Youlina 0.2.8 is the current official standalone source baseline published by brunonlinespace and is the direct rebrand continuation of Youlindo 0.2.3.

Canonical repository: <https://github.com/pythoine/youlina>

Canonical portable outer tree:

- `README.md`
- `main.py`
- `suite-pythoine-component.json`
- `youlina/`

Root `main.py` is the canonical Portable/freezer analysis entry. `suite-pythoine-component.json` is the single common component identity manifest.

exp18 is a narrow UI re-issue of exp17. The Keyboard Shortcuts dialog now follows Crawlindo's grouped menu-oriented layout, with File, View, Download, and Help sections, a centred title, right-aligned native shortcut text, and the Source field Enter/Return action. Shortcut assignments are unchanged. All exp17 sidebar-scrollbar, workspace geometry, output, retry/resume, and deterministic Stop/shutdown behaviour is retained.

The compact fixed-zone interface `SOURCE` remains full-width and top-anchored; its prompt is now `Insert video link:` and direct YouTube video links can be dragged from a browser into the source field/application. A labelled `PROGRESS` block remains full-width and bottom-anchored immediately above the status bar, with the progress bar to the left and the stateful Start/Stop Download action to the right.

The middle area contains independently hideable `CONFIGURATION` and `REVIEW` panels. Configuration toggles with `Ctrl+Alt+C`; Review toggles with `Ctrl+Alt+R`; Status Bar toggles with `Ctrl+Alt+S`; `Source…` uses `Ctrl+S`. Review keeps its visible heading and user-draggable Results / Errors / Activity tab order.

Window constraints remain adaptive rather than using one fixed minimum size. When Review is hidden, Configuration-only and Source+Progress-only modes compact toward their natural content height. In Top/Bottom layouts, Configuration is mounted directly and follows its natural height with no scroll area. In Left/Right sidebar layouts, Configuration uses a vertical scroll area so short windows scroll instead of squeezing dropdowns/buttons; when the scrollbar appears, the live form reserves its width so controls never run underneath it. Main output selectors and primary action buttons use consistent minimum control heights; output selectors also use consistent minimum widths.

Top/Bottom layouts retain one `CONFIGURATION` heading but now stack two compact content rows/blocks: output controls first and saving controls second. The `OUTPUT` and `SAVING` subheadings remain hidden in these modes. Extras remains a dropdown (`Without Subtitles` / `With Subtitles`). Left/Right layouts remain genuine top-aligned draggable, scrollable sidebars and show `OUTPUT`, `SAVING`, then `LOGS`; their `Current save path:` text wraps above vertically stacked Open Media Folder / Choose Media Folder actions.

The Download menu now uses `Clear This Log`, followed immediately by an `Export Download Logs` submenu. The submenu contains persistent `Automatic Full Export`, a separator, `Export Full Log Now…`, and `Export Error Log Now…`. Automatic Full Export writes the complete activity log into the timestamped media-session folder when a job completes, stops, or fails; manual error export uses only the filtered Errors log.

The downloader engine remains exp7-equivalent apart from version identity: persistent Video/Audio output presets, native-stream/no-transcoding policy, exp6 resumable transient-transfer recovery, exp5 Portable environment reuse and max-downloads fix, and exp4 deterministic process-isolated Stop/shutdown cleanup are retained.

Official red chameleon/play-roundel branding, Media Folder terminology, and the approved Pad-family About dialog are unchanged.

Platform packaging/build tooling is maintained externally and is not bundled in this source release.
