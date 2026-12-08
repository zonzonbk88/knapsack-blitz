[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/zonzonbk88/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/zonzonbk88/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz — Fastest Exact Solver

Exact 0/1 knapsack solver in pure Python 3.13 (stdlib only).

## Run

The program reads the test batch from `/input/<id>.in` and writes one
answer per case to `/output/<id>.out` (standard input is closed and
stdout is not read):

```sh
python3 main.py
```

Input format: first line `T`, then per case a line `N W`, then `N` lines
`weight value`. Output: `T` lines, one maximum total value per case.

## How it works

Per case it dispatches to the cheapest exact method:

- **All fit** — if every usable item's total weight is at most `W`, the
  answer is the sum of their values.
- **DP over capacities** — when `n × W` is small.
- **DP over values** (minimum weight per value) — when
  `n × sum(values)` is small.
- **Meet in the middle** — when `n ≤ 30`, with Pareto-pruned subset
  lists for both halves.

Before dispatching, unusable items (weight > `W`) and value-0 items are
dropped. Both DPs run their inner loop as a single list comprehension
with a walrus-bound candidate, measured ~2× faster than slice/`map`
updates and faster than textbook loops.
