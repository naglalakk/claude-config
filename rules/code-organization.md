# Code organization

- Group by domain, not by verb. A new file needs a new *noun*, not a new
  action on an existing one. Name a module after the entity the code operates
  on, never after a single field, metric or endpoint; put the narrower thing
  inside.
- If two modules share a name prefix (`order_create`, `order_cancel`), that
  prefix is the real module. Cohesive code (several operations on the same
  thing) collapses into one file (`order/actions`). Split only when each part
  is a distinct concern (`order/pricing`, `order/persistence`).
- Default to extending an existing module. Length alone is never a reason to
  split. Split only when a distinct noun has emerged inside it, and then into a
  package named for the domain, not sibling files named for actions.
- Once a domain has two or more files, give it its own directory. Flat files
  are fine for single-file domains.
- Domain code goes in that domain's module, not a shared grab-bag. Only
  genuinely domain-free code belongs in a `utils` module.
- Before writing a helper, search for an existing equivalent. If near-identical
  logic exists, extract it into one module and import it from both places.
  Never copy.
- Before creating any file, say in one line which existing module could hold
  it and why it can't. If you can't answer that, put it in the existing module.
