# async-python-patterns — static website applicability

Read complete Dua Studio pinned `.agents/skills/07-backend/async-python-patterns/SKILL.md` (blob `15905ae02e745a00cd235dfb18665344ca76d7d0`) and full `references/details.md` (blob `18de19d2e2457a4d310a64c945fe881baf2a5a01`) at `c2fc3c756c7ecfb97a51db1412050cfadb475b69`. Reviewed the sync-vs-async decision guide, event loop/coroutines/tasks/futures, error/timeout/cancellation handling, context managers and iterators, bounded queues/semaphores/locks, network/database/WebSocket patterns, batching, nonblocking I/O and async testing. Example code, URLs and mock services were read only, not executed.

## Exact application evidence

Shared checkpoint `8f62ba7c616ee3839404ced773dbb81da255ed01`. Examined the complete website source tree and manifest/config:
- `website/next.config.ts` sets `output: "export"`. `website/package.json` uses Next 16.4.6, React 19.3.1, TypeScript/Tailwind and Node build/lint/typecheck commands. No Python application framework or runtime service.
- The only tracked Python file within website is `website/tests/browser-smoke.py`, a synchronous Playwright local-static-site smoke test, explicitly not executing SLAY commands. No Python dependency manifest, ASGI/WSGI entrypoint, API route or async network/database worker in the website source tree.
- The actual website runtime's only named async operation observed is the browser-side JavaScript clipboard write in `src/components/install.tsx`, not an asyncio workload. Prior verified scoped copy cancellation/failed permission/stale result tests already account for asynchronous feedback; no duplicate runtime change or new test claimed. Displayed installation strings refer to the user's native CLI/preview tool outside this website audit; they are literal documentation, not a remotely executed Python service.

The transferable decision rule is to preserve the simplest appropriate execution model: a static frontend and quick synchronous browser checks do not benefit from async Python adapters, task pools, mock services or queues. The actual copy operation awaits the platform API and handles results at the owning UI; the separate native installer/core remains out of scope. No new Python runtime or concurrency is justified.

**Disposition: reviewed, not applicable to implementation.** No executable examples, external requests, backend/API/service, dependency, async test framework, source edits, redundant build, native/core change or ref update.
