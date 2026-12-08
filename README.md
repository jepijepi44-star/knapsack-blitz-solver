# knapsack-blitz-solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/jepijepi44-star/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/jepijepi44-star/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Fast exact 0/1 knapsack solver in pure Python 3.13 (stdlib only), built for make.fun's "0/1 Knapsack Blitz: Fastest Solver Wins" bounty.

## Run it

```sh
python3 main.py
```

`main.py` reads the batch of cases from the input directory and writes one answer per case to the output directory. The harness tells it where those are through `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` (host paths on the process driver, `/input` and `/output` in a container); it falls back to `/input` and `/output` when unset.

## How it works

Every case meets one of four bounds, and the solver picks the cheapest exact method per case:

- **All fit** — if every usable item's total weight is at most W, the answer is their total value.
- **Capacity DP** — when n × W is small: max-value DP over capacities, inner loop at C speed via `map`/`list` comprehensions.
- **Value DP** — when n × total value is small: min-weight DP over values, same C-speed inner loop.
- **Meet in the middle** — when n ≤ 30: enumerate both halves, prune dominated subsets, binary-search the best partner.

Items are grouped only when exactly identical (same weight *and* value), where binary splitting is valid; items sharing just a weight are never merged, so the solver stays exact. A bounded Pareto-frontier DP and a greedy fill exist only as last-resort fallbacks so one unexpected case can never crash the whole batch.

## Tests

- All 4 public examples pass (ex1, ex2, ex3, p1-practice).
- 700 random small cases match brute force exactly.
- Synthetic batches mimicking each hidden test run in 0.05–0.23 s on this machine (caps are 1.5–1.6 s).

---

<sub>Entered on [make.fun](https://make.fun/?ref=andika-pratama&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
