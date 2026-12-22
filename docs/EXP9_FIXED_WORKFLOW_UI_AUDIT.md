# Youlindo 0.0.1-exp9 — fixed workflow-zone UI audit

## Accepted layout contract

- SOURCE is always visible at the top and spans the full application width.
- Progress plus Start/Stop Download are always visible at the bottom of the central widget, directly above the status bar, and span the full application width.
- Only Configuration participates in Top / Bottom / Left Sidebar / Right Sidebar layout switching.
- WORKFLOW and REVIEW headings are absent.

## Top / Bottom

- one visible CONFIGURATION heading
- no OUTPUT or SAVE TO section headings
- top-aligned labelled fields: Media, Format, Quality, Extras, Save To
- Save To shows folder path plus Open and Choose controls inline
- Configuration can be hidden/restored from View

## Left / Right Sidebar

- genuine draggable QSplitter sidebar
- always top-aligned
- no CONFIGURATION heading
- OUTPUT is the first section
- SAVE TO is the second section
- remembered sidebar width, minimum 240 px

## Engine scope

No downloader policy changes are introduced by exp9. The exp7 native-format/no-transcoding presets, exp6 transient retry/resume logic, exp5 Portable runtime reuse, and exp4 deterministic Stop/shutdown process isolation remain the functional baseline.
