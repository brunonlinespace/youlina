"""Headless dependency and stop smoke tests from Youlina 0.2.8."""
from pathlib import Path
from threading import Event, Thread
import sys, tempfile, time
from .video_downloader import detect_video_capabilities, normalise_youtube_url, download_youtube_video_isolated
from ...core.diagnostics import write_console
from felina_fetcher.engine_api import worker_command as engine_worker_command
from .product import PRODUCT

def run_dependencies() -> int:
    capabilities = detect_video_capabilities()
    failed = []
    if not capabilities.yt_dlp_available:
        failed.append("yt-dlp")
    if not capabilities.yt_dlp_ejs_available:
        failed.append("yt-dlp-ejs")
    try:
        normalise_youtube_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    except ValueError:
        failed.append("YouTube URL validator")
    if failed:
        write_console("Video smoke test failed: " + ", ".join(failed), error=True)
        return 2
    write_console("Video smoke test passed.")
    return 0



def run_stop() -> int:
    """Prove that an unresponsive isolated worker can be stopped promptly."""
    with tempfile.TemporaryDirectory(prefix="youlina-stop-smoke-") as temp_dir:
        job = Path(temp_dir) / "job"
        job.mkdir()
        stop_event = Event()
        worker_command = engine_worker_command(PRODUCT, "--youlina-sleep-worker")

        def request_stop() -> None:
            time.sleep(0.20)
            stop_event.set()

        stopper = Thread(target=request_stop, daemon=True)
        stopper.start()
        started = time.monotonic()
        try:
            summary = download_youtube_video_isolated(
                "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                job,
                stop_event=stop_event,
                _worker_command=worker_command,
            )
        except Exception as exc:
            write_console(f"Stop smoke test failed: {exc}", error=True)
            return 2
        elapsed = time.monotonic() - started
        stopper.join(timeout=1)
        if not summary.stopped or elapsed >= 6.0:
            write_console(f"Stop smoke test failed: stopped={summary.stopped}, elapsed={elapsed:.2f}s", error=True)
            return 2
    write_console("Stop smoke test passed.")
    return 0


