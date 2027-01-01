# python-background-jobs

- Full pinned reference: `ThunderKhan/dua-studio@c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/07-backend/python-background-jobs/SKILL.md` plus `references/details.md`.
- Exact audited website: `ThunderKhan/slay@8f62ba7c616ee3839404ced773dbb81da255ed01`.
- **Not applicable to the static website; no runtime change.**

## Evidence and boundary

The actual Next configuration explicitly uses `output: "export"`. Exact Git tree has only `website/src/app/page.tsx`, `layout.tsx`, `globals.css` and `icon.svg` under the app directory; no route handler, Python API, backend, task worker or queue. The only Python file within the website is `tests/browser-smoke.py`, a synchronous developer QA script for a local static server. The README documents `python -m http.server` for locally serving the export; it is not an application job service.

The Git compare from independently verified frontend `77f74db32bb8bc473246779f2c97c728c94ef98b` to this candidate changes only the skill audit index. The exact runtime static export passed lint, typecheck, build, three viewport smoke tests and 12 integrated browser test groups, including platform selection and actual clipboard operations. Installation commands remain inert text copied to the user's own terminal; the website neither launches Slay nor submits files/jobs, and offers no remote task service.

Job ID/queue/polling workers, retry/deduplication, DLQ, idempotency, timeout and monitoring patterns require an actual background workload. Adding Celery, Redis, queues, polling, cloud services or fictional job status would invent unnecessary functionality and contradict the local-first product boundary. Native installer/compiler execution and core cleanup safety are independent engineering workstreams, not website background-job infrastructure. No package additions, external resources, scripts or core modifications were made. Revisit only if a separately approved genuine backend job workload is introduced.
