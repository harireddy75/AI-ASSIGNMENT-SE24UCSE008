"""
Missionaries and Cannibals Problem
====================================
3 missionaries and 3 cannibals must cross a river in a boat
that holds at most 2 people. Cannibals must never outnumber
missionaries on either bank (or missionaries get eaten).

State: (missionaries_left, cannibals_left, boat_side)
       boat_side = 1 (left bank), 0 (right bank)
Goal:  (0, 0, 0) — everyone on right bank
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from core.problem import Problem


class MissionariesCannibals(Problem):

    MISSIONARIES = 3
    CANNIBALS = 3
    BOAT_CAPACITY = 2

    def __init__(self):
        initial = (self.MISSIONARIES, self.CANNIBALS, 1)
        goal    = (0, 0, 0)
        super().__init__(initial_state=initial, goal_state=goal)

    def _is_valid(self, state) -> bool:
        m, c, _ = state
        # Values must be in range
        if not (0 <= m <= self.MISSIONARIES and 0 <= c <= self.CANNIBALS):
            return False
        # Left bank: missionaries not outnumbered (unless 0)
        if m > 0 and c > m:
            return False
        # Right bank
        rm = self.MISSIONARIES - m
        rc = self.CANNIBALS - c
        if rm > 0 and rc > rm:
            return False
        return True

    def goal_test(self, state) -> bool:
        return state == self.goal_state

    def actions(self, state) -> list:
        """All (m, c) combinations that fit in boat."""
        moves = []
        for m in range(self.BOAT_CAPACITY + 1):
            for c in range(self.BOAT_CAPACITY + 1):
                if 1 <= m + c <= self.BOAT_CAPACITY:
                    moves.append((m, c))
        return moves

    def result(self, state, action) -> tuple:
        m, c, boat = state
        dm, dc = action
        if boat == 1:   # boat going right
            new_state = (m - dm, c - dc, 0)
        else:           # boat going left (return)
            new_state = (m + dm, c + dc, 1)

        if self._is_valid(new_state):
            return new_state
        return None  # signal invalid — expand() will handle None gracefully
