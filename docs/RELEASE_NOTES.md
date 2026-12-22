# Youlina Release Notes

## 0.2.8 — 2026-12-10

Repository/About/public-README corrective based on accepted Youlina 0.2.7. The canonical repository is corrected to `https://github.com/pythoine/youlina` across current application links, component metadata, official-source documentation and the public README. About now follows the established Nuxpad implementation for the bold centred `Friendly. Fast. Focused.` tagline immediately after Version, labels the settings path `Configuration`, and renders `Bruno Machado (brunonlinespace)` with only `brunonlinespace` linked; the separate publisher-profile line is removed. The public README removes the invented top-level Publisher line and restores the standard bottom Links section in this order: Youlina, Issues, Suite Pythoine, Publisher. Downloader behaviour, dependencies, worker/Stop logic, GUI outside About, settings/storage, branding/artwork, source architecture and external packaging policy are unchanged.

## 0.2.7 — 2026-12-10

Suite Pythoine component-metadata corrective based on accepted Youlina 0.2.6. The authoritative root `suite-pythoine-component.json` now uses the valid Suite component kind `extension` instead of the invalid/nonexistent `downloader` value. Static QA is updated to enforce the corrected contract. Current version identity advances to 0.2.7. No downloader behaviour, dependency, GUI, menus, shortcuts, settings/storage, branding/artwork, source architecture, repository identity or external packaging policy changes are included.

## 0.2.6 — 2026-12-10

Public README/repository-identity documentation release based on the user-verified working Youlina 0.2.5 baseline. The previous detailed 0.2.5 README is preserved byte-for-byte under `docs/README-0.2.5-internal.md`; a new repository-root `README.md` adopts the established Suite Pythoine public README style and documents current Youlina behaviour without experimental changelog prose. Application GitHub/issue links and the component manifest were updated in that release; the repository URL and public-link layout from 0.2.6 were subsequently corrected in 0.2.8. Downloader logic, dependency versions, retry/resume, deterministic Stop, worker protocol, GUI behaviour, settings/storage, branding/artwork, source architecture and external packaging policy are unchanged.

## 0.2.5 — 2026-12-10

Corrective downloader-dependency release from accepted Youlina 0.2.4. The declared runtime dependency is updated from `yt-dlp[default]==2026.7.4` to `yt-dlp[default]==2026.10.21`, matching the version demonstrated working in the user's Portable environment. Upstream yt-dlp 2026.10.21 metadata declares `yt-dlp-ejs==0.8.0` in the `default` extra, so no separate application-side EJS pin is added. Downloader logic, retry/resume, deterministic Stop, worker protocol, GUI, branding, output presets, settings/storage, resources, source architecture, and external packaging/factory contracts are unchanged. Native AppImage acceptance remains pending a fresh external build and real-download verification.

## 0.2.4 — 2026-12-09

Rebrand continuation from accepted Youlindo 0.2.3 to Youlina 0.2.4. Current application/package identity is now `Youlina` / `youlina`, including the Python package, component manifest, repository/desktop/AppStream identity, Portable launcher, generated log names, worker flags, configuration path, and default download folder. Existing Youlindo preferences are copied non-destructively into an empty Youlina profile on first use; an existing Youlina profile always takes precedence, and legacy Youlindo data is never deleted or rewritten. Existing visual artwork is retained byte-for-byte under Youlina filenames. Downloader algorithms, formats, retry/resume, Stop semantics, menus, shortcuts, layouts, themes, crash-diagnostic mechanics and packaging policy are unchanged. Historical Youlindo release/audit records below retain their original identity.

## 0.2.3 — 2026-12-09

Pythoine Universal source-contract migration based on accepted 0.2.2. Root `main.py` is now the canonical importable/freezer-analysis entry and uses a normal package import rather than `runpy`; dependency-light `python -S main.py --version` remains available before GUI/downloader imports. Added the required root `suite-pythoine-component.json`, removed the partial legacy `youlindo/youlindo.json`, added a package marker, routed source-mode isolated workers through root `main.py`, and migrated `SOURCE_MANIFEST.sha256` to complete source-root-relative POSIX paths. Source-level appearance remains application-owned and unchanged. Downloader algorithms, Stop semantics, menus, shortcuts, layouts, settings, crash diagnostics and artwork are unchanged. Native AppImage/Windows/Flatpak acceptance and the still-undefined shared external-capability schema remain separate validation work.

## 0.2.2 — 2026-12-08

Diagnostic/documentation QA closure based on accepted 0.2.1. Crash-diagnostic persistence now returns explicit success/failure, reports a saved diagnostic only after a successful write, and reports write failure truthfully with the intended path and operating-system error. Main-thread and Python-thread exception hooks both preserve the original exception output; the thread hook now forwards to Python's original threading exception hook after attempting persistence. README coverage now documents the current 320–380 px Left/Right sidebar floor, deliberately menu-less Start/Stop control, and crash-diagnostic location/purpose. The QA plan now has unique stable test identifiers and dependency-light crash-diagnostic regression coverage. Downloader behaviour, Stop/process-tree behaviour, menus, shortcuts, layout, themes, assets, packaging policy and root launcher architecture are unchanged. Pythoine Universal Technical Standards remediation remains deferred.

## 0.2.1 — 2026-12-08

Audit truthfulness/documentation correction based on accepted 0.2.0. Restores the Keyboard Shortcuts re-issue to its true 0.0.1-exp18 identity, corrects current architecture/sidebar documentation to match the implemented 320–380 px content-aware sidebar floor, and documents the platform-specific Stop behaviour truthfully: POSIX begins with SIGTERM before escalation while Windows uses forced process-tree termination via `taskkill /T /F`. Current release identity is 0.2.1. Downloader behaviour, menus, shortcuts, layout, sidebar implementation, Stop implementation, diagnostics, settings and artwork are unchanged. AppStream/platform packaging remains external to this source tree as established in 0.2.0.

## 0.2.0

Corrective source/QA closure release based on canonical 0.0.1-exp19. Fixes the GUI smoke-test submenu assertion, removes bundled platform packaging/build tooling, makes static QA report PASS only after every assertion succeeds, extends the source manifest to cover the outer `main.py`, and makes `main.py --version` work without importing GUI/downloader dependencies. Downloader behaviour, menus, shortcuts, layout, sidebar geometry, Start/Stop behaviour, diagnostics, settings and artwork are otherwise unchanged. Historical release entries below are retained as originally recorded pending the separately scoped truthfulness pass.

## 0.0.1-exp19
Sidebar minimum-width protection, menu-less Start/Stop control, and persistent crash diagnostics; downloader engine unchanged.

## 0.0.1-exp18

Keyboard-shortcuts dialog reorganisation only. The dialog now mirrors Crawlindo 0.1.2-exp1's menu-oriented presentation: a retained modeless one-instance window with a centred heading, File / View / Download / Help groups in a compact two-column table, and right-aligned native shortcut text. The Download group also documents Enter / Return from the Source field. No shortcut assignments, downloader behaviour, workflow geometry, output presets, retry/resume logic, or Stop/shutdown handling changed from exp17.

## 0.0.1-exp15

Workspace-geometry hotfix of exp14. SOURCE remains fixed at the top and PROGRESS remains fixed above the status bar, while the middle Configuration/Review workspace now always owns the available stretch whenever either panel is visible. Left/Right Configuration-only views therefore expand through the available middle height and keep OUTPUT → SAVING → LOGS explicitly top-aligned, with spare height absorbed below the controls and scrolling used only when the viewport is too short. Top/Bottom Configuration remains non-scrolling at full natural height; Review now has an independent minimum and receives all remaining vertical splitter space, preventing Review from crossing Configuration and preventing Bottom Configuration from being covered by PROGRESS. Splitter sizes are re-applied after outer geometry settles. Downloader behaviour is unchanged.

## 0.0.1-exp14

Startup-layout hotfix of exp13. Top/Bottom Configuration could initially appear vertically crushed when a saved window geometry was restored, then immediately become correct after changing layout or toggling Configuration. The saved outer geometry is now restored before the internal Configuration/Review layout is applied, and a one-time post-show geometry finalizer re-polishes widgets, invalidates/activates the relevant layouts, and re-runs the same authoritative layout pass used by user-triggered layout/toggle changes. This keeps initial Top/Bottom Configuration at its natural height without changing the established layout design or downloader engine.

# Release Notes

## 0.0.1-exp10

- restores the visible REVIEW heading above Results / Errors / Activity
- makes Review tabs user-draggable and persists their order by semantic tab key
- adds independent Review visibility with `Ctrl+Shift+R`; Configuration now has `Ctrl+Shift+C`
- allows Configuration and Review to be hidden together for an ultra-compact SOURCE + Progress/Start-Stop workflow
- Download menu now begins with `Source…`, followed by Media Output / Format Output / Quality Output submenus
- moves checkable Subtitles into Media Output after Video / Audio Only
- replaces the Configuration Extras checkbox with `Without Subtitles` / `With Subtitles` dropdown choices
- moves Export Download Log… below Clear Log on Download and removes it from File
- Left/Right sidebars add a LOGS block below SAVE TO with Clear Log and Export Download Log… controls
- replaces the Save To input-looking path box with display-only responsive text; sidebars prefix it with `Current path:`
- Top/Bottom retain one CONFIGURATION block with aligned Media / Format / Quality / Extras / Save To: fields and inline folder buttons
- retains exp7 native-format/no-transcoding behavior, exp6 retry/resume, exp5 Portable environment reuse, and exp4 deterministic Stop/shutdown

## 0.0.1-exp9

- fixes the workflow hierarchy from exp8: SOURCE is now permanent full-width at the top and no longer participates in layout switching
- fixes Progress + Start/Stop Download as a permanent full-width action strip immediately above the status bar
- only Configuration now moves around the Results / Errors / Activity review workspace
- Top/Bottom layouts show one hideable CONFIGURATION block with top-aligned Media / Format / Quality / Extras / Save To fields
- Top/Bottom Save To keeps the folder display plus Open/Choose actions inline
- Left/Right are genuine top-aligned draggable sidebars with no CONFIGURATION heading; they show OUTPUT then SAVE TO directly
- removes the redundant WORKFLOW and REVIEW headings
- View → Configuration persists whether the middle configuration panel is visible
- retains all exp7 output/no-transcoding behavior, exp6 retry/resume behavior, exp5 Portable environment handling, and exp4 deterministic Stop/shutdown handling

## 0.0.1-exp8

- experimental workflow-first UI reorganisation based on the Sbookypad SOURCE/ACTION/REVIEW pattern
- replaces the dense toolbar-style strip with `SOURCE → OUTPUT → SAVE TO → DOWNLOAD` sections
- review workspace is reordered and relabelled `Results → Errors → Activity`
- View → Layout now offers Workflow Panel — Top, Bottom, Left, and Right
- Left/Right are genuine draggable sidebars with a 240 px minimum and remembered `sidebar_width`
- Top/Bottom are compact stacked workflow/review layouts
- native menu bar is always visible; duplicate inline menu buttons and Menu Only mode are removed
- download progress moves into the DOWNLOAD workflow section
- current media-folder path is visible directly in SAVE TO
- downloader/format/retry/Stop behavior is intentionally retained from exp7

## 0.0.1-exp7

- adds persistent Media, Format, and Quality selectors
- default output preset is Video / MP4 / 1080p
- Video supports MP4, WebM, or Auto with Best/1080p/720p/480p quality choices
- Audio Only supports native M4A and native WebM/Opus output
- deliberately does not transcode or re-encode codecs
- separate native video/audio streams may be muxed with ffmpeg when needed; without ffmpeg a native combined stream is selected
- transient final-retry fallback stays inside the selected output preset rather than silently changing format
- Download Log records the chosen output preset and explicitly records that transcoding is disabled
- adds dependency-light regression coverage for the native format plans and native M4A audio output
- retains exp6 transfer resume/re-extraction and exp4 deterministic Stop/shutdown behavior

## 0.0.1-exp6

- enables yt-dlp partial download resume (`continuedl`)
- raises internal network/fragment retries to 10
- adds up to three full extraction attempts for transient 403/429/5xx/timeouts and related transfer failures
- keeps `.part` data between automatic retries and re-extracts fresh YouTube media URLs
- final retry can fall back to a best single-file video+audio stream after repeated transient failures
- explicit Stop still uses deterministic child-process termination and cleans partial output
- adds dependency-light regression coverage for a mid-transfer HTTP 403 followed by successful resume

## 0.0.1-exp5

- removes the erroneous yt-dlp `max_downloads=1` guard that could turn a successful single-video download into a false failure
- Portable launcher prefers the reusable Youlindo venv, then a release-local `.venv`, then system Python
- Portable preflight reports missing Python dependencies clearly

## 0.0.1-exp4

- fixes the Stop Download / shutdown hang by moving yt-dlp execution into a disposable child process rather than running the third-party downloader directly inside a QThread
- Stop requests cancellation and then terminates the isolated downloader process tree if it does not exit promptly, including ffmpeg descendants on POSIX and Windows
- forced-stop jobs are cleaned rather than exposing a possibly incomplete final media file
- closing Youlindo while a Stop is already in progress waits for deterministic cleanup rather than prompting a second time
- Fedora AppDir/final-AppImage and Windows frozen builds include a dedicated deterministic Stop smoke test

## 0.0.1-exp3

- raised text-only File / View / Download / Help controls with no dropdown arrows

## 0.0.1-exp2

- Pad-family Inline/Split layouts and Menu Only toggle
- Media Folder terminology and corrected About wording

## 0.0.1-exp1

- First standalone experimental Youlindo source baseline.
- yt-dlp-backed direct single-video YouTube downloader.
- Official red chameleon/play-roundel branding.
