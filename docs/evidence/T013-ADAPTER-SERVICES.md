# Public adapter: injected services and ordering

The comparison target is [npkill `ca908483`](https://github.com/voidcosmos/npkill/blob/ca908483869c51ccf81dcde05a717c165b053785/src/core/npkill.ts). Its constructor accepts an internal `Services` object. Accepting the same key does not establish that its callbacks are used.

| Hook | What Slay does |
| --- | --- |
| `logger` | Sends logs to the supplied logger and returns its entry stream. |
| `fileService` | Delegates explicit read, validation and scan calls. It takes precedence over any worker override. The delete callback is never called. |
| `fileWorkerService.getSize(subject, absolutePath)` | Supports a read-only measurement provider. On subscription it receives a Subject; its first size or error is returned to the consumer. A size-only provider leaves discovery, exclusions and classification on the native scanner. Worker process lifetime belongs to the injected provider. |
| `fileWorkerService.startScan` / `cancelScan` / `stopScan` | Slay does not use a foreign worker pool for discovery. When such a scan worker is supplied in place of the native scanner, a scan errors rather than emitting its paths as native discoveries. Supply only `getSize` for a size override. The explicit fixture `fileService` remains available for read-only service doubles. |
| `searchStatus` | The native scanner has no npkill worker pool or queue counters. A standalone status override throws at construction. When a file/worker service is injected, the status object is not consulted, matching upstream's dependency wiring. No counters are invented. |
| `streamService`, `profilesService` | These are accepted constructor fields, not extension points for the public methods. In the pinned constructor the default file service and helpers are built before the supplied registry entries are stored. The differential test uses objects whose properties throw if read. |

**Deletion boundary:** Ordinary relative names are allowed. A literal `.` or `..` component anywhere in the supplied deletion path is rejected before resolving it, including in dry-run. Windows recognizes both separator spellings; a backslash within a POSIX file name is not a separator. Dry-run never calls a remover. With an injected file or worker service, live deletion returns a failed result with code `ENOTSUP`; it does not call the injected delete function or unexpectedly operate on the real filesystem. With default services the native guard alone decides whether removal can proceed. This is an intentional difference from npkill's injected-remover contract.

**Machine ordering:** The pinned non-interactive CLI computes measurements concurrently and emits each completed result. Its aggregate has no independent sort pass. Tests normalize scheduling-dependent discovery order only, and compare explicit Slay aggregate sorting and multiple-result API tie selection separately. Streaming remains incremental; an ordered UI or aggregate is not a guarantee of global stream ordering.

**Reproduce:** Build the adapter and Slay CLI per [reference setup](../REFERENCE.md), then run `node tests/integration/adapter_services.mjs /path/to/slay /path/to/pinned/npkill`. It creates fresh disposable roots and checks the worker-reported size, cold subscriptions, real native discovery under a size-only override, explicit refusal versus upstream's custom scan dispatch, inert dependencies, and a preserved marker. The stricter TypeScript consumer and injected-remover checks run under `npm test` in `adapter/` with `SLAY_BIN` pointing at the compiled CLI.
