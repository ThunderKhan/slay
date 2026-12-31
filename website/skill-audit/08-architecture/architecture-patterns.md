# architecture-patterns — verify the actual website boundary and dependency direction

Read the complete [pinned Dua Studio architecture-patterns skill](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/08-architecture/architecture-patterns/SKILL.md) (blob `d893cabeab6a84c17bd0dd4ea9f56b3c4d02c0f5`), full Clean/Hexagonal/DDD worked reference (blob `7b98690c602ac710938c4f99f6c5fc612b3911ad`) and full advanced context/Onion/DI/cycle reference (blob `158b062807afbc0bd1778655ba412f24121d7872`). Checkpoint `0be15b6009eb8dafd327f26225bf970e297593fa`. This is an assessment of the actual static site architecture, not authorization for new services, native-core refactors or package installs.

## Exact dependency graph

Enumerated all eleven actual `website/src/**/*.tsx` modules through repository tree and source. Extracted static import specifiers, resolved relative paths, `@/` aliases and directory index files against the exact source listing, and depth-first visited every node. Result: **11 source nodes, 14 resolved local TSX edges, zero unresolved local imports, zero cycles, zero client-module imports into non-client website modules.** Layout's single local global CSS import is a stylesheet leaf and not counted as a TSX edge. At this checkpoint the complete site internal TSX graph:

- App page → chrome, hero, install, ports, demo, widgets, bands.
- Bands → install, marks, widgets.
- Hero → install, wings, marks.
- Install → wings.
- Chrome, ports, demo, widgets, marks, wings and layout have no further local TSX imports.

The five actual interactive client modules remain chrome/install/ports/widgets/wings; server-compatible page/layout/hero/bands/marks/demo compose and display content. No inward dependency from a domain/use-case layer to business infrastructure exists, because the website does not contain a backend domain layer. The small graph is already acyclic with appropriate direct module composition; a forced DI/container/repository pattern would add unnecessary complexity and alter the user's actual imported Prized source. The preceding [App Router](../06-frontend/nextjs-app-router-patterns.md) and [output composition](../06-frontend/composition-patterns.md) audits support the actual rendering and variant-state boundary, respectively.

## Architecture fit

| Architecture principle | Applicable real site concern |
| --- | --- |
| Clean/Onion dependency direction | Website is a presentation surface separate from the native Blood application. It neither imports native filesystem/deletion internals nor owns a use case that executes system operations. The sole Home route composes local components; static assets/commands/benchmark records and browser-only selection are the real responsibilities. |
| Hexagonal/ports-and-adapters | The visible `Ports` component means local CLI output examples (not architecture service ports). Native browser clipboard and OS selection implement concrete UI interactions and need no speculative API adapters. A browser installs/scans/deletes nothing; native product is a separate execution context. |
| Bounded context and ubiquitous language | The site's source-preview install, local machine-output examples, platform capability, measured benchmark and documentation links describe the existing native contract and limitations, not a new backend model. Exact literal command/data behavior was independently verified in the [API principles](../07-backend/api-design-principles.md) review. No mixed customer account, payment, mutable project database, identity/order aggregate, cross-context data or event delivery. Preserve the website/native separation rather than create a shared mutable model. |
| Testability without infrastructure | Existing browser smoke operates against locally served static export and copies literal payloads only. The [Python resource review](../07-backend/python-resource-management.md) demonstrates injected failure closure using in-memory doubles, no real backend/hardware. Existing actual integrated 07 browser acceptance and earlier component-specific tests already exercise appropriate independent boundaries. No Docker/DB/network service needed for website test; no new test adapter introduced solely to match example DDD patterns. |

Repository graph check is a precise static import inventory, not a formal full native architecture review or dynamic runtime proof. No dependency graph tool was installed, no untrusted code run, no environment/credentials read, no new HTTP service, repositories, entities, queues, event outbox, ACL, provider or source state mutation. No separate graph-driven file shuffling, build or browser rerun for unchanged source. **Decision:** evidence-only; the current functional boundary and acyclic direct dependency graph satisfy relevant architectural discipline. Preserve real source components and native safety/release ownership. Do not manufacture additional layers.
