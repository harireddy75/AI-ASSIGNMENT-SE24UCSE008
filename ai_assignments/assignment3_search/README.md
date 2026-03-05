# Assignment 3 — Uninformed Search: BFS, DFS & Variants

**Course:** Artificial Intelligence  
**Type:** Individual  
**Deadline:** 3rd March 2026

---

## Overview

Implements six uninformed (blind) search strategies and benchmarks them on two classic AI problems:
- **Water Jug Problem** — measure a target quantity using two unmarked jugs
- **Missionaries & Cannibals** — river crossing under safety constraints

---

## Project Structure

```
assignment3_search/
├── core/
│   └── problem.py              # Abstract Problem and Node classes
├── algorithms/
│   └── search.py               # BFS, DFS, DLS, IDDFS, UCS, Bidirectional BFS
├── problems/
│   ├── water_jug.py            # Water Jug problem definition
│   └── missionaries_cannibals.py  # M&C problem definition
├── data/
│   └── benchmark_results.txt   # Pre-run sample benchmark output
├── benchmark.py                # Run all algorithms, compare performance
└── README.md                   # This file
```

---

## Algorithms Implemented

| Algorithm | Complete | Optimal | Time | Space |
|-----------|----------|---------|------|-------|
| **BFS** | Yes | Yes (unit cost) | O(b^d) | O(b^d) |
| **DFS** | No (cycles) | No | O(b^m) | O(bm) |
| **DLS** | Yes (if l≥d) | No | O(b^l) | O(bl) |
| **IDDFS** | Yes | Yes | O(b^d) | O(bd) |
| **UCS** | Yes | Yes | O(b^C*/ε) | O(b^C*/ε) |
| **Bidirectional BFS** | Yes | Yes | O(b^d/2) | O(b^d/2) |

*b=branching factor, d=solution depth, m=max depth, l=depth limit*

---

## Design Pattern

All algorithms operate on a shared abstraction:

```
Problem (abstract)
  ├── initial_state
  ├── goal_test(state) -> bool
  ├── actions(state)   -> [action]
  └── result(state, action) -> state

Node
  ├── state, parent, action, path_cost, depth
  ├── expand(problem) -> [Node]
  └── solution()      -> [actions]
```

Adding a new problem: subclass `Problem`, implement `actions()` and `result()`.

---

## How to Run

```bash
cd assignment3_search

# Run full benchmark (both problems, all 6 algorithms)
python benchmark.py
```

**Requirements:** Python 3.10+ · No external libraries

---

## Sample Results (Water Jug 4L/3L → 2L)

```
Algorithm           Found    Nodes    Depth    Cost    Time
─────────────────────────────────────────────────────────
BFS                   ✓        7        6       6.0    0.31ms
DFS                   ✓       11        8       8.0    0.14ms
IDDFS                 ✓       42        6       6.0    0.48ms
Bidirectional BFS     ✓        4        3       3.0    0.19ms
```

---

## Key Findings

1. **BFS** is optimal — always finds the shortest solution.
2. **DFS** uses the least memory but may find very long paths.
3. **IDDFS** combines BFS optimality with DFS's linear space — ideal when depth is unknown.
4. **Bidirectional BFS** cuts node expansions roughly in half by searching from both ends.
5. **UCS** generalises BFS to handle non-uniform step costs.

---

## References

- Russell & Norvig, *AI: A Modern Approach*, Chapter 3 (Search)
- Nilsson, N.J., *Principles of Artificial Intelligence*
- Korf, R.E. (1985), *Depth-first iterative-deepening*
