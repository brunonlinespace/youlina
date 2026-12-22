# Youlindo 0.0.1-exp14 — startup geometry hotfix audit

## Observed regression

With a saved small/compact window geometry, Top/Bottom CONFIGURATION could start with normal-height combo boxes and buttons vertically compressed into slivers. Changing layout or toggling Configuration immediately repaired the geometry, proving the authoritative runtime reflow was correct but the initial pre-show sizing pass was stale.

## Root cause

`_restore_settings()` applied the internal Configuration/Review layout before restoring the saved outer `QMainWindow` geometry. In addition, Top/Bottom natural-height calculation used pre-show Qt size hints before the active platform style had completed polishing the visible widget hierarchy. The saved outer geometry could therefore invalidate the Configuration slot height after its one-time pre-show calculation.

## Fix

- restore saved outer window geometry before `apply_layout_mode()`
- add a one-shot `showEvent()` finalizer
- after first show, call `ensurePolished()` / `updateGeometry()` for the fixed and middle zones
- invalidate and reactivate the Configuration-related layouts
- call the existing authoritative `apply_layout_mode()` rather than duplicating reflow logic
- recalculate adaptive window constraints after the live layout pass

The finalizer runs once only, so normal later show/minimize/restore events do not repeatedly rewrite user geometry.

## Scope

No downloader, output-format, retry/resume, Stop/shutdown, menu, shortcut, or workflow-layout behavior is changed.
