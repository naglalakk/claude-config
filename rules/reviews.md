# Reviews

- Fix all first-round findings, including ones in older code. After that, fix
  only CRITICAL and HIGH ones, at most as the `feature` skill describes.
- For any finding that is not fixed, ask for a decision with AskUserQuestion
  (header `Finding`), naming the finding and what it can do. One question can
  cover several. Never just list it as open.
- A critical finding is the first line of the reply: `CRITICAL:` and one sentence on what it can do.
- Keep replies short.
