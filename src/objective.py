class Objective:
    def __init__(self, name: str, done: bool = False):
        self.name = name
        self.done = done

    def mark_done(self):
        self.done = True

    def mark_undone(self):
        self.done = False

def create_objective(name: str) -> Objective:
    return Objective(name)