# Youlina

**Youlina 0.2.5** is the current standalone source baseline for the brunonlinespace video downloader.

Youlina was spun off from the YouTube-downloader prototype first explored inside Crawlindo, allowing Crawlindo to remain crawler-focused and lightweight.

## Current scope

- direct single-video YouTube URLs
- Video or Audio Only output
- Video formats: MP4, WebM, or Auto
- Video quality presets: Best, 1080p, 720p, or 480p
- Audio Only formats: native M4A or native WebM/Opus
- default everyday preset: Video / MP4 / 1080p
- no codec transcoding; native streams are selected and separate video/audio streams are only merged when needed
- optional creator-provided subtitles
- timestamped jobs under `~/Downloads/Youlina/YYYYMMDD-HHMMSS/`
- resumable recovery from transient YouTube/CDN failures
- deterministic Stop/shutdown cleanup
- official red chameleon/play-roundel branding

## Compact workflow interface experiment

exp18 is a narrow presentation re-issue of the working exp17 interface. It reorganises the **Keyboard Shortcuts** dialog to match Crawlindo's grouped menu-oriented presentation: File, View, Download, and Help sections in a single table with right-aligned native shortcut text. The assigned shortcuts themselves are unchanged. All exp17 workflow, sidebar-scrollbar, downloader, retry/resume, and Stop/shutdown behaviour is retained.

The interface keeps two permanent workflow zones:

- **SOURCE** is always full-width at the top and now says `Insert video link:`. A direct YouTube video URL can be typed, pasted, or dragged from a browser onto the link field/application.
- **PROGRESS + Start/Stop Download** are always full-width and bottom-aligned immediately above the status bar.

The middle workspace contains independently hideable **Configuration** and **Review** panels. Use **Ctrl+Alt+C** to toggle Configuration and **Ctrl+Alt+R** to toggle Review. The Status Bar uses **Ctrl+Alt+S**, and **Source…** uses **Ctrl+S**. Results / Errors / Activity tabs remain drag-reorderable and remembered.

The window now adapts to the visible workflow: if Review is hidden, Configuration-only and Source+Progress-only modes shrink toward their natural content height rather than leaving a large empty centre. In Top/Bottom modes, Configuration uses its natural content height and does not scroll. Left/Right sidebars remain vertically scrollable so controls keep normal heights instead of being crushed when the window becomes short; a dynamic scrollbar gutter protects the usable content width while scrolling is active. Main output dropdowns and action buttons use consistent control heights.

From **View → Layout**, Configuration can be placed at **Top**, **Bottom**, **Left Sidebar**, or **Right Sidebar**.

Top/Bottom use one compact **CONFIGURATION** block at natural height with two stacked rows/blocks: output controls first, saving controls second. The **OUTPUT** and **SAVING** subheadings stay hidden in these modes. `Media`, `Format`, `Quality`, and `Extras` remain aligned in the output row; the saving row contains display-only `Current save path:` text plus Open Media Folder / Choose Media Folder… actions. `Extras` offers `Without Subtitles` and `With Subtitles`.

Left/Right remain genuine draggable, remembered-width, top-aligned sidebars. They use a 320 px hard minimum width with a content-aware floor capped at 380 px, and restored widths are clamped to the applicable floor. They omit the CONFIGURATION heading and show **OUTPUT**, **SAVING**, then **LOGS**. SAVING displays the complete wrapping `Current save path:` above vertically stacked Open Media Folder / Choose Media Folder… buttons. The sidebar itself scrolls vertically when required.

The **Download** menu mirrors the workflow for compact use: `Source…`, Media Output, Format Output, Quality Output, Start/Stop, `Clear This Log`, then **Export Download Logs**. That submenu contains persistent **Automatic Full Export**, followed by **Export Full Log Now…** and **Export Error Log Now…**. Automatic export writes the complete activity log to the same timestamped media-session folder. Error export contains only entries surfaced by the Errors review log.

When Audio Only is selected, Quality and Subtitles are disabled because Youlina takes the best native audio stream in the chosen audio format.

The stateful **Start/Stop Download** control is deliberately menu-less: it changes action with download state and does not expose a dropdown menu or menu indicator.

## Crash diagnostics

Unhandled Python exceptions and fatal-signal tracebacks are recorded, where possible, in `~/.config/brunonlinespace/youlina/youlina-crash-diagnostic.log` to support post-crash diagnosis. Youlina reports a diagnostic as saved only after persistence succeeds; if the diagnostic cannot be written, it reports that failure while preserving the original exception output.

## Preferences

`~/.config/brunonlinespace/youlina/youlina.conf`

On first use after the rebrand, if this Youlina configuration file does not yet exist and `~/.config/brunonlinespace/youlindo/youlindo.conf` does, Youlina copies those legacy preferences into the new profile. An existing Youlina profile always takes precedence, and the legacy Youlindo file is never deleted or rewritten. Any saved media-folder path is preserved exactly.

Media, Video Format, Audio Format, Video Quality, subtitle preference, Automatic Full Export, Configuration visibility/layout, Review visibility, review tab order/default, sidebar width, and status-bar visibility persist between launches.

## Portable runtime

`youlina/portable/run-youlina.sh` prefers the reusable environment at `~/.local/share/brunonlinespace/youlina/venv`, then a local `.venv`, then system `python3`. Set `YOULINA_VENV` to use a different persistent venv.

Platform packaging/build tooling is maintained externally and is not bundled in this source release.

The canonical source/freezer entry is root `main.py`; common component identity is declared once at root in `suite-pythoine-component.json`.

## Transfer resilience

Transient YouTube/CDN failures such as mid-transfer HTTP 403 responses are retried with fresh extraction and `.part` resume where possible. Explicit Stop remains deterministic and cleans partial output.

## License

GPL-3.0-or-later.
