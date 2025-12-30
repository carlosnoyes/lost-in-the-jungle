import pygame
import math


class HUD:
    """Heads-up display for player stats."""

    def __init__(self):
        self.font = pygame.font.Font(None, 16)  # Use built-in font
        self.heart_full = self._load_or_create_heart(True)
        self.heart_empty = self._load_or_create_heart(False)
        self.status_icons = self._load_or_create_status_icons()

    def _load_or_create_heart(self, filled):
        """Try to load heart sprite, fall back to creating one."""
        filename = 'assets/sprites/heart_full.png' if filled else 'assets/sprites/heart_empty.png'
        try:
            return pygame.image.load(filename).convert_alpha()
        except Exception:
            return self._create_heart(filled)

    def _load_or_create_status_icons(self):
        """Try to load status icons, fall back to creating them."""
        icons = {}
        try:
            icons['poison'] = pygame.image.load('assets/sprites/poison_icon.png').convert_alpha()
        except Exception:
            icons['poison'] = self._create_status_icon('poison')
        try:
            icons['bleed'] = pygame.image.load('assets/sprites/bleed_icon.png').convert_alpha()
        except Exception:
            icons['bleed'] = self._create_status_icon('bleed')
        return icons

    def _create_status_icon(self, icon_type):
        """Create a status icon."""
        surface = pygame.Surface((10, 10), pygame.SRCALPHA)
        if icon_type == 'poison':
            pygame.draw.circle(surface, (100, 180, 70), (5, 5), 4)
        elif icon_type == 'bleed':
            pygame.draw.polygon(surface, (180, 50, 50), [(5, 1), (8, 6), (5, 9), (2, 6)])
        return surface

    def _create_heart(self, filled):
        """Create a pixel heart sprite."""
        surface = pygame.Surface((9, 8), pygame.SRCALPHA)
        if filled:
            color = (200, 50, 50)
            highlight = (255, 100, 100)
        else:
            color = (80, 40, 40)
            highlight = (100, 60, 60)

        # Heart shape (pixel by pixel)
        # Row 0:  ## ##
        # Row 1: #######
        # Row 2: #######
        # Row 3:  #####
        # Row 4:   ###
        # Row 5:    #
        pixels = [
            (1, 0), (2, 0), (6, 0), (7, 0),
            (0, 1), (1, 1), (2, 1), (3, 1), (5, 1), (6, 1), (7, 1), (8, 1),
            (0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (6, 2), (7, 2), (8, 2),
            (1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (6, 3), (7, 3),
            (2, 4), (3, 4), (4, 4), (5, 4), (6, 4),
            (3, 5), (4, 5), (5, 5),
            (4, 6),
        ]
        for x, y in pixels:
            surface.set_at((x, y), color)

        # Highlight
        highlights = [(1, 1), (2, 1), (1, 2)]
        for x, y in highlights:
            surface.set_at((x, y), highlight)

        return surface

    def _create_status_icons(self):
        """Create status effect icons."""
        icons = {}

        # Poison icon (green skull)
        poison = pygame.Surface((8, 8), pygame.SRCALPHA)
        poison.fill((0, 0, 0, 0))
        pygame.draw.circle(poison, (80, 180, 80), (4, 3), 3)
        pygame.draw.rect(poison, (80, 180, 80), (2, 5, 4, 3))
        icons['poison'] = poison

        # Bleed icon (red drops)
        bleed = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.polygon(bleed, (180, 50, 50), [(4, 0), (7, 5), (4, 7), (1, 5)])
        icons['bleed'] = bleed

        return icons

    def draw(self, surface, player):
        """Draw the complete HUD."""
        # Health hearts
        for i in range(player.max_health):
            x = 6 + i * 11
            y = 6
            if i < player.health:
                surface.blit(self.heart_full, (x, y))
            else:
                surface.blit(self.heart_empty, (x, y))

        # Status effects
        status_x = 6
        status_y = 18
        for effect_name in player.status_effects:
            if effect_name in self.status_icons:
                icon = self.status_icons[effect_name]
                surface.blit(icon, (status_x, status_y))
                status_x += 10

        # Dogtags collected (if any)
        if player.dogtags > 0:
            self._draw_dogtag_count(surface, player.dogtags)

    def _draw_dogtag_count(self, surface, count):
        """Draw dogtag counter in top right."""
        x = 290
        y = 6
        # Simple dogtag icon
        pygame.draw.ellipse(surface, (180, 180, 180), (x, y, 6, 8))
        # Count text
        text = self.font.render(str(count), True, (255, 255, 255))
        surface.blit(text, (x + 10, y))



class PauseMenu:
    """Pause menu overlay."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.selected = 0
        self.options = ["Resume", "Restart Level", "Quit"]
        self.font = pygame.font.Font(None, 20)
        self.title_font = pygame.font.Font(None, 28)

    def handle_input(self, event):
        """Handle menu input. Returns action string or None."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP or event.key == pygame.K_w:
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                return self.options[self.selected].lower().replace(" ", "_")
            elif event.key == pygame.K_ESCAPE:
                return "resume"
        return None

    def draw(self, surface):
        # Darken background
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        # Title
        title_text = self.title_font.render("PAUSED", True, (255, 255, 255))
        title_rect = title_text.get_rect(center=(self.width // 2, 50))
        surface.blit(title_text, title_rect)

        # Options
        for i, option in enumerate(self.options):
            y = 90 + i * 20
            color = (255, 255, 100) if i == self.selected else (180, 180, 180)
            prefix = "> " if i == self.selected else "  "
            text = self.font.render(prefix + option, True, color)
            text_rect = text.get_rect(center=(self.width // 2, y))
            surface.blit(text, text_rect)


class GameOverScreen:
    """Game over overlay."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.timer = 0.0
        self.options = ["Try Again", "Quit"]
        self.selected = 0
        self.font = pygame.font.Font(None, 20)
        self.title_font = pygame.font.Font(None, 32)

    def update(self, dt):
        self.timer += dt

    def handle_input(self, event):
        if self.timer < 1.0:
            return None

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP or event.key == pygame.K_w:
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                return self.options[self.selected].lower().replace(" ", "_")
        return None

    def draw(self, surface):
        # Red tint overlay
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        alpha = min(180, int(self.timer * 200))
        overlay.fill((60, 0, 0, alpha))
        surface.blit(overlay, (0, 0))

        if self.timer > 0.5:
            # "YOU DIED" text
            text = self.title_font.render("YOU DIED", True, (200, 50, 50))
            text_rect = text.get_rect(center=(self.width // 2, 60))
            surface.blit(text, text_rect)

        if self.timer > 1.0:
            # Options
            for i, option in enumerate(self.options):
                y = 100 + i * 20
                color = (255, 255, 100) if i == self.selected else (150, 150, 150)
                prefix = "> " if i == self.selected else "  "
                text = self.font.render(prefix + option, True, color)
                text_rect = text.get_rect(center=(self.width // 2, y))
                surface.blit(text, text_rect)


class LevelCompleteScreen:
    """Level complete overlay."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.timer = 0.0
        self.font = pygame.font.Font(None, 28)

    def update(self, dt):
        self.timer += dt

    def draw(self, surface):
        # Green tint
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        alpha = min(150, int(self.timer * 150))
        overlay.fill((0, 40, 0, alpha))
        surface.blit(overlay, (0, 0))

        if self.timer > 0.3:
            text = self.font.render("LEVEL COMPLETE", True, (100, 255, 100))
            text_rect = text.get_rect(center=(self.width // 2, 70))
            surface.blit(text, text_rect)


class LevelSelectMenu:
    """Level select menu overlay."""

    def __init__(self, width, height, num_levels):
        self.width = width
        self.height = height
        self.num_levels = num_levels
        self.selected = 0
        self.font = pygame.font.Font(None, 20)
        self.title_font = pygame.font.Font(None, 28)

    def handle_input(self, event):
        """Handle menu input. Returns selected level index or None."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP or event.key == pygame.K_w:
                self.selected = (self.selected - 1) % self.num_levels
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                self.selected = (self.selected + 1) % self.num_levels
            elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                self.selected = (self.selected - 1) % self.num_levels
            elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                self.selected = (self.selected + 1) % self.num_levels
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                return self.selected
            elif event.key == pygame.K_ESCAPE:
                return "back"
        return None

    def draw(self, surface):
        # Darken background
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        # Title
        title_text = self.title_font.render("SELECT LEVEL", True, (100, 255, 100))
        title_rect = title_text.get_rect(center=(self.width // 2, 30))
        surface.blit(title_text, title_rect)

        # Level options in a grid
        levels_per_row = 3
        start_y = 70
        spacing_x = 80
        spacing_y = 35

        for i in range(self.num_levels):
            row = i // levels_per_row
            col = i % levels_per_row

            x = self.width // 2 - spacing_x + col * spacing_x
            y = start_y + row * spacing_y

            # Highlight selected level
            if i == self.selected:
                color = (255, 255, 100)
                prefix = "> "
                # Draw selection box
                box_rect = pygame.Rect(x - 25, y - 10, 50, 20)
                pygame.draw.rect(surface, (100, 100, 50), box_rect, 2)
            else:
                color = (180, 180, 180)
                prefix = ""

            # Draw level number
            text = self.font.render(f"{prefix}Level {i + 1}", True, color)
            text_rect = text.get_rect(center=(x, y))
            surface.blit(text, text_rect)

        # Instructions at bottom
        instructions = self.font.render("ESC - Back", True, (150, 150, 150))
        instructions_rect = instructions.get_rect(center=(self.width // 2, self.height - 20))
        surface.blit(instructions, instructions_rect)


def draw_hud(surface, player):
    """Legacy function for backwards compatibility."""
    hud = HUD()
    hud.draw(surface, player)
