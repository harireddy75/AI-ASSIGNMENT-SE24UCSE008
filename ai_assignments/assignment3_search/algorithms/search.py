"""
Uninformed Search Algorithms
=============================
Implements: BFS, DFS, DLS, IDDFS, UCS, Bidirectional BFS

All return a dict:
    {
        "solution": [actions] or None,
        "nodes_expanded": int,
        "max_frontier_size": int,
        "depth": int,
        "path_cost": float,
        "algorithm": str
    }
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from collections import deque
import heapq
from core.problem import Node, Problem


def _result(algorithm, solution_node, nodes_expanded, max_frontier):
    if solution_node:
        return {
            "algorithm": algorithm,
            "solution": solution_node.solution(),
            "path_states": solution_node.path_states(),
            "nodes_expanded": nodes_expanded,
            "max_frontier_size": max_frontier,
            "depth": solution_node.depth,
            "path_cost": solution_node.path_cost,
            "found": True
        }
    return {
        "algorithm": algorithm, "solution": None, "path_states": [],
        "nodes_expanded": nodes_expanded, "max_frontier_size": max_frontier,
        "depth": -1, "path_cost": float("inf"), "found": False
    }


# ── BFS ──────────────────────────────────────────────────────────────────────

def bfs(problem: Problem) -> dict:
    """Breadth-First Search — complete, optimal for unit costs."""
    root = Node(problem.initial_state)
    if problem.goal_test(root.state):
        return _result("BFS", root, 0, 1)

    frontier = deque([root])
    explored = set()
    nodes_expanded = 0
    max_frontier = 1

    while frontier:
        node = frontier.popleft()
        explored.add(node.state)
        nodes_expanded += 1

        for child in node.expand(problem):
            if child.state not in explored and child.state not in {n.state for n in frontier}:
                if problem.goal_test(child.state):
                    return _result("BFS", child, nodes_expanded, max_frontier)
                frontier.append(child)
        max_frontier = max(max_frontier, len(frontier))

    return _result("BFS", None, nodes_expanded, max_frontier)


# ── DFS ──────────────────────────────────────────────────────────────────────

def dfs(problem: Problem, max_depth: int = 100) -> dict:
    """Depth-First Search — not complete (cycles), not optimal."""
    root = Node(problem.initial_state)
    frontier = [root]
    explored = set()
    nodes_expanded = 0
    max_frontier = 1

    while frontier:
        node = frontier.pop()
        if problem.goal_test(node.state):
            return _result("DFS", node, nodes_expanded, max_frontier)

        if node.state not in explored and node.depth < max_depth:
            explored.add(node.state)
            nodes_expanded += 1
            for child in reversed(node.expand(problem)):
                if child.state not in explored:
                    frontier.append(child)
        max_frontier = max(max_frontier, len(frontier))

    return _result("DFS", None, nodes_expanded, max_frontier)


# ── DLS ──────────────────────────────────────────────────────────────────────

def dls(problem: Problem, limit: int) -> dict:
    """Depth-Limited Search — DFS with a depth ceiling."""
    nodes_expanded = 0
    max_frontier = 1

    def recursive_dls(node, limit):
        nonlocal nodes_expanded, max_frontier
        if problem.goal_test(node.state):
            return node
        if limit == 0:
            return "cutoff"
        cutoff_occurred = False
        nodes_expanded += 1
        for child in node.expand(problem):
            result = recursive_dls(child, limit - 1)
            if result == "cutoff":
                cutoff_occurred = True
            elif result is not None:
                return result
        return "cutoff" if cutoff_occurred else None

    result = recursive_dls(Node(problem.initial_state), limit)
    found = result not in (None, "cutoff")
    return _result("DLS", result if found else None, nodes_expanded, max_frontier)


# ── IDDFS ─────────────────────────────────────────────────────────────────────

def iddfs(problem: Problem, max_limit: int = 200) -> dict:
    """Iterative Deepening DFS — complete + optimal, linear space."""
    total_nodes = 0
    for depth in range(max_limit):
        result = dls(problem, depth)
        total_nodes += result["nodes_expanded"]
        if result["found"]:
            result["algorithm"] = "IDDFS"
            result["nodes_expanded"] = total_nodes
            return result
    return _result("IDDFS", None, total_nodes, 0)


# ── UCS ──────────────────────────────────────────────────────────────────────

def ucs(problem: Problem) -> dict:
    """Uniform Cost Search — optimal for non-uniform step costs."""
    root = Node(problem.initial_state)
    frontier = [(0, root)]
    explored = {}
    nodes_expanded = 0
    max_frontier = 1

    while frontier:
        cost, node = heapq.heappop(frontier)
        if problem.goal_test(node.state):
            return _result("UCS", node, nodes_expanded, max_frontier)
        if node.state in explored:
            continue
        explored[node.state] = cost
        nodes_expanded += 1
        for child in node.expand(problem):
            if child.state not in explored:
                heapq.heappush(frontier, (child.path_cost, child))
        max_frontier = max(max_frontier, len(frontier))

    return _result("UCS", None, nodes_expanded, max_frontier)


# ── Bidirectional BFS ─────────────────────────────────────────────────────────

def bidirectional_bfs(problem: Problem) -> dict:
    """
    Bidirectional BFS — searches from both start and goal simultaneously.
    Requires goal_state to be defined on the problem.
    """
    if problem.goal_state is None:
        return _result("Bidirectional BFS", None, 0, 0)

    forward_frontier  = {problem.initial_state: Node(problem.initial_state)}
    backward_frontier = {problem.goal_state:    Node(problem.goal_state)}
    forward_explored  = {}
    backward_explored = {}
    nodes_expanded = 0
    max_frontier = 2

    def expand_level(frontier, explored, problem_fwd=True):
        nonlocal nodes_expanded, max_frontier
        next_frontier = {}
        for state, node in frontier.items():
            explored[state] = node
            nodes_expanded += 1
            for child in node.expand(problem):
                if child.state not in explored and child.state not in next_frontier:
                    next_frontier[child.state] = child
        max_frontier = max(max_frontier, len(next_frontier))
        return next_frontier

    while forward_frontier or backward_frontier:
        forward_frontier = expand_level(forward_frontier, forward_explored)
        intersection = set(forward_frontier) & set(backward_explored)
        intersection |= set(forward_explored) & set(backward_frontier)
        if intersection:
            mid = next(iter(intersection))
            f_node = forward_frontier.get(mid) or forward_explored.get(mid)
            return _result("Bidirectional BFS", f_node, nodes_expanded, max_frontier)

        backward_frontier = expand_level(backward_frontier, backward_explored)
        intersection = set(forward_frontier) & set(backward_explored)
        if intersection:
            mid = next(iter(intersection))
            f_node = forward_frontier.get(mid) or forward_explored.get(mid)
            return _result("Bidirectional BFS", f_node, nodes_expanded, max_frontier)

    return _result("Bidirectional BFS", None, nodes_expanded, max_frontier)
