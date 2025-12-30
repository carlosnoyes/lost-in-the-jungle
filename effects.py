import pygame
import math
import random


class Particle:
    """Single particle for visual effects."""

    def __init__(self, x, y, vx, vy, color, lifetime, size=2, gravity=0.1):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = size
        self.gravity = gravity

    def update(self, dt):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.lifetime -= dt
        return self.lifetime <= 0

    def draw(self, surface, cam_offset):
        if self.lifetime <= 0:
            return

        alpha = self.lifetime / self.max_lifetime
        size = max(1, int(self.size * alpha))
        x = int(self.x - cam_offset[0])
        y = int(self.y - cam_offset[1])

        pygame.draw.circle(surface, self.color, (x, y), size)


class ParticleSystem:
    """Manages all particles in the game."""

    def __init__(self):
        self.particles = []

    def update(self, dt):
        self.particles = [p for p in self.particles if not p.update(dt)]

    def draw(self, surface, camera):
        for particle in self.particles:
            particle.draw(surface, camera.offset)

    def spawn_dust(self, x, y, count=5):
        """Spawn dust particles (landing, running)."""
        for _ in range(count):
            vx = random.uniform(-0.5, 0.5)
            vy = random.uniform(-1.0, -0.2)
            color = random.choice([(140, 120, 90), (120, 100, 70), (100, 80, 50)])
            lifetime = random.uniform(0.2, 0.5)
            size = random.randint(1, 3)
            self.particles.append(Particle(x, y, vx, vy, color, lifetime, size, 0.05))

    def spawn_blood(self, x, y, count=8):
        """Spawn blood particles (damage)."""
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(1, 3)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - 1
            color = random.choice([(180, 40, 40), (150, 30, 30), (120, 20, 20)])
            lifetime = random.uniform(0.3, 0.6)
            size = random.randint(2, 4)
            self.particles.append(Particle(x, y, vx, vy, color, lifetime, size, 0.15))

    def spawn_leaves(self, x, y, count=3):
        """Spawn falling leaf particles."""
        for _ in range(count):
            vx = random.uniform(-0.3, 0.3)
            vy = random.uniform(0.2, 0.8)
            color = random.choice([(80, 140, 60), (60, 120, 40), (100, 160, 80)])
            lifetime = random.uniform(1.0, 2.0)
            size = random.randint(2, 4)
            self.particles.append(Particle(x, y, vx, vy, color, lifetime, size, 0.02))

    def spawn_splash(self, x, y, count=6):
        """Spawn water splash particles."""
        for _ in range(count):
            vx = random.uniform(-1.5, 1.5)
            vy = random.uniform(-2.5, -1.0)
            color = random.choice([(100, 150, 200), (80, 130, 180), (120, 170, 220)])
            lifetime = random.uniform(0.3, 0.5)
            size = random.randint(2, 4)
            self.particles.append(Particle(x, y, vx, vy, color, lifetime, size, 0.2))

    def spawn_sparks(self, x, y, count=4):
        """Spawn spark particles (metal hit)."""
        for _ in range(count):
            angle = random.uniform(-math.pi / 4, math.pi / 4) - math.pi / 2
            speed = random.uniform(2, 4)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            color = random.choice([(255, 255, 200), (255, 220, 150), (255, 200, 100)])
            lifetime = random.uniform(0.1, 0.25)
            size = random.randint(1, 2)
            self.particles.append(Particle(x, y, vx, vy, color, lifetime, size, 0.1))


class ScreenShake:
    """Screen shake effect manager."""

    def __init__(self):
        self.offset_x = 0
        self.offset_y = 0
        self.intensity = 0
        self.duration = 0
        self.timer = 0

    def shake(self, intensity=3, duration=0.2):
        """Start a screen shake."""
        self.intensity = intensity
        self.duration = duration
        self.timer = duration

    def update(self, dt):
        if self.timer > 0:
            self.timer -= dt
            progress = self.timer / self.duration
            shake_amount = self.intensity * progress
            self.offset_x = random.uniform(-shake_amount, shake_amount)
            self.offset_y = random.uniform(-shake_amount, shake_amount)
        else:
            self.offset_x = 0
            self.offset_y = 0

    def get_offset(self):
        return (int(self.offset_x), int(self.offset_y))


class DamageFlash:
    """Screen flash effect for damage."""

    def __init__(self):
        self.active = False
        self.timer = 0
        self.duration = 0.1
        self.color = (255, 0, 0)
        self.alpha = 80

    def flash(self, color=(255, 0, 0), duration=0.1, alpha=80):
        self.active = True
        self.timer = duration
        self.duration = duration
        self.color = color
        self.alpha = alpha

    def update(self, dt):
        if self.active:
            self.timer -= dt
            if self.timer <= 0:
                self.active = False

    def draw(self, surface):
        if self.active:
            progress = self.timer / self.duration
            current_alpha = int(self.alpha * progress)
            overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            overlay.fill((*self.color, current_alpha))
            surface.blit(overlay, (0, 0))


class FloatingText:
    """Floating text for damage numbers, pickups, etc."""

    def __init__(self, x, y, text, color=(255, 255, 255), duration=1.0):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.duration = duration
        self.timer = duration
        self.vy = -1.5

    def update(self, dt):
        self.timer -= dt
        self.y += self.vy
        self.vy *= 0.95
        return self.timer <= 0

    def draw(self, surface, camera, font):
        if self.timer <= 0:
            return

        alpha = min(255, int(255 * (self.timer / self.duration)))
        x = int(self.x - camera.offset[0])
        y = int(self.y - camera.offset[1])

        # Simple text rendering (pygame font)
        text_surface = font.render(self.text, False, self.color)
        text_surface.set_alpha(alpha)
        surface.blit(text_surface, (x, y))


class ParallaxLayer:
    """Single parallax background layer."""

    def __init__(self, color, scroll_factor, elements=None):
        self.color = color
        self.scroll_factor = scroll_factor
        self.elements = elements or []

    def add_element(self, x, y, width, height, color=None):
        """Add a decorative element to this layer."""
        self.elements.append({
            'x': x, 'y': y, 'w': width, 'h': height,
            'color': color or self.color
        })

    def draw(self, surface, camera):
        cam_x = camera.offset[0] * self.scroll_factor
        cam_y = camera.offset[1] * self.scroll_factor

        for elem in self.elements:
            x = int(elem['x'] - cam_x) % (surface.get_width() + elem['w']) - elem['w']
            y = int(elem['y'] - cam_y)
            pygame.draw.rect(surface, elem['color'], (x, y, elem['w'], elem['h']))


class ParallaxBackground:
    """Manages multiple parallax layers."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.layers = []
        self._generate_jungle_background()

    def _generate_jungle_background(self):
        """Generate jungle-themed parallax layers."""
        # Far background - sky gradient and distant mountains
        far_layer = ParallaxLayer((30, 50, 40), 0.1)
        for i in range(0, self.width * 2, 80):
            # Distant tree silhouettes
            height = random.randint(40, 80)
            far_layer.add_element(i, self.height - height - 20, 30, height, (25, 45, 35))
        self.layers.append(far_layer)

        # Mid background - medium trees
        mid_layer = ParallaxLayer((35, 60, 45), 0.3)
        for i in range(0, self.width * 2, 50):
            height = random.randint(50, 100)
            mid_layer.add_element(i, self.height - height - 10, 20, height, (30, 55, 40))
        self.layers.append(mid_layer)

        # Near background - close foliage
        near_layer = ParallaxLayer((40, 70, 50), 0.5)
        for i in range(0, self.width * 2, 30):
            height = random.randint(30, 60)
            near_layer.add_element(i, self.height - height, 15, height, (35, 65, 45))
        self.layers.append(near_layer)

    def draw(self, surface, camera):
        # Draw base sky color
        surface.fill((20, 35, 30))

        for layer in self.layers:
            layer.draw(surface, camera)
