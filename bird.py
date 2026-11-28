import pygame

from settings import (
    BIRD_SIZE, BIRD_X, BIRD_YELLOW, DEBUG_HITBOX, FLAP_VELOCITY, GRAVITY,
    MAX_FALL_SPEED, MAX_TILT_DOWN, MAX_TILT_UP, TILT_SMOOTHING,
)


class Bird:
    def __init__(self, y, x=BIRD_X, color=BIRD_YELLOW):
        self.x = x
        self.start_y = y
        self.color = color

        # Build the three wing positions once. Redrawing shapes every frame
        # is wasteful, and we only need to rotate the finished image.
        self.frames = [self._make_frame(wing_shift) for wing_shift in (-7, 0, 7)]
        self.reset()

    def reset(self):
        self.y = self.start_y
        self.velocity = 0.0
        self.angle = 0.0
        self.alive = True
        self.flap_time_left = 0.0   # wings animate for a moment after a flap
        self.anim_clock = 0.0

    def flap(self):
        if self.alive:
            self.velocity = FLAP_VELOCITY
            self.flap_time_left = 0.35

    def update(self, dt):
        self.velocity = min(self.velocity + GRAVITY * dt, MAX_FALL_SPEED)
        self.y += self.velocity * dt

        # Nose follows the velocity, but eases toward it so the tilt
        # doesn't snap from frame to frame.
        target = -self.velocity * 0.1
        target = max(MAX_TILT_DOWN, min(MAX_TILT_UP, target))
        self.angle += (target - self.angle) * min(1.0, TILT_SMOOTHING * dt)

        if self.flap_time_left > 0:
            self.flap_time_left -= dt
            self.anim_clock += dt

    @property
    def rect(self):
        # Hitbox is smaller than the drawn sprite. Dying to a pipe you
        # visibly missed feels unfair, so we forgive the beak and wing tips.
        width, height = BIRD_SIZE
        box = pygame.Rect(0, 0, width - 12, height - 10)
        box.center = (self.x, round(self.y))
        return box

    def _make_frame(self, wing_shift):
        width, height = BIRD_SIZE
        surface = pygame.Surface((width, height), pygame.SRCALPHA)

        darker = tuple(max(0, c - 45) for c in self.color)

        # Body and belly
        pygame.draw.ellipse(surface, self.color, (2, 4, width - 10, height - 8))
        pygame.draw.ellipse(surface, (255, 240, 200), (8, 17, width - 24, 11))

        # Beak
        pygame.draw.polygon(
            surface, (240, 120, 50),
            [(width - 10, 15), (width, 19), (width - 10, 23)],
        )

        # Eye
        pygame.draw.circle(surface, (255, 255, 255), (width - 17, 13), 6)
        pygame.draw.circle(surface, (20, 20, 20), (width - 15, 13), 3)

        # Wing: only this part moves between frames
        pygame.draw.ellipse(surface, darker, (5, 15 + wing_shift // 2, 18, 11))
        return surface

    def _current_frame(self):
        if self.flap_time_left > 0:
            # Cycle up -> mid -> down -> mid while flapping
            sequence = (0, 1, 2, 1)
            return self.frames[sequence[int(self.anim_clock * 16) % 4]]
        return self.frames[1]   # wings relaxed while gliding or falling

    def draw(self, screen):
        rotated = pygame.transform.rotate(self._current_frame(), self.angle)
        screen.blit(rotated, rotated.get_rect(center=(self.x, round(self.y))))

        if DEBUG_HITBOX:
            pygame.draw.rect(screen, (255, 0, 0), self.rect, 1)