import math
import random
import sys

import pygame

from ai import AIPilot
from bird import Bird
from leaderboard import Leaderboard
from pipe import Pipe
from player import Player
from sound import Sounds
from settings import (
    BIRD_X, DIRT, DIRT_DARK, FPS, GAME_OVER_LOCKOUT, GAP_MARGIN,
    GAP_SHRINK_PER_POINT, GRASS, GROUND_HEIGHT, GROUND_TILE, GROUND_Y, HEIGHT,
    MAX_GAP_SHIFT, MAX_NAME_LENGTH, P2_COLOR, P2_X_OFFSET, PIPE_GAP,
    PIPE_GAP_MIN, PIPE_SPACING, PIPE_SPEED, PIPE_SPEED_MAX, PIPE_WIDTH,
    SHOW_STATS, SKY_BOTTOM, SKY_TOP, SPEED_PER_POINT, TITLE, WHITE, WIDTH,
)
from ui import Menu, draw_panel, draw_text

P1_KEYS = (pygame.K_SPACE, pygame.K_w)
P2_KEYS = (pygame.K_UP,)
PAUSE_KEYS = (pygame.K_ESCAPE, pygame.K_p)
ENTER_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)
SPAWN_X = WIDTH + 40    # pipes appear just off the right edge
GOLD = (255, 230, 120)

# Screens that share the animated "title" backdrop (no pipes, no score)
SCENE_STATES = ("menu", "mode_select", "ai_difficulty", "controls", "leaderboard")

# Saved in the JSON as the key; shown on the leaderboard as the label
MODE_LABELS = {"single": "Solo", "two_player": "2P", "ai": "vs AI"}

CONTROLS_ROWS = [
    ("Player 1 flap", "Space  or  W"),
    ("Player 2 flap", "Up Arrow"),
    ("Mute sound", "M"),
    ("Pause", "P  or  Esc"),
    ("Menus", "Arrows + Enter / mouse"),
]


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        self.font = pygame.font.Font(None, 34)
        self.small_font = pygame.font.Font(None, 24)
        self.score_font = pygame.font.Font(None, 80)
        self.title_font = pygame.font.Font(None, 72)

        self.background = self._build_background()
        self.ground = self._build_ground()
        self.dim_layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.dim_layer.fill((0, 0, 0, 110))
        self.sounds = Sounds()

        self.menu_bird = Bird(y=200, x=WIDTH // 2)   # decoration for the menus
        self.menu_clock = 0.0

        self.leaderboard = Leaderboard()
        self.last_name = ""      # remembered so repeat players don't retype it
        self.ground_offset = 0.0
        self.mode = "single"
        self.ai_difficulty = "medium"
        self.state = "menu"
        self.menus = self._build_menus()

        self.event_handlers = {
            "menu": self._events_menu,
            "mode_select": self._events_mode_select,
            "ai_difficulty": self._events_ai_difficulty,
            "controls": self._events_info,
            "leaderboard": self._events_info,
            "playing": self._events_playing,
            "paused": self._events_paused,
            "game_over": self._events_game_over,
        }
        self.reset()

    def _build_menus(self):
        cx = WIDTH // 2
        return {
            "menu": Menu(
                [("play", "Play"), ("leaderboard", "Leaderboard"),
                 ("controls", "Controls"), ("quit", "Quit")],
                self.font, cx, 340,
            ),
            "mode_select": Menu(
                [("single", "Single Player"), ("two_player", "2 Players"),
                 ("ai", "vs. AI"), ("back", "Back")],
                self.font, cx, 340,
            ),
            "ai_difficulty": Menu(
                [("easy", "Easy"), ("medium", "Medium"),
                 ("hard", "Hard"), ("back", "Back")],
                self.font, cx, 340,
            ),
            "paused": Menu(
                [("resume", "Resume"), ("restart", "Restart"),
                 ("quit", "Main Menu")],
                self.font, cx, 330,
            ),
            "game_over": Menu(
                [("again", "Play Again"), ("quit", "Main Menu")],
                self.font, cx, 400,
            ),
        }

    # ---------- state changes ----------
    def _make_players(self):
        p1 = Player("P1", Bird(y=HEIGHT // 2), keys=P1_KEYS)
        if self.mode == "single":
            return [p1]
        p2_bird = Bird(y=HEIGHT // 2, x=BIRD_X + P2_X_OFFSET, color=P2_COLOR)
        if self.mode == "ai":
            ai_player = Player("AI", p2_bird, is_ai=True)
            ai_player.pilot = AIPilot(self.ai_difficulty)
            return [p1, ai_player]
        return [p1, Player("P2", p2_bird, keys=P2_KEYS)]

    def reset(self):
        self.players = self._make_players()
        self.pipes = []
        self.last_gap_center = None
        self._apply_difficulty()     # back to starting speed and gap
        self.started = False         # pipes wait for the first flap from anyone
        self.bob_clock = 0.0
        self.play_time = 0.0
        self.game_over_timer = 0.0
        self.entering_name = False
        self.name_text = ""
        self.name_queue = []         # players still waiting to type a name
        self.name_player = None      # the player typing right now

    def _go(self, state):
        self.state = state
        if state in self.menus:
            self.menus[state].selected = 0

    def start_game(self, mode):
        self.mode = mode
        self.reset()
        self.state = "playing"

    def _to_main_menu(self):
        self.reset()
        self._go("menu")

    # ---------- difficulty ----------
    def _apply_difficulty(self):
        # In 2-player mode the best score sets the pace for everyone.
        score = max(player.score for player in self.players)
        self.pipe_speed = min(PIPE_SPEED_MAX, PIPE_SPEED + score * SPEED_PER_POINT)
        self.gap_size = max(PIPE_GAP_MIN, PIPE_GAP - score * GAP_SHRINK_PER_POINT)

    # ---------- building static art ----------
    def _build_background(self):
        surface = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            t = y / HEIGHT
            color = tuple(
                int(top + (bottom - top) * t)
                for top, bottom in zip(SKY_TOP, SKY_BOTTOM)
            )
            pygame.draw.line(surface, color, (0, y), (WIDTH, y))
        return surface.convert()

    def _build_ground(self):
        width = WIDTH + GROUND_TILE
        surface = pygame.Surface((width, GROUND_HEIGHT))
        surface.fill(DIRT)
        pygame.draw.rect(surface, GRASS, (0, 0, width, 16))
        pygame.draw.line(surface, DIRT_DARK, (0, 16), (width, 16), 3)
        for x in range(0, width, GROUND_TILE):
            pygame.draw.line(surface, DIRT_DARK, (x, 20), (x - 12, GROUND_HEIGHT), 3)
        return surface.convert()

    # ---------- pipe generation ----------
    def _next_gap_center(self):
        lowest = GAP_MARGIN + self.gap_size / 2
        highest = GROUND_Y - GAP_MARGIN - self.gap_size / 2
        if self.last_gap_center is not None:
            lowest = max(lowest, self.last_gap_center - MAX_GAP_SHIFT)
            highest = min(highest, self.last_gap_center + MAX_GAP_SHIFT)
        self.last_gap_center = random.uniform(lowest, highest)
        return self.last_gap_center

    def _spawn_pipe_if_needed(self):
        if not self.pipes or self.pipes[-1].x <= SPAWN_X - PIPE_SPACING:
            self.pipes.append(Pipe(SPAWN_X, self._next_gap_center(), self.gap_size))

    # ---------- events (one small handler per screen) ----------
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif (event.type == pygame.KEYDOWN and event.key == pygame.K_m
                  and not self.entering_name):
                self.sounds.toggle()
            else:
                self.event_handlers[self.state](event)

    def _escape_pressed(self, event):
        return event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE

    def _events_menu(self, event):
        if self._escape_pressed(event):
            self.running = False
            return
        choice = self.menus["menu"].handle_event(event)
        if choice == "play":
            self._go("mode_select")
        elif choice == "leaderboard":
            self._go("leaderboard")
        elif choice == "controls":
            self._go("controls")
        elif choice == "quit":
            self.running = False

    def _events_mode_select(self, event):
        if self._escape_pressed(event):
            self._go("menu")
            return
        choice = self.menus["mode_select"].handle_event(event)
        if choice in ("single", "two_player"):
            self.start_game(choice)
        elif choice == "ai":
            self._go("ai_difficulty")
        elif choice == "back":
            self._go("menu")

    def _events_ai_difficulty(self, event):
        if self._escape_pressed(event):
            self._go("mode_select")
            return
        choice = self.menus["ai_difficulty"].handle_event(event)
        if choice in ("easy", "medium", "hard"):
            self.ai_difficulty = choice
            self.start_game("ai")
        elif choice == "back":
            self._go("mode_select")

    def _events_info(self, event):
        went_back_key = event.type == pygame.KEYDOWN and event.key in (
            pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_BACKSPACE,
        )
        clicked = event.type == pygame.MOUSEBUTTONDOWN
        if went_back_key or clicked:
            self._go("menu")

    def _events_playing(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in PAUSE_KEYS:
            self._go("paused")
            return
        # Each player has their own keys, so two people can flap on the same frame
        for player in self.players:
            if event.key in player.keys:
                if player.alive:
                    self.sounds.play("flap")
                player.started = True
                self.started = True
                player.bird.flap()

    def _events_paused(self, event):
        if event.type == pygame.KEYDOWN and event.key in PAUSE_KEYS:
            self.state = "playing"
            return
        choice = self.menus["paused"].handle_event(event)
        if choice == "resume":
            self.state = "playing"
        elif choice == "restart":
            self.start_game(self.mode)
        elif choice == "quit":
            self._to_main_menu()

    def _events_game_over(self, event):
        if self.game_over_timer > 0:
            return      # ignore the mashed flap keys right after dying
        if self.entering_name:
            self._events_name_entry(event)
            return
        if self._escape_pressed(event):
            self._to_main_menu()
            return
        choice = self.menus["game_over"].handle_event(event)
        if choice == "again":
            self.start_game(self.mode)
        elif choice == "quit":
            self._to_main_menu()

    def _events_name_entry(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in ENTER_KEYS:
            self._save_score()
        elif event.key == pygame.K_ESCAPE:
            self._next_name_entry()         # skip this player's score only
        elif event.key == pygame.K_BACKSPACE:
            self.name_text = self.name_text[:-1]
        elif (event.unicode and event.unicode.isprintable()
              and len(self.name_text) < MAX_NAME_LENGTH):
            self.name_text += event.unicode

    def _save_score(self):
        name = self.name_text.strip() or "Player"
        self.last_name = name
        self.leaderboard.add(name, self.name_player.score, self.mode)
        self._next_name_entry()

    def _next_name_entry(self):
        # Players who made the top 10 type their names one after another.
        if self.name_queue:
            self.name_player = self.name_queue.pop(0)
            self.entering_name = True
            self.name_text = "" if self.mode == "two_player" else self.last_name
        else:
            self.name_player = None
            self.entering_name = False

    # ---------- update ----------
    def update(self, dt):
        if self.state == "playing":
            self._update_playing(dt)
        elif self.state == "game_over":
            self._update_game_over(dt)
        elif self.state in SCENE_STATES:
            self._update_scene(dt)

    def _update_scene(self, dt):
        self._scroll_ground(dt)
        self.menu_clock += dt
        self.menu_bird.y = 200 + math.sin(self.menu_clock * 3) * 10

    def _update_playing(self, dt):
        self.bob_clock += dt
        self._scroll_ground(dt)
        for player in self.players:
            self._update_player(player, dt)
        if self.started:
            self.play_time += dt
            self._update_pipes(dt)
            self._check_collisions()

    def _update_player(self, player, dt):
        bird = player.bird
        if not bird.alive:
            self._fall_dead_bird(bird, dt)
            return

        if player.is_ai and self.started:
            player.started = True       # the AI takes off as soon as the human does
            if player.pilot.wants_flap(bird, self.pipes, dt):
                bird.flap()

        if player.started:
            bird.update(dt)
        else:
            # Gentle bob until this player's first flap
            bird.y = bird.start_y + math.sin(self.bob_clock * 4) * 8

    def _fall_dead_bird(self, bird, dt):
        # The bird keeps falling until it lands. Looks better than freezing mid-air.
        if bird.rect.bottom < GROUND_Y:
            bird.update(dt)
        else:
            bird.y = GROUND_Y - bird.rect.height / 2

    def _update_game_over(self, dt):
        self.game_over_timer = max(0.0, self.game_over_timer - dt)
        for player in self.players:
            self._fall_dead_bird(player.bird, dt)

    def _scroll_ground(self, dt):
        self.ground_offset = (self.ground_offset + self.pipe_speed * dt) % GROUND_TILE

    def _update_pipes(self, dt):
        self._spawn_pipe_if_needed()
        for pipe in self.pipes:
            pipe.update(dt, self.pipe_speed)
            for player in self.players:
                if (player.alive and player not in pipe.scored_by
                        and pipe.x + PIPE_WIDTH < player.bird.x):
                    pipe.scored_by.add(player)
                    player.score += 1
                    if not player.is_ai:
                        self.sounds.play("score")
                    self._apply_difficulty()
        self.pipes = [pipe for pipe in self.pipes if not pipe.is_offscreen()]

    def _check_collisions(self):
        for player in self.players:
            bird = player.bird
            if not bird.alive:
                continue
            hitbox = bird.rect
            if hitbox.top < 0:
                bird.y = hitbox.height / 2
                bird.velocity = 0
                hitbox = bird.rect

            hit_ground = hitbox.bottom >= GROUND_Y
            hit_pipe = any(pipe.collides_with(hitbox) for pipe in self.pipes)
            if hit_ground or hit_pipe:
                bird.alive = False
                player.survived = self.play_time
                self.sounds.play("hit")

        # The round only ends when every bird is out
        if not any(player.alive for player in self.players):
            self._end_round()

    def _end_round(self):
        self.game_over_timer = GAME_OVER_LOCKOUT
        self.name_queue = [
            player for player in self.players
            if not player.is_ai and self.leaderboard.qualifies(player.score)
        ]
        self._next_name_entry()
        self._go("game_over")

    def _winner_text(self):
        first, second = self.players
        if first.score != second.score:
            winner = max(self.players, key=lambda player: player.score)
        elif first.survived != second.survived:
            winner = max(self.players, key=lambda player: player.survived)
        else:
            return "Draw!"
        return f"{winner.label} wins!"

    # ---------- drawing ----------
    def draw(self):
        self._draw_world()

        if self.state in SCENE_STATES:
            self._draw_scene_screen()
        else:
            if self.state in ("paused", "game_over"):
                self.screen.blit(self.dim_layer, (0, 0))
            self._draw_scores()

            if self.state == "playing" and not self.started:
                draw_text(self.screen, self._start_prompt(), self.font,
                          WHITE, (WIDTH // 2, HEIGHT // 2 + 90))
            elif self.state == "paused":
                self._draw_pause()
            elif self.state == "game_over":
                self._draw_game_over()

        fps_text = self.small_font.render(f"FPS: {self.clock.get_fps():.0f}", True, WHITE)
        self.screen.blit(fps_text, (10, 10))
        if SHOW_STATS:
            stats = f"speed {self.pipe_speed:.0f}  gap {self.gap_size:.0f}"
            self.screen.blit(self.small_font.render(stats, True, WHITE), (10, 32))
        if self.sounds.muted:
            self.screen.blit(self.small_font.render("Muted", True, WHITE), (WIDTH - 70, 10))

        pygame.display.flip()

    def _start_prompt(self):
        if self.mode == "two_player":
            return "P1: Space / W     P2: Up Arrow"
        return "Press Space / W to start"

    def _draw_scores(self):
        if len(self.players) == 1:
            draw_text(self.screen, str(self.players[0].score), self.score_font,
                      WHITE, (WIDTH // 2, 70))
            return
        for player, x in zip(self.players, (WIDTH // 4, WIDTH * 3 // 4)):
            label = player.label if player.alive else f"{player.label} (out)"
            draw_text(self.screen, label, self.small_font, player.bird.color, (x, 38))
            draw_text(self.screen, str(player.score), self.score_font, WHITE, (x, 82))

    def _draw_world(self):
        self.screen.blit(self.background, (0, 0))
        for pipe in self.pipes:
            pipe.draw(self.screen)
        self.screen.blit(self.ground, (-self.ground_offset, GROUND_Y))
        if self.state in SCENE_STATES:
            self.menu_bird.draw(self.screen)
        else:
            for player in self.players:
                player.bird.draw(self.screen)

    def _draw_scene_screen(self):
        if self.state in ("menu", "mode_select", "ai_difficulty"):
            draw_text(self.screen, TITLE, self.title_font, WHITE, (WIDTH // 2, 120))
            subtitles = {
                "menu": "A quick break between classes",
                "mode_select": "Choose a mode",
                "ai_difficulty": "Choose AI difficulty",
            }
            draw_text(self.screen, subtitles[self.state], self.font,
                      WHITE, (WIDTH // 2, 275))
            self.menus[self.state].draw(self.screen)
        elif self.state == "controls":
            self._draw_controls()
        else:
            self._draw_leaderboard()

    def _draw_controls(self):
        draw_text(self.screen, "Controls", self.title_font, WHITE, (WIDTH // 2, 110))
        draw_panel(self.screen, pygame.Rect(30, 190, WIDTH - 60, 290))
        for row, (action, keys) in enumerate(CONTROLS_ROWS):
            y = 235 + row * 50
            left = self.font.render(action, True, WHITE)
            right = self.small_font.render(keys, True, GOLD)
            self.screen.blit(left, left.get_rect(midleft=(55, y)))
            self.screen.blit(right, right.get_rect(midright=(WIDTH - 55, y)))
        draw_text(self.screen, "Fly through the gaps. Don't touch the pipes!",
                  self.small_font, WHITE, (WIDTH // 2, 530))
        draw_text(self.screen, "Press Esc to go back", self.small_font,
                  WHITE, (WIDTH // 2, GROUND_Y - 25))

    def _draw_leaderboard(self):
        draw_text(self.screen, "Leaderboard", self.title_font, WHITE, (WIDTH // 2, 100))
        draw_panel(self.screen, pygame.Rect(30, 160, WIDTH - 60, 400))

        entries = self.leaderboard.entries
        if not entries:
            draw_text(self.screen, "No scores yet", self.font, WHITE, (WIDTH // 2, 340))
            draw_text(self.screen, "Play a round to set one!", self.small_font,
                      WHITE, (WIDTH // 2, 375))

        for rank, entry in enumerate(entries, start=1):
            y = 195 + (rank - 1) * 37
            color = GOLD if rank == 1 else WHITE
            rank_text = self.small_font.render(f"{rank}.", True, color)
            name_text = self.font.render(entry["name"], True, color)
            mode_label = MODE_LABELS.get(entry["mode"], entry["mode"])
            mode_text = self.small_font.render(mode_label, True, color)
            score_text = self.font.render(str(entry["score"]), True, color)
            self.screen.blit(rank_text, rank_text.get_rect(midleft=(50, y)))
            self.screen.blit(name_text, name_text.get_rect(midleft=(90, y)))
            self.screen.blit(mode_text, mode_text.get_rect(midleft=(300, y)))
            self.screen.blit(score_text, score_text.get_rect(midright=(WIDTH - 50, y)))

        draw_text(self.screen, "Press Esc to go back", self.small_font,
                  WHITE, (WIDTH // 2, GROUND_Y - 25))

    def _draw_pause(self):
        draw_text(self.screen, "Paused", self.title_font, WHITE, (WIDTH // 2, 230))
        self.menus["paused"].draw(self.screen)

    def _draw_game_over(self):
        draw_text(self.screen, "Game Over", self.title_font, WHITE, (WIDTH // 2, 215))
        if len(self.players) == 1:
            draw_text(self.screen, f"Score: {self.players[0].score}", self.font,
                      WHITE, (WIDTH // 2, 270))
            draw_text(self.screen, f"Best: {self.leaderboard.best_score}",
                      self.small_font, GOLD, (WIDTH // 2, 305))
        else:
            draw_text(self.screen, self._winner_text(), self.font,
                      GOLD, (WIDTH // 2, 270))
            scores = "     ".join(f"{p.label}: {p.score}" for p in self.players)
            draw_text(self.screen, scores, self.small_font, WHITE, (WIDTH // 2, 305))

        if self.entering_name:
            self._draw_name_entry()
        else:
            self.menus["game_over"].draw(self.screen)

    def _draw_name_entry(self):
        prefix = f"{self.name_player.label}: " if len(self.players) > 1 else ""
        draw_text(self.screen, f"{prefix}Top 10 score! Enter your name",
                  self.small_font, WHITE, (WIDTH // 2, 355))

        box = pygame.Rect(0, 0, 300, 46)
        box.center = (WIDTH // 2, 400)
        draw_panel(self.screen, box, 235, WHITE)

        cursor = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""
        text = self.font.render(self.name_text + cursor, True, (30, 40, 55))
        self.screen.blit(text, text.get_rect(midleft=(box.x + 14, box.centery)))

        draw_text(self.screen, "Enter to save   |   Esc to skip", self.small_font,
                  WHITE, (WIDTH // 2, 450))

    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, 0.05)
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
        sys.exit()