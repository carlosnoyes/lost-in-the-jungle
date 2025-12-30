import pygame


class Animation:
    """Simple frame-based animation system."""

    def __init__(self, frames, frame_duration=0.1, loop=True):
        self.frames = frames
        self.frame_duration = frame_duration
        self.loop = loop
        self.current_frame = 0
        self.timer = 0.0
        self.finished = False

    def update(self, dt):
        if self.finished:
            return

        self.timer += dt
        if self.timer >= self.frame_duration:
            self.timer = 0.0
            self.current_frame += 1

            if self.current_frame >= len(self.frames):
                if self.loop:
                    self.current_frame = 0
                else:
                    self.current_frame = len(self.frames) - 1
                    self.finished = True

    def reset(self):
        self.current_frame = 0
        self.timer = 0.0
        self.finished = False

    def get_frame(self):
        return self.frames[self.current_frame]


class AnimationController:
    """Manages multiple animations and transitions between them."""

    def __init__(self):
        self.animations = {}
        self.current_animation = None
        self.flip_x = False

    def add(self, name, animation):
        self.animations[name] = animation
        if self.current_animation is None:
            self.current_animation = name

    def play(self, name, reset=False):
        if name not in self.animations:
            return

        if self.current_animation != name:
            self.current_animation = name
            self.animations[name].reset()
        elif reset:
            self.animations[name].reset()

    def update(self, dt):
        if self.current_animation:
            self.animations[self.current_animation].update(dt)

    def get_frame(self):
        if self.current_animation:
            frame = self.animations[self.current_animation].get_frame()
            if self.flip_x:
                return pygame.transform.flip(frame, True, False)
            return frame
        return None


def create_colored_frames(base_color, size, frame_count, variation=20):
    """Create simple colored rectangle frames for placeholder animations."""
    frames = []
    for i in range(frame_count):
        surface = pygame.Surface(size, pygame.SRCALPHA)
        # Vary the color slightly for each frame to show animation
        r = max(0, min(255, base_color[0] + (i * variation) - (frame_count * variation // 2)))
        g = max(0, min(255, base_color[1] + (i * variation) - (frame_count * variation // 2)))
        b = max(0, min(255, base_color[2] + (i * variation) - (frame_count * variation // 2)))
        surface.fill((r, g, b))
        frames.append(surface)
    return frames


def load_spritesheet(path, frame_width, frame_height, frame_count):
    """Load frames from a horizontal spritesheet."""
    try:
        sheet = pygame.image.load(path).convert_alpha()
        frames = []
        for i in range(frame_count):
            frame = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
            frame.blit(sheet, (0, 0), (i * frame_width, 0, frame_width, frame_height))
            frames.append(frame)
        return frames
    except pygame.error:
        # Return placeholder frames if spritesheet doesn't exist
        return create_colored_frames((100, 150, 100), (frame_width, frame_height), frame_count)
