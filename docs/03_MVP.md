# First demonstration

Create a temporary project with app/node_modules, app/src and a sibling named node_modules_backup. Run the default scan from its parent. Expect one candidate, no writes and a clean exit after cancellation. Repeat with an exclusion and expect zero. Capture the observed result on both implementations.

This read-only milestone exercises argument resolution, traversal, profile matching and display. Next demonstrate a dry run, then authorized removal inside a fresh fixture. Only the complete [release gate](06_VERIFICATION.md) qualifies as parity.
