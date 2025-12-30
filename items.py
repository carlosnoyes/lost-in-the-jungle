import pygame
import math


class Item:
    """Base class for collectible items."""

    def __init__(self, pos, size=(12, 12)):
        self.rect = pygame.Rect(pos[0], pos[1], size[0], size[1])
        self.collected = False
        self.bob_timer = 0.0
        self.bob_offset = 0

    def update(self, dt, player):
        if self.collected:
            return True  # Remove item

        self.bob_timer += dt
        self.bob_offset = int(math.sin(self.bob_timer * 4) * 2)

        if self.rect.colliderect(player.rect):
            self._apply_effect(player)
            self.collected = True
            return True

        return False

    def _apply_effect(self, player):
        """Override in subclasses."""
        pass

    def draw(self, surface, camera):
        if self.collected:
            return

        cam_x, cam_y = camera.offset
        x = self.rect.x - cam_x
        y = self.rect.y - cam_y + self.bob_offset

        self._draw_item(surface, x, y)

    def _draw_item(self, surface, x, y):
        """Override in subclasses."""
        pygame.draw.rect(surface, (200, 200, 200), (x, y, self.rect.width, self.rect.height))


class Bandage(Item):
    """Stops bleeding effect."""

    def _apply_effect(self, player):
        player.remove_status("bleed")

    def _draw_item(self, surface, x, y):
        # White bandage roll
        pygame.draw.rect(surface, (240, 240, 240), (x, y, 12, 10))
        pygame.draw.rect(surface, (200, 200, 200), (x + 2, y + 2, 8, 6))
        # Red cross
        pygame.draw.rect(surface, (200, 60, 60), (x + 5, y + 1, 2, 8))
        pygame.draw.rect(surface, (200, 60, 60), (x + 2, y + 4, 8, 2))


class Antidote(Item):
    """Cures poison effect."""

    def _apply_effect(self, player):
        player.remove_status("poison")

    def _draw_item(self, surface, x, y):
        # Green potion bottle
        pygame.draw.rect(surface, (80, 80, 80), (x + 4, y, 4, 3))  # Cork
        pygame.draw.rect(surface, (60, 160, 80), (x + 2, y + 3, 8, 9))  # Bottle
        pygame.draw.rect(surface, (100, 200, 120), (x + 4, y + 5, 4, 5))  # Highlight


class Ration(Item):
    """Restores 1 HP."""

    def __init__(self, pos, heal_amount=1):
        super().__init__(pos)
        self.heal_amount = heal_amount

    def _apply_effect(self, player):
        if hasattr(player, 'heal'):
            player.heal(self.heal_amount)
        else:
            player.health = min(player.max_health, player.health + self.heal_amount)

    def _draw_item(self, surface, x, y):
        # Brown ration box
        pygame.draw.rect(surface, (120, 90, 60), (x, y + 2, 12, 8))
        pygame.draw.rect(surface, (100, 70, 40), (x + 2, y + 4, 8, 4))
        # Star emblem
        pygame.draw.circle(surface, (180, 160, 100), (x + 6, y + 6), 2)


class Ammo(Item):
    """Adds ammo for gun (if player has gun)."""

    def __init__(self, pos, amount=6):
        super().__init__(pos)
        self.amount = amount

    def _apply_effect(self, player):
        if hasattr(player, 'ammo'):
            player.ammo += self.amount

    def _draw_item(self, surface, x, y):
        # Ammo box
        pygame.draw.rect(surface, (80, 80, 60), (x, y + 2, 12, 8))
        # Bullets
        for i in range(3):
            pygame.draw.rect(surface, (180, 150, 60), (x + 2 + i * 3, y + 4, 2, 4))


class Dogtag(Item):
    """Collectible dogtag - for scoring/secrets."""

    def __init__(self, pos):
        super().__init__(pos, (8, 12))
        self.shine_timer = 0.0

    def update(self, dt, player):
        self.shine_timer += dt
        return super().update(dt, player)

    def _apply_effect(self, player):
        if hasattr(player, 'dogtags'):
            player.dogtags += 1

    def _draw_item(self, surface, x, y):
        # Chain
        pygame.draw.circle(surface, (150, 150, 150), (x + 4, y), 2)
        pygame.draw.line(surface, (120, 120, 120), (x + 4, y + 2), (x + 4, y + 4), 1)

        # Dog tag
        pygame.draw.ellipse(surface, (180, 180, 180), (x, y + 4, 8, 10))

        # Shine effect
        if int(self.shine_timer * 2) % 4 == 0:
            pygame.draw.line(surface, (255, 255, 255), (x + 2, y + 6), (x + 5, y + 9), 1)


class HealthPack(Item):
    """Full health restore - rare item."""

    def __init__(self, pos):
        super().__init__(pos, (14, 14))

    def _apply_effect(self, player):
        if hasattr(player, 'heal'):
            player.heal(player.max_health)
        else:
            player.health = player.max_health

    def _draw_item(self, surface, x, y):
        # White box with red cross
        pygame.draw.rect(surface, (240, 240, 240), (x, y, 14, 14))
        pygame.draw.rect(surface, (220, 220, 220), (x + 1, y + 1, 12, 12))
        # Red cross
        pygame.draw.rect(surface, (200, 60, 60), (x + 6, y + 2, 2, 10))
        pygame.draw.rect(surface, (200, 60, 60), (x + 2, y + 6, 10, 2))


class Checkpoint(Item):
    """Checkpoint marker - saves player position."""

    def __init__(self, pos):
        super().__init__(pos, (16, 24))
        self.activated = False
        self.flame_timer = 0.0

    def update(self, dt, player):
        self.bob_timer += dt
        self.flame_timer += dt

        if self.rect.colliderect(player.rect) and not self.activated:
            self.activated = True
            player.checkpoint_pos = (self.rect.x, self.rect.y - player.rect.height)
            return False  # Don't remove checkpoints

        return False

    def _draw_item(self, surface, x, y):
        # Torch post
        pygame.draw.rect(surface, (100, 70, 40), (x + 6, y + 8, 4, 16))

        # Flame or unlit bowl
        if self.activated:
            # Animated flame
            flame_offset = int(math.sin(self.flame_timer * 10) * 2)
            pygame.draw.ellipse(surface, (255, 200, 60),
                              (x + 4 + flame_offset, y, 8, 10))
            pygame.draw.ellipse(surface, (255, 100, 30),
                              (x + 5 + flame_offset, y + 2, 6, 6))
        else:
            pygame.draw.ellipse(surface, (60, 50, 40), (x + 4, y + 4, 8, 6))
