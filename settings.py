"""Tunable values live here so we never have to hunt for magic numbers later."""

# Window
WIDTH = 480
HEIGHT = 720
FPS = 60
TITLE = "Flappy Break"

# Sky gradient (top -> bottom)
SKY_TOP = (86, 182, 235)
SKY_BOTTOM = (205, 238, 250)

# UI colors
WHITE = (255, 255, 255)
DARK = (30, 40, 55)

# Bird physics (pixels and seconds, so speed doesn't depend on frame rate)
GRAVITY = 1400          # px/s^2, pulls the bird down
FLAP_VELOCITY = -430    # px/s, negative = up (pygame's y axis points down)
MAX_FALL_SPEED = 700    # terminal velocity, keeps long falls controllable

# Bird look and placement
BIRD_X = 120
BIRD_YELLOW = (255, 205, 60)
BIRD_SIZE = (44, 34)
MAX_TILT_UP = 30        # degrees
MAX_TILT_DOWN = -70
TILT_SMOOTHING = 10     # higher = snappier rotation

# Ground
GROUND_HEIGHT = 80
GROUND_Y = HEIGHT - GROUND_HEIGHT
GROUND_TILE = 24        # width of one repeating stripe, used for scrolling
GRASS = (110, 200, 70)
DIRT = (222, 190, 120)
DIRT_DARK = (190, 158, 92)

# Pipes
PIPE_WIDTH = 70
PIPE_GAP = 170          # vertical opening the bird flies through
PIPE_SPEED = 170        # px/s, how fast pipes scroll left
PIPE_SPACING = 260      # horizontal distance between neighbouring pipes
CAP_HEIGHT = 26         # the wider "lip" on the end of each pipe
CAP_EXTRA = 4           # how far the lip sticks out on each side
PIPE_GREEN = (96, 190, 60)
PIPE_LIGHT = (140, 220, 95)
PIPE_DARK = (50, 110, 35)

# Gap placement rules (see _next_gap_center in game.py)
GAP_MARGIN = 70         # gap never gets closer than this to the sky or ground
MAX_GAP_SHIFT = 150     # max vertical jump between two neighbouring gaps

# Flip to True to see collision boxes while tuning
DEBUG_HITBOX = False
# Menus and overlays
GREY = (140, 150, 160)        # disabled menu items
PANEL = (20, 30, 45)          # translucent panels behind text
GAME_OVER_LOCKOUT = 0.7       # seconds menu input is ignored after dying
# Difficulty: speed rises and the gap shrinks a little with every point,
# then both stop at a limit so the game never becomes impossible.
PIPE_SPEED_MAX = 270          # px/s, reached around score 25
SPEED_PER_POINT = 4
PIPE_GAP_MIN = 130            # px, tightest gap allowed
GAP_SHRINK_PER_POINT = 1.5

# Leaderboard
MAX_NAME_LENGTH = 12

# Flip to True to see the current speed and gap while testing difficulty
SHOW_STATS = False
# 2-player
P2_COLOR = (110, 185, 255)   # blue bird
P2_X_OFFSET = -50            # P2 sits a little left of P1 so the birds don't overlap
# AI opponent: tune these if it's too good or too clumsy
AI_AIM_OFFSET = 25      # px below the gap's centre the AI aims for
AI_JITTER = 12          # random +/- px per pipe; higher = more mistakes
AI_THINK_TIME = 0.04    # seconds between decisions; higher = slower reactions

# Sound
SOUND_ENABLED = True
SOUND_VOLUME = 0.6
# AI difficulty presets (Medium = the original AI tuning above)
AI_DIFFICULTIES = {
    "easy":   {"aim_offset": AI_AIM_OFFSET, "jitter": 32, "think_time": 0.09},
    "medium": {"aim_offset": AI_AIM_OFFSET, "jitter": AI_JITTER, "think_time": AI_THINK_TIME},
    "hard":   {"aim_offset": AI_AIM_OFFSET, "jitter": 4, "think_time": 0.02},
}