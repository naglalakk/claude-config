# Efficiency

- Before adding any expensive operation (network, database, disk, subprocess, heavy computation), check whether it runs more than once.
- Pay setup costs once and reuse them: connections, clients, sessions, compiled patterns, loaded files. Don't assume a library does this. Verify it.
- Don't recompute or refetch what is already available in scope. Compute once and pass it down.
- Prefer one batched operation over a loop of single ones, and run independent operations concurrently.
- Cache results that are expensive and rarely change, with a clear invalidation point.
