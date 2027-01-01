# SLAY website

This directory contains SLAY’s static landing page. It adapts the original Prized frontend study at `16b1208a4bfeea3652be8dced0ea29298fb3b90e`, rather than recreating its layout.

[Source audit](SOURCE_IMPORT.md) · [Design system](design.md) · [Skill audit and progress](skill-audit/README.md)

The site retains the original landing sections, typography, breakpoints, layout components and relevant animations. It uses SLAY’s real terminal capture, local output examples, measured benchmarks and npx source-preview installer. The cloud console, authentication, secondary routes, provider artwork, pricing and remote integrations do not ship.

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

Run without `-O` or `PYTHONOPTIMIZE` to keep test assertions enabled. The test covers 1440 px, 390 px and 320 px screens, including both unified installer controls, clipboard behavior, output tabs, benchmark selection, local navigation, image loading and overflow. It does not execute SLAY or scan or remove your files. It saves screenshots only in the unique run directory.

## Source preview and deployment

The intended Vercel project root is `website/`, with `main` as the production branch. Keep the site noindex until release approval. No published binary package exists yet.

The site displays one shared `npx ThunderKhan/slay install` command without OS tabs, with the full requirements available through the footer Install guide. This executes the current main GitHub launcher through npm/npx, then builds the exact verified native source `57a1b92` with a checksum-pinned Blood compiler and frozen dependencies. It is a source build, not a published binary or an npm registry package. Node 22.15+, npm/npx, Python 3.12+, Git, curl, Clang 16+ with linker/SDK and the platform-specific prerequisites are required. The npm global bin directory must already be on PATH within a user-owned prefix; the installer refuses occupied commands, checks the installed package, and does not modify shell profiles.

The default benchmark corresponds to native source `57a1b92`; the measured native executable does not include Node-launcher overhead. Linux x86-64 has guarded cleanup; macOS arm64 and Windows x86-64 have practical permanent local-workspace cleanup under the narrower [native contract](../docs/12_PRACTICAL_REMOVAL_CONTRACT.md). The older immutable HTTPS source launcher for `720ff8f` remains a linked alternative, with Linux-only cleanup; do not confuse its support or benchmark figures with the new command.

[Installer prerequisites and uninstall](../npm-slay/README.md) · [Older pinned preview and explicit first-stage checksum](https://github.com/ThunderKhan/slay/blob/e11d7ff4e1547a4ffd420acd47073a9a4308ab8a/docs/PREVIEW_INSTALL.md) · [Native benchmark evidence](https://github.com/ThunderKhan/slay/blob/947fa6aeea3e02647142d3b7d1579ea2108e99c9/docs/evidence/T014_57A1B92_RESULTS.md).
