"""
Benchmark — Compare All Search Algorithms
==========================================
Runs all 6 algorithms on both problems and prints a performance table.
"""

import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))

from algorithms.search import bfs, dfs, dls, iddfs, ucs, bidirectional_bfs
from problems.water_jug import WaterJugProblem
from problems.missionaries_cannibals import MissionariesCannibals


def run_benchmark(problem, problem_name: str):
    algorithms = [
        ("BFS",              lambda p: bfs(p)),
        ("DFS",              lambda p: dfs(p)),
        ("DLS (limit=20)",   lambda p: dls(p, 20)),
        ("IDDFS",            lambda p: iddfs(p)),
        ("UCS",              lambda p: ucs(p)),
        ("Bidirectional BFS",lambda p: bidirectional_bfs(p)),
    ]

    print(f"\n{'═'*80}")
    print(f"  PROBLEM: {problem_name}")
    print(f"{'═'*80}")
    print(f"  {'Algorithm':<22} {'Found':>6} {'Nodes':>8} {'Depth':>7} {'Cost':>8} {'Time(ms)':>10}")
    print(f"  {'-'*72}")

    for name, algo in algorithms:
        t0 = time.perf_counter()
        result = algo(problem)
        elapsed_ms = (time.perf_counter() - t0) * 1000

        found  = "✓" if result["found"] else "✗"
        nodes  = result["nodes_expanded"]
        depth  = result["depth"] if result["depth"] >= 0 else "-"
        cost   = result["path_cost"] if result["found"] else "-"
        print(f"  {name:<22} {found:>6} {nodes:>8} {str(depth):>7} {str(cost):>8} {elapsed_ms:>9.2f}ms")

    print()


def print_solution(result: dict, problem_name: str):
    if not result["found"]:
        print(f"  No solution found for {problem_name}.")
        return
    print(f"\n  ── BFS Solution for {problem_name} ──")
    for i, (state, action) in enumerate(zip(result["path_states"], ["START"] + result["solution"])):
        print(f"  Step {i:>2}: {str(action):<25} → State: {state}")
    print(f"  Total steps: {len(result['solution'])} | Cost: {result['path_cost']}\n")


if __name__ == "__main__":
    print("\n🔍 Uninformed Search — Algorithm Benchmark\n")

    # ── Water Jug (4L, 3L jugs → measure 2L) ──
    wj = WaterJugProblem(jug1_capacity=4, jug2_capacity=3, target=2)
    run_benchmark(wj, "Water Jug Problem (4L, 3L → 2L)")
    wj2 = WaterJugProblem(jug1_capacity=4, jug2_capacity=3, target=2)
    print_solution(bfs(wj2), "Water Jug")

    # ── Missionaries & Cannibals ──
    mc = MissionariesCannibals()
    run_benchmark(mc, "Missionaries & Cannibals (3+3)")
    mc2 = MissionariesCannibals()
    print_solution(bfs(mc2), "Missionaries & Cannibals")
