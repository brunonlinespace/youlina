"""Lightweight engine-owned declaration and lazy factory."""
from pathlib import Path


def describe_workspace():
    from felina_fetcher.engine_api import (ActionSpec, ActionGroupSpec, MenuSpec, SourceSpec,
        FieldSpec, ConfigurationSpec, ReviewSpec, StatusSpec, WorkspaceSpec)
    from .workspace import YoulinaController

    media = (("video", "Video"), ("audio", "Audio Only"))
    formats = (("video", "mp4", "MP4"), ("video", "webm", "WebM"), ("video", "auto", "Auto"),
               ("audio", "m4a", "M4A"), ("audio", "webm", "WebM / Opus"))
    quality = (("best", "Best"), ("1080", "1080p"), ("720", "720p"), ("480", "480p"))
    media_members = tuple((value, "mode_"+value) for value, _ in media)
    format_members = tuple(((mode,value), "format_"+mode+"_"+value) for mode,value,_ in formats)
    quality_members = tuple((value, "quality_"+value) for value,_ in quality)
    actions = (
        ActionSpec("open_folder_action", "Open Media Folder", "open_download_folder", "Ctrl+O"),
        ActionSpec("choose_folder_action", "Choose Media Folder…", "choose_folder", "Ctrl+Shift+O"),
        ActionSpec("source_action", "Source…", "show_source_dialog", "Ctrl+S"),
        ActionSpec("subtitles_action", "Subtitles", "toggle_subtitles", checkable=True),
        ActionSpec("start_action", "Start Download", "start_download", "F5"),
        ActionSpec("stop_action", "Stop Download", "stop_download", "Shift+F5"),
        ActionSpec("clear_log_action", "Clear This Log", "clear_log", "Ctrl+Del"),
        ActionSpec("export_log_action", "Export Full Log Now…", "export_full_log_now", "Ctrl+E"),
        ActionSpec("export_error_log_action", "Export Error Log Now…", "export_error_log_now"),
        ActionSpec("automatic_full_export_action", "Automatic Full Export", "toggle_automatic_full_export", checkable=True),
        ActionSpec("runtime_action", "Runtime…", "show_runtime"),
        *(ActionSpec("mode_"+value, label, "_set_media_mode_from_menu", checkable=True, arguments=(value,))
          for value,label in media),
        *(ActionSpec("format_"+mode+"_"+value, label, "_set_format_from_menu", checkable=True, arguments=(mode,value))
          for mode,value,label in formats),
        *(ActionSpec("quality_"+value, label, "_set_quality_from_menu", checkable=True, arguments=(value,))
          for value,label in quality),
    )
    return WorkspaceSpec(
        "youlina", YoulinaController,
        SourceSpec("Insert video link:", "https://www.youtube.com/watch?v=…", "url_edit",
                   "Type, paste, or drag a direct YouTube video link here", "start_download",
                   "normalize_source", "_source_link_dropped", "youtubeUrlEntry", normalize_dialog=False),
        ConfigurationSpec("OUTPUT", (
            FieldSpec("media_combo", "Media", "choice", tuple((label,value) for value,label in media),
                      tooltip="Choose whether to download video or audio only", object_name="mediaModeSelector",
                      change_callback="_media_mode_changed"),
            FieldSpec("format_combo", "Format", "choice", (),
                      tooltip="Choose the native output stream/container family", object_name="outputFormatSelector",
                      change_callback="_format_choice_changed"),
            FieldSpec("quality_combo", "Quality", "choice", tuple((label,value) for value,label in quality),
                      tooltip="Maximum video resolution; Best removes the resolution cap", object_name="videoQualitySelector",
                      change_callback="_quality_choice_changed"),
            FieldSpec("extras_combo", "Extras", "choice", (("Without Subtitles",False),("With Subtitles",True)),
                      tooltip="Choose whether creator-provided subtitles are downloaded", object_name="outputExtrasSelector",
                      change_callback="_extras_choice_changed"),
        ), export_menu="export_download_logs_menu", export_label="Export Download Logs"),
        (
            ReviewSpec("results", "Downloaded Files", "tree", "download_tree",
                       "download_tree_filter", "Search downloaded files…", "_apply_download_tree_filter",
                       ("Name", "Size", "Type", "Downloaded"), (440,100,90,175)),
            ReviewSpec("errors", "Errors", "log", "error_log", placeholder="Errors from the current download will appear here."),
            ReviewSpec("activity", "Activity", "log", "log", placeholder="Download activity will appear here."),
        ), actions,
        MenuSpec("&File", ("open_folder_action","choose_folder_action")),
        MenuSpec("&Download", ("source_action", None,
                MenuSpec("Media Output", (*tuple(key for _,key in media_members),None,"subtitles_action"), "media_output_menu"),
                MenuSpec("Format Output", tuple(key for _,key in format_members), "format_output_menu"),
                MenuSpec("Quality Output", tuple(key for _,key in quality_members), "quality_output_menu"),
                None, "start_action", "stop_action", None, "clear_log_action",
                MenuSpec("Export Download Logs", ("automatic_full_export_action",None,"export_log_action","export_error_log_action"),
                         "export_download_logs_menu"))),
        (StatusSpec("download_count", "Downloaded Files: 0"), StatusSpec("error_count", "Errors: 0")),
        default_review="results",
        action_groups=(ActionGroupSpec("media_output_actions",media_members),
                       ActionGroupSpec("format_output_actions",format_members),
                       ActionGroupSpec("quality_output_actions",quality_members)),
        help_entries=("runtime_action",),
    )


def worker(args):
    if len(args) != 3:
        return 2
    from .video_downloader import video_worker_process_main
    from .runtime_support import bundled_path
    with bundled_path():
        return video_worker_process_main(*args)


def sleep_worker(args):
    if args:
        return 2
    import time
    time.sleep(30)
    return 0


def stop_smoke(args):
    if args:
        return 2
    from .smoke import run_stop
    return run_stop()


def video_smoke(args):
    if args:
        return 2
    from .smoke import run_dependencies
    return run_dependencies()


def runtime_check(args):
    if args:
        return 2
    from .runtime_support import probe_runtime
    from felina_fetcher.core.diagnostics import write_console
    report = probe_runtime()
    write_console(report.describe())
    return 2 if report.blocking else 0
