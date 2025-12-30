import pygame


class SoundManager:
    """Manages all game sounds and music."""

    def __init__(self):
        self.sounds = {}
        self.music_playing = False
        self.sfx_volume = 0.7
        self.music_volume = 0.5
        self.initialized = False

        try:
            pygame.mixer.init()
            self.initialized = True
            self._create_placeholder_sounds()
        except pygame.error:
            print("Warning: Could not initialize audio. Running without sound.")

    def _create_placeholder_sounds(self):
        """Create simple beep sounds as placeholders."""
        if not self.initialized:
            return

        # We can't programmatically create sounds easily in pygame
        # So we'll just track what sounds WOULD play
        # In a real game, you'd load actual .wav or .ogg files

        self.sound_names = [
            "jump",
            "land",
            "hurt",
            "death",
            "attack",
            "enemy_hit",
            "enemy_death",
            "pickup_health",
            "pickup_item",
            "checkpoint",
            "level_complete",
        ]

    def load_sound(self, name, path):
        """Load a sound from file."""
        if not self.initialized:
            return

        try:
            sound = pygame.mixer.Sound(path)
            sound.set_volume(self.sfx_volume)
            self.sounds[name] = sound
        except pygame.error as e:
            print(f"Could not load sound {path}: {e}")

    def play(self, name):
        """Play a sound effect."""
        if not self.initialized:
            return

        if name in self.sounds:
            self.sounds[name].play()

    def play_music(self, path, loops=-1):
        """Play background music."""
        if not self.initialized:
            return

        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self.music_volume)
            pygame.mixer.music.play(loops)
            self.music_playing = True
        except pygame.error as e:
            print(f"Could not load music {path}: {e}")

    def stop_music(self):
        """Stop background music."""
        if not self.initialized:
            return

        pygame.mixer.music.stop()
        self.music_playing = False

    def pause_music(self):
        """Pause background music."""
        if not self.initialized:
            return

        pygame.mixer.music.pause()

    def unpause_music(self):
        """Unpause background music."""
        if not self.initialized:
            return

        pygame.mixer.music.unpause()

    def set_sfx_volume(self, volume):
        """Set sound effect volume (0.0 to 1.0)."""
        self.sfx_volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            sound.set_volume(self.sfx_volume)

    def set_music_volume(self, volume):
        """Set music volume (0.0 to 1.0)."""
        self.music_volume = max(0.0, min(1.0, volume))
        if self.initialized:
            pygame.mixer.music.set_volume(self.music_volume)
