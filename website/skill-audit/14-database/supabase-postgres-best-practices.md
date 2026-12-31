# supabase-postgres-best-practices

- Catalog pin: `ThunderKhan/dua-studio@c2fc3c756c7ecfb97a51db1412050cfadb475b69`, `.agents/skills/14-database/supabase-postgres-best-practices/SKILL.md` (6400792389dfcc82c81953054e546bd72ebcd259), version 1.1.1; full skill and `references/_sections.md` (8ba57c23e8119e411fcc8a230cda08e695792cac) read.
- Website reviewed: `7ee35bd5d261b2de7ff6183b3f9babb3c7bcd83b`.
- Disposition: reviewed, not applicable to the current static website; no runtime or configuration change.

## Evidence and applicability

The application is explicitly a static export in `website/next.config.ts` (0e58c8a0bb7d171ec14b56a844fce1658acb5f90). The website tree has 13 source blobs, all identical to the complete source previously inspected in the security entry-point audit at ba12c5b. There is no route handler, Server Action, SQL file, database schema, migration tree, or Supabase integration in the current website. The exact manifest (dc02178b4dcca66cc0736af71371e8fd8b9e31ef) has only Next, React/React DOM and Lucide as direct runtime dependencies; the 454 lockfile package entries (948a45969eaa79cc8297e8ef1ef285c4559053c9, including root) have no recognized Postgres/Supabase/Prisma/Drizzle or general database driver/ORM path. The package search is corroborating evidence rather than certification of all transitive code.

`src/app/page.tsx` composes static sections and local example records. The platform preference in `install.tsx` is an enum-valued browser cookie and local state; it is not a database record or identity token. Clipboard, output and benchmark selectors likewise remain browser-local. The README confirms the export and absence of cloud console, auth and remote integrations. The copied command is a separate user-invoked native source-preview workflow, not website SQL or database access. Do not change SLAY core based on the website review.

| Skill rule group | Current disposition |
|---|---|
| Query performance | No website SQL or query planner. |
| Connection management | No database sessions or pool. |
| Security and RLS | No database grants, rows, policies or tenant model; browser-local preference is not RLS. |
| Schema design | Static typed example records, no persistent relational schema. |
| Concurrency and locking | No database transactions, isolation or row locks. Clipboard async ordering is a separately tested browser concern. |
| Data access patterns | No ORM or remote row fetching; examples are already local. |
| Monitoring and diagnostics | No Postgres instance, plans, statistics or operational metrics to inspect. |
| Advanced features | No Postgres extension, vector/semantic search, full-text query, queue or spatial schema. |

No rule-specific SQL example is applicable to this scope; creating a database or running queries solely to exercise those examples would contradict the established static architecture. No account access, provisioning, schema edit, migration, external database or test query was performed. The source/tree/manifest/lock comparison is sufficient for this no-change applicability decision; no redundant build was initiated. If a persistent hosted feature is explicitly added in the future, re-evaluate the relevant rules before selecting a schema, SQL, role model or connection strategy. This ledger makes no claim about live hosting infrastructure or the independent Blood core.
