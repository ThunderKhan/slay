# SLAY website

The landing page is imported from the user's actual Prized frontend study at 16b1208a4bfeea3652be8dced0ea29298fb3b90e, rather than a recreated layout.
[Source audit](SOURCE_IMPORT.md) · [Design system](design.md)

All original landing sections, typesetting, breakpoints, layout components and relevant animations remain. Cloud console, auth, secondary routes, provider artwork, pricing and remote integrations do not ship. The website shows Slay's real terminal capture, example local output, measured evidence and source-build instructions.

Use Node 24+, npm ci and npm run dev. npm run check runs lint, typecheck and static production export in out/. Vercel project root is website/; production branch remains main and the build is noindex until release approval. No published binary package exists yet.

For optional independent browser QA, use Python Playwright with Chromium installed, then serve the static export locally:

    python -m http.server 8427 --bind 127.0.0.1 --directory out
    # In another terminal:
    python tests/browser-smoke.py

Set SLAY_CHROMIUM to the executable path if using a local Chromium installation. This check exercises 1440px, 390px and 320px screens, synchronized platform tabs and clipboard, output tabs, benchmark selector, local navigation, image loading and overflow. It does not run Slay or modify filesystem data.
