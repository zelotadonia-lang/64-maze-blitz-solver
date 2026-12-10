# 64-Maze Blitz Solver

Fastest-path solver for batches of up to 64 mazes: for each maze it prints
the fewest 4-directional steps from `S` to `E`, or `-1` when `E` is
unreachable.

The search is bidirectional BFS. Most mazes run bit-parallel: the grid is
one Python big-int mask (one padding wall bit per row, so steps never wrap
between rows) and each BFS level expands the whole frontier with four
shifts. Pure corridor mazes (serpentine/spiral, detected by counting branch
cells bit-parallel) instead walk cell by cell, since their frontier stays
one cell wide for thousands of levels.

## Run

```
python3 main.py
```

In grading it reads the single file in `/input/<id>.in` and writes answers
to `/output/<id>.out`. With no `/input`, it reads the batch from stdin and
prints answers to stdout, so `python3 main.py < sample.txt` also works.
Python 3.13, standard library only.

---
Entry for the make.fun bounty: https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142
