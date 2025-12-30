import pygame

from settings import (
    RENDER_WIDTH,
    RENDER_HEIGHT,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    TILE_DIR,
    SPRITE_DIR,
    LEVELS,
)
from player import Player
from level import Level
from camera import Camera
from ui import HUD, PauseMenu, GameOverScreen, LevelCompleteScreen, LevelSelectMenu
from effects import ParticleSystem, ScreenShake, DamageFlash, ParallaxBackground
from sound import SoundManager
from tilemap import Tilemap


class GameState:
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    LEVEL_COMPLETE = "level_complete"
    TITLE = "title"
    LEVEL_SELECT = "level_select"


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Lost in the Jungle")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
        self.render_surface = pygame.Surface((RENDER_WIDTH, RENDER_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        # Game state
        self.state = GameState.TITLE
        self.current_level_index = 0
        self.lives = 3

        # Load tile images
        self.tiles = self._load_tiles()

        # Load player image (with fallback)
        try:
            self.player_image = pygame.image.load(f"{SPRITE_DIR}/player.png").convert_alpha()
        except pygame.error:
            # Create a placeholder player sprite
            self.player_image = pygame.Surface((32, 32), pygame.SRCALPHA)
            # Body
            pygame.draw.rect(self.player_image, (80, 120, 80), (8, 8, 16, 20))
            # Head
            pygame.draw.ellipse(self.player_image, (180, 150, 120), (10, 2, 12, 12))
            # Helmet
            pygame.draw.arc(self.player_image, (60, 80, 60), (9, 0, 14, 10), 0, 3.14, 2)

        # Initialize level, player, camera
        self._load_level(self.current_level_index)

        # UI elements
        self.hud = HUD()
        self.pause_menu = PauseMenu(RENDER_WIDTH, RENDER_HEIGHT)
        self.game_over_screen = GameOverScreen(RENDER_WIDTH, RENDER_HEIGHT)
        self.level_complete_screen = LevelCompleteScreen(RENDER_WIDTH, RENDER_HEIGHT)
        self.level_select_menu = LevelSelectMenu(RENDER_WIDTH, RENDER_HEIGHT, len(LEVELS))

        # Effects
        self.particles = ParticleSystem()
        self.screen_shake = ScreenShake()
        self.damage_flash = DamageFlash()
        self.background = ParallaxBackground(RENDER_WIDTH * 4, RENDER_HEIGHT)

        # Sound
        self.sound = SoundManager()

        # Title screen timer
        self.title_timer = 0.0

        # Fonts
        self.title_font = pygame.font.Font(None, 32)
        self.font = pygame.font.Font(None, 16)
        self.small_font = pygame.font.Font(None, 14)

    def _load_tiles(self):
        """Load all tile images, falling back to generated tiles if files don't exist."""
        tiles = {}
        tile_files = {
            "#": "ground.png",
            "S": "spikes.png",
            "C": "checkpoint.png",
            "E": "exit.png",
        }

        # Generate fallback tiles
        generated_tiles = Tilemap.generate_all_tiles()

        for char, filename in tile_files.items():
            try:
                tiles[char] = pygame.image.load(f"{TILE_DIR}/{filename}").convert_alpha()
            except pygame.error:
                # Use generated tile as fallback
                if char in generated_tiles:
                    tiles[char] = generated_tiles[char]
                else:
                    # Ultimate fallback - colored rectangle
                    surface = pygame.Surface((16, 16))
                    if char == "#":
                        surface.fill((80, 60, 40))
                    elif char == "S":
                        surface.fill((150, 50, 50))
                    elif char == "C":
                        surface.fill((255, 200, 50))
                    elif char == "E":
                        surface.fill((50, 200, 50))
                    else:
                        surface.fill((100, 100, 100))
                    tiles[char] = surface

        return tiles

    def _load_level(self, level_index):
        """Load a level by index."""
        if level_index >= len(LEVELS):
            # Game complete!
            self.state = GameState.TITLE
            self.current_level_index = 0
            return

        level_data = LEVELS[level_index]
        self.level = Level(level_data, self.tiles)
        self.player = Player(self.level.spawn_pos, self.player_image)
        self.camera = Camera(self.level.pixel_width, self.level.pixel_height)
        self.current_level_index = level_index

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.render()

        pygame.quit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if self.state == GameState.TITLE:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        self.state = GameState.PLAYING
                        self._load_level(0)
                        self.lives = 3
                    elif event.key == pygame.K_1:
                        self.state = GameState.LEVEL_SELECT
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False

            elif self.state == GameState.LEVEL_SELECT:
                result = self.level_select_menu.handle_input(event)
                if result == "back":
                    self.state = GameState.TITLE
                elif result is not None:
                    # Start the selected level
                    self._load_level(result)
                    self.lives = 3
                    self.state = GameState.PLAYING

            elif self.state == GameState.PLAYING:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = GameState.PAUSED
                    self.sound.pause_music()

            elif self.state == GameState.PAUSED:
                action = self.pause_menu.handle_input(event)
                if action == "resume":
                    self.state = GameState.PLAYING
                    self.sound.unpause_music()
                elif action == "restart_level":
                    self._load_level(self.current_level_index)
                    self.state = GameState.PLAYING
                elif action == "quit":
                    self.state = GameState.TITLE

            elif self.state == GameState.GAME_OVER:
                action = self.game_over_screen.handle_input(event)
                if action == "try_again":
                    self._load_level(self.current_level_index)
                    self.lives = 3
                    self.state = GameState.PLAYING
                    self.game_over_screen.timer = 0
                elif action == "quit":
                    self.state = GameState.TITLE
                    self.game_over_screen.timer = 0

            elif self.state == GameState.LEVEL_COMPLETE:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        self._load_level(self.current_level_index + 1)
                        self.state = GameState.PLAYING
                        self.level_complete_screen.timer = 0

    def update(self, dt):
        if self.state == GameState.TITLE:
            self.title_timer += dt

        elif self.state == GameState.PLAYING:
            # Get solids including crumbling platforms
            solids = self.level.get_solid_rects()

            # Update player
            old_health = self.player.health
            self.player.update(dt, solids, self.particles, self.level.pixel_height)

            # Check if player took damage
            if self.player.health < old_health:
                self.screen_shake.shake(4, 0.2)
                self.damage_flash.flash()
                self.particles.spawn_blood(self.player.rect.centerx, self.player.rect.centery)
                self.sound.play("hurt")

            # Update level (enemies, hazards, items)
            self.level.update(dt, self.player, self.particles)

            # Check for death
            if self.player.health <= 0:
                self.lives -= 1
                if self.lives <= 0:
                    self.state = GameState.GAME_OVER
                    self.sound.play("death")
                else:
                    self.player.respawn(self.player.checkpoint_pos)
                    self.level.reset()
                    self.screen_shake.shake(6, 0.3)

            # Check if player fell into a pit
            if self.player.fell_in_pit:
                self.lives -= 1
                if self.lives <= 0:
                    self.state = GameState.GAME_OVER
                    self.sound.play("death")
                else:
                    self.player.respawn(self.player.checkpoint_pos)
                    self.level.reset()
                    self.screen_shake.shake(6, 0.3)

            # Check for level complete
            if self.player.reached_exit:
                self.state = GameState.LEVEL_COMPLETE
                self.sound.play("level_complete")

            # Update camera
            self.camera.update(self.player.rect, self.player.vel.x,
                             self.level.pixel_width, self.level.pixel_height)

            # Update effects
            self.particles.update(dt)
            self.screen_shake.update(dt)
            self.damage_flash.update(dt)

        elif self.state == GameState.PAUSED:
            pass  # Nothing to update

        elif self.state == GameState.GAME_OVER:
            self.game_over_screen.update(dt)

        elif self.state == GameState.LEVEL_COMPLETE:
            self.level_complete_screen.update(dt)

    def render(self):
        if self.state == GameState.TITLE:
            self._render_title()
        elif self.state == GameState.LEVEL_SELECT:
            self._render_level_select()
        else:
            self._render_game()

        # Apply screen shake
        shake_x, shake_y = self.screen_shake.get_offset()

        # Get current window size and scale to fit
        window_size = self.screen.get_size()
        scaled = pygame.transform.scale(self.render_surface, window_size)
        self.screen.fill((0, 0, 0))

        # Calculate scaling factor for screen shake
        scale_factor = window_size[0] / RENDER_WIDTH
        self.screen.blit(scaled, (shake_x * scale_factor, shake_y * scale_factor))
        pygame.display.flip()

    def _render_title(self):
        self.render_surface.fill((15, 25, 20))

        # Draw some jungle background elements
        self.background.draw(self.render_surface, self.camera)

        # Title
        self._draw_title_text("LOST IN THE JUNGLE", RENDER_WIDTH // 2, 40, (100, 180, 100))

        # Subtitle
        self._draw_text("A Jungle Survival Platformer", RENDER_WIDTH // 2, 70, (80, 120, 80))

        # Blinking "Press Start"
        if int(self.title_timer * 2) % 2 == 0:
            self._draw_text("Press SPACE to Start", RENDER_WIDTH // 2, 120, (200, 200, 150))

        # Level select option
        self._draw_text("Press 1 for Level Select", RENDER_WIDTH // 2, 135, (150, 200, 150))

        # Controls info
        self._draw_text("WASD / Arrows - Move", RENDER_WIDTH // 2, 150, (100, 100, 80))
        self._draw_text("SPACE - Jump  |  SHIFT - Run", RENDER_WIDTH // 2, 160, (100, 100, 80))
        self._draw_text("J - Attack  |  ESC - Pause", RENDER_WIDTH // 2, 170, (100, 100, 80))

    def _render_level_select(self):
        self.render_surface.fill((15, 25, 20))

        # Draw background
        self.background.draw(self.render_surface, self.camera)

        # Draw level select menu
        self.level_select_menu.draw(self.render_surface)

    def _render_game(self):
        # Draw parallax background
        self.background.draw(self.render_surface, self.camera)

        # Draw level
        self.level.draw(self.render_surface, self.camera)

        # Draw player
        self.player.draw(self.render_surface, self.camera)

        # Draw particles
        self.particles.draw(self.render_surface, self.camera)

        # Draw damage flash
        self.damage_flash.draw(self.render_surface)

        # Draw HUD
        self.hud.draw(self.render_surface, self.player)

        # Draw lives counter
        self._draw_lives()

        # Draw level indicator
        self._draw_level_indicator()

        # Draw overlays based on state
        if self.state == GameState.PAUSED:
            self.pause_menu.draw(self.render_surface)
        elif self.state == GameState.GAME_OVER:
            self.game_over_screen.draw(self.render_surface)
        elif self.state == GameState.LEVEL_COMPLETE:
            self.level_complete_screen.draw(self.render_surface)

    def _draw_lives(self):
        """Draw remaining lives in top right."""
        x = RENDER_WIDTH - 40
        y = 6
        text = self.small_font.render(f"x{self.lives}", True, (200, 200, 200))
        self.render_surface.blit(text, (x, y))

    def _draw_level_indicator(self):
        """Draw current level number."""
        x = RENDER_WIDTH - 40
        y = 16
        text = self.small_font.render(f"L{self.current_level_index + 1}", True, (150, 150, 150))
        self.render_surface.blit(text, (x, y))

    def _draw_title_text(self, text, x, y, color):
        """Draw large title text."""
        rendered = self.title_font.render(text, True, color)
        text_rect = rendered.get_rect(center=(x, y))
        self.render_surface.blit(rendered, text_rect)

    def _draw_text(self, text, x, y, color):
        """Draw regular text."""
        rendered = self.font.render(text, True, color)
        text_rect = rendered.get_rect(center=(x, y))
        self.render_surface.blit(rendered, text_rect)

    def _draw_small_text(self, text, x, y, color):
        """Draw small text."""
        rendered = self.small_font.render(text, True, color)
        self.render_surface.blit(rendered, (x, y))
