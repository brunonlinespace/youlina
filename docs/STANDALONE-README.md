<p align="center">
  <a href="https://github.com/pythoine/youlina">
    <img
      src="youlina/assets/branding/youlina-about.png"
      alt="Youlina"
      width="256"
    >
  </a>
</p>

# Youlina

**Friendly. Fast. Focused.**

Youlina is a lightweight standalone YouTube video and audio downloader built with Python, PyQt6 and yt-dlp. It focuses on direct single-video links, practical native-format presets, predictable per-job output folders, resumable transfer recovery, and deterministic Stop behaviour without exposing yt-dlp as a general-purpose command front end.

Current release: **0.2.8**

Repository: <https://github.com/pythoine/youlina>


## What Youlina is

Youlina is designed for people who want a focused desktop downloader for individual YouTube videos without a browser-style interface, playlist manager, conversion suite, or general media-grabbing workspace.

Paste, type, or drag a direct YouTube video link into **SOURCE**, choose the output you want, and start the download. Each job is written to its own timestamped folder under the configured Media Folder.

Youlina deliberately supports **direct single-video YouTube URLs only**. Playlists, channel/search URLs and active live streams are rejected. Browser-cookie import is not enabled, and arbitrary user-supplied yt-dlp arguments are not exposed through the interface.

Media is kept in native streams wherever possible. Youlina does not configure codec transcoding or re-encoding. When separate native video and audio streams are selected, host `ffmpeg` can merge them without re-encoding; when `ffmpeg` is unavailable, Youlina selects a compatible native combined stream instead.

## Highlights

- Direct **single-video YouTube URL** workflow.
- Video or **Audio Only** output.
- Video formats: **MP4**, **WebM**, or **Auto**.
- Video quality presets: **Best**, **1080p**, **720p**, or **480p**.
- Audio formats: native **M4A** or native **WebM / Opus**.
- Default everyday preset: **Video / MP4 / 1080p**.
- Optional creator-provided subtitles.
- Native-stream policy with no codec transcoding or re-encoding.
- Host `ffmpeg` merge support for separate video/audio streams, with native combined-stream fallback when unavailable.
- Fresh timestamped output folder for every job.
- Automatic retry/re-extraction for transient transfer failures with `.part` resume where possible.
- Deterministic **Stop Download** cleanup using an isolated downloader process.
- Full **Results / Errors / Activity** review area with draggable remembered tab order.
- Persistent **Automatic Full Export**, manual full-log export, and error-only export.
- Configurable **Top / Bottom / Left Sidebar / Right Sidebar** Configuration layouts.
- Drag-and-drop support for direct YouTube links from a browser.
- Searchable **Keyboard Shortcuts**, documentation, GitHub and issue links.
- Persistent crash diagnostics for otherwise unhandled Python failures.
- Non-destructive first-run preference migration from the former Youlindo identity.

## Interface

Youlina uses four top-level menus:

**File · View · Download · Help**

The main window keeps two permanent workflow zones:

- **SOURCE** — full-width at the top, containing `Insert video link:`.
- **PROGRESS** — full-width above the status bar, with progress information and the stateful Start/Stop Download control.

Between them are independently hideable **Configuration** and **Review** areas.

### Configuration

Configuration controls:

- Media — Video or Audio Only
- Format — MP4 / WebM / Auto for video, M4A / WebM-Opus for audio
- Quality — Best / 1080p / 720p / 480p for video
- Extras — Without Subtitles / With Subtitles
- Media Folder — current destination plus Open / Choose actions
- Log export controls in sidebar layouts

Use **View → Layout** to place Configuration at the Top, Bottom, Left Sidebar, or Right Sidebar.

Top/Bottom layouts use a compact non-scrolling configuration block. Left/Right layouts use genuine resizable sidebars with vertical scrolling when required.

### Review

Review contains three pages:

- **Results** — completed downloaded files.
- **Errors** — filtered download/error messages.
- **Activity** — the complete current activity log.

The tabs can be reordered by dragging and their order is remembered between launches.

## Download menu

The **Download** menu mirrors the main workflow for compact menu-driven use:

- Source… — `Ctrl+S`
- Media Output
- Format Output
- Quality Output
- Start Download — `F5`
- Stop Download — `Shift+F5`
- Clear This Log — `Ctrl+Del`
- Export Download Logs

**Export Download Logs** contains **Automatic Full Export**, **Export Full Log Now…**, and **Export Error Log Now…**.

## Output and transfer behaviour

Every download uses a timestamped job folder:

```text
~/Downloads/Youlina/YYYYMMDD-HHMMSS/
```

unless a different Media Folder has been chosen.

For retryable HTTP 403/429/5xx, timeout, connection-reset, and similar transfer failures, Youlina can retain yt-dlp `.part` data while retrying, perform a fresh extraction, and resume where possible. Explicit Stop remains deterministic and cleans partial output from the active job.

Youlina uses `yt-dlp[default]==2026.10.21`. Current YouTube extraction also benefits from a supported host JavaScript runtime; Youlina recognises **Deno 2.3+** or **Node.js 22+**. `ffmpeg` is optional but enables merging of separate native video and audio streams.

## Preferences and diagnostics

Current preferences are stored at:

```text
~/.config/brunonlinespace/youlina/youlina.conf
```

When no Youlina profile exists, Youlina can copy the former Youlindo preferences once from:

```text
~/.config/brunonlinespace/youlindo/youlindo.conf
```

The legacy file is never deleted or rewritten, and an existing Youlina profile always takes precedence.

Unhandled Python exceptions and fatal-signal tracebacks are recorded where possible at:

```text
~/.config/brunonlinespace/youlina/youlina-crash-diagnostic.log
```

## Running from source

Youlina requires Python 3 plus the dependencies declared in `youlina/requirements.txt`.

The source-portable layout contains:

```text
README.md
main.py
suite-pythoine-component.json
youlina/
```

From the extracted source root:

```bash
python3 -m venv youlina/.venv
source youlina/.venv/bin/activate
python -m pip install -r youlina/requirements.txt
python main.py
```

Useful command-line form:

```bash
python main.py --version
```

The source launcher can also be invoked through:

```bash
youlina/portable/run-youlina.sh
```

Platform packaging/build tooling is maintained externally and is not bundled in the canonical source tree.

## Documentation

Detailed implementation, QA, release-history and downloader documentation is retained under `youlina/docs/`.

The pre-public 0.2.5 README has been preserved there unchanged as `README-0.2.5-internal.md`.

## License

Youlina is licensed under the **GNU General Public License v3.0 or later**.

See `youlina/LICENSE` for the complete license text.

## Links

- Youlina: <https://github.com/pythoine/youlina>
- Issues: <https://github.com/pythoine/youlina/issues>
- Suite Pythoine: <https://github.com/pythoine/suite>
- Publisher: <https://github.com/brunonlinespace/>

Copyright © 2026 Bruno Machado.
