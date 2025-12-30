import pygame
import math


class Hazard:
    """Base class for environmental hazards."""

    def __init__(self, rect):
        self.rect = rect
        self.active = True

    def update(self, dt, player):
        pass

    def draw(self, surface, camera):
        pass


class Mud(Hazard):
    """Mud tile that slows the player."""

    def __init__(self, rect):
        super().__init__(rect)
        self.slow_factor = 0.4  # Reduce speed to 40%
        self.color = (70, 55, 40)

    def update(self, dt, player):
        if self.rect.colliderect(player.rect):
            # Apply slow effect
            player.vel.x *= self.slow_factor
            player.in_mud = True
        return False

    def draw(self, surface, camera):
        cam_x, cam_y = camera.offset
        # Draw mud with bubbling effect
        pygame.draw.rect(surface, self.color,
                        (self.rect.x - cam_x, self.rect.y - cam_y,
                         self.rect.width, self.rect.height))
        # Add some texture
        pygame.draw.rect(surface, (60, 45, 30),
                        (self.rect.x - cam_x + 2, self.rect.y - cam_y + 2, 4, 4))
        pygame.draw.rect(surface, (60, 45, 30),
                        (self.rect.x - cam_x + 10, self.rect.y - cam_y + 6, 3, 3))


class Quicksand(Hazard):
    """Quicksand that pulls player down. Mash jump to escape."""

    def __init__(self, rect):
        super().__init__(rect)
        self.sink_speed = 0.3
        self.color = (110, 100, 70)
        self.bubble_timer = 0.0

    def update(self, dt, player):
        self.bubble_timer += dt

        if self.rect.colliderect(player.rect):
            player.in_quicksand = True
            # Pull player down slowly
            if not player.escaping_quicksand:
                player.vel.y = max(player.vel.y, self.sink_speed)
                player.vel.x *= 0.5

            # Damage if fully submerged
            if player.rect.top > self.rect.top + 8:
                if player.invuln_timer <= 0:
                    player.take_damage(self.rect.centerx)

        return False

    def draw(self, surface, camera):
        cam_x, cam_y = camera.offset
        x = self.rect.x - cam_x
        y = self.rect.y - cam_y

        # Draw quicksand base
        pygame.draw.rect(surface, self.color,
                        (x, y, self.rect.width, self.rect.height))

        # Animated bubbles
        bubble_offset = int(math.sin(self.bubble_timer * 3) * 2)
        pygame.draw.circle(surface, (130, 120, 90),
                          (x + 5, y + 8 + bubble_offset), 2)
        pygame.draw.circle(surface, (130, 120, 90),
                          (x + 12, y + 4 - bubble_offset), 2)


class CrumblingPlatform(Hazard):
    """Platform that crumbles after player stands on it."""

    def __init__(self, rect):
        super().__init__(rect)
        self.state = "solid"  # solid, shaking, falling, respawning
        self.shake_time = 0.5
        self.fall_time = 0.0
        self.respawn_time = 3.0
        self.timer = 0.0
        self.shake_offset = 0
        self.original_y = rect.y
        self.color = (100, 90, 70)

    def get_collision_rect(self):
        """Return collision rect only when solid."""
        if self.state == "solid" or self.state == "shaking":
            return self.rect
        return None

    def update(self, dt, player):
        if self.state == "solid":
            # Check if player is standing on top
            check_rect = pygame.Rect(self.rect.x, self.rect.y - 2,
                                    self.rect.width, 4)
            if player.rect.colliderect(check_rect) and player.vel.y >= 0:
                if player.rect.bottom <= self.rect.top + 4:
                    self.state = "shaking"
                    self.timer = 0

        elif self.state == "shaking":
            self.timer += dt
            self.shake_offset = int(math.sin(self.timer * 40) * 2)
            if self.timer >= self.shake_time:
                self.state = "falling"
                self.timer = 0
                self.active = False  # No longer solid

        elif self.state == "falling":
            self.timer += dt
            self.rect.y += 4  # Fall down
            if self.timer >= 1.0:
                self.state = "respawning"
                self.timer = 0

        elif self.state == "respawning":
            self.timer += dt
            if self.timer >= self.respawn_time:
                self.state = "solid"
                self.rect.y = self.original_y
                self.active = True
                self.shake_offset = 0

        return False

    def draw(self, surface, camera):
        if self.state == "respawning":
            return  # Don't draw while respawning

        cam_x, cam_y = camera.offset
        x = self.rect.x - cam_x + self.shake_offset
        y = self.rect.y - cam_y

        # Draw cracked platform
        if self.state == "shaking":
            color = (80, 70, 50)  # Darker when shaking
        else:
            color = self.color

        pygame.draw.rect(surface, color, (x, y, self.rect.width, self.rect.height))
        # Crack lines
        pygame.draw.line(surface, (60, 50, 40), (x + 4, y), (x + 8, y + self.rect.height), 1)
        pygame.draw.line(surface, (60, 50, 40), (x + 12, y), (x + 10, y + self.rect.height), 1)


class TripWire(Hazard):
    """Hidden tripwire that triggers a trap when touched."""

    def __init__(self, rect, trap_type="spikes"):
        super().__init__(rect)
        self.trap_type = trap_type
        self.triggered = False
        self.trigger_timer = 0.0

    def update(self, dt, player):
        if not self.triggered and self.rect.colliderect(player.rect):
            self.triggered = True
            self.trigger_timer = 0.0
            return "trigger"  # Signal to spawn trap

        if self.triggered:
            self.trigger_timer += dt

        return False

    def draw(self, surface, camera):
        if self.triggered:
            return

        cam_x, cam_y = camera.offset
        # Nearly invisible wire
        y = self.rect.y - cam_y + self.rect.height // 2
        pygame.draw.line(surface, (80, 80, 80),
                        (self.rect.x - cam_x, y),
                        (self.rect.right - cam_x, y), 1)


class SwingingLog(Hazard):
    """Log that swings back and forth."""

    def __init__(self, pos, length=48):
        self.pivot = pos
        self.length = length
        self.angle = 0.8  # Start at a moderate angle (not max)
        self.angular_vel = 0.0
        self.max_angle = 1.0  # Reduced max angle (about 57 degrees)
        self.gravity = 0.15  # Reduced gravity constant for more controlled motion
        self.damping = 0.998  # Slight damping to keep it swinging
        self.max_angular_vel = 0.08  # Cap maximum angular velocity
        self.log_width = 16
        self.log_height = 12
        self.rect = pygame.Rect(0, 0, self.log_width, self.log_height)
        self._update_rect()
        super().__init__(self.rect)

    def _update_rect(self):
        # Calculate log position based on angle
        end_x = self.pivot[0] + math.sin(self.angle) * self.length
        end_y = self.pivot[1] + math.cos(self.angle) * self.length
        self.rect.centerx = int(end_x)
        self.rect.centery = int(end_y)

    def update(self, dt, player):
        # Pendulum physics with fixed timestep to prevent instability
        # Use smaller timesteps for stability
        substeps = 3
        sub_dt = dt / substeps

        for _ in range(substeps):
            # Angular acceleration based on pendulum formula: a = -(g/L) * sin(angle)
            angular_accel = -(self.gravity / self.length) * math.sin(self.angle) * self.length

            # Update angular velocity
            self.angular_vel += angular_accel * sub_dt

            # Clamp angular velocity to prevent erratic behavior
            self.angular_vel = max(-self.max_angular_vel, min(self.max_angular_vel, self.angular_vel))

            # Apply damping
            self.angular_vel *= self.damping

            # Update angle
            self.angle += self.angular_vel

            # Constrain angle to prevent over-swinging
            if abs(self.angle) > self.max_angle:
                self.angle = self.max_angle if self.angle > 0 else -self.max_angle
                self.angular_vel *= -0.3  # Bounce back with energy loss

        self._update_rect()

        # Check collision with player
        if self.rect.colliderect(player.rect) and player.invuln_timer <= 0:
            player.take_damage(self.rect.centerx)
            # Knockback in swing direction
            player.vel.x += math.sin(self.angle) * 2.5

        return False

    def draw(self, surface, camera):
        cam_x, cam_y = camera.offset
        pivot_screen = (self.pivot[0] - cam_x, self.pivot[1] - cam_y)
        log_screen = (self.rect.centerx - cam_x, self.rect.centery - cam_y)

        # Draw rope
        pygame.draw.line(surface, (100, 80, 50), pivot_screen, log_screen, 2)

        # Draw log
        pygame.draw.rect(surface, (80, 60, 40),
                        (log_screen[0] - self.log_width // 2,
                         log_screen[1] - self.log_height // 2,
                         self.log_width, self.log_height))


class PoisonPlant(Hazard):
    """Plant that poisons player on contact."""

    def __init__(self, rect):
        super().__init__(rect)
        self.color = (80, 140, 60)
        self.pulse_timer = 0.0

    def update(self, dt, player):
        self.pulse_timer += dt

        if self.rect.colliderect(player.rect):
            if not player.has_status("poison"):
                player.apply_status("poison", 3.0)  # 3 seconds of poison
        return False

    def draw(self, surface, camera):
        cam_x, cam_y = camera.offset
        x = self.rect.x - cam_x
        y = self.rect.y - cam_y

        # Pulsing green plant
        pulse = int(math.sin(self.pulse_timer * 2) * 20)
        color = (80 + pulse, 140, 60)

        # Draw stem
        pygame.draw.rect(surface, (60, 100, 40), (x + 6, y + 8, 4, 8))
        # Draw leaves
        pygame.draw.ellipse(surface, color, (x, y, 8, 6))
        pygame.draw.ellipse(surface, color, (x + 8, y, 8, 6))
        pygame.draw.ellipse(surface, color, (x + 4, y - 2, 8, 8))


class FallingCoconut(Hazard):
    """Coconut that falls when player passes underneath."""

    def __init__(self, pos):
        super().__init__(pygame.Rect(pos[0], pos[1], 10, 10))
        self.original_pos = pos
        self.falling = False
        self.fall_speed = 0.0
        self.trigger_range = 24
        self.respawn_timer = 0.0

    def update(self, dt, player):
        if not self.active:
            self.respawn_timer += dt
            if self.respawn_timer > 4.0:
                self.active = True
                self.falling = False
                self.fall_speed = 0.0
                self.rect.topleft = self.original_pos
            return False

        if not self.falling:
            # Check if player is below
            if abs(player.rect.centerx - self.rect.centerx) < self.trigger_range:
                if player.rect.top > self.rect.bottom:
                    self.falling = True
        else:
            self.fall_speed += 0.3
            self.rect.y += int(self.fall_speed)

            # Check collision with player
            if self.rect.colliderect(player.rect) and player.invuln_timer <= 0:
                player.take_damage(self.rect.centerx)
                self.active = False
                self.respawn_timer = 0

            # Check if fallen off screen
            if self.rect.y > self.original_pos[1] + 200:
                self.active = False
                self.respawn_timer = 0

        return False

    def draw(self, surface, camera):
        if not self.active:
            return

        cam_x, cam_y = camera.offset
        pygame.draw.circle(surface, (90, 70, 50),
                          (self.rect.centerx - cam_x, self.rect.centery - cam_y), 5)


class Ladder(Hazard):
    """Ladder/vine for climbing."""

    def __init__(self, rect):
        super().__init__(rect)
        self.color = (100, 80, 50)

    def update(self, dt, player):
        if self.rect.colliderect(player.rect):
            player.on_ladder = True
        return False

    def draw(self, surface, camera):
        cam_x, cam_y = camera.offset
        x = self.rect.x - cam_x
        y = self.rect.y - cam_y

        # Draw ladder rungs
        pygame.draw.rect(surface, (80, 60, 40), (x + 2, y, 2, self.rect.height))
        pygame.draw.rect(surface, (80, 60, 40), (x + self.rect.width - 4, y, 2, self.rect.height))

        for rung_y in range(0, self.rect.height, 8):
            pygame.draw.rect(surface, self.color, (x + 2, y + rung_y, self.rect.width - 4, 2))
