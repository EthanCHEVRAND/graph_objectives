from __future__ import annotations
from objective import Objective, create_objective

class Node:
    def __init__(self, obj: Objective):
        self.objective = obj
        self.children = []

    def add_child(self, child_node: Node):
        self.children.append(child_node)

    def remove_child(self, child_node: Node):
        self.children.remove(child_node)

    def is_leaf(self) -> bool:
        return len(self.children) == 0

def create_node(name: str) -> Node:
    obj = create_objective(name)
    return Node(obj)