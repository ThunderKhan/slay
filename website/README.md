# SLAY website

The landing page is imported from the user's actual Prized frontend study at 16b1208a4bfeea3652be8dced0ea29298fb3b90e, rather than a recreated layout.
[Source audit](SOURCE_IMPORT.md) · [Design system](design.md) · [Skill audit and progress](skill-audit/README.md)

All original landing sections, typesetting, breakpoints, layout components and relevant animations remain. Cloud console, auth, secondary routes, provider artwork, pricing and remote integrations do not ship. The website shows Slay's real terminal capture, example local output, measured evidence and a compact, pinned one-paste source-preview launcher.

Use Node 24+. Run `npm ci` to install dependencies and `npm run dev` for development. `npm run check` runs lint, typecheck and the static production export in `out/`. Vercel project root is website/; production branch remains main and the build is noindex until release approval. No published binary package exists yet. The exact 163-character Bash/zsh and 166-character PowerShell preview commands buffer and execute a reviewed immutable GitHub HTTPS launcher in your shell. The first stage trusts HTTPS and the pinned Git reference, not an inline SHA-256; review the full commit and launcher checksum before running, or follow the guide for explicit first-stage checksum verification. The launcher separately checksums the Python bootstrap and Blood compiler, builds reviewed Slay source locally, installs under the current user, and only adds the verified directory to the current shell PATH when the name is free. [Source-preview install, removal and optional first-stage checksum](https://github.com/ThunderKhan/slay/blob/e11d7ff4e1547a4ffd420acd47073a9a4308ab8a/docs/PREVIEW_INSTALL.md) · [All three native compact paste tests](https://github.com/ThunderKhan/slay/actions/runs/52925504358).

To inspect the production export locally, build it and serve `out/` with Python. The website is a static export, so `next start` is not supported:

    npm run build
    python -m http.server 8427 --bind 127.0.0.1 --directory out

For optional independent browser QA, use Python Playwright with Chromium installed and run in another terminal:

    python tests/browser-smoke.py

Optional browser QA settings:

- `SLAY_SITE_URL`: local HTTP(S) loopback URL (default `http://127.0.0.1:8427`; localhost and IPv6 loopback are supported).
- `SLAY_SCREENSHOTS`: existing writable parent directory (default: the operating system's temporary directory). Each run prints its own unique screenshot subdirectory; that run's images stay separate from earlier or parallel runs.
- `SLAY_CHROMIUM`: path to a trusted local Chromium executable; omit to use Playwright's installed Chromium.

Run this QA only against a trusted locally built export and trusted browser executable. It launches Chromium with `--no-sandbox` and grants clipboard permissions to test contexts. The local-origin guard blocks direct off-origin requests and reports redirect drift; it is not a security sandbox.

Run without `-O` or `PYTHONOPTIMIZE` so the smoke-test assertions remain enabled. This check exercises 1440px, 390px and 320px screens, synchronized platform tabs and clipboard, output tabs, benchmark selector, local navigation, image loading and overflow. It does not execute SLAY or scan or remove your files. It writes QA screenshots only to its own run directory.
