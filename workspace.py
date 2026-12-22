#!/usr/bin/env python3
"""Youlina operational controller for the shared Felina workspace."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from threading import Event
from typing import TextIO
import html
import os
import re
import sys
import tempfile
import time

from PyQt6.QtCore import QSettings, Qt, QThread, QUrl, pyqtSignal
from PyQt6.QtGui import QDesktopServices, QKeySequence
from PyQt6.QtWidgets import QApplication, QBoxLayout, QDialog, QDialogButtonBox, QFileDialog, QHBoxLayout, QLabel, QMessageBox, QPlainTextEdit, QPushButton, QSizePolicy, QTreeWidgetItem, QVBoxLayout

from .product import PRODUCT
from .video_downloader import (
    VideoDownloadError, download_youtube_video_isolated,
    normalise_youtube_url,
)

from .runtime_support import probe_runtime, installation_help, installation_commands, failure_guidance

APP_NAME = "Youlina"
APP_ID = PRODUCT.component_id
APP_VERSION = PRODUCT.version
ORGANISATION = "brunonlinespace"
DESKTOP_ID = PRODUCT.desktop_id
PROJECT_URL = PRODUCT.repository
PROFILE_URL = "https://github.com/brunonlinespace"
DEFAULT_DOWNLOAD_FOLDER = Path.home() / "Downloads" / 'Youlina'
PROGRAM_DIR = Path(__file__).resolve().parent
from felina_fetcher.engine_api import worker_command
ASSET_DIR = PROGRAM_DIR / "assets"
ENGINE_LOGO = ASSET_DIR / "youlina-logo-master.png"
ERROR_REPORT_NAME = "youlina-errors.txt"
EXPORTED_LOG_NAME = "youlina-download-log.txt"
EXPORTED_ERROR_LOG_NAME = "youlina-error-log.txt"
CRASH_DIAGNOSTIC_NAME = PRODUCT.log_name()


class VideoThread(QThread):
    """Own one yt-dlp download outside the GUI thread."""

    log_line = pyqtSignal(str)
    progress = pyqtSignal(dict)

    def __init__(
        self,
        url: str,
        folder: str,
        subtitles: bool,
        media_mode: str,
        format_choice: str,
        quality: str,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.url = url
        self.folder = folder
        self.subtitles = bool(subtitles)
        self.media_mode = media_mode
        self.format_choice = format_choice
        self.quality = quality
        self.stop_event = Event()
        self.summary: dict | None = None
        self.error_message = ""

    def stop(self) -> None:
        self.stop_event.set()

    def run(self) -> None:
        try:
            summary = download_youtube_video_isolated(
                self.url,
                self.folder,
                subtitles=self.subtitles,
                media_mode=self.media_mode,
                format_choice=self.format_choice,
                quality=self.quality,
                stop_event=self.stop_event,
                on_log=self.log_line.emit,
                on_progress=self.progress.emit,
                _worker_command_prefix=worker_command(PRODUCT, "--youlina-worker"),
            )
            self.summary = summary.to_dict()
        except VideoDownloadError as exc:
            self.error_message = str(exc)
        except Exception as exc:  # defensive boundary around a third-party downloader
            self.error_message = f"Unexpected downloader failure: {exc}"


class YoulinaController:
    """Operational state, processing callbacks and runtime diagnostics."""

    def initialize_controller(self, host) -> None:
        self.host = host
        self.config_directory = host.engine_config_directory
        self.config_file = self.config_directory / f"{PRODUCT.config_id}.conf"
        self._settings_init_error = ""
        try:
            self.config_directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        except OSError as exc:
            directory_error = str(exc)
            self._settings_init_error = (
                f"{self._settings_init_error}; {directory_error}"
                if self._settings_init_error
                else directory_error
            )
        self.settings = QSettings(str(self.config_file), QSettings.Format.IniFormat)
        self._harden_config_permissions()

        self.video_worker: VideoThread | None = None
        self._close_when_worker_finishes = False
        self.download_folder = str(DEFAULT_DOWNLOAD_FOLDER)
        self.media_mode = "video"
        self.video_format_choice = "mp4"
        self.audio_format_choice = "m4a"
        self.video_quality_choice = "1080"
        self._updating_output_controls = False
        self.automatic_full_export = False
        self._download_tree_items: dict[tuple[str, ...], QTreeWidgetItem] = {}
        self._session_log_stream: TextIO | None = None
        try:
            self._session_log_stream = tempfile.TemporaryFile(
                mode="w+", encoding="utf-8", newline="\n", buffering=1
            )
        except OSError:
            pass


    def show_runtime(self, report=None) -> None:
        # QAction can supply a boolean; never interpret it as a report.
        if report is None or isinstance(report, bool):
            report = probe_runtime()
        dialog = QDialog(self)
        dialog.setWindowTitle(self._dialog_title("Runtime"))
        dialog.resize(640, 460)
        layout = QVBoxLayout(dialog)
        details = QPlainTextEdit(dialog)
        details.setReadOnly(True)
        layout.addWidget(details)
        def render(current):
            details.setPlainText(current.describe() + "\n\n" + installation_help(current))
            copy_commands.setEnabled(bool(installation_commands(current)))
            copy_commands.setProperty("commands", installation_commands(current))
        row = QHBoxLayout()
        refresh = QPushButton("Refresh", dialog)
        refresh.clicked.connect(lambda: render(probe_runtime()))
        row.addWidget(refresh)
        copy_commands = QPushButton("Copy installation commands", dialog)
        copy_commands.clicked.connect(lambda: QApplication.clipboard().setText(copy_commands.property("commands") or ""))
        row.addWidget(copy_commands)
        render(report)
        row.addStretch(1)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, parent=dialog)
        buttons.rejected.connect(dialog.reject)
        row.addWidget(buttons)
        layout.addLayout(row)
        dialog.exec()


    def _runtime_ready(self, media_mode: str) -> bool:
        report = probe_runtime()
        if report.blocking:
            self.status_message.setText("Download not started — runtime requirements missing")
            self.show_runtime(report)
            return False
        # Optional tools affect available formats; they must not prevent the
        # original downloader from trying its native single-stream fallback.
        return True


    def _source_link_dropped(self, _url: str) -> None:
        self.status_message.setText("Video link inserted")
        self._save_settings()


    def toggle_subtitles(self) -> None:
        checked = self.subtitles_action.isChecked()
        self.set_choice_value(self.extras_combo, checked)
        self._save_settings()


    def _extras_choice_changed(self) -> None:
        if self._updating_output_controls:
            return
        checked = bool(self.extras_combo.currentData())
        if self.subtitles_action.isChecked() != checked:
            self.subtitles_action.setChecked(checked)
        self._save_settings()


    def _sync_output_controls(self) -> None:
        """Populate dependent output controls without creating signal loops."""
        self._updating_output_controls = True
        try:
            self.set_choice_value(self.media_combo, self.media_mode)
            if hasattr(self, "media_output_actions"):
                action = self.media_output_actions.get(self.media_mode)
                if action is not None:
                    action.setChecked(True)
            if self.media_mode == "audio":
                self.set_choice_items(self.format_combo, (("M4A", "m4a"), ("WebM / Opus", "webm")),
                                      self.audio_format_choice)
                self.quality_combo.setEnabled(False)
                self.quality_combo.setToolTip("Audio Only uses the best native audio stream in the selected format")
            else:
                self.set_choice_items(self.format_combo, (("MP4", "mp4"), ("WebM", "webm"), ("Auto", "auto")),
                                      self.video_format_choice)
                self.quality_combo.setEnabled(True)
                self.quality_combo.setToolTip("Maximum video resolution; Best removes the resolution cap")
                self.set_choice_value(self.quality_combo, self.video_quality_choice)

            if hasattr(self, "format_output_actions"):
                selected_format = (
                    self.audio_format_choice if self.media_mode == "audio" else self.video_format_choice
                )
                for (mode, value), action in self.format_output_actions.items():
                    action.setVisible(mode == self.media_mode)
                    action.setChecked(mode == self.media_mode and value == selected_format)

            if hasattr(self, "quality_output_actions"):
                for value, action in self.quality_output_actions.items():
                    action.setChecked(value == self.video_quality_choice)
                self.quality_output_menu.setEnabled(self.media_mode == "video")

            subtitles_available = self.media_mode == "video"
            if not subtitles_available and self.subtitles_action.isChecked():
                self.subtitles_action.setChecked(False)
            self.subtitles_action.setEnabled(subtitles_available)
            if hasattr(self, "extras_combo"):
                self.set_choice_value(self.extras_combo, self.subtitles_action.isChecked())
                self.extras_combo.setEnabled(subtitles_available)
                if subtitles_available:
                    self.extras_combo.setToolTip(
                        "Choose whether creator-provided subtitles are downloaded"
                    )
                else:
                    self.extras_combo.setToolTip("Subtitles are unavailable for Audio Only output")
        finally:
            self._updating_output_controls = False


    def _media_mode_changed(self) -> None:
        if self._updating_output_controls:
            return
        value = str(self.media_combo.currentData() or "video")
        self.media_mode = value if value in {"video", "audio"} else "video"
        self._sync_output_controls()
        self._save_settings()


    def _set_media_mode_from_menu(self, value: str) -> None:
        self.media_mode = value if value in {"video", "audio"} else "video"
        self._sync_output_controls()
        self._save_settings()


    def _format_choice_changed(self) -> None:
        if self._updating_output_controls:
            return
        value = str(self.format_combo.currentData() or "")
        if self.media_mode == "audio":
            if value in {"m4a", "webm"}:
                self.audio_format_choice = value
        elif value in {"mp4", "webm", "auto"}:
            self.video_format_choice = value
        self._sync_output_controls()
        self._save_settings()


    def _set_format_from_menu(self, mode: str, value: str) -> None:
        if mode != self.media_mode:
            return
        if mode == "audio" and value in {"m4a", "webm"}:
            self.audio_format_choice = value
        elif mode == "video" and value in {"mp4", "webm", "auto"}:
            self.video_format_choice = value
        self._sync_output_controls()
        self._save_settings()


    def _quality_choice_changed(self) -> None:
        if self._updating_output_controls:
            return
        value = str(self.quality_combo.currentData() or "1080")
        if value in {"best", "1080", "720", "480"}:
            self.video_quality_choice = value
        self._sync_output_controls()
        self._save_settings()


    def _set_quality_from_menu(self, value: str) -> None:
        if value in {"best", "1080", "720", "480"}:
            self.video_quality_choice = value
        self._sync_output_controls()
        self._save_settings()


    def choose_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self,
            self._dialog_title("Choose Media Folder"),
            self.download_folder,
        )
        if folder:
            self.download_folder = folder
            self._sync_folder_display()
            self._refresh_download_tree()
            self._save_settings()


    def open_download_folder(self) -> None:
        target = Path(self.download_folder)
        try:
            target.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            QMessageBox.critical(self, self._dialog_title("Media Folder"), f"Cannot create the media folder:\n{exc}")
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))


    def clear_log(self) -> None:
        self.log.clear()
        self.error_log.clear()
        self._reset_counts()
        self._close_session_log_stream()
        try:
            self._session_log_stream = tempfile.TemporaryFile(
                mode="w+", encoding="utf-8", newline="\n", buffering=1
            )
        except OSError:
            self._session_log_stream = None


    def _session_log_text(self) -> str:
        text = self.log.toPlainText()
        if self._session_log_stream is not None:
            try:
                self._session_log_stream.seek(0)
                text = self._session_log_stream.read()
            except (OSError, ValueError):
                text = self.log.toPlainText()
        return text


    def _export_text_log(self, text: str, default_name: str, dialog_name: str) -> None:
        default_path = Path(self.download_folder) / default_name
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            self._dialog_title(dialog_name),
            str(default_path),
            "Text Files (*.txt);;All Files (*)",
        )
        if not file_path:
            return
        try:
            Path(file_path).write_text(text, encoding="utf-8")
        except OSError as exc:
            QMessageBox.critical(self, self._dialog_title(dialog_name), str(exc))
            return
        self.status_message.setText(f"{dialog_name} exported")


    def export_full_log_now(self) -> None:
        self._export_text_log(self._session_log_text(), EXPORTED_LOG_NAME, "Full Download Log")


    def export_error_log_now(self) -> None:
        text = self.error_log.toPlainText()
        if not text.strip():
            QMessageBox.information(
                self, self._dialog_title("Error Log"), "There are no errors in the current activity log."
            )
            return
        self._export_text_log(text, EXPORTED_ERROR_LOG_NAME, "Error Download Log")


    def toggle_automatic_full_export(self) -> None:
        self.automatic_full_export = self.automatic_full_export_action.isChecked()
        self._save_settings()


    def _automatic_export_session_log(self, job_folder: Path) -> None:
        if not self.automatic_full_export_action.isChecked():
            return
        target = job_folder / EXPORTED_LOG_NAME
        try:
            job_folder.mkdir(parents=True, exist_ok=True)
            self._append_log(f"INFO: Automatic full log export: {target}")
            target.write_text(self._session_log_text(), encoding="utf-8")
        except OSError as exc:
            self._append_log(f"ERROR: Automatic full log export failed — {exc}")


    def _create_job_folder(self) -> Path | None:
        download_root = Path(self.download_folder).expanduser()
        try:
            download_root.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            QMessageBox.critical(self, self._dialog_title("Media Folder"), f"Cannot create the media folder:\n{exc}")
            return None
        job_folder = download_root / datetime.now().strftime("%Y%m%d-%H%M%S")
        try:
            job_folder.mkdir(parents=False, exist_ok=False)
        except FileExistsError:
            QMessageBox.warning(
                self,
                self._dialog_title("Job Folder"),
                "A job folder for this exact second already exists. Please wait one second and try again.",
            )
            return None
        except OSError as exc:
            QMessageBox.critical(self, self._dialog_title("Job Folder"), f"Cannot create the job folder:\n{exc}")
            return None
        return job_folder


    def start_download(self) -> None:
        if self.host.shutting_down or self.video_worker is not None:
            return
        try:
            url = normalise_youtube_url(self.url_edit.text())
        except ValueError as exc:
            QMessageBox.warning(self, self._dialog_title("YouTube URL"), str(exc))
            self.url_edit.setFocus()
            self.url_edit.selectAll()
            return
        self.url_edit.setText(url)
        self._save_settings()
        format_choice = (
            self.audio_format_choice if self.media_mode == "audio" else self.video_format_choice
        )
        quality = "best" if self.media_mode == "audio" else self.video_quality_choice
        self._start_video_download(
            url,
            self.media_mode == "video" and self.subtitles_action.isChecked(),
            self.media_mode,
            format_choice,
            quality,
        )


    def stop_download(self) -> None:
        if self.video_worker and self.video_worker.isRunning():
            self.status_message.setText("Stopping download…")
            self.stop_action.setEnabled(False)
            self.primary_toggle_button.setEnabled(False)
            self.video_worker.stop()


    def _start_video_download(
        self,
        url: str,
        subtitles: bool,
        media_mode: str,
        format_choice: str,
        quality: str,
    ) -> None:
        if self.host.shutting_down or self.video_worker is not None:
            return
        if not self._runtime_ready(media_mode):
            return
        job_folder = self._create_job_folder()
        if job_folder is None:
            return
        self.clear_log()
        self._refresh_download_tree()
        self._append_log(f"{APP_NAME} {APP_VERSION}")
        self._append_log(f"Job folder: {job_folder}")
        self._append_log(f"YouTube URL: {url}")
        self._append_log("Subtitles: creator-provided/all languages" if subtitles else "Subtitles: off")
        if media_mode == "audio":
            format_label = "M4A" if format_choice == "m4a" else "WebM / Opus"
            self._append_log(f"Output: Audio Only / {format_label} / Best native audio")
        else:
            format_label = {"mp4": "MP4", "webm": "WebM", "auto": "Auto"}.get(format_choice, format_choice)
            quality_label = "Best" if quality == "best" else f"up to {quality}p"
            self._append_log(f"Output: Video / {format_label} / {quality_label}")
        self._append_log("Transcoding: disabled (native streams; merge only when needed)")

        worker = VideoThread(
            url,
            str(job_folder),
            subtitles,
            media_mode,
            format_choice,
            quality,
            self,
        )
        self.video_worker = worker
        worker.log_line.connect(self._append_log)
        worker.progress.connect(self._update_video_progress)
        worker.finished.connect(self._video_worker_finished)
        self._set_video_running(True)
        self.busy_bar.setRange(0, 0)
        worker.start()


    def _update_video_progress(self, state: dict) -> None:
        status = str(state.get("status") or "")
        percent = state.get("percent")
        noun = "audio" if self.video_worker and self.video_worker.media_mode == "audio" else "video"
        if isinstance(percent, (int, float)) and percent >= 0:
            value = max(0, min(int(float(percent) * 10), 1000))
            self.busy_bar.setRange(0, 1000)
            self.busy_bar.setValue(value)
            self.status_message.setText(f"Downloading {noun}… {float(percent):.1f}%")
        elif status == "postprocessing":
            self.busy_bar.setRange(0, 0)
            self.status_message.setText(f"Finalising {noun}…")
        else:
            self.busy_bar.setRange(0, 0)
            self.status_message.setText(f"Downloading {noun}…")


    def _video_worker_finished(self) -> None:
        worker = self.video_worker
        if worker is None:
            return
        summary = worker.summary
        error_message = worker.error_message
        if error_message:
            guidance = failure_guidance(error_message)
            if guidance:
                error_message += "\n\n" + guidance
        worker_folder = Path(worker.folder)
        self.video_worker = None
        self._set_video_running(False)
        worker.deleteLater()

        if self._close_when_worker_finishes:
            if error_message:
                self._append_log(f"ERROR: Download — {error_message}")
            else:
                self._append_log("INFO: Download stopped during application shutdown.")
            self._automatic_export_session_log(worker_folder)
            self._close_when_worker_finishes = False
            return

        if error_message:
            self._append_log(f"ERROR: Download — {error_message}")
            self.error_count.setText("Errors: 1")
            errors_index = self._review_index("errors")
            if errors_index >= 0:
                self.log_tabs.setTabText(errors_index, "Errors (1)")
            self.status_message.setText("Download failed")
            self._set_progress_idle()
            self._write_error_report(error_message, worker_folder)
            self._automatic_export_session_log(worker_folder)
            self.engine_notification(QMessageBox.Icon.Critical, self._dialog_title("Download Failed"), error_message)
            self._refresh_download_tree()
            return
        if summary is None:
            self._append_log("ERROR: Download — worker finished without a result.")
            self.status_message.setText("Download failed")
            self._set_progress_idle()
            self._automatic_export_session_log(worker_folder)
            self.engine_notification(
                QMessageBox.Icon.Critical,
                self._dialog_title("Download Failed"),
                "The downloader finished without returning a result.",
            )
            return

        files = [str(path) for path in summary.get("files", [])]
        media_mode = str(summary.get("media_mode") or "video")
        self.download_count.setText(f"Downloaded Files: {len(files)}")
        for path_text in files:
            path = Path(path_text)
            if path.suffix.lower() in {".vtt", ".srt", ".ass", ".ssa", ".lrc"}:
                prefix = "SUBTITLE"
            else:
                prefix = "AUDIO" if media_mode == "audio" else "VIDEO"
            self._append_log(f"{prefix}: {path}")

        if bool(summary.get("stopped")):
            self._append_log("INFO: Download stopped by user.")
            self.status_message.setText("Download stopped")
            self._set_progress_idle()
            self._refresh_download_tree()
            self._automatic_export_session_log(worker_folder)
            self.engine_notification(
                QMessageBox.Icon.Information,
                self._dialog_title("Download Stopped"),
                f"The download was stopped. Completed files: {len(files)}.",
            )
            return

        self._append_log("INFO: Download finished successfully.")
        self.status_message.setText("Download finished")
        self._set_progress_finished()
        self._refresh_download_tree()
        self._automatic_export_session_log(worker_folder)
        title = str(summary.get("title") or ("Audio" if media_mode == "audio" else "Video"))
        folder = str(summary.get("output_dir") or self.download_folder)
        self.engine_notification(
            QMessageBox.Icon.Information,
            self._dialog_title("Download Finished"),
            f"{title}\n\nDownloaded files: {len(files)}\n\nSaved in:\n{folder}",
        )


    def _write_error_report(self, message: str, job_folder: Path) -> None:
        try:
            root = Path(self.download_folder).expanduser().resolve(strict=False)
            target = job_folder.expanduser().resolve(strict=False)
            target.relative_to(root)
            target.mkdir(parents=True, exist_ok=True)
            (target / ERROR_REPORT_NAME).write_text(
                "Youlina downloader error\n" + message.strip() + "\n",
                encoding="utf-8",
            )
        except (OSError, ValueError):
            pass


    def _set_video_running(self, running: bool) -> None:
        self.start_action.setEnabled(not running)
        self.stop_action.setEnabled(running)
        self.choose_folder_action.setEnabled(not running)
        self.open_folder_action.setEnabled(not running)
        self.export_log_action.setEnabled(not running)
        self.source_action.setEnabled(not running)
        subtitles_available = (not running) and self.media_mode == "video"
        self.subtitles_action.setEnabled(subtitles_available)
        self.extras_combo.setEnabled(subtitles_available)
        self.media_combo.setEnabled(not running)
        self.format_combo.setEnabled(not running)
        self.quality_combo.setEnabled(not running and self.media_mode == "video")
        self.media_output_menu.setEnabled(not running)
        self.format_output_menu.setEnabled(not running)
        self.quality_output_menu.setEnabled(not running and self.media_mode == "video")
        self.url_edit.setEnabled(not running)
        self.primary_toggle_button.setEnabled(True)
        self._sync_primary_toggle_button(running)
        if running:
            noun = "audio" if self.media_mode == "audio" else "video"
            self.status_message.setText(f"Downloading {noun}…")


    def _set_progress_finished(self) -> None:
        self.busy_bar.setRange(0, 1000)
        self.busy_bar.setValue(1000)


    def _dialog_title(self, text: str) -> str:
        return f"{text} — {APP_NAME}"


    def _append_log(self, text: str) -> None:
        if self._session_log_stream is not None:
            try:
                self._session_log_stream.write(text + "\n")
            except (OSError, ValueError):
                self._close_session_log_stream()

        self.log.appendPlainText(text)
        self.log.verticalScrollBar().setValue(self.log.verticalScrollBar().maximum())

        if text.startswith("ERROR:") or text.startswith("Fatal error:"):
            self.error_log.appendPlainText(text)
            self.error_log.verticalScrollBar().setValue(self.error_log.verticalScrollBar().maximum())

        if text.startswith(("VIDEO:", "AUDIO:", "SUBTITLE:")):
            _kind, _separator, path_text = text.partition(":")
            if path_text.strip():
                self._add_download_tree_path(Path(path_text.strip()))


    def _reset_counts(self) -> None:
        self.download_count.setText("Downloaded Files: 0")
        self.error_count.setText("Errors: 0")
        errors_index = self._review_index("errors")
        if errors_index >= 0:
            self.log_tabs.setTabText(errors_index, "Errors")


    def _harden_config_permissions(self) -> None:
        if os.name == "nt":
            return
        try:
            if self.config_directory.exists():
                self.config_directory.chmod(0o700)
            if self.config_file.exists():
                self.config_file.chmod(0o600)
        except OSError:
            pass


    def _close_session_log_stream(self) -> None:
        stream = self._session_log_stream
        self._session_log_stream = None
        if stream is None:
            return
        try:
            stream.flush()
        except (OSError, ValueError):
            pass
        try:
            stream.close()
        except (OSError, ValueError):
            pass


    def standalone_smoke_checks(self, app):
        """Exercise the original product GUI smoke assertions without network."""
        # Smoke checks must not depend on a developer/user's saved layout and must
        # not rewrite their preferences merely because the smoke mode was invoked.
        self._restoring_settings = True
        self.show_configuration_action.setChecked(True)
        self.show_review_action.setChecked(True)
        self.layout_mode = 1
        self.layout_actions[1].setChecked(True)
        self.apply_layout_mode()
        self._restoring_settings = False
        app.processEvents()
        checks = {
            "three inspector tabs": self.log_tabs.count() == 3,
            "results tab": self._review_index("results") >= 0,
            "errors tab": self._review_index("errors") >= 0,
            "activity tab": self._review_index("activity") >= 0,
            "review heading": self.review_heading.text() == "<b>REVIEW</b>",
            "review movable": self.log_tabs.isMovable(),
            "review visibility action": self.show_review_action.isCheckable(),
            "configuration shortcut": self.show_configuration_action.shortcut().toString()
            == QKeySequence("Ctrl+Alt+C").toString(),
            "review shortcut": self.show_review_action.shortcut().toString()
            == QKeySequence("Ctrl+Alt+R").toString(),
            "status shortcut": self.show_status_action.shortcut().toString()
            == QKeySequence("Ctrl+Alt+S").toString(),
            "source shortcut": self.source_action.shortcut().toString()
            == QKeySequence("Ctrl+S").toString(),
            "target placeholder": self.url_edit.placeholderText().startswith("https://www.youtube.com/"),
            "media selector": self.media_combo.currentData() in {"video", "audio"},
            "format selector": self.format_combo.currentData() in {"mp4", "webm", "auto", "m4a"},
            "quality selector": self.quality_combo.currentData() in {"best", "1080", "720", "480"},
            "configuration splitter": self.workspace_splitter.objectName() == "configurationReviewSplitter",
            "source fixed outside splitter": self.workspace_splitter.indexOf(self.source_section) == -1,
            "action fixed outside splitter": self.workspace_splitter.indexOf(self.action_section) == -1,
            "configuration movable": self.workspace_splitter.indexOf(self.configuration_slot) >= 0,
            "four layouts": len(self.layout_actions) == 4,
            "configuration visibility action": self.show_configuration_action.isCheckable(),
            "top configuration heading": self.configuration_heading.isVisible(),
            "top output heading hidden": not self.output_heading.isVisible(),
            "top save heading hidden": not self.destination_heading.isVisible(),
            "top save field label": self.destination_field_label.isVisible(),
            "top save path label": self.destination_field_label.text() == "Current save path:",
            "top path is label": isinstance(self.folder_display, QLabel),
            "top path no sidebar prefix": not self.folder_display.text().startswith("Current save path:"),
            "top save buttons inline": self.destination_buttons_layout.direction() == QBoxLayout.Direction.LeftToRight,
            "top logs hidden": not self.logs_section.isVisible(),
            "top configuration direct": self.configuration_scroll.widget() is None
            and self.configuration_panel.parent() is self.configuration_slot,
            "top configuration no scroll": not self.configuration_scroll.isVisible(),
            "top two-row sections": self.configuration_sections_layout.direction()
            == QBoxLayout.Direction.TopToBottom,
            "top output controls horizontal": self.output_controls_layout.direction()
            == QBoxLayout.Direction.LeftToRight,
            "extras dropdown": self.extras_combo.currentData() in {False, True},
            "source menu first": self.operation_menu.actions()[0] is self.source_action,
            "download menu log order": self.operation_menu.actions().index(self.clear_log_action)
            < self.operation_menu.actions().index(self.export_download_logs_menu.menuAction()),
            "full log export submenu": self.export_log_action in self.export_download_logs_menu.actions(),
            "progress heading": self.progress_heading.text() == "<b>PROGRESS</b>",
            "bottom action order": self.progress_controls_layout.indexOf(self.busy_bar)
            < self.progress_controls_layout.indexOf(self.primary_toggle_button),
            "source top policy": self.source_section.sizePolicy().verticalPolicy()
            == QSizePolicy.Policy.Maximum,
            "progress bottom policy": self.action_section.sizePolicy().verticalPolicy()
            == QSizePolicy.Policy.Maximum,
            "media folder labels": self.open_folder_action.text() == "Open Media Folder"
            and self.choose_folder_action.text() == "Choose Media Folder…",
        }

        # Left/Right must be genuine top-aligned sidebars with OUTPUT then SAVE TO,
        # and no CONFIGURATION heading. Exercise the reflow rather than only
        # checking static declarations.
        self._restoring_settings = True
        self.layout_mode = 3
        self.layout_actions[3].setChecked(True)
        self.apply_layout_mode()
        self._restoring_settings = False
        app.processEvents()
        checks.update({
            "sidebar horizontal splitter": self.workspace_splitter.orientation() == Qt.Orientation.Horizontal,
            "sidebar configuration heading hidden": not self.configuration_heading.isVisible(),
            "sidebar output heading": self.output_heading.isVisible(),
            "sidebar save heading": self.destination_heading.isVisible(),
            "sidebar save field label hidden": not self.destination_field_label.isVisible(),
            "sidebar current path prefix": self.folder_display.text().startswith("Current save path:"),
            "sidebar path wraps": self.folder_display.wordWrap(),
            "sidebar save buttons stacked": self.destination_buttons_layout.direction()
            == QBoxLayout.Direction.TopToBottom,
            "sidebar logs heading": self.logs_section.isVisible()
            and self.logs_heading.text() == "<b>LOGS</b>",
            "sidebar sections vertical": self.configuration_sections_layout.direction()
            == QBoxLayout.Direction.TopToBottom,
            "sidebar output vertical": self.output_controls_layout.direction()
            == QBoxLayout.Direction.TopToBottom,
            "sidebar top alignment": bool(
                self.configuration_layout.alignment() & Qt.AlignmentFlag.AlignTop
            ),
        })

        self._restoring_settings = True
        self._set_media_mode_from_menu("audio")
        self._restoring_settings = False
        app.processEvents()
        checks.update({
            "audio subtitles action disabled": not self.subtitles_action.isEnabled(),
            "audio extras disabled": not self.extras_combo.isEnabled(),
            "audio subtitles forced off": not self.subtitles_action.isChecked(),
        })

        return checks


    def _relative_parts(self, path: Path) -> tuple[str, ...] | None:
        try:
            root = Path(self.download_folder).expanduser().resolve(strict=False)
            resolved = path.expanduser().resolve(strict=False)
            relative = resolved.relative_to(root)
        except (OSError, ValueError):
            return None
        return tuple(relative.parts)


    @staticmethod
    def _format_size(size: int) -> str:
        units = ["B", "KiB", "MiB", "GiB", "TiB"]
        value = float(max(0, size))
        unit = units[0]
        for unit in units:
            if value < 1024 or unit == units[-1]:
                break
            value /= 1024.0
        return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"


    @staticmethod
    def _file_type_label(path: Path) -> str:
        if path.is_dir():
            return "Folder"
        suffix = path.suffix.lower()
        if suffix in {".vtt", ".srt", ".ass", ".ssa", ".lrc"}:
            return "Subtitle"
        if suffix in {".mp4", ".mkv", ".webm", ".mov", ".m4a", ".mp3", ".opus"}:
            return "Media"
        return suffix[1:].upper() if suffix.startswith(".") else "File"


    def _add_download_tree_path(self, path: Path) -> None:
        parts = self._relative_parts(path)
        if not parts:
            return
        parent = self.download_tree.invisibleRootItem()
        cumulative: list[str] = []
        for part in parts:
            cumulative.append(part)
            key = tuple(cumulative)
            item = self._download_tree_items.get(key)
            current_path = Path(self.download_folder, *cumulative)
            if item is None:
                item = QTreeWidgetItem(parent)
                item.setText(0, part)
                self._download_tree_items[key] = item
                parent.addChild(item)
            try:
                stat_result = current_path.stat()
            except OSError:
                parent = item
                continue
            is_dir = current_path.is_dir()
            item.setText(1, "" if is_dir else self._format_size(stat_result.st_size))
            item.setText(2, self._file_type_label(current_path))
            item.setText(3, datetime.fromtimestamp(stat_result.st_mtime).strftime("%Y-%m-%d %H:%M:%S"))
            parent = item
        if self.download_tree_filter.text().strip():
            self._apply_download_tree_filter()


    def _refresh_download_tree(self) -> None:
        self.download_tree.setSortingEnabled(False)
        self.download_tree.clear()
        self._download_tree_items.clear()
        root = Path(self.download_folder)
        if root.exists():
            try:
                paths = sorted(root.rglob("*"))
            except OSError:
                paths = []
            for path in paths:
                if path.is_dir() or not path.is_file():
                    continue
                if path.name in {ERROR_REPORT_NAME, EXPORTED_LOG_NAME}:
                    continue
                self._add_download_tree_path(path)
        self.download_tree.expandToDepth(1)
        self.download_tree.setSortingEnabled(True)
        self.download_tree.sortItems(0, Qt.SortOrder.AscendingOrder)
        self._apply_download_tree_filter()


    def _apply_download_tree_filter(self) -> None:
        needle = self.download_tree_filter.text().strip().lower()
        root = self.download_tree.invisibleRootItem()
        for i in range(root.childCount()):
            self._filter_tree_item(root.child(i), needle)


    def _filter_tree_item(self, item: QTreeWidgetItem, needle: str) -> bool:
        matched_here = (
            any(needle in (item.text(column) or "").lower() for column in range(4))
            if needle
            else True
        )
        child_match = False
        for index in range(item.childCount()):
            child_match = self._filter_tree_item(item.child(index), needle) or child_match
        visible = matched_here or child_match
        item.setHidden(not visible)
        return visible


    def discard_failed_initialization(self):
        self.stop_initialization_timers()
        stream = getattr(self, '_session_log_stream', None)
        if stream is not None:
            stream.close()
            self._session_log_stream = None


    def operation_active(self):
        return self.video_worker is not None


    def begin_shutdown(self):
        self.dismiss_engine_notifications()
        self._save_settings()
        self._close_when_worker_finishes = True
        if self.video_worker is not None:
            self.status_message.setText("Stopping before exit…")
            self.video_worker.stop()


    def shutdown_ready(self):
        return self.video_worker is None


    def finalize_shutdown(self):
        self._close_session_log_stream()


    def finish_after_event_loop(self):
        self.wait_for_completion_signal(self.video_worker)


    def normalize_source(self, text):
        return normalise_youtube_url(text)

    def restore_operational_settings(self):
        last_url = self.settings.value("last_url", "")
        download_folder = self.settings.value("download_folder", str(DEFAULT_DOWNLOAD_FOLDER))
        subtitles = self.settings.value("download_subtitles", False)
        media_mode = self.settings.value("media_mode", "video")
        video_format = self.settings.value("video_format", "mp4")
        audio_format = self.settings.value("audio_format", "m4a")
        video_quality = self.settings.value("video_quality", "1080")
        automatic_full_export = self.settings.value("automatic_full_export", False)
        self.url_edit.setText(str(last_url or ""))
        self.download_folder = str(download_folder or self.download_folder)
        self.subtitles_action.setChecked(self._as_bool(subtitles))
        self.media_mode = str(media_mode or "video")
        if self.media_mode not in {"video", "audio"}:
            self.media_mode = "video"
        self.video_format_choice = str(video_format or "mp4")
        if self.video_format_choice not in {"mp4", "webm", "auto"}:
            self.video_format_choice = "mp4"
        self.audio_format_choice = str(audio_format or "m4a")
        if self.audio_format_choice not in {"m4a", "webm"}:
            self.audio_format_choice = "m4a"
        self.video_quality_choice = str(video_quality or "1080")
        if self.video_quality_choice not in {"best", "1080", "720", "480"}:
            self.video_quality_choice = "1080"
        self._sync_output_controls()
        self.automatic_full_export = self._as_bool(automatic_full_export)
        self.automatic_full_export_action.setChecked(self.automatic_full_export)
        self._sync_folder_display()
        self._refresh_download_tree()
        self._set_video_running(False)
        self._set_progress_idle()
        if self._settings_init_error:
            self.status_message.setText(f"Preferences are not writable: {self._settings_init_error}")

    def save_operational_settings(self):
        self.settings.setValue("last_url", self.url_edit.text().strip())
        self.settings.setValue("download_folder", self.download_folder.strip())
        self.settings.setValue("download_subtitles", self.subtitles_action.isChecked())
        self.settings.setValue("media_mode", self.media_mode)
        self.settings.setValue("video_format", self.video_format_choice)
        self.settings.setValue("audio_format", self.audio_format_choice)
        self.settings.setValue("video_quality", self.video_quality_choice)
        self.settings.setValue("automatic_full_export", self.automatic_full_export_action.isChecked())
        self.settings.sync()
        self._harden_config_permissions()
