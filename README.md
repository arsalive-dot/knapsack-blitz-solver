# Knapsack Blitz Solver

[![Bounty](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=bounty)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/arsalive-dot/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=bounty)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/arsalive-dot/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=bounty)

An exact, fast 0/1 knapsack solver in pure Python 3.13 (standard library
only, no network), built for the
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
bounty on [make.fun](https://make.fun).

## What it does

Given a batch of 0/1 knapsack cases, it writes the maximum achievable
total value per case — always the exact optimum, never an approximation.

## How it runs

The program is `main.py` at the repository root. The grader runs it once
per test: it reads that test's batch from `/input/<id>.in` and writes one
answer line per case to `/output/<id>.out`.

Input format: first line `T` (number of cases); then per case a line with
`N` (items) and `W` (capacity), then `N` lines of `weight value`.

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

## How it stays exact and fast

Every case is guaranteed to admit at least one fast exact method, so the
solver picks the cheapest one per case:

- **All items fit** — if the usable items' total weight is at most `W`,
  the answer is their total value.
- **DP over capacities** — when `n * W` is small, a vectorised DP over
  capacities (C-speed list operations, no Python-level inner loop).
- **DP over values** — when `n * total value` is small, a DP over values
  storing the minimum weight per value.
- **Meet in the middle** — when `n <= 30`, split the items, enumerate both
  halves, prune dominated pairs, and binary-search the best complement.
- **Pareto-frontier DP** — an exact sparse-DP fallback that keeps only
  non-dominated (weight, value) pairs.

Edge cases handled: `N = 0`, `W = 0`, items heavier than `W`, zero-value
items, duplicate items, capacities up to `10^18`, weights up to `10^12`,
and values up to `10^9`. Output is deterministic: repeated runs on the
same input produce byte-identical output.

## License

MIT — see [LICENSE](LICENSE).
