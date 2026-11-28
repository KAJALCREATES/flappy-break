from ai import AIPilot


class Player:
    """Everything that belongs to one bird: its score, keys and survival time."""

    def __init__(self, label, bird, keys=(), is_ai=False):
        self.label = label
        self.bird = bird
        self.keys = keys
        self.is_ai = is_ai
        self.pilot = AIPilot() if is_ai else None
        self.score = 0
        self.started = False
        self.survived = 0.0

    @property
    def alive(self):
        return self.bird.alive