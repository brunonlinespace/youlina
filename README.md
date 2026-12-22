<p align="center">
  <a href="https://github.com/brunonlinespace/youlina">
    <img
      src="assets/youlina-logo-master.png"
      alt="Youlina"
      width="256"
    >
  </a>
</p>

# Youlina

**Friendly. Fast. Focused.**

Youlina is a lightweight YouTube video and audio downloader engine for Felina Fetcher built with Python, PyQt6 and yt-dlp. It focuses on direct single-video links, practical native-format presets, predictable per-job output folders, resumable transfer recovery, and deterministic Stop behaviour without exposing yt-dlp as a general-purpose command front end.

Current release: **0.3.5**

Repository: <https://github.com/brunonlinespace/youlina>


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
- Full **Downloaded Files / Errors / Activity** review area with draggable remembered tab order.
- Persistent **Automatic Full Export**, manual full-log export, and error-only export.
- Configurable **Top / Bottom / Left Sidebar / Right Sidebar** Configuration layouts.
- Drag-and-drop support for direct YouTube links from a browser.
- Searchable **Keyboard Shortcuts**, documentation, GitHub and issue links.
- Persistent crash diagnostics for otherwise unhandled Python failures.
- Independent engine operational settings and host-owned visual preferences.

## Interface

With Youlina selected, Felina uses five top-level menus:

**File · View · Download · Engines · Help**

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

Top/Bottom layouts use compact configuration controls. Left/Right layouts use genuine resizable sidebars with vertical scrolling when required.

### File and View

File opens or changes the Media Folder and exits Felina. View controls Engine Selector, Configuration, Review, Status Bar, default Review tab and layout.

### Review

Review contains three pages:

- **Downloaded Files** — searchable read-only tree of completed files, with Name, Size, Type and Downloaded columns.
- **Errors** — filtered download/error messages.
- **Activity** — the complete current activity log.

The tabs can be reordered by dragging and their order is remembered between launches.

## Layouts

**View → Engine Selector** places the selector at the top, left or right sidebar, with independent Show Labels and Show Logos controls. At least one representation remains visible.

**View → Layout** provides four persistent Configuration placements:

- **Configuration — Top** (`Ctrl+1`)
- **Configuration — Right Sidebar** (`Ctrl+2`)
- **Configuration — Bottom** (`Ctrl+3`)
- **Configuration — Left Sidebar** (`Ctrl+4`)

Top and Bottom use compact control rows. The sidebars group controls vertically and can be resized. Configuration, Review and Status Bar can be shown or hidden independently. Review tabs can be reordered, and **View → Default Review** selects the default tab. Felina owns the common visual settings; operational settings remain independent.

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

### Help

Help begins with the shared searchable Keyboard Shortcuts dialog, followed by a Felina Fetcher group (documentation, GitHub repository, issue tracker and About) and a separate active engine group with the same four entries. Any engine-specific Help commands appear below a separator. **Runtime…** is Youlina’s specialised Help command.

## Output and transfer behaviour

Every download uses a timestamped job folder:

```text
~/Downloads/Youlina/YYYYMMDD-HHMMSS/
```

unless a different Media Folder has been chosen.

For retryable HTTP 403/429/5xx, timeout, connection-reset, and similar transfer failures, Youlina can retain yt-dlp `.part` data while retrying, perform a fresh extraction, and resume where possible. Explicit Stop remains deterministic and cleans partial output from the active job.

Youlina uses `yt-dlp[default]==2026.10.21`. Current YouTube extraction also benefits from a supported host JavaScript runtime; Youlina recognises **Deno 2.3+** or **Node.js 22+**. `ffmpeg` is optional but enables merging of separate native video and audio streams.

## Drag and drop

Drag direct single-video YouTube links from a browser onto SOURCE or the active Youlina workspace. A valid link fills the source field without automatically starting a download. Review the output preset before starting.

## Runtime requirements and troubleshooting

**Help → Runtime…** checks the actual running environment and provides copyable commands for missing components. See the comprehensive [runtime dependencies guide](docs/RUNTIME_DEPENDENCIES.md).

- yt-dlp is pinned to 2026.10.21; the EJS Python package is explicitly declared as `yt-dlp-ejs==0.8.0`. Fedora’s packaged yt-dlp can omit EJS even when pip reports yt-dlp[default] installed. If EJS is missing in a source run, use `python -m pip install "yt-dlp-ejs==0.8.0"` with the same interpreter.
- Supported native JavaScript runtimes include Deno 2.3+ or Node.js 22+. FFmpeg and FFprobe enable native-stream merging. Example Windows commands for missing tools: `winget install --id DenoLand.Deno -e` and `winget install --id Gyan.FFmpeg -e`. On Linux use the package manager or official installers. Restart Felina so PATH changes take effect.
- Installing Python packages into an unrelated interpreter cannot repair missing dependencies in a frozen executable. Use a corrected native build.
- Inspect Activity and Errors for extraction, format, access-denial and isolated worker issues. A provider can deny unauthenticated requests even when all dependencies are present. Try another acceptable native output preset if formats are unavailable. No automatic authentication or transcoding is enabled.

## Useful keyboard shortcuts

| Command | Shortcut |
| --- | --- |
| Source… | `Ctrl+S` |
| Open Media Folder | `Ctrl+O` |
| Choose Media Folder… | `Ctrl+Shift+O` |
| Start Download | `F5` |
| Stop Download | `Shift+F5` |
| Start from source field | `Enter / Return` |
| Clear This Log | `Ctrl+Del` |
| Export Full Log Now… | `Ctrl+E` |
| Engine Manager… | `Ctrl+Shift+E` |
| Install Engine… | `Ctrl+Shift+I` |
| Previous Engine | `Ctrl+Left / Ctrl+Up` |
| Next Engine | `Ctrl+Right / Ctrl+Down` |
| Configuration | `Ctrl+Alt+C` |
| Review | `Ctrl+Alt+R` |
| Status Bar | `Ctrl+Alt+S` |
| Configuration — Top | `Ctrl+1` |
| Configuration — Right Sidebar | `Ctrl+2` |
| Configuration — Bottom | `Ctrl+3` |
| Configuration — Left Sidebar | `Ctrl+4` |
| Engine Documentation | `F1` |
| Felina Fetcher Documentation | `Shift+F1` |
| Keyboard Shortcuts | `Ctrl+Shift+/` |
| Exit | `Ctrl+Q` |

The searchable **Help → Keyboard Shortcuts** dialog is the authoritative reference for current commands. Ctrl+Arrow navigation is reserved in the main window, including editable text fields.

## Configuration

Youlina stores its operational preferences separately in the Felina Fetcher configuration directory. Default Linux path:

```text
~/.config/brunonlinespace/felina-fetcher/engines/youlina.conf
```

The XDG configuration location is respected; Windows uses `%APPDATA%\brunonlinespace\felina-fetcher\engines\youlina.conf`. About shows the actual configuration file.

Preferences include source address, media mode, format, quality, subtitles, media folder and automatic log export. Runtime and Activity/Errors provide extraction diagnostics.

Felina owns window geometry, selector options, visual layout, visibility and per-engine review order/default. Unhandled failures are logged by Felina where possible. No standalone preference migration is performed.

## Running from source and installation

Youlina is an independently released **API 3 engine for [Felina Fetcher](https://github.com/brunonlinespace/felina-fetcher)**, not a standalone application or individual Suite Pythoine component. The corresponding workbench release is Felina Fetcher 0.2.8.

Install Felina from its own source or native build, or as a single Extension through a compatible [Suite Pythoine](https://github.com/pythoine/suite/) catalogue. Engines are installed within Felina.

From the extracted Felina source root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r felina_fetcher/requirements.txt
python main.py
```

On Windows use `.venv\Scripts\python.exe` instead of the activated interpreter. For an additional engine dependency, install `python -m pip install -r /path/to/youlina/requirements.txt` in the *same* Python environment. Frozen hosts must contain the Python runtime dependencies at build time.

Download the published [Youlina engine ZIP](https://github.com/brunonlinespace/youlina/releases), not GitHub's generated source archive. In Felina use **Engines → Install Engine…** (`Ctrl+Shift+I`), then restart. Alternatively extract the single `youlina/` directory into one of these locations while every Felina instance is closed:

| Mode | Engine directory |
| --- | --- |
| Linux user | `$XDG_DATA_HOME/brunonlinespace/felina-fetcher/engines/` (default `~/.local/share/brunonlinespace/felina-fetcher/engines/`) |
| Windows user | `%LOCALAPPDATA%\brunonlinespace\felina-fetcher\engines\` |
| Source portable | `felina_fetcher/engines/` under the Felina source root |
| Frozen portable | `engines/` beside the executable or outer AppImage |

Engines opens both stores. User packages take precedence; update by closing all instances and replacing the directory (do not merge files). Only install trusted code. Engine Manager (`Ctrl+Shift+E`) reports engine identity and availability. Host version probe: `python3 -S main.py --version`. The actual engine version appears in the title bar and About dialog. No automatic dependency installation or preference migration.

## Validation

From the extracted `youlina/` package directory:

```bash
sha256sum --check ENGINE_MANIFEST.sha256
```

The manifest covers every package file except itself. Felina validates API 3 metadata and integrity before loading. With the engine installed, from the host source root:

```bash
python main.py --felina-host-smoke-test
```

Retained host commands include `python main.py --youlina-runtime-check`, `python main.py --youlina-stop-smoke-test` and `python main.py --youlina-video-smoke-test`. See [QA test plan](docs/QA_TEST_PLAN.md).

The host smoke probe tests local startup and workspace construction, not public-provider availability. See release validation for native Qt, frozen-runtime and live-operation limitations. Processing code remains unchanged from the preceding engine release.

## Documentation

Detailed implementation, QA, release-history and downloader documentation is retained under `docs/`.

The pre-public 0.2.5 README has been preserved there unchanged as `README-0.2.5-internal.md`.

## Scope

Youlina is a focused native-stream downloader for direct individual YouTube videos. It is not a playlist manager, audio conversion suite, general downloader or browser. Users should respect content rights and service access rules.

## License

Youlina is licensed under the **GNU General Public License v3.0 or later**.

See `LICENSE` for the complete license text.

## Links

- Youlina: <https://github.com/brunonlinespace/youlina>
- Felina Fetcher: <https://github.com/brunonlinespace/felina-fetcher>
- Issues: <https://github.com/brunonlinespace/youlina/issues>
- Suite Pythoine: <https://github.com/pythoine/suite>
- Publisher: <https://github.com/brunonlinespace/>

Copyright © 2026 Bruno Machado.
