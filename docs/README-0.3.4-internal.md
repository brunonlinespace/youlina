# Youlina

Current release: 0.3.4

Direct single-video YouTube downloads for Felina Fetcher.

Corrective engine release for Felina Fetcher 0.2.2 (Lindo API 3). Restores the original worker request/result communication, while retaining the manifest-pinned host dispatch. Missing optional tools generate warnings rather than preventing a download; the original downloader determines actual available formats. Download/extraction, authentication, networking, URL validation, format selection, merge and cancellation logic from 0.2.8 is unchanged. Only the worker command construction and startup diagnostics within the isolated launcher have changed.

**Install:** close all Felina instances, then use **Engines → Install Engine…** with the released engine ZIP, or replace the existing `youlina/` engine folder with the extracted folder (do not merge old files). The user/XDG store takes precedence over the portable engine store. Restart Felina Fetcher and confirm Youlina 0.3.4. No host or other engine upgrade is necessary.

For source installations, use the same Python interpreter as Felina Fetcher to install this engine's `requirements.txt` if needed. EJS is declared explicitly because Fedora's packaged yt-dlp omits the optional EJS dependency. If using a frozen executable, Python dependencies must be included in the executable build; installing packages into another interpreter does not change it.

See [Runtime dependencies](docs/RUNTIME_DEPENDENCIES.md). **Help → Runtime…** reports missing components and provides copyable installation commands where applicable. No automatic installation or updating.

Repository: https://github.com/pythoine/youlina
Publisher: brunonlinespace
License: GNU GPL v3 or later.
