import pygame

from settings import (
    CAP_EXTRA, CAP_HEIGHT, DEBUG_HITBOX, GROUND_Y, PIPE_DARK, PIPE_GREEN,
    PIPE_LIGHT, PIPE_WIDTH,
)


class Pipe:
    """One top + bottom pipe pair with a gap between them."""

    def __init__(self, x, gap_center, gap_size):
        self.x = float(x)
        self.gap_center = gap_center
        self.gap_size = gap_size
        self.scored_by = set()  # which players already got a point from this pipe

    @property
    def gap_top(self):
        return self.gap_center - self.gap_size / 2

    @property
    def gap_bottom(self):
        return self.gap_center + self.gap_size / 2

    def update(self, dt, speed):
        self.x -= speed * dt

    def is_offscreen(self):
        return self.x + PIPE_WIDTH + CAP_EXTRA < 0

    def hitboxes(self):
        # The caps are part of the hitbox too. If the lip is visible,
        # touching it has to count, otherwise collisions look broken.
        x = round(self.x)
        top = round(self.gap_top)
        bottom = round(self.gap_bottom)
        cap_width = PIPE_WIDTH + CAP_EXTRA * 2

        top_body = pygame.Rect(x, 0, PIPE_WIDTH, top - CAP_HEIGHT)
        top_cap = pygame.Rect(x - CAP_EXTRA, top - CAP_HEIGHT, cap_width, CAP_HEIGHT)
        bottom_cap = pygame.Rect(x - CAP_EXTRA, bottom, cap_width, CAP_HEIGHT)
        bottom_body = pygame.Rect(
            x, bottom + CAP_HEIGHT, PIPE_WIDTH, GROUND_Y - bottom - CAP_HEIGHT
        )
        return top_body, top_cap, bottom_cap, bottom_body

    def collides_with(self, rect):
        return any(rect.colliderect(box) for box in self.hitboxes())

    def draw(self, screen):
        for box in self.hitboxes():
            pygame.draw.rect(screen, PIPE_GREEN, box)
            # Light stripe on the left edge fakes a cylinder highlight
            shine = pygame.Rect(box.x + 6, box.y, 8, box.height)
            pygame.draw.rect(screen, PIPE_LIGHT, shine)
            pygame.draw.rect(screen, PIPE_DARK, box, 3)

            if DEBUG_HITBOX:
                pygame.draw.rect(screen, (255, 0, 0), box, 1)