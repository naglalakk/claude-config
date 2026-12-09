---
paths:
  - "**/*.py"
---

# Docstrings

- Every function gets a Google-style docstring.
- The summary says what the function does. Add quirks (limits, error behavior) after it only when the signature doesn't show them.
- Write for a reader who is looking at this function in isolation and wants to know what it does and how to call it. Use plain words and short sentences.
- Each `Args`/`Returns` entry is a short phrase giving only what the name and type don't show (units, allowed values, shape). Never restate the name.
- Never mention callers, other modules, or why the function exists. That belongs in the caller or the architecture doc.
- Describe current behavior only. No history ("previously", "replaced"), and no contrasts with what the code doesn't do.
- Keep it short unless the function is genuinely complex.
- An abstract method documents the contract every implementation must meet, not which subclasses exist or what each returns.
