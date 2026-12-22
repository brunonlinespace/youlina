# Youlindo 0.0.1-exp8 — workflow UI experimental audit

Baseline: Youlindo 0.0.1-exp7.

## Scope

This branch changes Youlindo's information architecture and layout system only. The exp7 output-presets/no-transcoding behavior, exp6 resumable transient-transfer recovery, exp5 Portable environment reuse, and exp4 deterministic isolated Stop/shutdown architecture are retained. `video_downloader.py` differs from exp7 only in the user-facing version identity.

## Workflow model

The old toolbar-like control strip is replaced by a workflow-first panel:

1. **SOURCE** — direct YouTube link
2. **OUTPUT** — Media, Format, Quality, Subtitles
3. **SAVE TO** — current media-folder path, Open/Choose folder actions
4. **DOWNLOAD** — stateful Start/Stop action and progress

The review workspace is deliberately separate and ordered:

1. **Results** — downloaded-file tree and search
2. **Errors** — downloader failures
3. **Activity** — detailed download log

The native File / View / Download / Help menu bar is always visible. The previous duplicate inline menu-button row and Menu Only mode are intentionally removed in this experiment.

## Layout system

View → Layout exposes:

- Workflow Panel — Top
- Workflow Panel — Bottom
- Workflow Panel — Left
- Workflow Panel — Right

Top/Bottom use a compact vertical workflow/review arrangement. Left/Right switch the same workspace splitter to horizontal orientation and reflow the workflow sections into an uninterrupted top-aligned sidebar stack.

The Left/Right sidebar:

- is draggable;
- has a 240 px workflow minimum;
- keeps at least 420 px for Review when space permits;
- persists the user's width as `sidebar_width` in `youlindo.conf`.

No workflow widgets are recreated when layouts change; the same controls are moved/reflowed so their state and signal connections remain intact.

## Verification

- Python compilation: PASS
- dependency-light downloader regression suite: 11/11 PASS
- Bash syntax: PASS
- JSON/AppStream XML parsing: PASS
- static source/packaging QA: PASS
- downloader diff against exp7: version identity only
- source manifest verification: PASS after final regeneration
- final ZIP integrity/extracted-package verification: required before handoff
- live PyQt6 GUI smoke: unavailable in the source-preparation container because PyQt6 is not installed; packaged Fedora/AppImage smoke path remains present
