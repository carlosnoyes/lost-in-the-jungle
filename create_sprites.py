"""
Sprite Generator for Lost in the Jungle
Generates all pixel art sprites for the game.
Run this script once to create all assets.
"""

import pygame
import os
import math

# Initialize pygame for surface creation
pygame.init()

# Ensure asset directories exist
os.makedirs("assets/sprites", exist_ok=True)
os.makedirs("assets/tiles", exist_ok=True)

# Color palettes - Vietnam jungle theme
COLORS = {
    # Player colors
    'skin': (210, 170, 130),
    'skin_shadow': (180, 140, 100),
    'uniform': (80, 90, 60),  # Olive drab
    'uniform_dark': (60, 70, 45),
    'uniform_light': (100, 110, 75),
    'boots': (50, 40, 30),
    'helmet': (70, 80, 55),
    'helmet_band': (90, 75, 60),
    'gear': (60, 55, 45),
    'knife': (180, 180, 190),
    'knife_handle': (60, 40, 30),

    # Environment
    'grass': (60, 110, 50),
    'grass_dark': (45, 85, 40),
    'grass_light': (80, 130, 65),
    'dirt': (90, 70, 50),
    'dirt_dark': (70, 55, 40),
    'dirt_light': (110, 90, 65),
    'mud': (75, 60, 45),
    'mud_dark': (55, 45, 35),
    'quicksand': (120, 110, 80),
    'quicksand_dark': (100, 90, 65),
    'wood': (100, 75, 50),
    'wood_dark': (75, 55, 40),
    'wood_light': (130, 100, 70),
    'vine': (70, 100, 55),
    'vine_dark': (50, 80, 40),
    'leaf': (55, 100, 45),
    'leaf_light': (75, 125, 60),
    'spike': (60, 50, 45),
    'spike_tip': (90, 80, 75),

    # Hazards
    'poison_green': (100, 180, 70),
    'poison_dark': (60, 120, 40),
    'poison_glow': (140, 220, 100),
    'coconut': (100, 75, 50),
    'coconut_dark': (75, 55, 40),
    'rope': (140, 120, 90),
    'log': (90, 70, 50),
    'log_dark': (65, 50, 40),

    # Enemies
    'snake_body': (90, 120, 60),
    'snake_dark': (65, 90, 45),
    'snake_belly': (130, 150, 100),
    'snake_eye': (180, 40, 40),
    'boar_body': (100, 80, 65),
    'boar_dark': (75, 60, 50),
    'boar_snout': (130, 100, 85),
    'boar_tusk': (230, 220, 200),
    'insect': (50, 45, 35),
    'insect_wing': (80, 75, 65),

    # Soldier enemy
    'soldier_uniform': (60, 75, 55),
    'soldier_dark': (45, 55, 40),
    'soldier_skin': (180, 150, 110),
    'soldier_hat': (55, 65, 45),
    'rifle': (70, 60, 50),
    'muzzle_flash': (255, 220, 100),

    # Items
    'bandage': (240, 235, 220),
    'bandage_cross': (200, 60, 60),
    'antidote': (120, 200, 100),
    'antidote_bottle': (200, 220, 210),
    'ration': (90, 70, 50),
    'ration_label': (180, 160, 120),
    'health_pack': (220, 220, 220),
    'health_cross': (200, 50, 50),
    'dogtag': (160, 160, 170),
    'dogtag_chain': (140, 140, 150),

    # UI
    'heart_full': (200, 50, 60),
    'heart_empty': (80, 60, 65),
    'heart_outline': (150, 40, 50),
    'poison_icon': (100, 180, 70),
    'bleed_icon': (180, 50, 50),
}


def create_surface(width, height, alpha=True):
    """Create a new surface with optional alpha channel."""
    if alpha:
        return pygame.Surface((width, height), pygame.SRCALPHA)
    return pygame.Surface((width, height))


def draw_pixel(surface, x, y, color):
    """Draw a single pixel."""
    if 0 <= x < surface.get_width() and 0 <= y < surface.get_height():
        surface.set_at((int(x), int(y)), color)


def draw_rect(surface, x, y, w, h, color):
    """Draw a filled rectangle."""
    pygame.draw.rect(surface, color, (x, y, w, h))


# ============================================================================
# PLAYER SPRITE SHEET (32x32 per frame, 20 frames total)
# ============================================================================

def create_player_frame(action, frame_num=0):
    """Create a single player frame."""
    surface = create_surface(32, 32)

    # Base position offsets for different actions
    base_x, base_y = 16, 16  # Center of sprite

    if action == "idle":
        # Subtle breathing animation
        bob = 1 if frame_num == 1 else 0
        draw_player_standing(surface, base_x, base_y + bob, frame_num)

    elif action == "run":
        # Running animation - 6 frames
        draw_player_running(surface, base_x, base_y, frame_num)

    elif action == "jump":
        draw_player_jumping(surface, base_x, base_y)

    elif action == "fall":
        draw_player_falling(surface, base_x, base_y)

    elif action == "climb":
        draw_player_climbing(surface, base_x, base_y, frame_num)

    elif action == "attack":
        draw_player_attacking(surface, base_x, base_y, frame_num)

    elif action == "hurt":
        draw_player_hurt(surface, base_x, base_y)

    elif action == "death":
        draw_player_death(surface, base_x, base_y, frame_num)

    return surface


def draw_player_standing(surface, cx, cy, frame):
    """Draw player in standing/idle pose."""
    bob = 1 if frame == 1 else 0

    # Boots
    draw_rect(surface, cx - 5, cy + 8, 4, 4, COLORS['boots'])
    draw_rect(surface, cx + 1, cy + 8, 4, 4, COLORS['boots'])

    # Legs
    draw_rect(surface, cx - 4, cy + 3, 3, 5, COLORS['uniform_dark'])
    draw_rect(surface, cx + 1, cy + 3, 3, 5, COLORS['uniform_dark'])

    # Body/torso
    draw_rect(surface, cx - 5, cy - 4 + bob, 10, 7, COLORS['uniform'])
    draw_rect(surface, cx - 4, cy - 5 + bob, 8, 2, COLORS['uniform'])
    # Gear/belt
    draw_rect(surface, cx - 5, cy + 1 + bob, 10, 2, COLORS['gear'])

    # Arms
    draw_rect(surface, cx - 7, cy - 3 + bob, 2, 5, COLORS['uniform'])
    draw_rect(surface, cx + 5, cy - 3 + bob, 2, 5, COLORS['uniform'])
    # Hands
    draw_rect(surface, cx - 7, cy + 2 + bob, 2, 2, COLORS['skin'])
    draw_rect(surface, cx + 5, cy + 2 + bob, 2, 2, COLORS['skin'])

    # Head
    draw_rect(surface, cx - 4, cy - 9 + bob, 8, 5, COLORS['skin'])
    draw_rect(surface, cx - 3, cy - 10 + bob, 6, 2, COLORS['skin'])
    # Face details
    draw_pixel(surface, cx - 2, cy - 7 + bob, COLORS['skin_shadow'])  # Eye
    draw_pixel(surface, cx + 1, cy - 7 + bob, COLORS['skin_shadow'])  # Eye

    # Helmet
    draw_rect(surface, cx - 5, cy - 12 + bob, 10, 3, COLORS['helmet'])
    draw_rect(surface, cx - 4, cy - 13 + bob, 8, 2, COLORS['helmet'])
    # Helmet band
    draw_rect(surface, cx - 5, cy - 10 + bob, 10, 1, COLORS['helmet_band'])


def draw_player_running(surface, cx, cy, frame):
    """Draw player running animation."""
    # Leg positions for 6-frame run cycle
    leg_positions = [
        ((-5, 4, 3, 5), (2, 6, 3, 4)),   # Frame 0: left forward, right back
        ((-4, 5, 3, 5), (1, 4, 3, 5)),   # Frame 1: legs passing
        ((-3, 6, 3, 4), (0, 4, 3, 5)),   # Frame 2: right forward
        ((0, 4, 3, 5), (-3, 6, 3, 4)),   # Frame 3: right forward, left back
        ((-1, 4, 3, 5), (-4, 5, 3, 5)),  # Frame 4: legs passing
        ((-2, 6, 3, 4), (-5, 4, 3, 5)),  # Frame 5: left forward
    ]

    arm_swing = [2, 1, 0, -2, -1, 0]
    bob = [0, -1, 0, 0, -1, 0]

    left_leg, right_leg = leg_positions[frame % 6]
    arm_offset = arm_swing[frame % 6]
    y_bob = bob[frame % 6]

    # Boots
    draw_rect(surface, cx + left_leg[0], cy + left_leg[1] + 4, 4, 3, COLORS['boots'])
    draw_rect(surface, cx + right_leg[0], cy + right_leg[1] + 3, 4, 3, COLORS['boots'])

    # Legs
    draw_rect(surface, cx + left_leg[0], cy + left_leg[1], left_leg[2], left_leg[3], COLORS['uniform_dark'])
    draw_rect(surface, cx + right_leg[0], cy + right_leg[1], right_leg[2], right_leg[3], COLORS['uniform_dark'])

    # Body
    draw_rect(surface, cx - 5, cy - 4 + y_bob, 10, 7, COLORS['uniform'])
    draw_rect(surface, cx - 4, cy - 5 + y_bob, 8, 2, COLORS['uniform'])
    draw_rect(surface, cx - 5, cy + 1 + y_bob, 10, 2, COLORS['gear'])

    # Arms (swinging)
    draw_rect(surface, cx - 7, cy - 3 + arm_offset + y_bob, 2, 5, COLORS['uniform'])
    draw_rect(surface, cx + 5, cy - 3 - arm_offset + y_bob, 2, 5, COLORS['uniform'])
    draw_rect(surface, cx - 7, cy + 2 + arm_offset + y_bob, 2, 2, COLORS['skin'])
    draw_rect(surface, cx + 5, cy + 2 - arm_offset + y_bob, 2, 2, COLORS['skin'])

    # Head
    draw_rect(surface, cx - 4, cy - 9 + y_bob, 8, 5, COLORS['skin'])
    draw_rect(surface, cx - 3, cy - 10 + y_bob, 6, 2, COLORS['skin'])
    draw_pixel(surface, cx - 2, cy - 7 + y_bob, COLORS['skin_shadow'])
    draw_pixel(surface, cx + 1, cy - 7 + y_bob, COLORS['skin_shadow'])

    # Helmet
    draw_rect(surface, cx - 5, cy - 12 + y_bob, 10, 3, COLORS['helmet'])
    draw_rect(surface, cx - 4, cy - 13 + y_bob, 8, 2, COLORS['helmet'])
    draw_rect(surface, cx - 5, cy - 10 + y_bob, 10, 1, COLORS['helmet_band'])


def draw_player_jumping(surface, cx, cy):
    """Draw player jumping pose."""
    # Legs tucked slightly
    draw_rect(surface, cx - 5, cy + 5, 4, 4, COLORS['boots'])
    draw_rect(surface, cx + 1, cy + 5, 4, 4, COLORS['boots'])
    draw_rect(surface, cx - 4, cy + 2, 3, 4, COLORS['uniform_dark'])
    draw_rect(surface, cx + 1, cy + 2, 3, 4, COLORS['uniform_dark'])

    # Body
    draw_rect(surface, cx - 5, cy - 5, 10, 7, COLORS['uniform'])
    draw_rect(surface, cx - 4, cy - 6, 8, 2, COLORS['uniform'])
    draw_rect(surface, cx - 5, cy, 10, 2, COLORS['gear'])

    # Arms up
    draw_rect(surface, cx - 7, cy - 6, 2, 5, COLORS['uniform'])
    draw_rect(surface, cx + 5, cy - 6, 2, 5, COLORS['uniform'])
    draw_rect(surface, cx - 7, cy - 7, 2, 2, COLORS['skin'])
    draw_rect(surface, cx + 5, cy - 7, 2, 2, COLORS['skin'])

    # Head looking up slightly
    draw_rect(surface, cx - 4, cy - 10, 8, 5, COLORS['skin'])
    draw_rect(surface, cx - 3, cy - 11, 6, 2, COLORS['skin'])
    draw_pixel(surface, cx - 2, cy - 8, COLORS['skin_shadow'])
    draw_pixel(surface, cx + 1, cy - 8, COLORS['skin_shadow'])

    # Helmet
    draw_rect(surface, cx - 5, cy - 13, 10, 3, COLORS['helmet'])
    draw_rect(surface, cx - 4, cy - 14, 8, 2, COLORS['helmet'])
    draw_rect(surface, cx - 5, cy - 11, 10, 1, COLORS['helmet_band'])


def draw_player_falling(surface, cx, cy):
    """Draw player falling pose."""
    # Legs spread
    draw_rect(surface, cx - 6, cy + 6, 4, 4, COLORS['boots'])
    draw_rect(surface, cx + 2, cy + 6, 4, 4, COLORS['boots'])
    draw_rect(surface, cx - 5, cy + 3, 3, 4, COLORS['uniform_dark'])
    draw_rect(surface, cx + 2, cy + 3, 3, 4, COLORS['uniform_dark'])

    # Body
    draw_rect(surface, cx - 5, cy - 4, 10, 7, COLORS['uniform'])
    draw_rect(surface, cx - 4, cy - 5, 8, 2, COLORS['uniform'])
    draw_rect(surface, cx - 5, cy + 1, 10, 2, COLORS['gear'])

    # Arms spread
    draw_rect(surface, cx - 8, cy - 2, 3, 4, COLORS['uniform'])
    draw_rect(surface, cx + 5, cy - 2, 3, 4, COLORS['uniform'])
    draw_rect(surface, cx - 9, cy - 1, 2, 2, COLORS['skin'])
    draw_rect(surface, cx + 7, cy - 1, 2, 2, COLORS['skin'])

    # Head
    draw_rect(surface, cx - 4, cy - 9, 8, 5, COLORS['skin'])
    draw_rect(surface, cx - 3, cy - 10, 6, 2, COLORS['skin'])
    draw_pixel(surface, cx - 2, cy - 7, COLORS['skin_shadow'])
    draw_pixel(surface, cx + 1, cy - 7, COLORS['skin_shadow'])

    # Helmet
    draw_rect(surface, cx - 5, cy - 12, 10, 3, COLORS['helmet'])
    draw_rect(surface, cx - 4, cy - 13, 8, 2, COLORS['helmet'])
    draw_rect(surface, cx - 5, cy - 10, 10, 1, COLORS['helmet_band'])


def draw_player_climbing(surface, cx, cy, frame):
    """Draw player climbing pose."""
    arm_offset = 2 if frame == 0 else -2
    leg_offset = -2 if frame == 0 else 2

    # Boots
    draw_rect(surface, cx - 3, cy + 6 + leg_offset, 3, 3, COLORS['boots'])
    draw_rect(surface, cx, cy + 6 - leg_offset, 3, 3, COLORS['boots'])

    # Legs
    draw_rect(surface, cx - 3, cy + 2 + leg_offset, 3, 5, COLORS['uniform_dark'])
    draw_rect(surface, cx, cy + 2 - leg_offset, 3, 5, COLORS['uniform_dark'])

    # Body
    draw_rect(surface, cx - 4, cy - 4, 8, 6, COLORS['uniform'])
    draw_rect(surface, cx - 4, cy, 8, 2, COLORS['gear'])

    # Arms reaching
    draw_rect(surface, cx - 6, cy - 6 + arm_offset, 2, 5, COLORS['uniform'])
    draw_rect(surface, cx + 4, cy - 6 - arm_offset, 2, 5, COLORS['uniform'])
    draw_rect(surface, cx - 6, cy - 8 + arm_offset, 2, 2, COLORS['skin'])
    draw_rect(surface, cx + 4, cy - 8 - arm_offset, 2, 2, COLORS['skin'])

    # Head
    draw_rect(surface, cx - 3, cy - 9, 6, 5, COLORS['skin'])
    draw_pixel(surface, cx - 1, cy - 7, COLORS['skin_shadow'])
    draw_pixel(surface, cx + 1, cy - 7, COLORS['skin_shadow'])

    # Helmet
    draw_rect(surface, cx - 4, cy - 11, 8, 3, COLORS['helmet'])
    draw_rect(surface, cx - 4, cy - 9, 8, 1, COLORS['helmet_band'])


def draw_player_attacking(surface, cx, cy, frame):
    """Draw player attack animation (knife slash)."""
    # Attack phases: wind-up, strike, follow-through

    if frame == 0:  # Wind-up
        knife_x, knife_y = cx - 8, cy - 2
        knife_angle = -45
    elif frame == 1:  # Strike
        knife_x, knife_y = cx + 6, cy
        knife_angle = 45
    else:  # Follow-through
        knife_x, knife_y = cx + 8, cy + 4
        knife_angle = 90

    # Body (leaning forward slightly)
    lean = 1 if frame == 1 else 0

    # Boots
    draw_rect(surface, cx - 4 + lean, cy + 8, 4, 4, COLORS['boots'])
    draw_rect(surface, cx + 2 + lean, cy + 8, 4, 4, COLORS['boots'])

    # Legs
    draw_rect(surface, cx - 3 + lean, cy + 3, 3, 5, COLORS['uniform_dark'])
    draw_rect(surface, cx + 2 + lean, cy + 3, 3, 5, COLORS['uniform_dark'])

    # Body
    draw_rect(surface, cx - 4 + lean, cy - 4, 10, 7, COLORS['uniform'])
    draw_rect(surface, cx - 3 + lean, cy - 5, 8, 2, COLORS['uniform'])
    draw_rect(surface, cx - 4 + lean, cy + 1, 10, 2, COLORS['gear'])

    # Non-attacking arm
    draw_rect(surface, cx - 6 + lean, cy - 3, 2, 5, COLORS['uniform'])
    draw_rect(surface, cx - 6 + lean, cy + 2, 2, 2, COLORS['skin'])

    # Attacking arm with knife
    if frame == 0:
        draw_rect(surface, cx - 8, cy - 4, 3, 5, COLORS['uniform'])
        draw_rect(surface, cx - 8, cy + 1, 2, 2, COLORS['skin'])
        # Knife
        draw_rect(surface, cx - 10, cy - 2, 3, 1, COLORS['knife_handle'])
        draw_rect(surface, cx - 12, cy - 3, 4, 3, COLORS['knife'])
    elif frame == 1:
        draw_rect(surface, cx + 4, cy - 4, 5, 3, COLORS['uniform'])
        draw_rect(surface, cx + 7, cy - 3, 2, 2, COLORS['skin'])
        # Knife extended
        draw_rect(surface, cx + 9, cy - 3, 2, 1, COLORS['knife_handle'])
        draw_rect(surface, cx + 11, cy - 4, 6, 2, COLORS['knife'])
        draw_pixel(surface, cx + 16, cy - 3, COLORS['knife'])
    else:
        draw_rect(surface, cx + 5, cy, 4, 4, COLORS['uniform'])
        draw_rect(surface, cx + 7, cy + 3, 2, 2, COLORS['skin'])
        # Knife follow-through
        draw_rect(surface, cx + 8, cy + 4, 2, 1, COLORS['knife_handle'])
        draw_rect(surface, cx + 8, cy + 5, 2, 5, COLORS['knife'])

    # Head
    draw_rect(surface, cx - 3 + lean, cy - 9, 8, 5, COLORS['skin'])
    draw_rect(surface, cx - 2 + lean, cy - 10, 6, 2, COLORS['skin'])
    draw_pixel(surface, cx - 1 + lean, cy - 7, COLORS['skin_shadow'])
    draw_pixel(surface, cx + 2 + lean, cy - 7, COLORS['skin_shadow'])

    # Helmet
    draw_rect(surface, cx - 4 + lean, cy - 12, 10, 3, COLORS['helmet'])
    draw_rect(surface, cx - 3 + lean, cy - 13, 8, 2, COLORS['helmet'])
    draw_rect(surface, cx - 4 + lean, cy - 10, 10, 1, COLORS['helmet_band'])


def draw_player_hurt(surface, cx, cy):
    """Draw player hurt pose."""
    # Recoiling backwards

    # Boots
    draw_rect(surface, cx - 6, cy + 7, 4, 4, COLORS['boots'])
    draw_rect(surface, cx, cy + 8, 4, 4, COLORS['boots'])

    # Legs
    draw_rect(surface, cx - 5, cy + 3, 3, 5, COLORS['uniform_dark'])
    draw_rect(surface, cx + 1, cy + 4, 3, 5, COLORS['uniform_dark'])

    # Body leaning back
    draw_rect(surface, cx - 6, cy - 3, 10, 6, COLORS['uniform'])
    draw_rect(surface, cx - 5, cy - 4, 8, 2, COLORS['uniform'])
    draw_rect(surface, cx - 6, cy + 1, 10, 2, COLORS['gear'])

    # Arms flailing
    draw_rect(surface, cx - 9, cy - 2, 3, 4, COLORS['uniform'])
    draw_rect(surface, cx + 3, cy - 4, 3, 4, COLORS['uniform'])
    draw_rect(surface, cx - 10, cy - 1, 2, 2, COLORS['skin'])
    draw_rect(surface, cx + 5, cy - 5, 2, 2, COLORS['skin'])

    # Head thrown back
    draw_rect(surface, cx - 5, cy - 8, 8, 5, COLORS['skin'])
    draw_pixel(surface, cx - 2, cy - 6, COLORS['skin_shadow'])
    draw_pixel(surface, cx + 1, cy - 6, COLORS['skin_shadow'])
    # Open mouth
    draw_pixel(surface, cx - 1, cy - 4, COLORS['skin_shadow'])
    draw_pixel(surface, cx, cy - 4, COLORS['skin_shadow'])

    # Helmet
    draw_rect(surface, cx - 6, cy - 10, 10, 3, COLORS['helmet'])
    draw_rect(surface, cx - 6, cy - 8, 10, 1, COLORS['helmet_band'])


def draw_player_death(surface, cx, cy, frame):
    """Draw player death animation."""
    # Progressive collapse
    fall_progress = min(frame / 3.0, 1.0)

    if frame == 0:
        # Falling backwards
        draw_rect(surface, cx - 4, cy + 6, 4, 3, COLORS['boots'])
        draw_rect(surface, cx + 2, cy + 7, 4, 3, COLORS['boots'])
        draw_rect(surface, cx - 3, cy + 2, 3, 5, COLORS['uniform_dark'])
        draw_rect(surface, cx + 2, cy + 3, 3, 5, COLORS['uniform_dark'])
        draw_rect(surface, cx - 5, cy - 3, 10, 6, COLORS['uniform'])
        draw_rect(surface, cx - 8, cy - 1, 3, 4, COLORS['uniform'])
        draw_rect(surface, cx + 4, cy - 3, 3, 4, COLORS['uniform'])
        draw_rect(surface, cx - 4, cy - 7, 8, 5, COLORS['skin'])
        draw_rect(surface, cx - 5, cy - 9, 10, 3, COLORS['helmet'])
    elif frame == 1:
        # More horizontal
        draw_rect(surface, cx - 6, cy + 7, 4, 3, COLORS['boots'])
        draw_rect(surface, cx + 4, cy + 6, 4, 3, COLORS['boots'])
        draw_rect(surface, cx - 5, cy + 3, 4, 5, COLORS['uniform_dark'])
        draw_rect(surface, cx + 3, cy + 2, 4, 5, COLORS['uniform_dark'])
        draw_rect(surface, cx - 6, cy - 1, 12, 5, COLORS['uniform'])
        draw_rect(surface, cx - 8, cy + 1, 3, 3, COLORS['uniform'])
        draw_rect(surface, cx + 5, cy - 1, 3, 3, COLORS['uniform'])
        draw_rect(surface, cx - 5, cy - 5, 8, 4, COLORS['skin'])
        draw_rect(surface, cx - 6, cy - 7, 10, 3, COLORS['helmet'])
    elif frame == 2:
        # Nearly flat
        draw_rect(surface, cx - 8, cy + 6, 4, 3, COLORS['boots'])
        draw_rect(surface, cx + 6, cy + 5, 4, 3, COLORS['boots'])
        draw_rect(surface, cx - 7, cy + 3, 5, 4, COLORS['uniform_dark'])
        draw_rect(surface, cx + 4, cy + 2, 5, 4, COLORS['uniform_dark'])
        draw_rect(surface, cx - 6, cy, 14, 4, COLORS['uniform'])
        draw_rect(surface, cx - 9, cy + 2, 3, 3, COLORS['uniform'])
        draw_rect(surface, cx + 7, cy + 1, 3, 3, COLORS['uniform'])
        draw_rect(surface, cx - 6, cy - 3, 8, 4, COLORS['skin'])
        draw_rect(surface, cx - 7, cy - 5, 10, 3, COLORS['helmet'])
    else:
        # On ground
        draw_rect(surface, cx - 10, cy + 6, 4, 2, COLORS['boots'])
        draw_rect(surface, cx + 8, cy + 5, 4, 2, COLORS['boots'])
        draw_rect(surface, cx - 9, cy + 4, 5, 3, COLORS['uniform_dark'])
        draw_rect(surface, cx + 5, cy + 3, 5, 3, COLORS['uniform_dark'])
        draw_rect(surface, cx - 6, cy + 2, 14, 3, COLORS['uniform'])
        draw_rect(surface, cx - 10, cy + 3, 4, 2, COLORS['uniform'])
        draw_rect(surface, cx + 8, cy + 2, 4, 2, COLORS['uniform'])
        draw_rect(surface, cx - 7, cy, 8, 3, COLORS['skin'])
        draw_rect(surface, cx - 8, cy - 2, 10, 3, COLORS['helmet'])


def create_player_spritesheet():
    """Create complete player sprite sheet."""
    # 20 frames total: 2 idle, 6 run, 1 jump, 1 fall, 2 climb, 3 attack, 1 hurt, 4 death
    sheet_width = 32 * 20
    sheet = create_surface(sheet_width, 32)

    frame_index = 0

    # Idle (2 frames)
    for i in range(2):
        frame = create_player_frame("idle", i)
        sheet.blit(frame, (frame_index * 32, 0))
        frame_index += 1

    # Run (6 frames)
    for i in range(6):
        frame = create_player_frame("run", i)
        sheet.blit(frame, (frame_index * 32, 0))
        frame_index += 1

    # Jump (1 frame)
    frame = create_player_frame("jump")
    sheet.blit(frame, (frame_index * 32, 0))
    frame_index += 1

    # Fall (1 frame)
    frame = create_player_frame("fall")
    sheet.blit(frame, (frame_index * 32, 0))
    frame_index += 1

    # Climb (2 frames)
    for i in range(2):
        frame = create_player_frame("climb", i)
        sheet.blit(frame, (frame_index * 32, 0))
        frame_index += 1

    # Attack (3 frames)
    for i in range(3):
        frame = create_player_frame("attack", i)
        sheet.blit(frame, (frame_index * 32, 0))
        frame_index += 1

    # Hurt (1 frame)
    frame = create_player_frame("hurt")
    sheet.blit(frame, (frame_index * 32, 0))
    frame_index += 1

    # Death (4 frames)
    for i in range(4):
        frame = create_player_frame("death", i)
        sheet.blit(frame, (frame_index * 32, 0))
        frame_index += 1

    return sheet


# ============================================================================
# ENEMY SPRITES
# ============================================================================

def create_snake_spritesheet():
    """Create snake enemy sprite sheet."""
    # 8 frames: 2 idle, 2 alert, 3 attack, 1 dead
    sheet = create_surface(16 * 8, 8)

    for i in range(2):  # Idle
        frame = create_surface(16, 8)
        # Coiled snake body
        draw_rect(frame, 2 + i, 3, 12, 4, COLORS['snake_body'])
        draw_rect(frame, 4, 2, 8, 2, COLORS['snake_body'])
        draw_rect(frame, 3, 5, 10, 2, COLORS['snake_belly'])
        # Head
        draw_rect(frame, 10, 1, 4, 3, COLORS['snake_body'])
        draw_pixel(frame, 12, 2, COLORS['snake_eye'])
        # Tongue flicker
        if i == 1:
            draw_rect(frame, 14, 2, 2, 1, (180, 60, 60))
        sheet.blit(frame, (i * 16, 0))

    for i in range(2):  # Alert (raised head)
        frame = create_surface(16, 8)
        draw_rect(frame, 2, 4, 10, 3, COLORS['snake_body'])
        draw_rect(frame, 3, 5, 8, 2, COLORS['snake_belly'])
        # Raised head
        draw_rect(frame, 10, 0, 4, 5, COLORS['snake_body'])
        draw_rect(frame, 10, 2, 4, 2, COLORS['snake_dark'])
        draw_pixel(frame, 12, 1, COLORS['snake_eye'])
        if i == 1:
            draw_rect(frame, 14, 1, 2, 1, (180, 60, 60))
        sheet.blit(frame, ((2 + i) * 16, 0))

    for i in range(3):  # Attack (lunging)
        frame = create_surface(16, 8)
        stretch = i * 2
        draw_rect(frame, 1, 4, 8 + stretch, 3, COLORS['snake_body'])
        draw_rect(frame, 2, 5, 6 + stretch, 2, COLORS['snake_belly'])
        # Extended head
        draw_rect(frame, 9 + stretch, 2, 5, 4, COLORS['snake_body'])
        draw_pixel(frame, 12 + stretch, 3, COLORS['snake_eye'])
        # Open mouth
        draw_rect(frame, 14 + stretch, 3, 2, 2, (180, 60, 60))
        # Fangs
        draw_pixel(frame, 14 + stretch, 5, (240, 240, 230))
        sheet.blit(frame, ((4 + i) * 16, 0))

    # Dead
    frame = create_surface(16, 8)
    draw_rect(frame, 2, 5, 12, 2, COLORS['snake_dark'])
    draw_rect(frame, 3, 6, 10, 1, COLORS['snake_belly'])
    # X eyes
    draw_pixel(frame, 12, 5, (100, 100, 100))
    sheet.blit(frame, (7 * 16, 0))

    return sheet


def create_boar_spritesheet():
    """Create boar enemy sprite sheet."""
    # 10 frames: 2 idle, 4 patrol, 2 alert, 2 charge
    sheet = create_surface(24 * 10, 16)

    for i in range(2):  # Idle
        frame = create_surface(24, 16)
        bob = i
        # Body
        draw_rect(frame, 4, 4 + bob, 14, 8, COLORS['boar_body'])
        draw_rect(frame, 6, 3 + bob, 10, 2, COLORS['boar_body'])
        draw_rect(frame, 5, 6 + bob, 12, 4, COLORS['boar_dark'])
        # Legs
        draw_rect(frame, 5, 12, 3, 4, COLORS['boar_dark'])
        draw_rect(frame, 14, 12, 3, 4, COLORS['boar_dark'])
        # Head
        draw_rect(frame, 16, 5 + bob, 6, 6, COLORS['boar_body'])
        draw_rect(frame, 18, 7 + bob, 4, 4, COLORS['boar_snout'])
        # Eye
        draw_pixel(frame, 17, 6 + bob, (40, 30, 25))
        # Tusks
        draw_rect(frame, 20, 10 + bob, 2, 2, COLORS['boar_tusk'])
        sheet.blit(frame, (i * 24, 0))

    for i in range(4):  # Patrol (walking)
        frame = create_surface(24, 16)
        leg_offset = [0, 1, 0, -1][i]
        # Body
        draw_rect(frame, 4, 4, 14, 8, COLORS['boar_body'])
        draw_rect(frame, 6, 3, 10, 2, COLORS['boar_body'])
        draw_rect(frame, 5, 6, 12, 4, COLORS['boar_dark'])
        # Legs (animated)
        draw_rect(frame, 5, 12 + leg_offset, 3, 4 - leg_offset, COLORS['boar_dark'])
        draw_rect(frame, 14, 12 - leg_offset, 3, 4 + leg_offset, COLORS['boar_dark'])
        # Head
        draw_rect(frame, 16, 5, 6, 6, COLORS['boar_body'])
        draw_rect(frame, 18, 7, 4, 4, COLORS['boar_snout'])
        draw_pixel(frame, 17, 6, (40, 30, 25))
        draw_rect(frame, 20, 10, 2, 2, COLORS['boar_tusk'])
        sheet.blit(frame, ((2 + i) * 24, 0))

    for i in range(2):  # Alert (snorting)
        frame = create_surface(24, 16)
        # Body lowered
        draw_rect(frame, 4, 5, 14, 8, COLORS['boar_body'])
        draw_rect(frame, 6, 4, 10, 2, COLORS['boar_body'])
        draw_rect(frame, 5, 7, 12, 4, COLORS['boar_dark'])
        # Legs spread
        draw_rect(frame, 4, 12, 3, 4, COLORS['boar_dark'])
        draw_rect(frame, 15, 12, 3, 4, COLORS['boar_dark'])
        # Head lowered
        draw_rect(frame, 16, 6, 7, 6, COLORS['boar_body'])
        draw_rect(frame, 19, 8, 4, 4, COLORS['boar_snout'])
        draw_pixel(frame, 17, 7, (180, 40, 40))  # Angry eye
        draw_rect(frame, 21, 11, 2, 2, COLORS['boar_tusk'])
        # Snort particles
        if i == 1:
            draw_pixel(frame, 22, 9, (200, 200, 200))
            draw_pixel(frame, 23, 8, (180, 180, 180))
        sheet.blit(frame, ((6 + i) * 24, 0))

    for i in range(2):  # Charge
        frame = create_surface(24, 16)
        stretch = i * 2
        # Body stretched forward
        draw_rect(frame, 2 - stretch, 5, 16 + stretch, 7, COLORS['boar_body'])
        draw_rect(frame, 4 - stretch, 4, 12 + stretch, 2, COLORS['boar_body'])
        draw_rect(frame, 3 - stretch, 7, 14 + stretch, 4, COLORS['boar_dark'])
        # Legs (running)
        if i == 0:
            draw_rect(frame, 3, 11, 3, 5, COLORS['boar_dark'])
            draw_rect(frame, 14, 12, 3, 4, COLORS['boar_dark'])
        else:
            draw_rect(frame, 5, 12, 3, 4, COLORS['boar_dark'])
            draw_rect(frame, 12, 11, 3, 5, COLORS['boar_dark'])
        # Head forward
        draw_rect(frame, 16, 4, 7, 7, COLORS['boar_body'])
        draw_rect(frame, 19, 6, 5, 5, COLORS['boar_snout'])
        draw_pixel(frame, 17, 5, (180, 40, 40))
        draw_rect(frame, 22, 9, 2, 3, COLORS['boar_tusk'])
        sheet.blit(frame, ((8 + i) * 24, 0))

    return sheet


def create_insect_spritesheet():
    """Create insect swarm sprite sheet."""
    # 4 frames of buzzing insects
    sheet = create_surface(12 * 4, 12)

    for i in range(4):
        frame = create_surface(12, 12)
        # Multiple small insects
        positions = [
            (3, 4 + (i % 2)),
            (7, 6 - (i % 2)),
            (5, 2 + ((i + 1) % 2)),
            (2, 7 - ((i + 1) % 2)),
            (9, 4 + (i % 2)),
        ]
        for px, py in positions:
            draw_rect(frame, px, py, 2, 2, COLORS['insect'])
            # Wings
            if (i + positions.index((px, py))) % 2 == 0:
                draw_pixel(frame, px - 1, py, COLORS['insect_wing'])
                draw_pixel(frame, px + 2, py, COLORS['insect_wing'])
        sheet.blit(frame, (i * 12, 0))

    return sheet


def create_soldier_spritesheet():
    """Create soldier enemy sprite sheet."""
    # 12 frames: 2 idle, 4 patrol, 2 alert, 2 shoot, 2 dead
    sheet = create_surface(20 * 12, 24)

    for i in range(2):  # Idle
        frame = create_surface(20, 24)
        bob = i
        # Boots
        draw_rect(frame, 6, 20 + bob, 3, 4, COLORS['boots'])
        draw_rect(frame, 11, 20 + bob, 3, 4, COLORS['boots'])
        # Legs
        draw_rect(frame, 6, 15 + bob, 3, 5, COLORS['soldier_dark'])
        draw_rect(frame, 11, 15 + bob, 3, 5, COLORS['soldier_dark'])
        # Body
        draw_rect(frame, 5, 8 + bob, 10, 7, COLORS['soldier_uniform'])
        draw_rect(frame, 6, 7 + bob, 8, 2, COLORS['soldier_uniform'])
        # Arms
        draw_rect(frame, 3, 9 + bob, 2, 5, COLORS['soldier_uniform'])
        draw_rect(frame, 15, 9 + bob, 2, 5, COLORS['soldier_uniform'])
        # Rifle (held)
        draw_rect(frame, 14, 10 + bob, 4, 2, COLORS['rifle'])
        draw_rect(frame, 16, 8 + bob, 2, 8, COLORS['rifle'])
        # Head
        draw_rect(frame, 7, 2 + bob, 6, 5, COLORS['soldier_skin'])
        # Hat
        draw_rect(frame, 6, 0 + bob, 8, 3, COLORS['soldier_hat'])
        draw_rect(frame, 5, 2 + bob, 10, 1, COLORS['soldier_hat'])
        sheet.blit(frame, (i * 20, 0))

    for i in range(4):  # Patrol
        frame = create_surface(20, 24)
        leg_offset = [0, 1, 0, -1][i]
        # Boots
        draw_rect(frame, 5, 20 + leg_offset, 3, 4 - leg_offset, COLORS['boots'])
        draw_rect(frame, 12, 20 - leg_offset, 3, 4 + leg_offset, COLORS['boots'])
        # Legs
        draw_rect(frame, 5, 15 + leg_offset, 3, 5, COLORS['soldier_dark'])
        draw_rect(frame, 12, 15 - leg_offset, 3, 5, COLORS['soldier_dark'])
        # Body
        draw_rect(frame, 5, 8, 10, 7, COLORS['soldier_uniform'])
        draw_rect(frame, 6, 7, 8, 2, COLORS['soldier_uniform'])
        # Arms swinging
        arm_swing = [1, 0, -1, 0][i]
        draw_rect(frame, 3, 9 + arm_swing, 2, 5, COLORS['soldier_uniform'])
        draw_rect(frame, 15, 9 - arm_swing, 2, 5, COLORS['soldier_uniform'])
        # Rifle
        draw_rect(frame, 14, 10 - arm_swing, 4, 2, COLORS['rifle'])
        draw_rect(frame, 16, 8 - arm_swing, 2, 8, COLORS['rifle'])
        # Head
        draw_rect(frame, 7, 2, 6, 5, COLORS['soldier_skin'])
        draw_rect(frame, 6, 0, 8, 3, COLORS['soldier_hat'])
        draw_rect(frame, 5, 2, 10, 1, COLORS['soldier_hat'])
        sheet.blit(frame, ((2 + i) * 20, 0))

    for i in range(2):  # Alert (aiming)
        frame = create_surface(20, 24)
        # Boots spread
        draw_rect(frame, 4, 20, 3, 4, COLORS['boots'])
        draw_rect(frame, 13, 20, 3, 4, COLORS['boots'])
        # Legs
        draw_rect(frame, 4, 15, 3, 5, COLORS['soldier_dark'])
        draw_rect(frame, 13, 15, 3, 5, COLORS['soldier_dark'])
        # Body crouched
        draw_rect(frame, 4, 9, 12, 6, COLORS['soldier_uniform'])
        draw_rect(frame, 5, 8, 10, 2, COLORS['soldier_uniform'])
        # Arms aiming rifle
        draw_rect(frame, 2, 10, 3, 4, COLORS['soldier_uniform'])
        draw_rect(frame, 14, 9, 3, 4, COLORS['soldier_uniform'])
        # Rifle extended
        draw_rect(frame, 16, 10, 4, 2, COLORS['rifle'])
        # Head
        draw_rect(frame, 6, 3, 6, 5, COLORS['soldier_skin'])
        draw_rect(frame, 5, 1, 8, 3, COLORS['soldier_hat'])
        draw_rect(frame, 4, 3, 10, 1, COLORS['soldier_hat'])
        sheet.blit(frame, ((6 + i) * 20, 0))

    for i in range(2):  # Shooting
        frame = create_surface(20, 24)
        # Same pose as alert
        draw_rect(frame, 4, 20, 3, 4, COLORS['boots'])
        draw_rect(frame, 13, 20, 3, 4, COLORS['boots'])
        draw_rect(frame, 4, 15, 3, 5, COLORS['soldier_dark'])
        draw_rect(frame, 13, 15, 3, 5, COLORS['soldier_dark'])
        draw_rect(frame, 4, 9, 12, 6, COLORS['soldier_uniform'])
        draw_rect(frame, 5, 8, 10, 2, COLORS['soldier_uniform'])
        draw_rect(frame, 2, 10, 3, 4, COLORS['soldier_uniform'])
        draw_rect(frame, 14, 9, 3, 4, COLORS['soldier_uniform'])
        draw_rect(frame, 16, 10, 4, 2, COLORS['rifle'])
        draw_rect(frame, 6, 3, 6, 5, COLORS['soldier_skin'])
        draw_rect(frame, 5, 1, 8, 3, COLORS['soldier_hat'])
        draw_rect(frame, 4, 3, 10, 1, COLORS['soldier_hat'])
        # Muzzle flash
        if i == 0:
            draw_rect(frame, 18, 9, 2, 4, COLORS['muzzle_flash'])
            draw_rect(frame, 17, 10, 4, 2, COLORS['muzzle_flash'])
        sheet.blit(frame, ((8 + i) * 20, 0))

    for i in range(2):  # Dead
        frame = create_surface(20, 24)
        # Fallen over
        if i == 0:
            draw_rect(frame, 2, 18, 16, 4, COLORS['soldier_uniform'])
            draw_rect(frame, 0, 19, 4, 3, COLORS['boots'])
            draw_rect(frame, 14, 20, 4, 2, COLORS['soldier_skin'])
            draw_rect(frame, 14, 18, 4, 3, COLORS['soldier_hat'])
        else:
            draw_rect(frame, 2, 19, 16, 3, COLORS['soldier_uniform'])
            draw_rect(frame, 0, 20, 4, 2, COLORS['boots'])
            draw_rect(frame, 14, 20, 4, 2, COLORS['soldier_skin'])
            draw_rect(frame, 14, 19, 4, 2, COLORS['soldier_hat'])
        sheet.blit(frame, ((10 + i) * 20, 0))

    return sheet


# ============================================================================
# TILE SPRITES (16x16)
# ============================================================================

def create_ground_tile():
    """Create ground tile with grass and dirt."""
    surface = create_surface(16, 16)

    # Dirt base
    surface.fill(COLORS['dirt'])

    # Dirt texture
    draw_rect(surface, 3, 8, 3, 3, COLORS['dirt_dark'])
    draw_rect(surface, 10, 10, 4, 3, COLORS['dirt_dark'])
    draw_rect(surface, 6, 12, 2, 2, COLORS['dirt_light'])
    draw_pixel(surface, 12, 7, COLORS['dirt_light'])
    draw_pixel(surface, 2, 14, COLORS['dirt_light'])

    # Grass top layer
    draw_rect(surface, 0, 0, 16, 4, COLORS['grass'])
    draw_rect(surface, 0, 4, 16, 2, COLORS['grass_dark'])

    # Grass tufts
    draw_pixel(surface, 2, 0, COLORS['grass_light'])
    draw_pixel(surface, 3, 0, COLORS['grass_light'])
    draw_pixel(surface, 8, 0, COLORS['grass_light'])
    draw_pixel(surface, 13, 0, COLORS['grass_light'])
    draw_pixel(surface, 14, 0, COLORS['grass_light'])

    return surface


def create_spike_tile():
    """Create spike hazard tile."""
    surface = create_surface(16, 16)

    # Draw 4 spikes
    for i in range(4):
        x = i * 4
        # Spike body
        for y in range(12):
            width = max(1, 4 - (y * 4 // 12))
            offset = (4 - width) // 2
            draw_rect(surface, x + offset, 16 - y - 4, width, 1, COLORS['spike'])
        # Spike tip
        draw_pixel(surface, x + 2, 0, COLORS['spike_tip'])
        draw_pixel(surface, x + 1, 1, COLORS['spike_tip'])
        draw_pixel(surface, x + 2, 1, COLORS['spike_tip'])

    return surface


def create_checkpoint_tile():
    """Create checkpoint torch tile."""
    surface = create_surface(16, 16)

    # Torch post
    draw_rect(surface, 6, 6, 4, 10, COLORS['wood'])
    draw_rect(surface, 7, 6, 2, 10, COLORS['wood_dark'])

    # Flame
    draw_rect(surface, 5, 1, 6, 6, (255, 180, 60))
    draw_rect(surface, 6, 0, 4, 2, (255, 220, 100))
    draw_rect(surface, 6, 2, 4, 3, (255, 140, 40))
    draw_rect(surface, 7, 5, 2, 2, (255, 100, 30))

    return surface


def create_exit_tile():
    """Create exit/extraction tile."""
    surface = create_surface(16, 16)

    # Pad background
    surface.fill((60, 80, 60))
    draw_rect(surface, 1, 1, 14, 14, (80, 100, 80))

    # Circle
    for angle in range(0, 360, 30):
        x = 8 + int(5 * math.cos(math.radians(angle)))
        y = 8 + int(5 * math.sin(math.radians(angle)))
        draw_pixel(surface, x, y, (180, 180, 100))

    # H marker
    draw_rect(surface, 4, 4, 2, 8, (200, 200, 100))
    draw_rect(surface, 10, 4, 2, 8, (200, 200, 100))
    draw_rect(surface, 4, 7, 8, 2, (200, 200, 100))

    return surface


def create_mud_tile():
    """Create mud tile."""
    surface = create_surface(16, 16)

    surface.fill(COLORS['mud'])

    # Mud texture
    draw_rect(surface, 2, 3, 4, 3, COLORS['mud_dark'])
    draw_rect(surface, 9, 7, 5, 4, COLORS['mud_dark'])
    draw_rect(surface, 5, 11, 3, 3, COLORS['mud_dark'])

    # Bubbles
    draw_pixel(surface, 4, 5, (90, 75, 60))
    draw_pixel(surface, 11, 3, (90, 75, 60))
    draw_pixel(surface, 7, 9, (90, 75, 60))

    return surface


def create_quicksand_tile():
    """Create quicksand tile."""
    surface = create_surface(16, 16)

    surface.fill(COLORS['quicksand'])

    # Swirl pattern
    draw_rect(surface, 3, 4, 3, 2, COLORS['quicksand_dark'])
    draw_rect(surface, 5, 5, 4, 3, COLORS['quicksand_dark'])
    draw_rect(surface, 8, 7, 3, 2, COLORS['quicksand_dark'])
    draw_rect(surface, 10, 8, 4, 3, COLORS['quicksand_dark'])
    draw_rect(surface, 2, 10, 3, 3, COLORS['quicksand_dark'])

    return surface


def create_ladder_tile():
    """Create ladder/vine tile."""
    surface = create_surface(16, 16)

    # Side vines
    draw_rect(surface, 2, 0, 3, 16, COLORS['vine'])
    draw_rect(surface, 11, 0, 3, 16, COLORS['vine'])
    draw_rect(surface, 3, 0, 1, 16, COLORS['vine_dark'])
    draw_rect(surface, 12, 0, 1, 16, COLORS['vine_dark'])

    # Rungs
    for y in range(0, 16, 5):
        draw_rect(surface, 2, y, 12, 2, COLORS['vine'])
        draw_rect(surface, 2, y + 1, 12, 1, COLORS['vine_dark'])

    return surface


def create_crumbling_platform_tile():
    """Create crumbling platform tile."""
    surface = create_surface(16, 16)

    # Base
    surface.fill(COLORS['wood'])
    draw_rect(surface, 0, 0, 16, 2, COLORS['wood_light'])
    draw_rect(surface, 0, 14, 16, 2, COLORS['wood_dark'])

    # Cracks
    draw_rect(surface, 3, 0, 1, 10, COLORS['wood_dark'])
    draw_rect(surface, 4, 8, 1, 4, COLORS['wood_dark'])
    draw_rect(surface, 10, 2, 1, 8, COLORS['wood_dark'])
    draw_rect(surface, 11, 6, 1, 6, COLORS['wood_dark'])
    draw_rect(surface, 7, 4, 1, 12, COLORS['wood_dark'])

    return surface


# ============================================================================
# HAZARD SPRITES
# ============================================================================

def create_poison_plant_sprite():
    """Create poison plant sprite."""
    surface = create_surface(16, 16)

    # Stem
    draw_rect(surface, 7, 8, 2, 8, COLORS['poison_dark'])

    # Leaves
    draw_rect(surface, 2, 4, 5, 4, COLORS['poison_green'])
    draw_rect(surface, 9, 4, 5, 4, COLORS['poison_green'])
    draw_rect(surface, 4, 2, 8, 4, COLORS['poison_green'])

    # Glow spots
    draw_pixel(surface, 4, 4, COLORS['poison_glow'])
    draw_pixel(surface, 11, 5, COLORS['poison_glow'])
    draw_pixel(surface, 8, 3, COLORS['poison_glow'])

    return surface


def create_coconut_sprite():
    """Create falling coconut sprite."""
    surface = create_surface(10, 10)

    # Main body
    draw_rect(surface, 2, 1, 6, 8, COLORS['coconut'])
    draw_rect(surface, 1, 2, 8, 6, COLORS['coconut'])

    # Shading
    draw_rect(surface, 3, 2, 4, 6, COLORS['coconut_dark'])

    # Highlight
    draw_pixel(surface, 6, 3, (140, 110, 80))
    draw_pixel(surface, 7, 4, (140, 110, 80))

    return surface


def create_swinging_log_sprite():
    """Create swinging log sprite."""
    surface = create_surface(16, 12)

    # Log body
    draw_rect(surface, 0, 2, 16, 8, COLORS['log'])
    draw_rect(surface, 0, 4, 16, 4, COLORS['log_dark'])

    # Wood grain
    for x in range(0, 16, 4):
        draw_rect(surface, x + 1, 3, 1, 6, COLORS['wood_dark'])

    # End caps
    draw_rect(surface, 0, 2, 2, 8, COLORS['wood_dark'])
    draw_rect(surface, 14, 2, 2, 8, COLORS['wood_dark'])

    return surface


# ============================================================================
# ITEM SPRITES
# ============================================================================

def create_bandage_sprite():
    """Create bandage item sprite."""
    surface = create_surface(12, 12)

    # Bandage roll
    draw_rect(surface, 2, 3, 8, 6, COLORS['bandage'])
    draw_rect(surface, 3, 2, 6, 8, COLORS['bandage'])

    # Red cross
    draw_rect(surface, 5, 3, 2, 6, COLORS['bandage_cross'])
    draw_rect(surface, 3, 5, 6, 2, COLORS['bandage_cross'])

    return surface


def create_antidote_sprite():
    """Create antidote item sprite."""
    surface = create_surface(12, 12)

    # Bottle
    draw_rect(surface, 3, 5, 6, 6, COLORS['antidote_bottle'])
    draw_rect(surface, 4, 3, 4, 3, COLORS['antidote_bottle'])
    draw_rect(surface, 5, 1, 2, 3, (100, 80, 60))  # Cork

    # Liquid
    draw_rect(surface, 4, 6, 4, 4, COLORS['antidote'])
    draw_rect(surface, 5, 5, 2, 2, COLORS['antidote'])

    return surface


def create_ration_sprite():
    """Create ration item sprite."""
    surface = create_surface(12, 12)

    # Can
    draw_rect(surface, 2, 3, 8, 7, COLORS['ration'])
    draw_rect(surface, 3, 2, 6, 9, COLORS['ration'])

    # Label
    draw_rect(surface, 3, 4, 6, 4, COLORS['ration_label'])

    # Lid
    draw_rect(surface, 4, 2, 4, 1, (120, 100, 80))

    return surface


def create_health_pack_sprite():
    """Create health pack item sprite."""
    surface = create_surface(14, 14)

    # Box
    draw_rect(surface, 1, 3, 12, 10, COLORS['health_pack'])
    draw_rect(surface, 2, 2, 10, 11, COLORS['health_pack'])

    # Red cross
    draw_rect(surface, 6, 4, 2, 8, COLORS['health_cross'])
    draw_rect(surface, 4, 6, 6, 4, COLORS['health_cross'])

    # Handle
    draw_rect(surface, 5, 1, 4, 2, (160, 160, 160))

    return surface


def create_dogtag_sprite():
    """Create dogtag item sprite."""
    surface = create_surface(10, 14)

    # Chain
    draw_rect(surface, 4, 0, 2, 4, COLORS['dogtag_chain'])

    # Tag
    draw_rect(surface, 2, 4, 6, 9, COLORS['dogtag'])
    draw_rect(surface, 1, 5, 8, 7, COLORS['dogtag'])

    # Hole
    draw_pixel(surface, 5, 5, (100, 100, 110))

    # Text lines
    draw_rect(surface, 2, 7, 5, 1, (120, 120, 130))
    draw_rect(surface, 2, 9, 4, 1, (120, 120, 130))

    return surface


# ============================================================================
# UI SPRITES
# ============================================================================

def create_heart_sprites():
    """Create heart sprites for health UI."""
    full = create_surface(9, 8)
    empty = create_surface(9, 8)

    # Heart shape
    heart_pixels = [
        (1, 1), (2, 1), (3, 1), (5, 1), (6, 1), (7, 1),
        (0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (6, 2), (7, 2), (8, 2),
        (0, 3), (1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (6, 3), (7, 3), (8, 3),
        (1, 4), (2, 4), (3, 4), (4, 4), (5, 4), (6, 4), (7, 4),
        (2, 5), (3, 5), (4, 5), (5, 5), (6, 5),
        (3, 6), (4, 6), (5, 6),
        (4, 7),
    ]

    for px, py in heart_pixels:
        draw_pixel(full, px, py, COLORS['heart_full'])
        draw_pixel(empty, px, py, COLORS['heart_empty'])

    # Highlight on full heart
    draw_pixel(full, 2, 2, (255, 150, 160))
    draw_pixel(full, 6, 2, (255, 150, 160))

    return full, empty


def create_status_icons():
    """Create status effect icons."""
    poison = create_surface(10, 10)
    bleed = create_surface(10, 10)

    # Poison skull
    draw_rect(poison, 2, 2, 6, 5, COLORS['poison_icon'])
    draw_rect(poison, 3, 1, 4, 2, COLORS['poison_icon'])
    draw_rect(poison, 3, 6, 4, 3, COLORS['poison_icon'])
    draw_pixel(poison, 3, 3, (40, 40, 40))  # Eye
    draw_pixel(poison, 6, 3, (40, 40, 40))  # Eye
    draw_rect(poison, 4, 5, 2, 1, (40, 40, 40))  # Nose

    # Bleed drop
    draw_rect(bleed, 4, 1, 2, 2, COLORS['bleed_icon'])
    draw_rect(bleed, 3, 3, 4, 2, COLORS['bleed_icon'])
    draw_rect(bleed, 2, 5, 6, 3, COLORS['bleed_icon'])
    draw_rect(bleed, 3, 8, 4, 1, COLORS['bleed_icon'])
    draw_pixel(bleed, 4, 5, (255, 150, 150))  # Highlight

    return poison, bleed


def create_bullet_sprite():
    """Create bullet projectile sprite."""
    surface = create_surface(6, 3)

    draw_rect(surface, 0, 0, 4, 3, (180, 160, 100))
    draw_rect(surface, 4, 1, 2, 1, (200, 180, 120))

    return surface


# ============================================================================
# BACKGROUND ELEMENTS
# ============================================================================

def create_background_layers():
    """Create parallax background layer elements."""
    # Far trees
    far = create_surface(32, 48)
    draw_rect(far, 14, 30, 4, 18, COLORS['wood_dark'])
    draw_rect(far, 6, 10, 20, 25, (30, 55, 40))
    draw_rect(far, 10, 5, 12, 10, (35, 60, 45))
    draw_rect(far, 12, 0, 8, 8, (40, 65, 50))

    # Mid trees
    mid = create_surface(24, 64)
    draw_rect(mid, 10, 40, 4, 24, COLORS['wood'])
    draw_rect(mid, 4, 15, 16, 30, (40, 70, 50))
    draw_rect(mid, 6, 8, 12, 12, (50, 85, 60))
    draw_rect(mid, 8, 2, 8, 10, (55, 90, 65))

    # Near foliage
    near = create_surface(20, 40)
    draw_rect(near, 0, 10, 20, 30, (45, 80, 55))
    draw_rect(near, 2, 5, 16, 10, (55, 95, 65))
    draw_rect(near, 4, 0, 12, 8, (60, 100, 70))

    return far, mid, near


# ============================================================================
# MAIN GENERATION
# ============================================================================

def main():
    print("Generating sprites for Lost in the Jungle...")

    # Player
    print("  Creating player sprite sheet...")
    player_sheet = create_player_spritesheet()
    pygame.image.save(player_sheet, "assets/sprites/player.png")

    # Enemies
    print("  Creating enemy sprites...")
    snake_sheet = create_snake_spritesheet()
    pygame.image.save(snake_sheet, "assets/sprites/snake.png")

    boar_sheet = create_boar_spritesheet()
    pygame.image.save(boar_sheet, "assets/sprites/boar.png")

    insect_sheet = create_insect_spritesheet()
    pygame.image.save(insect_sheet, "assets/sprites/insects.png")

    soldier_sheet = create_soldier_spritesheet()
    pygame.image.save(soldier_sheet, "assets/sprites/soldier.png")

    # Tiles
    print("  Creating tile sprites...")
    ground = create_ground_tile()
    pygame.image.save(ground, "assets/tiles/ground.png")

    spikes = create_spike_tile()
    pygame.image.save(spikes, "assets/tiles/spikes.png")

    checkpoint = create_checkpoint_tile()
    pygame.image.save(checkpoint, "assets/tiles/checkpoint.png")

    exit_tile = create_exit_tile()
    pygame.image.save(exit_tile, "assets/tiles/exit.png")

    mud = create_mud_tile()
    pygame.image.save(mud, "assets/tiles/mud.png")

    quicksand = create_quicksand_tile()
    pygame.image.save(quicksand, "assets/tiles/quicksand.png")

    ladder = create_ladder_tile()
    pygame.image.save(ladder, "assets/tiles/ladder.png")

    crumbling = create_crumbling_platform_tile()
    pygame.image.save(crumbling, "assets/tiles/crumbling.png")

    # Hazards
    print("  Creating hazard sprites...")
    poison_plant = create_poison_plant_sprite()
    pygame.image.save(poison_plant, "assets/sprites/poison_plant.png")

    coconut = create_coconut_sprite()
    pygame.image.save(coconut, "assets/sprites/coconut.png")

    swinging_log = create_swinging_log_sprite()
    pygame.image.save(swinging_log, "assets/sprites/swinging_log.png")

    # Items
    print("  Creating item sprites...")
    bandage = create_bandage_sprite()
    pygame.image.save(bandage, "assets/sprites/bandage.png")

    antidote = create_antidote_sprite()
    pygame.image.save(antidote, "assets/sprites/antidote.png")

    ration = create_ration_sprite()
    pygame.image.save(ration, "assets/sprites/ration.png")

    health_pack = create_health_pack_sprite()
    pygame.image.save(health_pack, "assets/sprites/health_pack.png")

    dogtag = create_dogtag_sprite()
    pygame.image.save(dogtag, "assets/sprites/dogtag.png")

    # UI
    print("  Creating UI sprites...")
    heart_full, heart_empty = create_heart_sprites()
    pygame.image.save(heart_full, "assets/sprites/heart_full.png")
    pygame.image.save(heart_empty, "assets/sprites/heart_empty.png")

    poison_icon, bleed_icon = create_status_icons()
    pygame.image.save(poison_icon, "assets/sprites/poison_icon.png")
    pygame.image.save(bleed_icon, "assets/sprites/bleed_icon.png")

    bullet = create_bullet_sprite()
    pygame.image.save(bullet, "assets/sprites/bullet.png")

    # Background
    print("  Creating background elements...")
    far, mid, near = create_background_layers()
    pygame.image.save(far, "assets/sprites/bg_far.png")
    pygame.image.save(mid, "assets/sprites/bg_mid.png")
    pygame.image.save(near, "assets/sprites/bg_near.png")

    print("Done! All sprites created successfully.")
    print("\nSprite files created:")
    print("  - assets/sprites/player.png (20 frames)")
    print("  - assets/sprites/snake.png (8 frames)")
    print("  - assets/sprites/boar.png (10 frames)")
    print("  - assets/sprites/insects.png (4 frames)")
    print("  - assets/sprites/soldier.png (12 frames)")
    print("  - assets/tiles/*.png (8 tiles)")
    print("  - assets/sprites/*.png (items, hazards, UI)")


if __name__ == "__main__":
    main()
