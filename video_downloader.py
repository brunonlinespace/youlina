"""Single-video YouTube downloader for Youlina.

This module deliberately keeps yt-dlp isolated from the GUI shell.  It
uses the Python API, accepts only direct YouTube video URLs, never imports
browser cookies or netrc credentials, and never enables remote yt-dlp
components.  yt-dlp and yt-dlp-ejs are runtime dependencies of the experimental
branch; ffmpeg and a supported JavaScript runtime remain host tools.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from importlib.util import find_spec
from pathlib import Path
from threading import Event
from typing import Callable
from urllib.parse import parse_qs, urlsplit, urlunsplit
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

MAX_VIDEO_URL_LENGTH = 8192
MAX_VIDEO_BYTES = 20 * 1024 * 1024 * 1024
_YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
    "www.youtu.be",
}
_URL_RE = re.compile(r"https?://[^\s<>'\"]+", re.IGNORECASE)


class VideoDownloadError(RuntimeError):
    """User-facing failure from the experimental video downloader."""


@dataclass(slots=True)
class VideoCapabilities:
    yt_dlp_available: bool
    yt_dlp_ejs_available: bool
    ffmpeg_path: str = ""
    js_runtime: str = ""
    js_runtime_path: str = ""
    js_runtime_version: str = ""
    js_runtime_issue: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(slots=True)
class VideoDownloadSummary:
    url: str
    output_dir: str
    title: str = ""
    video_id: str = ""
    downloaded_files: int = 0
    files: list[str] = field(default_factory=list)
    stopped: bool = False
    used_ffmpeg: bool = False
    js_runtime: str = ""
    subtitles_requested: bool = False
    media_mode: str = "video"
    format_choice: str = "mp4"
    quality: str = "1080"

    def to_dict(self) -> dict:
        return asdict(self)


def _which(name: str) -> str:
    return shutil.which(name) or ""


def _parse_version_tuple(text: str) -> tuple[int, ...]:
    match = re.search(r"(?:^|\s|v)(\d+)(?:\.(\d+))?(?:\.(\d+))?", text or "")
    if not match:
        return ()
    return tuple(int(part or 0) for part in match.groups())


def _runtime_version(path: str) -> str:
    try:
        kwargs = {
            "stdout": subprocess.PIPE,
            "stderr": subprocess.STDOUT,
            "text": True,
            "timeout": 2,
            "check": False,
        }
        if os.name == "nt":
            kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        completed = subprocess.run([path, "--version"], **kwargs)
    except (OSError, subprocess.SubprocessError):
        return ""
    first_line = (completed.stdout or "").splitlines()[:1]
    return first_line[0].strip() if first_line else ""


def detect_video_capabilities() -> VideoCapabilities:
    """Return dependency availability and a genuinely supported JS runtime."""
    runtime = ""
    runtime_path = ""
    runtime_version = ""
    runtime_issues: list[str] = []
    requirements = (("deno", (2, 3)), ("node", (22, 0)))
    for name, minimum in requirements:
        candidate = _which(name)
        if not candidate:
            continue
        version_text = _runtime_version(candidate)
        parsed = _parse_version_tuple(version_text)
        if parsed and parsed >= minimum:
            runtime = name
            runtime_path = candidate
            runtime_version = version_text
            break
        minimum_text = ".".join(str(part) for part in minimum)
        found = version_text or "unknown version"
        runtime_issues.append(f"{name} {found} is below/unverified for the required {minimum_text}+")
    return VideoCapabilities(
        yt_dlp_available=find_spec("yt_dlp") is not None,
        yt_dlp_ejs_available=find_spec("yt_dlp_ejs") is not None,
        ffmpeg_path=_which("ffmpeg"),
        js_runtime=runtime,
        js_runtime_path=runtime_path,
        js_runtime_version=runtime_version,
        js_runtime_issue="; ".join(runtime_issues),
    )


def normalise_youtube_url(value: str) -> str:
    """Validate and normalize a direct YouTube video URL.

    Playlist/channel/search URLs are rejected. A watch URL may contain a
    playlist parameter, but only its explicit ``v=`` video is retained.
    """
    text = (value or "").strip()
    if not text:
        raise ValueError("Enter a YouTube video URL.")
    if len(text) > MAX_VIDEO_URL_LENGTH:
        raise ValueError("The YouTube URL is too long.")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        raise ValueError("The YouTube URL contains control characters.")
    if "://" not in text:
        text = "https://" + text

    try:
        parsed = urlsplit(text)
        host = (parsed.hostname or "").lower().rstrip(".")
        port = parsed.port
    except ValueError as exc:
        raise ValueError(f"Invalid YouTube URL: {exc}") from exc

    if parsed.scheme.lower() not in {"http", "https"}:
        raise ValueError("Only HTTP or HTTPS YouTube URLs are supported.")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("YouTube URLs containing embedded credentials are not supported.")
    if host not in _YOUTUBE_HOSTS:
        raise ValueError("This experimental downloader accepts YouTube video URLs only.")
    if port not in (None, 80, 443):
        raise ValueError("Non-standard ports are not supported for YouTube downloads.")

    path = parsed.path or "/"
    query = parse_qs(parsed.query, keep_blank_values=True)
    video_id = ""
    canonical_path = path
    canonical_query = ""

    if host in {"youtu.be", "www.youtu.be"}:
        parts = [part for part in path.split("/") if part]
        if parts:
            video_id = parts[0]
            canonical_path = "/" + video_id
    elif path == "/watch":
        values = query.get("v", [])
        if values:
            video_id = values[0].strip()
            canonical_query = "v=" + video_id
    else:
        parts = [part for part in path.split("/") if part]
        if len(parts) >= 2 and parts[0] in {"shorts", "live", "embed"}:
            video_id = parts[1].strip()
            canonical_path = f"/{parts[0]}/{video_id}"

    if not video_id or not re.fullmatch(r"[A-Za-z0-9_-]{6,32}", video_id):
        raise ValueError("Enter a direct YouTube video URL, not a channel, search, or playlist URL.")

    scheme = "https"
    netloc = host
    return urlunsplit((scheme, netloc, canonical_path, canonical_query, ""))


def _redact_log_message(message: str) -> str:
    """Remove query strings/fragments from URLs before they enter Youlina logs."""
    def replace(match: re.Match[str]) -> str:
        raw = match.group(0).rstrip(".,;:!?)\"]}")
        suffix = match.group(0)[len(raw):]
        try:
            parsed = urlsplit(raw)
            clean = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", ""))
        except ValueError:
            clean = "[URL]"
        return clean + suffix

    text = str(message).replace("\r", " ").replace("\n", " ").strip()
    return _URL_RE.sub(replace, text)


def _safe_files(output_dir: Path) -> list[str]:
    files: list[str] = []
    try:
        root = output_dir.resolve(strict=False)
    except OSError:
        root = output_dir
    for path in output_dir.rglob("*"):
        if not path.is_file() or path.is_symlink():
            continue
        name = path.name
        if name.endswith((".part", ".ytdl", ".tmp")) or ".part-" in name:
            continue
        try:
            resolved = path.resolve(strict=False)
            resolved.relative_to(root)
        except (OSError, ValueError):
            continue
        files.append(str(path))
    return sorted(files)


def _cleanup_partials(output_dir: Path) -> None:
    for path in output_dir.rglob("*"):
        if not path.is_file() or path.is_symlink():
            continue
        if path.name.endswith((".part", ".ytdl", ".tmp")) or ".part-" in path.name:
            try:
                path.unlink()
            except OSError:
                pass


def _cleanup_failed_job(output_dir: Path) -> None:
    """Delete downloader-produced files after a fatal failure in a dedicated empty job."""
    try:
        root = output_dir.resolve(strict=False)
    except OSError:
        root = output_dir
    paths = sorted(output_dir.rglob("*"), key=lambda item: len(item.parts), reverse=True)
    for path in paths:
        if path.is_symlink():
            continue
        try:
            resolved = path.resolve(strict=False)
            resolved.relative_to(root)
        except (OSError, ValueError):
            continue
        try:
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                path.rmdir()
        except OSError:
            pass


WORKER_POLL_SECONDS = 0.05
WORKER_GRACE_SECONDS = 1.5
TRANSIENT_DOWNLOAD_ATTEMPTS = 3
TRANSIENT_RETRY_DELAY_SECONDS = 1.25

MEDIA_MODES = {"video", "audio"}
VIDEO_FORMATS = {"auto", "mp4", "webm"}
AUDIO_FORMATS = {"m4a", "webm"}
VIDEO_QUALITIES = {"best", "1080", "720", "480"}


def _normalise_output_preferences(
    media_mode: str,
    format_choice: str,
    quality: str,
) -> tuple[str, str, str]:
    """Validate the small, app-owned output preset surface.

    Youlina intentionally exposes only native-stream selection.  It does not
    expose yt-dlp's arbitrary format language or any codec-transcoding option.
    """
    mode = str(media_mode or "video").strip().lower()
    if mode not in MEDIA_MODES:
        raise VideoDownloadError(f"Unsupported media mode: {media_mode!r}")

    selected_format = str(format_choice or ("mp4" if mode == "video" else "m4a")).strip().lower()
    allowed_formats = VIDEO_FORMATS if mode == "video" else AUDIO_FORMATS
    if selected_format not in allowed_formats:
        raise VideoDownloadError(f"Unsupported {mode} format: {format_choice!r}")

    selected_quality = str(quality or "best").strip().lower()
    if mode == "audio":
        selected_quality = "best"
    elif selected_quality not in VIDEO_QUALITIES:
        raise VideoDownloadError(f"Unsupported video quality: {quality!r}")
    return mode, selected_format, selected_quality


def _native_format_plan(
    media_mode: str,
    format_choice: str,
    quality: str,
    *,
    ffmpeg_available: bool,
) -> tuple[str, str, list[str]]:
    """Return primary selector, single-file retry selector and format sorting.

    The selectors choose streams already encoded by YouTube in the requested
    family.  ffmpeg may *merge* separate native video/audio streams, but this
    plan never configures an ExtractAudio, VideoConvertor or recode operation.
    """
    mode, selected_format, selected_quality = _normalise_output_preferences(
        media_mode, format_choice, quality
    )

    if mode == "audio":
        if selected_format == "m4a":
            primary = "ba[ext=m4a]/ba[acodec^=mp4a]"
        else:
            primary = "ba[ext=webm][acodec=opus]/ba[acodec=opus]/ba[ext=webm]"
        return primary, primary, []

    quality_filter = "" if selected_quality == "best" else f"[height<=?{selected_quality}]"
    if selected_format == "mp4":
        split = f"bv*[ext=mp4]{quality_filter}+ba[ext=m4a]/b[ext=mp4]{quality_filter}"
        single = f"b[ext=mp4]{quality_filter}"
    elif selected_format == "webm":
        split = f"bv*[ext=webm]{quality_filter}+ba[ext=webm]/b[ext=webm]{quality_filter}"
        single = f"b[ext=webm]{quality_filter}"
    else:
        split = f"bv*{quality_filter}+ba/b{quality_filter}"
        single = f"b{quality_filter}"

    primary = split if ffmpeg_available else single
    return primary, single, []


def _is_retryable_download_error(message: str) -> bool:
    """Return True for transfer failures worth a fresh YouTube re-extraction.

    yt-dlp already retries individual HTTP operations.  This outer classifier is
    intentionally narrow: it is for cases where the signed media URL itself may
    have gone stale or a transient CDN/network failure needs a fresh extraction.
    """
    text = str(message or "").lower()
    retry_markers = (
        "http error 403",
        "http error 408",
        "http error 409",
        "http error 425",
        "http error 429",
        "http error 500",
        "http error 502",
        "http error 503",
        "http error 504",
        "unable to download video data",
        "connection reset",
        "connection aborted",
        "remote end closed connection",
        "timed out",
        "timeout",
        "temporary failure",
    )
    return any(marker in text for marker in retry_markers)


def _wait_before_retry(stop_event: Event, seconds: float) -> bool:
    """Wait interruptibly; return False when the user requested Stop."""
    return not stop_event.wait(max(0.0, float(seconds)))


def _atomic_write_json(path: Path, payload: dict) -> None:
    temp = path.with_name(path.name + f".tmp-{os.getpid()}")
    temp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    os.replace(temp, path)


def _terminate_process_tree(process: subprocess.Popen, *, force: bool = False) -> None:
    """Terminate the isolated downloader and descendants without blocking the GUI.

    The worker is always started in a new POSIX session, so killing its process
    group also reaches ffmpeg/ffprobe children.  Windows uses taskkill /T for the
    same reason and never invokes a shell.
    """
    if process.poll() is not None:
        return
    if os.name == "nt":
        command = ["taskkill", "/PID", str(process.pid), "/T", "/F"]
        try:
            subprocess.run(
                command,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=3,
                check=False,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except (OSError, subprocess.SubprocessError):
            try:
                process.kill()
            except OSError:
                pass
        return

    sig = signal.SIGKILL if force else signal.SIGTERM
    try:
        os.killpg(process.pid, sig)
    except (ProcessLookupError, PermissionError, OSError):
        try:
            process.kill() if force else process.terminate()
        except OSError:
            pass


def video_worker_process_main(
    request_file: str | os.PathLike[str],
    events_file: str | os.PathLike[str],
    result_file: str | os.PathLike[str],
) -> int:
    """Hidden child-process entry point used by the GUI's kill-safe worker.

    No Qt objects are constructed here.  Progress/log IPC is append-only JSONL,
    avoiding pipe deadlocks when the GUI requests cancellation.
    """
    request_path = Path(request_file)
    events_path = Path(events_file)
    result_path = Path(result_file)
    try:
        request = json.loads(request_path.read_text(encoding="utf-8"))
        url = str(request["url"])
        output_dir = str(request["output_dir"])
        subtitles = bool(request.get("subtitles", False))
        media_mode = str(request.get("media_mode", "video"))
        format_choice = str(request.get("format_choice", "mp4"))
        quality = str(request.get("quality", "1080"))
    except Exception as exc:
        _atomic_write_json(result_path, {"ok": False, "error": f"Invalid worker request: {exc}"})
        return 2

    child_stop = Event()
    if os.name != "nt":
        def request_stop(_signum, _frame) -> None:
            child_stop.set()
        try:
            signal.signal(signal.SIGTERM, request_stop)
            signal.signal(signal.SIGINT, request_stop)
        except (ValueError, OSError):
            pass

    events_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        event_stream = events_path.open("a", encoding="utf-8", buffering=1)
    except OSError as exc:
        _atomic_write_json(result_path, {"ok": False, "error": f"Could not open worker event stream: {exc}"})
        return 2

    def send(kind: str, value) -> None:
        try:
            event_stream.write(json.dumps({"kind": kind, "value": value}, ensure_ascii=False) + "\n")
            event_stream.flush()
        except OSError:
            pass

    try:
        summary = download_youtube_video(
            url,
            output_dir,
            subtitles=subtitles,
            media_mode=media_mode,
            format_choice=format_choice,
            quality=quality,
            stop_event=child_stop,
            on_log=lambda message: send("log", str(message)),
            on_progress=lambda value: send("progress", dict(value)),
        )
        _atomic_write_json(result_path, {"ok": True, "summary": summary.to_dict()})
        return 0
    except VideoDownloadError as exc:
        _atomic_write_json(result_path, {"ok": False, "error": str(exc)})
        return 2
    except Exception as exc:
        _atomic_write_json(result_path, {"ok": False, "error": f"Unexpected downloader failure: {exc}"})
        return 2
    finally:
        try:
            event_stream.close()
        except OSError:
            pass


def _drain_worker_events(stream, on_log, on_progress) -> None:
    while True:
        position = stream.tell()
        line = stream.readline()
        if not line:
            stream.seek(position)
            break
        if not line.endswith("\n"):
            stream.seek(position)
            break
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        kind = event.get("kind")
        value = event.get("value")
        if kind == "log" and isinstance(value, str):
            on_log(value)
        elif kind == "progress" and isinstance(value, dict):
            on_progress(value)


def download_youtube_video_isolated(
    url: str,
    output_dir: str | os.PathLike[str],
    *,
    subtitles: bool = False,
    media_mode: str = "video",
    format_choice: str = "mp4",
    quality: str = "1080",
    stop_event: Event | None = None,
    on_log: Callable[[str], None] | None = None,
    on_progress: Callable[[dict], None] | None = None,
    worker_entrypoint: str | os.PathLike[str] | None = None,
    _worker_command: list[str] | None = None,
    _worker_command_prefix: list[str] | None = None,
) -> VideoDownloadSummary:
    """Run yt-dlp in a disposable child process so Stop is deterministic.

    Python threads cannot safely interrupt an extractor blocked in socket I/O or
    an ffmpeg postprocessor.  Isolating the third-party downloader lets Youlina
    terminate that entire process tree without terminating a Qt/Python thread.
    """
    target_url = normalise_youtube_url(url)
    media_mode, format_choice, quality = _normalise_output_preferences(
        media_mode, format_choice, quality
    )
    folder = Path(output_dir).expanduser().resolve()
    folder.mkdir(parents=True, exist_ok=True)
    try:
        if any(folder.iterdir()):
            raise VideoDownloadError("The video job folder must be empty before a download starts.")
    except OSError as exc:
        raise VideoDownloadError(f"Could not inspect the video job folder: {exc}") from exc

    stop_event = stop_event or Event()
    log = on_log or (lambda _message: None)
    progress = on_progress or (lambda _value: None)
    if stop_event.is_set():
        return VideoDownloadSummary(
            target_url,
            str(folder),
            stopped=True,
            subtitles_requested=subtitles,
            media_mode=media_mode,
            format_choice=format_choice,
            quality=quality,
        )

    with tempfile.TemporaryDirectory(prefix="youlina-worker-") as control_dir_text:
        control_dir = Path(control_dir_text)
        request_path = control_dir / "request.json"
        events_path = control_dir / "events.jsonl"
        result_path = control_dir / "result.json"
        request_path.write_text(
            json.dumps(
                {
                    "url": target_url,
                    "output_dir": str(folder),
                    "subtitles": bool(subtitles),
                    "media_mode": media_mode,
                    "format_choice": format_choice,
                    "quality": quality,
                }
            ),
            encoding="utf-8",
        )
        events_path.touch()

        if _worker_command_prefix is not None:
            # The host provides the pinned command prefix, not the complete IPC
            # command. Only this function knows the three per-job file paths.
            if _worker_command is not None:
                raise VideoDownloadError("Conflicting isolated worker launch commands.")
            command = [*_worker_command_prefix, str(request_path), str(events_path), str(result_path)]
        elif _worker_command is not None:
            # Legacy complete-command override (used by cancellation smoke tests).
            command = list(_worker_command)
        elif getattr(sys, "frozen", False):
            command = [
                sys.executable,
                "--youlina-worker",
                str(request_path),
                str(events_path),
                str(result_path),
            ]
        else:
            entrypoint = Path(worker_entrypoint) if worker_entrypoint else Path(__file__).resolve().parent.parent / "main.py"
            command = [
                sys.executable,
                str(entrypoint),
                "--youlina-worker",
                str(request_path),
                str(events_path),
                str(result_path),
            ]

        popen_kwargs = {
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
            "close_fds": True,
        }
        if os.name == "nt":
            popen_kwargs["creationflags"] = (
                getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                | getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )
        else:
            popen_kwargs["start_new_session"] = True

        stderr_path = control_dir / "worker-stderr.txt"
        try:
            # Retain local startup diagnostics only until the job exits. The
            # normal downloader Activity/Progress messages still use JSONL.
            with stderr_path.open("wb") as stderr_stream:
                popen_kwargs["stderr"] = stderr_stream
                process = subprocess.Popen(command, **popen_kwargs)
        except OSError as exc:
            raise VideoDownloadError(f"Could not start the isolated downloader: {exc}") from exc

        stop_started_at: float | None = None
        stop_initiated = False
        try:
            with events_path.open("r", encoding="utf-8") as event_stream:
                while process.poll() is None:
                    _drain_worker_events(event_stream, log, progress)
                    if stop_event.is_set():
                        now = time.monotonic()
                        if stop_started_at is None:
                            stop_started_at = now
                            stop_initiated = True
                            log("INFO: Stop requested; terminating the isolated download process…")
                            _terminate_process_tree(process, force=(os.name == "nt"))
                        elif now - stop_started_at >= WORKER_GRACE_SECONDS:
                            _terminate_process_tree(process, force=True)
                    time.sleep(WORKER_POLL_SECONDS)

                _drain_worker_events(event_stream, log, progress)
        finally:
            if process.poll() is None:
                _terminate_process_tree(process, force=True)
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                _terminate_process_tree(process, force=True)

        if stop_initiated:
            # The child may have been killed while writing/merging a final media
            # file.  The job directory was empty on entry, so removing all output
            # is safer than presenting a potentially corrupt file as completed.
            _cleanup_failed_job(folder)
            return VideoDownloadSummary(
                target_url,
                str(folder),
                stopped=True,
                subtitles_requested=bool(subtitles),
                media_mode=media_mode,
                format_choice=format_choice,
                quality=quality,
            )

        if not result_path.is_file():
            _cleanup_failed_job(folder)
            detail = ""
            try:
                with stderr_path.open("rb") as stream:
                    stream.seek(max(0, stderr_path.stat().st_size - 4096))
                    detail = _redact_log_message(stream.read(4096).decode("utf-8", errors="replace")).strip()
            except OSError:
                pass
            message = f"The isolated downloader exited unexpectedly (code {process.returncode})."
            if detail:
                message += "\nWorker diagnostics: " + detail
            raise VideoDownloadError(message)
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            _cleanup_failed_job(folder)
            raise VideoDownloadError(f"Could not read the downloader result: {exc}") from exc

        if not result.get("ok"):
            _cleanup_failed_job(folder)
            raise VideoDownloadError(str(result.get("error") or "The downloader failed."))
        summary_data = result.get("summary")
        if not isinstance(summary_data, dict):
            _cleanup_failed_job(folder)
            raise VideoDownloadError("The downloader returned an invalid result.")
        return VideoDownloadSummary(**summary_data)


def download_youtube_video(
    url: str,
    output_dir: str | os.PathLike[str],
    *,
    subtitles: bool = False,
    media_mode: str = "video",
    format_choice: str = "mp4",
    quality: str = "1080",
    stop_event: Event | None = None,
    on_log: Callable[[str], None] | None = None,
    on_progress: Callable[[dict], None] | None = None,
    _backend=None,
    _retry_delay_seconds: float | None = None,
) -> VideoDownloadSummary:
    """Download one YouTube video into an already dedicated job directory.

    ``_backend`` exists solely for dependency-light QA; production callers leave
    it unset and the installed yt-dlp package is imported lazily.
    """
    target_url = normalise_youtube_url(url)
    media_mode, format_choice, quality = _normalise_output_preferences(
        media_mode, format_choice, quality
    )
    folder = Path(output_dir).expanduser().resolve()
    folder.mkdir(parents=True, exist_ok=True)
    try:
        if any(folder.iterdir()):
            raise VideoDownloadError("The video job folder must be empty before a download starts.")
    except OSError as exc:
        raise VideoDownloadError(f"Could not inspect the video job folder: {exc}") from exc
    stop_event = stop_event or Event()
    if stop_event.is_set():
        return VideoDownloadSummary(
            target_url,
            str(folder),
            stopped=True,
            subtitles_requested=subtitles,
            media_mode=media_mode,
            format_choice=format_choice,
            quality=quality,
        )
    log = on_log or (lambda _message: None)
    progress = on_progress or (lambda _value: None)
    capabilities = detect_video_capabilities()

    if _backend is None:
        if not capabilities.yt_dlp_available:
            raise VideoDownloadError(
                "yt-dlp is not installed. Install Youlina's runtime requirements and try again."
            )
        try:
            import yt_dlp as backend  # type: ignore
            from yt_dlp.globals import plugin_dirs as yt_dlp_plugin_dirs  # type: ignore
            from yt_dlp.utils import DownloadCancelled, DownloadError  # type: ignore
            # Youlina deliberately does not execute user-installed yt-dlp plugins.
            # The pinned yt-dlp API loads plugins at YoutubeDL construction time, so
            # clear its search list before creating an instance.
            yt_dlp_plugin_dirs.value = []
        except Exception as exc:  # pragma: no cover - requires optional runtime dependency
            raise VideoDownloadError(f"Could not load yt-dlp: {exc}") from exc
    else:
        backend = _backend
        DownloadCancelled = getattr(backend, "DownloadCancelled", RuntimeError)
        DownloadError = getattr(backend, "DownloadError", RuntimeError)

    if not capabilities.yt_dlp_ejs_available and _backend is None:
        log("WARNING: yt-dlp-ejs is unavailable; current YouTube extraction may be incomplete.")
    if not capabilities.js_runtime:
        detail = f" ({capabilities.js_runtime_issue})" if capabilities.js_runtime_issue else ""
        log(f"WARNING: No supported JavaScript runtime was found{detail}; current YouTube extraction may be incomplete.")
    if capabilities.ffmpeg_path:
        log(f"ffmpeg: {capabilities.ffmpeg_path}")
    elif media_mode == "video":
        log("INFO: ffmpeg was not found; selecting a native single-file video+audio stream.")

    primary_format, single_file_format, format_sort = _native_format_plan(
        media_mode,
        format_choice,
        quality,
        ffmpeg_available=bool(capabilities.ffmpeg_path),
    )
    if media_mode == "audio":
        log(
            f"Output preset: Audio Only / {'M4A' if format_choice == 'm4a' else 'WebM / Opus'} "
            "(native stream; no transcoding)"
        )
    else:
        quality_label = "Best" if quality == "best" else f"up to {quality}p"
        format_label = {"mp4": "MP4", "webm": "WebM", "auto": "Auto"}[format_choice]
        log(f"Output preset: Video / {format_label} / {quality_label} (no transcoding)")

    js_runtimes: dict[str, dict[str, str]] = {}
    if capabilities.js_runtime and capabilities.js_runtime_path:
        js_runtimes[capabilities.js_runtime] = {"path": capabilities.js_runtime_path}
        version_note = f" — {capabilities.js_runtime_version}" if capabilities.js_runtime_version else ""
        log(f"JavaScript runtime: {capabilities.js_runtime} ({capabilities.js_runtime_path}){version_note}")

    class YoulinaLogger:
        def debug(self, message):
            text = str(message)
            if not text.startswith("[debug] "):
                self.info(text)

        def info(self, message):
            text = _redact_log_message(str(message))
            if text:
                log(f"yt-dlp: {text}")

        def warning(self, message):
            text = _redact_log_message(str(message))
            if text:
                log(f"WARNING: yt-dlp — {text}")

        def error(self, message):
            text = _redact_log_message(str(message))
            if text:
                log(f"ERROR: yt-dlp — {text}")

    def cancellation_guard() -> None:
        if stop_event.is_set():
            raise DownloadCancelled("Stopped by user")

    per_file_bytes: dict[str, int] = {}

    def progress_hook(state: dict) -> None:
        cancellation_guard()
        status = str(state.get("status") or "")
        downloaded = int(state.get("downloaded_bytes") or 0)
        total = int(state.get("total_bytes") or state.get("total_bytes_estimate") or 0)
        file_key = str(state.get("filename") or state.get("tmpfilename") or "current")
        per_file_bytes[file_key] = max(per_file_bytes.get(file_key, 0), downloaded)
        aggregate_downloaded = sum(per_file_bytes.values())
        if downloaded > MAX_VIDEO_BYTES or total > MAX_VIDEO_BYTES or aggregate_downloaded > MAX_VIDEO_BYTES:
            raise VideoDownloadError(
                f"Video download exceeds Youlina's {MAX_VIDEO_BYTES // (1024 ** 3)} GiB per-job media limit."
            )
        percent = (downloaded / total * 100.0) if total > 0 else None
        progress({
            "status": status,
            "downloaded_bytes": downloaded,
            "total_bytes": total,
            "percent": percent,
            "speed": float(state.get("speed") or 0.0),
            "eta": int(state.get("eta") or 0),
        })

    def postprocessor_hook(state: dict) -> None:
        cancellation_guard()
        progress({
            "status": "postprocessing",
            "downloaded_bytes": 0,
            "total_bytes": 0,
            "percent": None,
            "speed": 0.0,
            "eta": 0,
        })

    def match_filter(info: dict, *, incomplete: bool = False):
        cancellation_guard()
        if not incomplete and info.get("_type") == "playlist":
            return "Playlists are not supported by Youlina 0.2.8"
        if not incomplete and (info.get("is_live") or info.get("live_status") == "is_live"):
            return "Live streams are not supported by Youlina 0.2.8"
        return None

    options = {
        "logger": YoulinaLogger(),
        "progress_hooks": [progress_hook],
        "postprocessor_hooks": [postprocessor_hook],
        "noplaylist": True,
        "allowed_extractors": ["^youtube$"],
        "match_filter": match_filter,
        "paths": {"home": str(folder), "temp": str(folder)},
        "outtmpl": {"default": "%(title).180B [%(id)s].%(ext)s"},
        "windowsfilenames": True,
        "trim_file_name": 180,
        "overwrites": False,
        "continuedl": True,
        "nopart": False,
        "cachedir": False,
        "usenetrc": False,
        "remote_components": [],
        "js_runtimes": js_runtimes,
        "quiet": True,
        "no_warnings": False,
        "writedescription": False,
        "writeinfojson": False,
        "writethumbnail": False,
        "allow_playlist_files": False,
        "writesubtitles": bool(subtitles),
        "writeautomaticsub": False,
        "subtitleslangs": ["all", "-live_chat"] if subtitles else [],
        "subtitlesformat": "best",
        "socket_timeout": 30,
        "retries": 10,
        "fragment_retries": 10,
        "file_access_retries": 3,
        "extractor_retries": 5,
        "concurrent_fragment_downloads": 1,
        "max_filesize": MAX_VIDEO_BYTES,
        "progress_delta": 0.10,
        "warn_when_outdated": False,
        "format": primary_format,
    }
    if format_sort:
        options["format_sort"] = format_sort
    if capabilities.ffmpeg_path:
        options["ffmpeg_location"] = capabilities.ffmpeg_path

    summary = VideoDownloadSummary(
        url=target_url,
        output_dir=str(folder),
        used_ffmpeg=bool(capabilities.ffmpeg_path),
        js_runtime=capabilities.js_runtime,
        subtitles_requested=bool(subtitles),
        media_mode=media_mode,
        format_choice=format_choice,
        quality=quality,
    )

    retry_delay = (
        TRANSIENT_RETRY_DELAY_SECONDS
        if _retry_delay_seconds is None
        else max(0.0, float(_retry_delay_seconds))
    )
    completed = False
    last_retryable_error = ""

    try:
        for attempt in range(1, TRANSIENT_DOWNLOAD_ATTEMPTS + 1):
            cancellation_guard()
            attempt_options = dict(options)
            # A final single-file video attempt avoids another split-stream CDN
            # path after repeated transient failures while still respecting the
            # selected container/quality preset. Audio-only already downloads a
            # single native stream, so its selector is left unchanged.
            if (
                media_mode == "video"
                and
                attempt == TRANSIENT_DOWNLOAD_ATTEMPTS
                and last_retryable_error
                and capabilities.ffmpeg_path
            ):
                attempt_options["format"] = single_file_format
                log(
                    "INFO: Final retry is using a native single-file video+audio "
                    "stream within the selected output preset."
                )

            if attempt > 1:
                log(
                    f"INFO: Retry {attempt}/{TRANSIENT_DOWNLOAD_ATTEMPTS}: "
                    "re-extracting YouTube media URLs and resuming partial data where possible."
                )

            try:
                with backend.YoutubeDL(attempt_options) as ydl:
                    info = ydl.extract_info(target_url, download=True)
                    if info:
                        summary.title = str(info.get("title") or summary.title)
                        summary.video_id = str(info.get("id") or summary.video_id)
                cancellation_guard()
                completed = True
                break
            except DownloadCancelled as exc:
                if stop_event.is_set() or "Stopped by user" in str(exc):
                    summary.stopped = True
                    break
                message = _redact_log_message(str(exc))
                _cleanup_failed_job(folder)
                raise VideoDownloadError(message) from exc
            except DownloadError as exc:
                if stop_event.is_set():
                    summary.stopped = True
                    break
                message = _redact_log_message(str(exc))
                if _is_retryable_download_error(message) and attempt < TRANSIENT_DOWNLOAD_ATTEMPTS:
                    last_retryable_error = message
                    log(
                        f"WARNING: Transient YouTube transfer failure on attempt "
                        f"{attempt}/{TRANSIENT_DOWNLOAD_ATTEMPTS}; keeping partial data for resume."
                    )
                    if not _wait_before_retry(stop_event, retry_delay * attempt):
                        summary.stopped = True
                        break
                    continue
                _cleanup_failed_job(folder)
                raise VideoDownloadError(message) from exc
            except VideoDownloadError:
                if stop_event.is_set():
                    summary.stopped = True
                    break
                _cleanup_failed_job(folder)
                raise
            except Exception as exc:
                if stop_event.is_set():
                    summary.stopped = True
                    break
                message = _redact_log_message(str(exc))
                if _is_retryable_download_error(message) and attempt < TRANSIENT_DOWNLOAD_ATTEMPTS:
                    last_retryable_error = message
                    log(
                        f"WARNING: Transient downloader failure on attempt "
                        f"{attempt}/{TRANSIENT_DOWNLOAD_ATTEMPTS}; keeping partial data for resume."
                    )
                    if not _wait_before_retry(stop_event, retry_delay * attempt):
                        summary.stopped = True
                        break
                    continue
                _cleanup_failed_job(folder)
                raise VideoDownloadError(message) from exc

        if not completed and not summary.stopped:
            _cleanup_failed_job(folder)
            raise VideoDownloadError(last_retryable_error or "The video download failed after retry attempts.")
    finally:
        if stop_event.is_set():
            summary.stopped = True
        # Partials survive only between automatic retries.  A completed, stopped,
        # or finally failed operation must not leave transient yt-dlp files behind.
        _cleanup_partials(folder)

    summary.files = _safe_files(folder)
    summary.downloaded_files = len(summary.files)
    media_suffixes = {
        ".mp4", ".webm", ".mkv", ".mov", ".m4v", ".avi", ".flv", ".mpeg", ".mpg",
        ".m4a", ".aac", ".opus", ".ogg",
    }
    if not summary.stopped:
        media_files = [Path(path) for path in summary.files if Path(path).suffix.lower() in media_suffixes]
        try:
            aggregate_size = sum(path.stat().st_size for path in map(Path, summary.files))
            has_nonempty_media = any(path.stat().st_size > 0 for path in media_files)
        except OSError as exc:
            _cleanup_failed_job(folder)
            raise VideoDownloadError(f"Could not verify downloaded media files: {exc}") from exc
        if aggregate_size > MAX_VIDEO_BYTES:
            _cleanup_failed_job(folder)
            raise VideoDownloadError(
                f"Video download exceeds Youlina's {MAX_VIDEO_BYTES // (1024 ** 3)} GiB per-job media limit."
            )
        if not media_files or not has_nonempty_media:
            _cleanup_failed_job(folder)
            raise VideoDownloadError("yt-dlp completed without producing a playable media file.")
    return summary
