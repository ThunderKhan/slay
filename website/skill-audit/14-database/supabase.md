# Supabase — static website applicability

- Full pinned [Dua Studio Supabase skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/14-database/supabase/SKILL.md), blob `66093e0a0f8d9268094c1a4b38c04419b787ca89`. Reviewed the full guidance on Data API exposure/RLS, auth claims, privileged functions, key handling, CLI/MCP, migrations and security/verification. Its conditional skill-feedback reference does not apply: no report of incorrect skill behavior.
- Exact website checkpoint `7ee35bd5d261b2de7ff6183b3f9babb3c7bcd83b`.
- Result: **not applicable; no Supabase integration exists or is needed on the current website.**

## Actual code boundary

The complete, non-truncated Git tree has 38 non-ledger website blobs; no Supabase directory/config, database schema, SQL migration, environment file, authentication module or authored API/server route. `next.config.ts` (`0e58c8a0bb7d171ec14b56a844fce1658acb5f90`) explicitly sets `output: "export"`. Current package manifest (`dc02178b4dcca66cc0736af71371e8fd8b9e31ef`) lists Next, React, React DOM and Lucide as runtime dependencies; committed lockfile (`948a45969eaa79cc8297e8ef1ef285c4559053c9`) has no Supabase client/PostgREST entry. Inspected all eleven authored TSX files, sole Python QA, package/lock files, README and design: no @supabase/client imports, createClient/createServerClient, Data API/RPC/session usage, Supabase environment variable, service role or Postgres integration markers. This is scoped current website-source evidence, not a claim about the user's other projects or external accounts.

The site's OS cookie is only a finite local non-secret display preference, not an authenticated session or database record. Output/benchmark examples are authored local/static evidence, not a live database query. The user's approved imported landing expressly excludes the cloud console, sign-in, remote project integrations and data collection. The native Blood tool and installer are separate scope.

There is no Supabase feature, error, migration, exposed schema, RLS policy, auth/storage/Realtime project or database to verify against a changelog or current service documentation. The skill's version/discovery/test-query workflow applies when implementing or debugging such a feature; fetching irrelevant service docs, probing availability, authenticating MCP/CLI, querying an account or setting up a backend would violate the website-only task. Do not add publishable/service keys, database grants, sample migrations, remote storage, auth/SSR middleware, connector configuration or external provisioning for a nonexistent requirement. A future explicit data feature would warrant a separate scoped design and current official documentation review before any implementation, with independently verified access policies.

No website source, dependencies, account/connector, remote database, core, branch reference, build or deployment changes.
