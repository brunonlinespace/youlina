# Youlina QA Test Plan — 0.2.8

QA-01. Launch Portable/source and confirm SOURCE is always full-width at the top and PROGRESS is always full-width immediately above the status bar.
QA-02. Confirm SOURCE label is `Insert video link:` and Ctrl+S opens Source….
QA-03. Drag a direct YouTube video link from a browser onto the main URL field/window and confirm it populates the source without starting automatically.
QA-04. Confirm Ctrl+Alt+C toggles Configuration, Ctrl+Alt+R toggles Review, and Ctrl+Alt+S toggles Status Bar.
QA-05. Hide Review and Configuration; confirm the window compacts vertically toward SOURCE + PROGRESS with no large forced empty centre.
QA-06. Show Configuration with Review hidden in Top and Bottom layouts; confirm the window compacts around the CONFIGURATION block rather than vertically centring it in empty space.
QA-07. In Top/Bottom confirm CONFIGURATION has no scrollbar, follows its natural height, and stacks two rows/blocks: output controls first and saving controls second, with OUTPUT/SAVING subheadings hidden.
QA-08. In Top/Bottom confirm Media/Format/Quality/Extras controls retain consistent usable sizes and the saving row shows display-only `Current save path:` plus the folder actions.
QA-09. In Left/Right confirm sidebar order OUTPUT → SAVING → LOGS and permanent top alignment. Hide Review and enlarge the window vertically: the sidebar viewport must fill the whole middle region from below SOURCE to above PROGRESS, with controls staying at its top and spare space below LOGS.
QA-10. Make a sidebar window short; confirm a vertical scrollbar appears and Media/Format/Quality/Extras controls retain usable heights. Confirm SAVING shows full wrapping `Current save path:` text and Open Media Folder above Choose Media Folder.
QA-11. With a narrow Left/Right sidebar and active vertical scrollbar, confirm the scrollbar occupies its own visual gutter: combo arrows, section borders, SAVING path text, and LOGS controls must stop to the left of the scrollbar rather than rendering underneath it. Enlarge the window until scrolling is no longer needed and confirm the extra gutter disappears.
QA-12. With Configuration + Review both visible, test Top: Configuration must stay at natural height above Review and Review must not cross it. Test Bottom: Review must remain above Configuration, Configuration must stay fully visible, and PROGRESS must not cover it.
QA-13. Confirm Audio Only disables both Extras subtitles and Download → Media Output → Subtitles.
QA-14. Confirm Review heading remains visible when Review is shown and Results/Errors/Activity tabs can be dragged and their order survives restart.
QA-15. Confirm Download menu begins Source…, then Media Output / Format Output / Quality Output, then Start/Stop.
QA-16. Confirm Download menu says `Clear This Log` and immediately below it contains submenu `Export Download Logs`.
QA-17. Confirm Export Download Logs contains checkable `Automatic Full Export`, a separator, `Export Full Log Now…`, and `Export Error Log Now…`.
QA-18. Enable Automatic Full Export, complete a job, and confirm `youlina-download-log.txt` is written inside that timestamped media-session folder. Repeat with a failed job and verify the log is still exported.
QA-19. Use Export Full Log Now… and confirm it exports the entire current activity log.
QA-20. Produce an error, use Export Error Log Now…, and confirm the exported file contains only Errors-tab entries. Confirm no-errors case reports that there is nothing to export.
QA-21. Confirm `Clear This Log` clears Activity/Errors and resets counters as before.
QA-22. Exercise Video MP4/WebM/Auto and Audio M4A/WebM-Opus presets; confirm no transcoding behavior is unchanged.
QA-23. Re-test exp6 transient 403 retry/resume and exp4 Stop/shutdown cleanup.
QA-24. Platform packaging is maintained externally. Any external AppImage/Windows build must independently run the GUI, video dependency, and deterministic Stop smoke tests against this exact source release.
QA-25. Open Keyboard Shortcuts and confirm Crawlindo-style File / View / Download / Help grouping, right-aligned native shortcut text, and Source field — start = Enter / Return.
QA-26. Run the dependency-light crash-diagnostic regression and confirm a writable diagnostic destination returns success, writes the synthetic exception traceback, and reports the saved path truthfully.
QA-27. Run the dependency-light crash-diagnostic regression with an invalid/unwritable destination and confirm it returns failure, reports the intended path/write error, and the main/thread exception hooks still forward to Python’s original exception output.
QA-28. Run `python3 -S main.py --version` from an isolated temporary HOME and confirm exactly `Youlina 0.2.8`, exit 0, no GUI/runtime-only imports, and no user-state files created.
QA-29. Validate root `suite-pythoine-component.json`: required fields, stable identity, `portable_command` exactly `["main.py"]`, declared PNG icon present, false routing/open/create capabilities, and empty extensions.
QA-30. Validate the canonical root entry/worker contract: no `runpy`, normal `youlina.youlina` import, source-mode isolated downloader and Stop-smoke workers route through root `main.py`, while existing direct internal smoke/worker arguments remain supported.
QA-31. Verify `youlina/SOURCE_MANIFEST.sha256` from the source root and confirm complete coverage of every released file except the checksum manifest itself, using unique non-escaping POSIX root-relative paths with no `./` or `../`.
QA-32. Confirm source-level native appearance remains application-owned: no factory QSS/iconsets/theme variables, no `packaging/appimage/styles`, no current-working-directory asset lookup, and all renamed artwork remains byte-identical to Youlindo 0.2.3.
QA-33. With no existing Youlina config and a legacy `~/.config/brunonlinespace/youlindo/youlindo.conf`, confirm first-run migration copies the file to `~/.config/brunonlinespace/youlina/youlina.conf`, preserves the exact saved media-folder path, and leaves the legacy file byte-for-byte untouched.
QA-34. With both legacy Youlindo and current Youlina config files present, confirm Youlina never overwrites the current profile from legacy data and continues reading/writing only the Youlina path.
QA-35. Build this exact source externally with the unchanged Universal AppImage Factory 10X-05 using a fresh environment; confirm the build lock records `yt-dlp==2026.10.21` and the upstream-resolved `yt-dlp-ejs==0.8.0`, run the existing video smoke test, then repeat the same real Video / Auto / up to 480p download and confirm transfer plus FFmpeg merge before native acceptance.

QA-36. Confirm repository-root `README.md` uses the Suite Pythoine public README pattern, identifies current release 0.2.8, repository `https://github.com/pythoine/youlina`, points to the current Youlina artwork, and ends with a Links section in this order: Youlina, Issues, Suite Pythoine (`https://github.com/pythoine/suite`), Publisher (`https://github.com/brunonlinespace/`). Confirm there is no invented standalone Publisher line near the top.
QA-37. Confirm the former detailed 0.2.5 README is preserved byte-for-byte at `youlina/docs/README-0.2.5-internal.md`, no package-root `youlina/README.md` remains, and current GitHub/issue actions use `https://github.com/pythoine/youlina`.

QA-38. Open About and confirm the Nuxpad-style bold centred `Friendly. Fast. Focused.` tagline appears immediately after Version; the details label says `Configuration`, shows repository `github.com/pythoine/youlina`, renders `Bruno Machado (brunonlinespace)` with only `brunonlinespace` linked to the publisher profile, and contains no separate publisher/GitHub-profile line.
