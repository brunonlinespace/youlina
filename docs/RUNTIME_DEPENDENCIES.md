# Youlina 0.3.4 — runtime requirements

Youlina is the graphical frontend: yt-dlp performs extraction, EJS contains the JavaScript challenge-solving scripts, Deno or Node.js executes them, and FFmpeg/FFprobe enable native-stream merging.

| Component | Requirement | Effect if missing |
|---|---|---|
| yt-dlp | 2026.10.21 foundation | Required to start a download |
| yt-dlp-ejs | 0.8.0 paired with yt-dlp 2026.10.21 | Extraction may be incomplete; warning only |
| Deno / Node.js | Deno 2.3+ or Node.js 22+ | Extraction may be incomplete; warning only |
| FFmpeg / FFprobe | System tools | Native stream merging may be limited; the existing downloader can use a compatible combined stream without FFmpeg |

## Source installations

Install the engine requirements with the same interpreter used to run Felina Fetcher. On Fedora, the distro's yt-dlp distribution can omit EJS even when pip says yt-dlp[default] is already installed. Install the matching EJS directly:

```bash
python3 -m pip install --user "yt-dlp-ejs==0.8.0"
python3 -c "import yt_dlp_ejs; print(yt_dlp_ejs.__file__)"
```

If using a virtual environment, use its Python and omit --user. No need to reinstall Deno or FFmpeg when already present. Official EJS guidance: https://github.com/yt-dlp/yt-dlp/wiki/EJS

Windows PowerShell (only for missing native tools):

```powershell
winget install --id DenoLand.Deno -e
winget install --id Gyan.FFmpeg -e
```

On Linux, use your distribution's package manager or official installers for Deno and FFmpeg/FFprobe. Close and reopen Felina after installation so it inherits the updated PATH.

## Frozen executables

If an embedded Python dependency is missing, obtain a corrected build that includes it or rebuild the host. Installing into a separate system Python does not repair a PyInstaller executable. Native tools can ordinarily be supplied through PATH or the existing optional platform-specific bundle under `youlina/assets/runtime/<platform>-<architecture>/`. This engine ZIP contains no native executable payload.

## Diagnostics

**Help → Runtime…** checks the actual environment, distinguishes blocking and optional dependencies, and provides commands only for missing components where supported. Refresh rechecks the same process environment. The copy button copies commands, not executes them. The headless equivalent is `python main.py --youlina-runtime-check`. Linux/Windows source commands use the running interpreter; frozen builds never suggest pip to repair the executable.

If video retrieval fails, inspect the Activity and Errors tabs. A local worker failure includes reported exit code and safe available stderr detail. For the YouTube anti-bot error, YouTube may reject an unauthenticated request even if all dependencies are installed. Youlina does not automatically use browser cookies. Format unavailability is distinct and may be addressed by selecting another acceptable native format such as Video / Auto / Best.

No automatic dependency installation, remote component enabling, network/authentication changes, codec transcoding or download engine updates are performed.
