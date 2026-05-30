from beet import Context
from typing import Callable


class BinaryTree:

    iterable = lambda a: a
    objective = ""
    score_holder = ""

    def __init__(self, objective: str, score_holder: str, iterable: Callable[[str], str] = lambda a: a):
        self.objective = objective
        self.score_holder = score_holder
        self.iterable = iterable

    def on(self, value: int, command: str):
        """Run a score check binary tree"""
        return "say hi"


def beet_default(ctx: Context):
    yield
