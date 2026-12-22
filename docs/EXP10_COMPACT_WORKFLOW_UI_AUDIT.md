# Youlindo 0.0.1-exp10 — compact workflow UI audit

exp10 is a UI-only continuation of the exp9 fixed-zone model.

## Permanent zones

- SOURCE remains fixed full-width at the top.
- Progress + Start/Stop Download remains fixed full-width immediately above the status bar.
- Only the middle Configuration/Review workspace can disappear or reflow.

## Independent middle panels

- Configuration can be toggled with View → Configuration or Ctrl+Shift+C.
- Review can be toggled with View → Review or Ctrl+Shift+R.
- Both preferences persist.
- If both are hidden, the middle splitter collapses cleanly.

## Review

- REVIEW heading is restored.
- Results / Errors / Activity tabs are draggable.
- User tab order persists using semantic keys so Errors handling is not tied to a tab index.

## Top/Bottom Configuration

- one CONFIGURATION heading
- Media / Format / Quality / Extras / Save To: labels align on the top row
- output dropdowns and Save To buttons align on the control row
- Extras is a dropdown: Without Subtitles / With Subtitles
- Save To path is display-only text immediately following Save To:
- Open Media Folder / Choose Media Folder… remain inline
- OUTPUT / SAVE TO / LOGS headings are hidden

## Left/Right sidebars

The sidebar remains top-aligned and ordered:

1. OUTPUT
2. SAVE TO
3. LOGS

SAVE TO displays `Current path:` above the inline folder buttons. LOGS exposes Clear Log and Export Download Log….

## Download menu

Order begins with Source… then a separator. Media Output, Format Output and Quality Output mirror the Configuration controls. Subtitles is checkable at the bottom of Media Output after a separator. Clear Log appears before Export Download Log….

## Downloader behavior

No downloader-policy change is introduced by exp10. exp7 native/no-transcoding presets, exp6 transient retry/resume, exp5 Portable venv reuse and max-downloads fix, and exp4 deterministic Stop/shutdown isolation remain the functional baseline.
