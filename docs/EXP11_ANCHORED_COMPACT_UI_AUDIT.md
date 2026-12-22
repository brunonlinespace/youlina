# Youlindo 0.0.1-exp11 — anchored compact UI audit

- SOURCE remains outside layout switching, full-width at the top, with a Maximum vertical size policy and top-aligned contents.
- PROGRESS is restored as a labelled fixed block immediately above the status bar; its progress bar and stateful Start/Stop button are bottom-aligned.
- Configuration and Review remain independently hideable.
- Left/Right sidebar Save To actions stack Open Media Folder above Choose Media Folder.
- Sidebar current-path text is selectable, word-wrapped, top-aligned, and allowed to grow vertically instead of being clipped to a one-line hint.
- Audio Only disables and clears subtitles in both the Extras selector and Download → Media Output → Subtitles action.
- Shortcuts: Source Ctrl+S; Configuration Ctrl+Alt+C; Review Ctrl+Alt+R; Status Bar Ctrl+Alt+S.
- Downloader/retry/resume/no-transcoding behavior is unchanged from exp10.
