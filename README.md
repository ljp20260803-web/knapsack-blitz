# 0/1 Knapsack Blitz

Fast exact 0/1 knapsack solver for make.fun's `u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313` bounty.

`main.py` reads the batch from `/input/<id>.in` and writes answers to `/output/<id>.out` (Python 3.13, stdlib only).

Per case it picks the cheapest exact method:
- all items fit: sum of values
- DP over capacity when `n * W` is small
- DP over value when `n * total_value` is small
- meet-in-the-middle when `n <= 30`
- Pareto frontier otherwise
