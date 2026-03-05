"""
Water Jug Problem
=================
Given two jugs of capacity X and Y litres (no markings),
find the sequence of steps to measure exactly Z litres in one jug.

State: (jug1_current, jug2_current)
Goal:  jug1 == target OR jug2 == target
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from core.problem import Problem


class WaterJugProblem(Problem):
    """
    jug1_capacity: int  — capacity of jug 1
    jug2_capacity: int  — capacity of jug 2
    target: int         — desired amount
    """

    def __init__(self, jug1_capacity: int, jug2_capacity: int, target: int):
        self.cap1 = jug1_capacity
        self.cap2 = jug2_capacity
        self.target = target
        super().__init__(initial_state=(0, 0))

    def goal_test(self, state) -> bool:
        return state[0] == self.target or state[1] == self.target

    def actions(self, state) -> list:
        j1, j2 = state
        acts = []
        if j1 < self.cap1:           acts.append("Fill Jug1")
        if j2 < self.cap2:           acts.append("Fill Jug2")
        if j1 > 0:                   acts.append("Empty Jug1")
        if j2 > 0:                   acts.append("Empty Jug2")
        if j1 > 0 and j2 < self.cap2: acts.append("Pour Jug1->Jug2")
        if j2 > 0 and j1 < self.cap1: acts.append("Pour Jug2->Jug1")
        return acts

    def result(self, state, action) -> tuple:
        j1, j2 = state
        if action == "Fill Jug1":
            return (self.cap1, j2)
        elif action == "Fill Jug2":
            return (j1, self.cap2)
        elif action == "Empty Jug1":
            return (0, j2)
        elif action == "Empty Jug2":
            return (j1, 0)
        elif action == "Pour Jug1->Jug2":
            pour = min(j1, self.cap2 - j2)
            return (j1 - pour, j2 + pour)
        elif action == "Pour Jug2->Jug1":
            pour = min(j2, self.cap1 - j1)
            return (j1 + pour, j2 - pour)
        return state
