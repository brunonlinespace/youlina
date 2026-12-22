"""Local-only runtime readiness, separate from the frozen downloader."""
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
import os
import platform
import shutil
import shlex
import sys

from .video_downloader import VideoCapabilities, detect_video_capabilities

WINDOWS_COMMANDS = (
    "winget install --id DenoLand.Deno -e\n"
    "winget install --id Gyan.FFmpeg -e"
)


def bundle_directory():
    """Recognise only a complete, platform-specific, application-owned bundle."""
    system = platform.system().lower()
    machine = platform.machine().lower()
    arch = {"amd64": "x86_64", "x86_64": "x86_64", "arm64": "arm64",
            "aarch64": "arm64"}.get(machine)
    if system not in {"windows", "linux", "darwin"} or arch is None:
        return None
    base = Path(__file__).resolve().parent / "assets" / "runtime"
    directory = base / f"{system}-{arch}"
    suffix = ".exe" if system == "windows" else ""
    if directory.is_symlink() or base.is_symlink():
        return None
    for name in ("deno", "ffmpeg", "ffprobe"):
        path = directory / (name + suffix)
        if path.is_symlink() or not path.is_file() or (system != "windows" and not os.access(path, os.X_OK)):
            return None
    return directory


@contextmanager
def bundled_path():
    """Use bundled tools only at an explicit probe/worker boundary.

    No PATH mutation on normal startup, dependency-free version probes, or
    machines with no complete application-owned bundle.
    """
    directory = bundle_directory()
    if directory is None:
        yield None
        return
    previous = os.environ.get("PATH")
    os.environ["PATH"] = str(directory) + (os.pathsep + previous if previous else "")
    try:
        yield directory
    finally:
        if previous is None:
            os.environ.pop("PATH", None)
        else:
            os.environ["PATH"] = previous


@dataclass(frozen=True)
class RuntimeReport:
    capabilities: VideoCapabilities
    ffprobe_path: str = ""
    bundle: str = ""

    @property
    def blocking(self):
        return () if self.capabilities.yt_dlp_available else ("yt-dlp is not available.",)

    @property
    def warnings(self):
        cap = self.capabilities
        missing = []
        if not cap.yt_dlp_ejs_available:
            missing.append("yt-dlp EJS is missing; extraction may be incomplete.")
        if not cap.js_runtime:
            missing.append("No supported JavaScript runtime; extraction may be incomplete.")
        if not cap.ffmpeg_path:
            missing.append("FFmpeg is missing; video uses compatible single-file streams only.")
        if not self.ffprobe_path:
            missing.append("FFprobe is missing; native stream merging may be incomplete.")
        return tuple(missing)

    @property
    def merge_ready(self):
        return bool(self.capabilities.ffmpeg_path and self.ffprobe_path)

    def describe(self):
        cap = self.capabilities
        return "\n".join((
            "yt-dlp: " + ("found" if cap.yt_dlp_available else "missing"),
            "yt-dlp EJS: " + ("found" if cap.yt_dlp_ejs_available else "missing"),
            "JavaScript: " + (f"{cap.js_runtime_version} — {cap.js_runtime_path}" if cap.js_runtime else "not found / unsupported"),
            *([cap.js_runtime_issue] if cap.js_runtime_issue else []),
            "FFmpeg: " + (cap.ffmpeg_path or "missing"),
            "FFprobe: " + (self.ffprobe_path or "missing"),
            "Application bundle: " + (self.bundle or "not supplied; using available system tools"),
            "",
            "Extraction readiness: " + ("blocked — yt-dlp is missing" if self.blocking else "available with limitations" if self.warnings else "requirements detected"),
            *self.blocking,
            *self.warnings,
            "Native stream merging: " + ("tools found" if self.merge_ready else "not fully available"),
        ))


def probe_runtime():
    with bundled_path() as directory:
        return RuntimeReport(detect_video_capabilities(), shutil.which("ffprobe") or "",
                             str(directory) if directory else "")


YTDLP_VERSION = "2026.10.21"
EJS_VERSION = "0.8.0"


def _pip_command(package):
    # Use the same interpreter as the running source app, not an unrelated pip.
    if os.name == "nt":
        return "& '" + sys.executable.replace("'", "''") + "' -m pip install '" + package + "'"
    return shlex.quote(sys.executable) + " -m pip install " + shlex.quote(package)


def installation_commands(report):
    cap = report.capabilities
    commands = []
    if not getattr(sys, "frozen", False):
        if not cap.yt_dlp_available:
            commands.append(_pip_command("yt-dlp[default]==" + YTDLP_VERSION))
        if not cap.yt_dlp_ejs_available:
            # Fedora's yt-dlp metadata omits this optional dependency.
            commands.append(_pip_command("yt-dlp-ejs==" + EJS_VERSION))
    if os.name == "nt":
        if not cap.js_runtime:
            commands.append(WINDOWS_COMMANDS.splitlines()[0])
        if not report.merge_ready:
            commands.append(WINDOWS_COMMANDS.splitlines()[1])
    return "\n".join(commands)


def installation_help(report):
    cap = report.capabilities
    lines = []
    frozen = getattr(sys, "frozen", False)
    if not cap.yt_dlp_available or not cap.yt_dlp_ejs_available:
        if frozen:
            lines.append("Python packages are missing inside this executable. Replace or rebuild Felina Fetcher with those packages included; pip outside the executable cannot repair it.")
        else:
            lines.append("Run the missing Python package commands below in a terminal. Fedora's packaged yt-dlp can omit EJS even when yt-dlp[default] reports already installed; install EJS explicitly. If using a virtual environment, install into that environment.")
    if not cap.js_runtime:
        lines.append("Install Deno 2.3+ (preferred) or Node.js 22+. Official installer: https://deno.com/")
    if not report.merge_ready:
        lines.append("Install FFmpeg including FFprobe using your package manager or official installer: https://ffmpeg.org/")
    commands = installation_commands(report)
    if commands:
        lines.append(("PowerShell:" if os.name == "nt" else "Terminal:") + "\n" + commands)
    if lines:
        lines.append("Close and reopen Felina Fetcher after installation. Optional missing tools do not block downloads; selected formats may be unavailable.")
    else:
        lines.append("All listed dependencies are present. No installation required. YouTube can still reject individual requests; dependency detection is not a guarantee of extraction success.")
    lines.append("No dependencies are downloaded or installed automatically.")
    return "\n\n".join(lines)


def failure_guidance(message):
    lowered = message.lower()
    if "isolated downloader exited unexpectedly" in lowered or "could not start the isolated downloader" in lowered:
        return ("The download process did not return a result. This indicates a worker launch or execution failure; it is not itself a YouTube rejection. Close all Felina instances, check that the intended Youlina engine version is installed, and restart. If it persists, report the Activity log and worker diagnostics with the host and engine versions.")
    if "sign in to confirm" in lowered and "bot" in lowered:
        return ("YouTube refused this unauthenticated request. This can occur even with all dependencies installed. Youlina does not load browser cookies automatically. This message alone does not indicate a missing dependency.")
    if "requested format is not available" in lowered:
        return ("The requested output format or quality was unavailable. Check Help → Runtime for missing extraction/merging tools and try Video / Auto / Best if another native format is acceptable.")
    if "yt-dlp is not installed" in lowered or "could not load yt-dlp" in lowered:
        return "Open Help → Runtime for the missing Python dependency and the appropriate source or frozen-executable remedy."
    return ""
