[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/longd487/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/longd487/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# 64-Maze Blitz: Fastest Python Solver

Batch maze shortest paths in pure Python 3.13 (standard library only).
Each maze is laid out as one flat bytearray with a wall column between
rows and wall rows top and bottom, so neighbour checks need no bounds
tests. The search is bidirectional breadth-first, one full level per side
in strict alternation, which keeps the meeting distance exact and makes
unreachable pockets exhaust almost immediately; if both frontiers stay
tiny for 16 levels (corridor-like mazes), it switches to plain BFS from
the start frontier, where per-cell bookkeeping is cheaper.

Bounty: [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

<sub>Entered on make.fun — 64-Maze Blitz: Fastest Python Solver Wins.</sub>
