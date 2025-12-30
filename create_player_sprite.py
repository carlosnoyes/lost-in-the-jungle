"""
Generate awesome pixel art character sprites for Lost in the Jungle.
Creates a jungle soldier character with detailed animations.
"""
import pygame
import os

pygame.init()

# Sprite dimensions
FRAME_WIDTH = 32
FRAME_HEIGHT = 32

# Colors - Jungle soldier palette
SKIN_LIGHT = (245, 215, 180)
SKIN = (220, 180, 140)
SKIN_DARK = (180, 140, 100)
HAIR = (60, 40, 20)
BANDANA_RED = (200, 40, 40)
BANDANA_DARK = (140, 20, 20)
SHIRT_GREEN = (80, 100, 60)
SHIRT_DARK = (50, 70, 40)
PANTS_BROWN = (100, 80, 50)
PANTS_DARK = (70, 50, 30)
BOOTS = (50, 35, 25)
KNIFE = (160, 160, 180)
KNIFE_HANDLE = (90, 60, 40)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
EYE = (40, 30, 20)


def draw_pixel(surface, x, y, color):
    """Draw a single pixel on the surface."""
    if 0 <= x < FRAME_WIDTH and 0 <= y < FRAME_HEIGHT:
        surface.set_at((x, y), color)


def draw_rect(surface, x, y, w, h, color):
    """Draw a filled rectangle."""
    for dy in range(h):
        for dx in range(w):
            draw_pixel(surface, x + dx, y + dy, color)


def draw_circle(surface, cx, cy, radius, color):
    """Draw a simple circle."""
    for y in range(-radius, radius + 1):
        for x in range(-radius, radius + 1):
            if x*x + y*y <= radius*radius:
                draw_pixel(surface, cx + x, cy + y, color)


def create_frame():
    """Create a blank transparent frame."""
    surface = pygame.Surface((FRAME_WIDTH, FRAME_HEIGHT), pygame.SRCALPHA)
    surface.fill((0, 0, 0, 0))
    return surface


def draw_soldier_base(surface, x_offset=0, y_offset=0, arm_left=0, arm_right=0, leg_left=0, leg_right=0, body_tilt=0):
    """
    Draw the base soldier character.
    x_offset, y_offset: position offsets
    arm_left, arm_right: arm rotation (-2 to 2)
    leg_left, leg_right: leg positions (-2 to 2)
    body_tilt: body lean (-1 to 1)
    """
    base_x = 16 + x_offset + body_tilt
    base_y = 8 + y_offset

    # Legs (back leg first)
    # Right leg (back)
    leg_y = base_y + 11
    draw_rect(surface, base_x + 1 + leg_right, leg_y, 3, 6, PANTS_BROWN)
    draw_rect(surface, base_x + 1 + leg_right, leg_y, 1, 6, PANTS_DARK)
    draw_rect(surface, base_x + 1 + leg_right, leg_y + 6, 3, 3, BOOTS)

    # Left leg (front)
    draw_rect(surface, base_x - 2 + leg_left, leg_y, 3, 6, PANTS_BROWN)
    draw_rect(surface, base_x - 2 + leg_left, leg_y, 1, 6, PANTS_DARK)
    draw_rect(surface, base_x - 2 + leg_left, leg_y + 6, 3, 3, BOOTS)

    # Body
    draw_rect(surface, base_x - 3, base_y + 6, 7, 6, SHIRT_GREEN)
    draw_rect(surface, base_x - 3, base_y + 6, 2, 6, SHIRT_DARK)  # Shading

    # Belt
    draw_rect(surface, base_x - 3, base_y + 11, 7, 1, PANTS_DARK)

    # Back arm
    arm_y = base_y + 7
    draw_rect(surface, base_x + 3 + arm_right, arm_y + arm_right, 2, 5, SKIN)
    draw_pixel(surface, base_x + 3 + arm_right, arm_y + arm_right, SKIN_DARK)

    # Head
    head_y = base_y
    # Face
    draw_rect(surface, base_x - 3, head_y, 7, 7, SKIN)
    # Shading
    draw_pixel(surface, base_x + 3, head_y + 1, SKIN_DARK)
    draw_pixel(surface, base_x + 3, head_y + 2, SKIN_DARK)
    draw_rect(surface, base_x - 3, head_y + 5, 7, 2, SKIN_DARK)

    # Eyes
    draw_pixel(surface, base_x - 1, head_y + 3, EYE)
    draw_pixel(surface, base_x + 2, head_y + 3, EYE)

    # Mouth
    draw_pixel(surface, base_x, head_y + 5, SKIN_DARK)
    draw_pixel(surface, base_x + 1, head_y + 5, SKIN_DARK)

    # Bandana
    draw_rect(surface, base_x - 3, head_y - 1, 7, 2, BANDANA_RED)
    draw_pixel(surface, base_x - 3, head_y - 1, BANDANA_DARK)
    draw_pixel(surface, base_x + 3, head_y - 1, BANDANA_DARK)
    # Bandana knot on side
    draw_pixel(surface, base_x + 4, head_y, BANDANA_RED)
    draw_pixel(surface, base_x + 4, head_y + 1, BANDANA_RED)
    draw_pixel(surface, base_x + 5, head_y + 1, BANDANA_RED)

    # Hair showing
    draw_rect(surface, base_x - 2, head_y, 5, 1, HAIR)

    # Front arm
    draw_rect(surface, base_x - 5 + arm_left, arm_y + arm_left, 2, 5, SKIN)
    draw_pixel(surface, base_x - 5 + arm_left, arm_y + arm_left, SKIN_DARK)


# IDLE ANIMATION (2 frames - subtle breathing)
def create_idle_frames():
    frames = []
    # Frame 1
    frame = create_frame()
    draw_soldier_base(frame, y_offset=0, arm_left=0, arm_right=0)
    frames.append(frame)

    # Frame 2 - slight breathing motion
    frame = create_frame()
    draw_soldier_base(frame, y_offset=1, arm_left=0, arm_right=0)
    frames.append(frame)

    return frames


# RUN ANIMATION (6 frames - running cycle)
def create_run_frames():
    frames = []

    # Frame 1 - left leg forward
    frame = create_frame()
    draw_soldier_base(frame, y_offset=0, arm_left=-2, arm_right=2, leg_left=2, leg_right=-2, body_tilt=1)
    frames.append(frame)

    # Frame 2
    frame = create_frame()
    draw_soldier_base(frame, y_offset=-1, arm_left=-1, arm_right=1, leg_left=1, leg_right=-1, body_tilt=1)
    frames.append(frame)

    # Frame 3 - contact position
    frame = create_frame()
    draw_soldier_base(frame, y_offset=0, arm_left=0, arm_right=0, leg_left=0, leg_right=0, body_tilt=0)
    frames.append(frame)

    # Frame 4 - right leg forward
    frame = create_frame()
    draw_soldier_base(frame, y_offset=0, arm_left=2, arm_right=-2, leg_left=-2, leg_right=2, body_tilt=-1)
    frames.append(frame)

    # Frame 5
    frame = create_frame()
    draw_soldier_base(frame, y_offset=-1, arm_left=1, arm_right=-1, leg_left=-1, leg_right=1, body_tilt=-1)
    frames.append(frame)

    # Frame 6 - contact position
    frame = create_frame()
    draw_soldier_base(frame, y_offset=0, arm_left=0, arm_right=0, leg_left=0, leg_right=0, body_tilt=0)
    frames.append(frame)

    return frames


# JUMP ANIMATION (1 frame)
def create_jump_frame():
    frame = create_frame()
    # Arms up, legs tucked
    draw_soldier_base(frame, y_offset=-1, arm_left=-3, arm_right=-3, leg_left=-1, leg_right=-1, body_tilt=0)
    return [frame]


# FALL ANIMATION (1 frame)
def create_fall_frame():
    frame = create_frame()
    # Arms out, one leg down
    draw_soldier_base(frame, y_offset=0, arm_left=-2, arm_right=2, leg_left=1, leg_right=2, body_tilt=0)
    return [frame]


# CLIMB ANIMATION (2 frames)
def create_climb_frames():
    frames = []

    # Frame 1 - reaching up
    frame = create_frame()
    draw_soldier_base(frame, y_offset=-1, arm_left=-3, arm_right=-3, leg_left=1, leg_right=-1)
    frames.append(frame)

    # Frame 2 - pulling up
    frame = create_frame()
    draw_soldier_base(frame, y_offset=1, arm_left=-1, arm_right=-1, leg_left=-1, leg_right=1)
    frames.append(frame)

    return frames


# ATTACK ANIMATION (3 frames - knife slash)
def create_attack_frames():
    frames = []

    # Frame 1 - wind up
    frame = create_frame()
    draw_soldier_base(frame, arm_left=-3, arm_right=-2, body_tilt=-1)
    # Knife behind
    draw_rect(frame, 10, 16, 4, 1, KNIFE)
    draw_rect(frame, 10, 17, 2, 2, KNIFE_HANDLE)
    frames.append(frame)

    # Frame 2 - slash
    frame = create_frame()
    draw_soldier_base(frame, arm_left=3, arm_right=0, body_tilt=1)
    # Knife extended
    draw_rect(frame, 22, 14, 5, 1, KNIFE)
    draw_rect(frame, 22, 15, 2, 2, KNIFE_HANDLE)
    # Slash effect
    for i in range(4):
        draw_pixel(frame, 20 + i, 13 + i, (200, 200, 220, 150))
    frames.append(frame)

    # Frame 3 - follow through
    frame = create_frame()
    draw_soldier_base(frame, arm_left=2, arm_right=0, body_tilt=0)
    draw_rect(frame, 20, 16, 4, 1, KNIFE)
    draw_rect(frame, 20, 17, 2, 2, KNIFE_HANDLE)
    frames.append(frame)

    return frames


# HURT ANIMATION (1 frame)
def create_hurt_frame():
    frame = create_frame()
    # Recoiling back
    draw_soldier_base(frame, x_offset=-2, arm_left=-2, arm_right=-1, body_tilt=-2)
    return [frame]


# DEATH ANIMATION (4 frames)
def create_death_frames():
    frames = []

    # Frame 1 - staggering
    frame = create_frame()
    draw_soldier_base(frame, y_offset=0, arm_left=-1, arm_right=-1, body_tilt=-1)
    frames.append(frame)

    # Frame 2 - falling
    frame = create_frame()
    draw_soldier_base(frame, y_offset=2, arm_left=-2, arm_right=-2, leg_left=1, body_tilt=-2)
    frames.append(frame)

    # Frame 3 - on ground
    frame = create_frame()
    base_x, base_y = 16, 18
    # Body horizontal
    draw_rect(frame, base_x - 6, base_y, 8, 4, SHIRT_GREEN)
    draw_rect(frame, base_x - 6, base_y, 2, 4, SHIRT_DARK)
    # Head
    draw_rect(frame, base_x - 8, base_y, 4, 4, SKIN)
    draw_rect(frame, base_x - 8, base_y, 1, 1, BANDANA_RED)
    draw_rect(frame, base_x - 7, base_y, 2, 1, BANDANA_RED)
    # Legs
    draw_rect(frame, base_x + 2, base_y + 1, 4, 3, PANTS_BROWN)
    frames.append(frame)

    # Frame 4 - same as frame 3 (holding)
    frames.append(frame.copy())

    return frames


def create_spritesheet():
    """Create a complete spritesheet with all animations."""
    animations = {
        'idle': create_idle_frames(),
        'run': create_run_frames(),
        'jump': create_jump_frame(),
        'fall': create_fall_frame(),
        'climb': create_climb_frames(),
        'attack': create_attack_frames(),
        'hurt': create_hurt_frame(),
        'death': create_death_frames()
    }

    # Calculate total frames
    total_frames = sum(len(frames) for frames in animations.values())

    # Create spritesheet surface
    sheet_width = FRAME_WIDTH * total_frames
    sheet_height = FRAME_HEIGHT
    sheet = pygame.Surface((sheet_width, sheet_height), pygame.SRCALPHA)
    sheet.fill((0, 0, 0, 0))

    # Blit all frames
    x_pos = 0
    frame_map = {}

    for anim_name, frames in animations.items():
        start_frame = x_pos // FRAME_WIDTH
        for frame in frames:
            sheet.blit(frame, (x_pos, 0))
            x_pos += FRAME_WIDTH
        end_frame = (x_pos // FRAME_WIDTH) - 1
        frame_map[anim_name] = (start_frame, len(frames))

    return sheet, frame_map


def main():
    # Create output directory
    os.makedirs('assets/sprites', exist_ok=True)

    # Generate spritesheet
    print("Creating awesome jungle soldier sprite...")
    sheet, frame_map = create_spritesheet()

    # Save spritesheet
    output_path = 'assets/sprites/player.png'
    pygame.image.save(sheet, output_path)

    print(f"[OK] Sprite sheet saved to: {output_path}")
    print("\nAnimation frame map:")
    for anim_name, (start, count) in frame_map.items():
        print(f"  {anim_name}: {count} frames (starting at frame {start})")

    # Save frame map to a text file
    with open('assets/sprites/player_animations.txt', 'w') as f:
        f.write("# Player Animation Frame Map\n")
        f.write(f"# Frame size: {FRAME_WIDTH}x{FRAME_HEIGHT}\n\n")
        for anim_name, (start, count) in frame_map.items():
            f.write(f"{anim_name}: start={start}, count={count}\n")

    print("[OK] Animation data saved to: assets/sprites/player_animations.txt")
    print("\nDone! Your character looks AWESOME!")


if __name__ == '__main__':
    main()
