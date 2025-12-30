import pygame
from settings import TILE_SIZE


class Tilemap:
    """
    Helper class for creating and managing tile graphics.
    This can be used to generate placeholder tiles programmatically.
    """

    @staticmethod
    def create_ground_tile():
        """Create a ground tile with grass top."""
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE))
        # Brown dirt
        surface.fill((80, 60, 40))
        # Grass top
        pygame.draw.rect(surface, (60, 100, 50), (0, 0, TILE_SIZE, 4))
        pygame.draw.rect(surface, (50, 80, 40), (0, 4, TILE_SIZE, 2))
        # Some dirt texture
        pygame.draw.rect(surface, (70, 50, 35), (3, 8, 3, 3))
        pygame.draw.rect(surface, (70, 50, 35), (10, 12, 2, 2))
        return surface

    @staticmethod
    def create_spike_tile():
        """Create a spike tile."""
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        # Draw multiple spikes
        spike_color = (140, 120, 100)
        tip_color = (180, 160, 140)

        for i in range(4):
            x = i * 4
            points = [(x, TILE_SIZE), (x + 2, 4), (x + 4, TILE_SIZE)]
            pygame.draw.polygon(surface, spike_color, points)
            pygame.draw.line(surface, tip_color, (x + 2, 4), (x + 2, 8), 1)

        return surface

    @staticmethod
    def create_checkpoint_tile():
        """Create a checkpoint/torch tile."""
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        # Torch post
        pygame.draw.rect(surface, (100, 70, 40), (6, 6, 4, 10))
        # Flame
        pygame.draw.ellipse(surface, (255, 200, 60), (4, 0, 8, 8))
        pygame.draw.ellipse(surface, (255, 100, 30), (5, 2, 6, 5))
        return surface

    @staticmethod
    def create_exit_tile():
        """Create an exit/extraction tile."""
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        # Helicopter pad style
        pygame.draw.rect(surface, (60, 80, 60), (0, 0, TILE_SIZE, TILE_SIZE))
        pygame.draw.rect(surface, (80, 100, 80), (2, 2, TILE_SIZE - 4, TILE_SIZE - 4))
        # H marker
        pygame.draw.rect(surface, (200, 200, 100), (4, 4, 2, 8))
        pygame.draw.rect(surface, (200, 200, 100), (10, 4, 2, 8))
        pygame.draw.rect(surface, (200, 200, 100), (4, 7, 8, 2))
        return surface

    @staticmethod
    def create_mud_tile():
        """Create a mud tile."""
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE))
        surface.fill((70, 55, 40))
        # Mud texture
        pygame.draw.rect(surface, (60, 45, 30), (2, 2, 4, 4))
        pygame.draw.rect(surface, (60, 45, 30), (10, 6, 3, 3))
        pygame.draw.rect(surface, (80, 65, 50), (6, 10, 5, 3))
        return surface

    @staticmethod
    def create_water_tile():
        """Create a water tile."""
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        # Semi-transparent blue
        surface.fill((60, 100, 140, 180))
        # Wave lines
        pygame.draw.line(surface, (80, 120, 160), (0, 4), (TILE_SIZE, 4), 1)
        pygame.draw.line(surface, (80, 120, 160), (0, 10), (TILE_SIZE, 10), 1)
        return surface

    @staticmethod
    def create_ladder_tile():
        """Create a ladder/vine tile."""
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        # Side rails (vines)
        pygame.draw.rect(surface, (80, 100, 60), (3, 0, 2, TILE_SIZE))
        pygame.draw.rect(surface, (80, 100, 60), (11, 0, 2, TILE_SIZE))
        # Rungs
        for y in range(0, TILE_SIZE, 5):
            pygame.draw.rect(surface, (100, 120, 70), (3, y, 10, 2))
        return surface

    @staticmethod
    def generate_all_tiles():
        """Generate all tile types and return a dictionary."""
        return {
            '#': Tilemap.create_ground_tile(),
            'S': Tilemap.create_spike_tile(),
            'C': Tilemap.create_checkpoint_tile(),
            'E': Tilemap.create_exit_tile(),
            'M': Tilemap.create_mud_tile(),
            'W': Tilemap.create_water_tile(),
            'L': Tilemap.create_ladder_tile(),
        }
