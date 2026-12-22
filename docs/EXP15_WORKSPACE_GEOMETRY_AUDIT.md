# Youlindo 0.0.1-exp15 — workspace geometry audit

Exp15 is a narrow layout-ownership hotfix on top of exp14. It does not change downloader, format-selection, retry/resume, Stop/shutdown, logging, or Portable-runtime behaviour.

## Fixed vertical ownership

The main window now enforces three independent zones:

1. SOURCE is fixed full-width at the top.
2. The Configuration/Review workspace owns all flexible vertical space in the middle.
3. PROGRESS + Start/Stop is fixed full-width above the status bar.

The middle workspace receives stretch whenever either Configuration or Review is visible. This prevents a Configuration-only sidebar from becoming a natural-height island inside otherwise empty vertical space.

## Sidebar anchoring

Left/Right Configuration remains inside a vertical QScrollArea. The live Configuration layout now includes an explicit trailing vertical stretch after OUTPUT → SAVING → LOGS, so extra viewport height is absorbed below the controls. Controls therefore remain top-aligned; if the viewport becomes too short, it scrolls rather than compressing controls.

## Top/Bottom isolation

Top/Bottom Configuration remains direct and non-scrolling at its full natural height. When Review is also visible, Review has an independent minimum height and receives the splitter stretch. Adaptive minimum-window height is calculated from fixed chrome + full Configuration natural height + Review minimum, preventing Review from running through Configuration and preventing Bottom Configuration from being covered by PROGRESS.

A post-geometry splitter sizing pass is retained so the final visible splitter allocation is applied only after outer-window resizing has settled.

## QA focus

Manual Fedora/AppImage checks should cover:

- Left/Right with Review hidden: OUTPUT begins directly below SOURCE and the sidebar viewport fills down to PROGRESS, with spare space below LOGS rather than above OUTPUT.
- Left/Right at short heights: scrollbar appears and controls keep normal height.
- Top with Configuration + Review visible: Configuration stays natural-height above Review with no overlap.
- Bottom with Configuration + Review visible: Review stays above natural-height Configuration, and PROGRESS remains below Configuration with no overlap.
- Toggle Configuration/Review and change all four layouts after startup to confirm the ownership contract remains stable.
