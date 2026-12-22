# Video Downloader

Youlina uses the Python API of `yt-dlp` and keeps downloader work outside the GUI thread.

Design constraints in 0.2.4:

- direct single-video YouTube URLs only
- playlists, channel/search URLs and active live streams are rejected
- browser-cookie import is not enabled
- arbitrary user yt-dlp arguments are not exposed
- log lines are redacted so signed media URLs do not leak into exported logs
- each run uses a fresh `YYYYMMDD-HHMMSS` job folder
- explicit Stop cleans partial output
- transient transfer failures may keep `.part` data only while Youlina is automatically retrying

## Native output presets

0.2.4 retains the app-owned Media, Format, and Quality presets introduced in exp7.

Video:

- MP4 — selects native MP4-family video plus native M4A audio where separate streams are needed
- WebM — selects native WebM video plus native WebM audio where separate streams are needed
- Auto — lets yt-dlp choose the best native stream/container combination
- Quality — Best, up to 1080p, up to 720p, or up to 480p

Audio Only:

- M4A — selects the best native M4A/AAC-family audio-only stream
- WebM / Opus — selects the best native Opus/WebM audio-only stream
- audio quality is always the best native stream available in the chosen family

The default is **Video / MP4 / 1080p**.

Youlina does **not** configure audio extraction, video conversion, codec recoding, or other transcoding postprocessors. When a video needs separate video and audio streams, ffmpeg may mux/merge those already-encoded native streams into one file without re-encoding them. If ffmpeg is unavailable, Youlina selects a native combined video+audio stream instead.

## Stop and shutdown

The exp4 process-isolation design remains in place. On POSIX, a Stop first sends SIGTERM to the isolated downloader process group and escalates to SIGKILL if it remains alive after the grace interval. On Windows, Stop uses deterministic forced process-tree termination with `taskkill /PID <pid> /T /F` (falling back to `process.kill()` if that command cannot be run). Because a hard stop can occur while a final media container is being written, the dedicated timestamped job is cleaned instead of presenting potentially corrupt output as completed.

## Transient transfer recovery

The exp6 recovery design remains in place. For retryable 403/429/5xx, timeout, connection-reset, and similar errors, Youlina keeps yt-dlp `.part` data, waits briefly, creates a fresh yt-dlp extraction session, and resumes where possible. Up to three full extraction attempts are made. The final video retry may switch from separate streams to a native combined stream, but it remains inside the user's selected format/quality preset. An explicit Stop still terminates the isolated process tree and cleans partial output.
