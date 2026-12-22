# Youlindo 0.0.1-exp12 — adaptive compact UI audit

## Geometry and overflow

- SOURCE and PROGRESS remain fixed outside the configurable middle workspace.
- Window minimum dimensions are recalculated from current panel visibility/layout rather than using one permanent 760×520 floor.
- When Review is hidden, panel toggles compact the window toward its visible content height.
- Configuration is hosted in a `QScrollArea` with vertical scroll-as-needed and no horizontal scrollbar.
- Sidebar configuration retains its natural content height, so short windows scroll instead of compressing combo boxes/buttons.
- Main output selectors share a consistent minimum width/height; folder/log/start controls share the same minimum control height.

## Source

- Main/source-dialog prompt is `Insert video link:`.
- The main source field accepts direct YouTube links dragged from browser URL/link drags and normalises them before insertion.
- Dropping a link does not automatically start a download.

## Saving terminology

- Top/Bottom: `Current save path:` is the fifth configuration label.
- Left/Right: section heading is `SAVING` and its wrapping text begins `Current save path:`.

## Log workflow

- Download uses `Clear This Log`.
- Immediately below is `Export Download Logs`.
- Submenu order: Automatic Full Export (persistent), separator, Export Full Log Now…, Export Error Log Now….
- Automatic Full Export writes `youlindo-download-log.txt` into the timestamped job folder on success, Stop, or failure.
- Error export is sourced from the filtered Errors review log rather than the full Activity log.

Downloader format selection, no-transcoding policy, retry/resume, and deterministic process Stop/shutdown behavior are unchanged.
