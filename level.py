import pygame

from settings import TILE_SIZE
from hazard import Mud, Quicksand, CrumblingPlatform, Ladder, PoisonPlant, FallingCoconut, SwingingLog
from enemy import Snake, Boar, InsectSwarm, Soldier
from items import Bandage, Antidote, Ration, HealthPack, Dogtag


class Level:
    def __init__(self, data, tiles):
        self.tiles = tiles
        width = max(len(row) for row in data)
        self.map = [row.ljust(width, ".") for row in data]
        self.width = width
        self.height = len(self.map)
        self.pixel_width = self.width * TILE_SIZE
        self.pixel_height = self.height * TILE_SIZE

        self.solid_rects = []
        self.spike_rects = []
        self.checkpoint_rect = None
        self.exit_rect = None
        self.checkpoint_pos = (TILE_SIZE, TILE_SIZE)
        self.spawn_pos = (TILE_SIZE * 2, TILE_SIZE * 2)

        # New entity lists
        self.hazards = []
        self.enemies = []
        self.items = []
        self.crumbling_platforms = []

        self._build()

    def _build(self):
        for y, row in enumerate(self.map):
            for x, char in enumerate(row):
                pos = (x * TILE_SIZE, y * TILE_SIZE)
                rect = pygame.Rect(pos[0], pos[1], TILE_SIZE, TILE_SIZE)

                if char == "#":
                    self.solid_rects.append(rect)
                elif char == "S":
                    self.spike_rects.append(rect)
                elif char == "C":
                    self.checkpoint_rect = rect
                elif char == "E":
                    self.exit_rect = rect
                # Hazards
                elif char == "M":
                    self.hazards.append(Mud(rect))
                elif char == "Q":
                    self.hazards.append(Quicksand(rect))
                elif char == "P":
                    self.crumbling_platforms.append(CrumblingPlatform(rect))
                elif char == "L":
                    self.hazards.append(Ladder(rect))
                elif char == "V":
                    self.hazards.append(PoisonPlant(rect))
                elif char == "O":
                    self.hazards.append(FallingCoconut(pos))
                elif char == "T":
                    self.hazards.append(SwingingLog(pos, 48))
                # Enemies
                elif char == "s":
                    self.enemies.append(Snake(pos))
                elif char == "b":
                    self.enemies.append(Boar(pos))
                elif char == "i":
                    self.enemies.append(InsectSwarm(pos))
                elif char == "g":  # 'g' for guard/soldier
                    self.enemies.append(Soldier(pos))
                # Items
                elif char == "!":
                    self.items.append(Bandage(pos))
                elif char == "@":
                    self.items.append(Antidote(pos))
                elif char == "$":
                    self.items.append(Ration(pos))
                elif char == "+":
                    self.items.append(HealthPack(pos))
                elif char == "*":
                    self.items.append(Dogtag(pos))

        if self.checkpoint_rect:
            self.checkpoint_pos = self.checkpoint_rect.topleft
            self.spawn_pos = (self.checkpoint_pos[0], self.checkpoint_pos[1] - TILE_SIZE)

    def get_solid_rects(self):
        """Return all solid collision rects including active crumbling platforms."""
        rects = self.solid_rects.copy()
        for platform in self.crumbling_platforms:
            collision = platform.get_collision_rect()
            if collision:
                rects.append(collision)
        return rects

    def update(self, dt, player, particles=None):
        """Update all level entities."""
        # Spike damage
        if self.spike_rects and player.invuln_timer <= 0:
            for rect in self.spike_rects:
                if player.rect.colliderect(rect):
                    if player.take_damage(rect.centerx):
                        if particles:
                            particles.spawn_blood(player.rect.centerx, player.rect.centery)
                    break

        # Checkpoint
        if self.checkpoint_rect and player.rect.colliderect(self.checkpoint_rect):
            self.checkpoint_pos = self.checkpoint_rect.topleft
            player.checkpoint_pos = (self.checkpoint_pos[0], self.checkpoint_pos[1] - player.rect.height)

        # Exit
        if self.exit_rect and player.rect.colliderect(self.exit_rect):
            player.reached_exit = True

        # Update hazards
        for hazard in self.hazards:
            hazard.update(dt, player)

        # Update crumbling platforms
        for platform in self.crumbling_platforms:
            platform.update(dt, player)

        # Update enemies
        enemies_to_remove = []
        attack_rect = player.get_attack_rect()

        for enemy in self.enemies:
            should_remove = enemy.update(dt, player, self.solid_rects)
            if should_remove:
                enemies_to_remove.append(enemy)

            # Check player attack hitting enemy - prevent hitting same enemy multiple times
            if attack_rect and not enemy.dead:
                if attack_rect.colliderect(enemy.rect):
                    if id(enemy) not in player.attack_hit_enemies:
                        enemy.take_damage(1, player.rect.centerx)
                        player.attack_hit_enemies.add(id(enemy))
                        if particles:
                            particles.spawn_blood(enemy.rect.centerx, enemy.rect.centery)

        for enemy in enemies_to_remove:
            self.enemies.remove(enemy)

        # Update items
        items_to_remove = []
        for item in self.items:
            if item.update(dt, player):
                items_to_remove.append(item)

        for item in items_to_remove:
            self.items.remove(item)

    def draw(self, surface, camera):
        cam_x, cam_y = camera.offset

        # Calculate visible tile range for culling
        start_x = max(0, cam_x // TILE_SIZE)
        end_x = min(self.width, (cam_x + surface.get_width()) // TILE_SIZE + 1)
        start_y = max(0, cam_y // TILE_SIZE)
        end_y = min(self.height, (cam_y + surface.get_height()) // TILE_SIZE + 1)

        # Draw tiles
        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                char = self.map[y][x]
                if char in self.tiles:
                    image = self.tiles[char]
                    surface.blit(
                        image,
                        (x * TILE_SIZE - cam_x, y * TILE_SIZE - cam_y),
                    )

        # Draw hazards
        for hazard in self.hazards:
            hazard.draw(surface, camera)

        # Draw crumbling platforms
        for platform in self.crumbling_platforms:
            platform.draw(surface, camera)

        # Draw items
        for item in self.items:
            item.draw(surface, camera)

        # Draw enemies
        for enemy in self.enemies:
            enemy.draw(surface, camera)

    def reset(self):
        """Reset level state (for respawning)."""
        # Re-build the level to reset enemies and items
        self.hazards.clear()
        self.enemies.clear()
        self.items.clear()
        self.crumbling_platforms.clear()
        self._build()
