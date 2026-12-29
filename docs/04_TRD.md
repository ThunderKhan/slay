# Technical requirements

Resolve arguments and configuration into one immutable request containing the root, rule set, excludes, measurements, risk policy, output mode and deletion intent. Reject incompatible requests before starting workers. Keep the filesystem root used for traversal distinct from any candidate.

The scanner emits discoveries, measurement updates, diagnostics and one terminal outcome. Carry stable identity, original path, effective rule, risk reasons and nullable measurements. Use bounded work queues and propagate cancellation to producers. Buffer only where sorting, interactive state or final JSON requires it.

The terminal and machine formatters consume the same events. Selection stores IDs. Resolve a requested operation to a frozen candidate set, revalidate each entry through the removal guard and emit per-item outcomes before summary and exit. No renderer performs filesystem deletion.

The library adapter maps subscriptions, completion, errors and cancellation to native operations. Preserve public types and test consumers independently. Keep Node outside the standalone executable.
