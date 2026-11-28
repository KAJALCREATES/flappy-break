import pygame

from settings import DARK, GREY, PANEL, WHITE


def draw_text(screen, text, font, color, center, shadow=True):
    if shadow:
        shade = font.render(text, True, DARK)
        screen.blit(shade, shade.get_rect(center=(center[0] + 2, center[1] + 2)))
    label = font.render(text, True, color)
    screen.blit(label, label.get_rect(center=center))


def draw_panel(screen, rect, alpha=150, color=PANEL):
    # Plain draw calls ignore alpha, so we draw onto a transparent
    # surface first and blit that.
    panel = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(panel, (*color, alpha), panel.get_rect(), border_radius=16)
    screen.blit(panel, rect.topleft)


class Menu:
    """A vertical list of buttons driven by keyboard or mouse.

    items is a list of (key, label) pairs. handle_event() returns the key
    of the chosen item, so the game never has to compare label text.
    """

    ITEM_SIZE = (300, 46)

    def __init__(self, items, font, center_x, top, spacing=58, disabled=()):
        self.items = items
        self.font = font
        self.center_x = center_x
        self.top = top
        self.spacing = spacing
        self.disabled = set(disabled)   # visible but not selectable yet
        self.selected = 0

    def _rect(self, index):
        rect = pygame.Rect(0, 0, *self.ITEM_SIZE)
        rect.center = (self.center_x, self.top + index * self.spacing)
        return rect

    def _hover(self, pos):
        for index in range(len(self.items)):
            if self._rect(index).collidepoint(pos):
                self.selected = index
                return True
        return False

    def _activate(self):
        key = self.items[self.selected][0]
        return None if key in self.disabled else key

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.items)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.items)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                return self._activate()
        elif event.type == pygame.MOUSEMOTION:
            self._hover(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._hover(event.pos):
                return self._activate()
        return None

    def draw(self, screen):
        for index, (key, label) in enumerate(self.items):
            rect = self._rect(index)
            is_selected = index == self.selected

            fill = WHITE if is_selected else PANEL
            draw_panel(screen, rect, 235 if is_selected else 150, fill)

            if key in self.disabled:
                color = GREY
                label += "  (soon)"
            else:
                color = DARK if is_selected else WHITE

            text = self.font.render(label, True, color)
            screen.blit(text, text.get_rect(center=rect.center))