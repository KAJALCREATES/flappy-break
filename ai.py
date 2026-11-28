import random

from settings import AI_DIFFICULTIES, CAP_EXTRA, HEIGHT, PIPE_WIDTH


class AIPilot:
    """Decides when the AI bird should flap. It never touches the bird directly."""

    def __init__(self, difficulty="medium"):
        settings = AI_DIFFICULTIES[difficulty]
        self.aim_offset = settings["aim_offset"]
        self.jitter = settings["jitter"]
        self.think_time = settings["think_time"]
        self.timer = 0.0
        self.current_pipe = None
        self.offset = self.aim_offset

    def _next_pipe(self, bird, pipes):
        # First pipe whose right edge is still ahead of the bird's back
        for pipe in pipes:
            if pipe.x + PIPE_WIDTH + CAP_EXTRA > bird.rect.left:
                return pipe
        return None

    def wants_flap(self, bird, pipes, dt):
        # Reacting only every few hundredths of a second makes it feel less robotic
        self.timer -= dt
        if self.timer > 0:
            return False
        self.timer = self.think_time

        pipe = self._next_pipe(bird, pipes)
        if pipe is None:
            target = HEIGHT // 2
        else:
            if pipe is not self.current_pipe:
                # New pipe: pick this pipe's own small "mistake"
                self.current_pipe = pipe
                self.offset = self.aim_offset + random.uniform(-self.jitter, self.jitter)
            # Aim a bit BELOW the centre: a flap lifts the bird, so it
            # rises into the middle of the gap instead of hitting the top lip.
            target = pipe.gap_center + self.offset

        # Flap when below the target line and not already moving up
        return bird.y > target and bird.velocity >= 0