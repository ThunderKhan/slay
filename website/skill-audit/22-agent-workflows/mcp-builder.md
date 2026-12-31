# mcp-builder

- Catalog pin: `ThunderKhan/dua-studio@c2fc3c756c7ecfb97a51db1412050cfadb475b69`, `.agents/skills/22-agent-workflows/mcp-builder/SKILL.md` (d61a9056202a0f8b2d064c896e62f415c45b1bf1). Full skill and universal `reference/mcp_best_practices.md` (b9d343cc3ae89b1fc139dae96bdb2b7e29ba3648) read; language implementation, migration and evaluation references are conditional on an actual MCP build and not applicable.
- Exact website baseline `f79fc7e867efbc7f1e16152b0ac830e028b534c3`.
- Disposition: no MCP project or user request in scope; evidence-only/no change.

## Scope evidence

SLAY website is the user's actual imported static Next landing page, not an LLM service or agent dashboard. The website tree has no MCP client/server, MCP configuration path, API route or private-service integration. The exact app paths are globals.css, icon.svg, layout.tsx and page.tsx, and next.config.ts explicitly uses output: export. Website package.json names only Next/React/React DOM/Lucide runtime dependencies; the exact npm lockfile (948a45969eaa79cc8297e8ef1ef285c4559053c9, 454 entries including root) contains no recognized modelcontextprotocol/FastMCP/MCP client/server package names. Its only Python script is optional local Playwright browser QA, not a server. These checks corroborate the previously reviewed browser-local action boundaries rather than claiming a blanket dependency security certification.

The website depicts actual native terminal, JSON and NDJSON output examples, and a copied source-preview launcher. Displaying machine-readable output does not establish an MCP endpoint, JSON-RPC transport, tool schema, auth policy or an agent calling the filesystem. The shell command is separately chosen and executed by a visitor outside the browser; the website never scans/removes files or exposes a native deletion function. Native SLAY API, adapter and release safety gates are out of scope. Using agent tools for development is distinct from shipping an MCP integration in the product.

## Four-phase applicability

- Research/plan: no requested external service, API integration, model tool use case or authorization/transport requirements to design. Do not infer an MCP feature solely from CLI output.
- Implementation: no server lifecycle, transport, tool/resource/prompt schemas, authentication or pagination exists to modify. No SDK install or codemod migration, scaffold, bearer token, proxy, new remote service or permissions.
- Review/test: existing typed static build and browser acceptance are appropriate for current UI; no MCP Inspector, protocol/security tests or fabricated tool annotations for absent server functions.
- Evaluation: no actual MCP tools/data to inspect or 10 realistic verified tool questions to solve. Do not create artificial evaluation results, call external APIs, or add a service solely to exercise the skill.

Future use requires an explicit requested integration and scoped real use case, reviewed current protocol/SDK, clear tool operations, schemas and actionable errors, minimum permissions and protected transport, real authorization/guards (annotations are hints, not security enforcement), and appropriate testing/evaluation. In particular no native removal tool may bypass the independent platform/identity/approval safeguards. No development or deployment action now. Hold this ledger for ordered workflow-category integration after product acceptance.
