"""
Search Core — Node and Problem Abstractions
============================================
All search algorithms operate on these base classes.
Define a new problem by subclassing Problem and implementing:
    - initial_state
    - goal_test(state)
    - actions(state)
    - result(state, action)
    - step_cost(state, action)   [optional, default=1]
"""

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class Node:
    """A node in the search tree."""
    state: Any
    parent: Optional["Node"] = field(default=None, repr=False)
    action: Any = None
    path_cost: float = 0
    depth: int = 0

    def __lt__(self, other):
        return self.path_cost < other.path_cost  # for priority queue

    def expand(self, problem) -> list["Node"]:
        """Generate child nodes for all applicable actions."""
        children = []
        for action in problem.actions(self.state):
            new_state = problem.result(self.state, action)
            if new_state is None:
                continue  # invalid action
            cost = self.path_cost + problem.step_cost(self.state, action)
            child = Node(
                state=new_state,
                parent=self,
                action=action,
                path_cost=cost,
                depth=self.depth + 1
            )
            children.append(child)
        return children

    def solution(self) -> list:
        """Trace actions from root to this node."""
        path = []
        node = self
        while node.parent is not None:
            path.append(node.action)
            node = node.parent
        return list(reversed(path))

    def path_states(self) -> list:
        """Trace states from root to this node."""
        states = []
        node = self
        while node is not None:
            states.append(node.state)
            node = node.parent
        return list(reversed(states))


class Problem:
    """Abstract base class for a search problem."""

    def __init__(self, initial_state, goal_state=None):
        self.initial_state = initial_state
        self.goal_state = goal_state

    def goal_test(self, state) -> bool:
        return state == self.goal_state

    def actions(self, state) -> list:
        raise NotImplementedError

    def result(self, state, action) -> Any:
        raise NotImplementedError

    def step_cost(self, state, action) -> float:
        return 1  # unit cost by default
