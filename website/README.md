# SLAY website

This directory contains SLAY’s static landing page. It adapts the original Prized frontend study at `16b1208a4bfeea3652be8dced0ea29298fb3b90e`, rather than recreating its layout.

[Source audit](SOURCE_IMPORT.md) · [Design system](design.md) · [Skill audit and progress](skill-audit/README.md)

The site retains the original landing sections, typography, breakpoints, layout components and relevant animations. It uses SLAY’s real terminal capture, local output examples, measured benchmarks and pinned source-preview installer. The cloud console, authentication, secondary routes, provider artwork, pricing and remote integrations do not ship.

## Develop the website

Install Node.js 24 or newer. From the repository root, enter `website/` and install its locked dependencies:

```sh
cd website
npm ci
```

To start the development server:

```sh
npm run dev
```

Run the combined lint, TypeScript and static production build checks from `website/`:

```sh
npm run check
```

## Inspect the production build locally

Build the static export and serve `out/` locally using Python 3. The website does not support `next start`:

```sh
npm run build
python -m http.server 8427 --bind 127.0.0.1 --directory out
```

## Run the browser smoke test

Install Python Playwright and Chromium for optional browser quality assurance (QA). Keep the local static server running and use another terminal in `website/`:

```sh
python tests/browser-smoke.py
```

Optional browser QA settings:

- `SLAY_SITE_URL`: local HTTP(S) loopback URL (default `http://127.0.0.1:8427`; localhost and IPv6 loopback are supported)
- `SLAY_SCREENSHOTS`: existing writable parent directory (default: the operating system’s temporary directory). Each run prints a unique child directory, keeping its screenshots separate from other runs.
- `SLAY_CHROMIUM`: path to a trusted local Chromium executable. Omit to use Playwright’s installed Chromium.

Run this test only against a trusted locally built export and trusted browser executable. The test launches Chromium with `--no-sandbox` and grants clipboard permissions to test contexts. The local-origin guard blocks direct off-origin requests and reports redirect drift; it is not a security sandbox.

Run without `-O` or `PYTHONOPTIMIZE` to keep test assertions enabled. The test covers 1440 px, 390 px and 320 px screens, including synchronized installer tabs, clipboard behavior, output tabs, benchmark selection, local navigation, image loading and overflow. It does not execute SLAY or scan or remove your files. It saves screenshots only in the unique run directory.

## Source preview and deployment

The intended Vercel project root is `website/`, with `main` as the production branch. Keep the site noindex until release approval. No published binary package exists yet.

The site’s exact 163-character Bash/zsh and 166-character PowerShell commands execute a reviewed, immutable GitHub launcher in your shell after buffering it. This first stage trusts HTTPS and the pinned Git reference, not an inline SHA-256 checksum. Review the full commit and launcher checksum before running it, or use the guide’s explicit checksum verification steps.

The displayed command builds `720ff8f`, **not** the newer native candidate `57a1b92`. The “Preview” benchmark and platform labels refer to that older build; macOS and Windows are scan-only there. See the [candidate README](../README.md#platform-support) for the newer runtime.

The launcher separately verifies the Python bootstrap and Blood compiler checksums, then builds the reviewed SLAY source locally. It installs under the current user. It adds the verified directory to the current shell’s `PATH` only when the name is free.

[Source-preview install, removal and optional first-stage checksum](https://github.com/ThunderKhan/slay/blob/e11d7ff4e1547a4ffd420acd47073a9a4308ab8a/docs/PREVIEW_INSTALL.md) · [All three native compact paste tests](https://github.com/ThunderKhan/slay/actions/runs/52925504358).
