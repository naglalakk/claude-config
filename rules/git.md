# Git

- Never push directly to `main`. All work goes on a branch and lands via PR.
- Branch names use a conventional-commit type prefix:
  `<type>/<short-description>`, e.g. `feat/order-cancel`, `fix/retry-timeout`.
- Commit messages follow Conventional Commits: `<type>(<scope>): <summary>`,
  e.g. `fix(order): handle empty cancel response`.
- Types: `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `build`, `ci`,
  `chore`.
- Keep the summary short, imperative, lowercase, no trailing
  period. Add a body only when the *why* isn't obvious from the diff.
