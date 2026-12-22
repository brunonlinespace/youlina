# Youlindo 0.0.1-exp19 — sidebar and crash diagnostics audit

- Left/Right Configuration now has a content-aware hard minimum width (320–380 px) and restored saved widths are clamped to that floor. The splitter cannot crush OUTPUT/SAVING/LOGS below the usable form width.
- The stateful Start/Stop Download QToolButton is explicitly menu-less, uses DelayedPopup, and suppresses the menu indicator pseudo-element, preventing the stray down arrow.
- Startup installs a persistent crash diagnostic at `~/.config/brunonlinespace/youlindo/youlindo-crash-diagnostic.log`. Python main-thread/thread exceptions and Python faulthandler fatal-signal tracebacks are captured; clean event-loop exits are marked.
- Downloader engine behavior is unchanged.
