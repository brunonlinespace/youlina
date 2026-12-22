# Youlindo 0.0.1-exp13 — two-row Top/Bottom configuration audit

## Scope

This is a UI-only refinement of exp12. Downloader behavior is intentionally unchanged.

## Top / Bottom

- CONFIGURATION is mounted directly in the splitter slot rather than through `QScrollArea`.
- The configuration slot is constrained to the panel's natural `sizeHint()` height.
- Configuration sections are stacked vertically: output first, saving second.
- `OUTPUT` and `SAVING` section headings remain hidden in Top/Bottom.
- The output controls remain horizontally arranged.
- LOGS remains sidebar-only.

## Left / Right

- The same configuration panel is moved into the existing vertical `QScrollArea`.
- Sidebar content remains top-aligned and ordered OUTPUT → SAVING → LOGS.
- Vertical scrolling appears only when sidebar height is insufficient; controls are not compressed.

## Invariants retained

SOURCE remains fixed full-width at the top. REVIEW remains independently hideable. PROGRESS + Start/Stop remains fixed full-width at the bottom above the status bar. Output presets, drag/drop links, log export, retry/resume, no-transcoding behavior, and deterministic Stop/shutdown handling are unchanged.
