# ADR 001 · One Blood core

Proposed for T000 validation. Use one native Blood core behind CLI, terminal and library interfaces. A small Node adapter may be needed for the upstream Observable API. Compare subprocess transport with native bindings using cancellation, packaging and failure isolation as criteria. Record the choice before implementation.

A wrapper around npkill would retain the original runtime and duplicate the product boundary. Separate deletion implementations would make safety drift likely. Centralize policy and isolate OS-specific handle operations. Prototype link-safe removal and terminal recovery on each OS before claiming support. If primitives are missing, block that capability and document the gap.
