# Canonical source entry

Root `main.py` is the supported Portable and generic freezer-analysis entry. It handles dependency-light version discovery from root `suite-pythoine-component.json`, then imports `youlina.youlina.main()` normally for application and internal worker/smoke modes. Source-mode isolated workers route back through root `main.py`; frozen mode continues to use the frozen executable itself. Runtime resources remain package-relative under `youlina/assets/`.

# Youlina Architecture

Youlina is intentionally small in this standalone source line.

- `youlina.py` — PyQt6 application shell and user interface
- `video_downloader.py` — isolated yt-dlp-backed download engine
- `config_migration.py` — dependency-light, one-time non-destructive legacy Youlindo preference copier
- `assets/` — official branding, hicolor icons, retrobar SVG icons
- `portable/` — portable launcher helper
- `qa/` — lightweight static and video-downloader regression checks

Platform packaging/build tooling is external to the canonical source tree.

The application creates timestamped job folders beneath the selected parent download root using the local start time in `YYYYMMDD-HHMMSS` format.

## Interface layout

The current window uses the established three-zone structure with a post-show geometry-finalization pass:

1. **SOURCE** — fixed full-width at the top and never part of layout switching.
2. **Configuration + Review workspace** — a `QSplitter` containing two independently hideable panels.
3. **PROGRESS action strip** — fixed full-width and bottom-anchored immediately above the status bar, with a restored PROGRESS heading, the progress bar first, and the stateful Start/Stop Download button to its right.

Configuration can be Top, Bottom, Left Sidebar or Right Sidebar. Top/Bottom mount the Configuration panel directly at its natural height with no scroll area and stack two content rows/blocks: output first, saving second; `OUTPUT`/`SAVING` subheadings stay hidden. Left/Right are genuine draggable sidebars with the CONFIGURATION heading hidden; their content is top-aligned and ordered `OUTPUT` → `SAVING` → `LOGS`. Their effective minimum width is content-aware: a 320 px hard floor, increased by the widest control when needed, and capped at 380 px. Restored sidebar widths are clamped to at least that effective minimum. The remembered sidebar width is stored as `sidebar_width`.

Review has a visible `REVIEW` heading. Its Results / Errors / Activity tabs use a movable QTabBar. Order is persisted semantically as `review_tab_order`, so Errors reporting and the Default Review preference remain correct even after tabs are rearranged.

Configuration and Review visibility are independent (`show_configuration`, `show_review`). If both are hidden, the middle splitter collapses and Youlina becomes a compact source + action-strip downloader. Source and the action strip are always available.

## Output state mirroring

Media, Format, Quality and Extras are mirrored between the visible Configuration controls and the Download menu. The app keeps one canonical output state and updates both UI surfaces without signal loops. Audio mode dynamically changes the Format choices and disables both Quality and Subtitles.

Saving paths are display-only text, not editable path fields. Top/Bottom show `Current save path:` in the second (saving) configuration row with the folder actions; this direct natural-height layout does not scroll. Left/Right show the complete wrapping `Current save path:` text above vertically stacked Open Media Folder / Choose Media Folder buttons inside the scrollable sidebar, so controls keep their natural heights when the window is short.

## Rebrand preference continuity

Youlina writes current preferences only to `~/.config/brunonlinespace/youlina/youlina.conf`. If that file is absent and the legacy `~/.config/brunonlinespace/youlindo/youlindo.conf` exists, the dependency-light migration helper copies it once before QSettings is opened. Existing Youlina configuration always wins; legacy Youlindo data is never moved, deleted, or rewritten.
