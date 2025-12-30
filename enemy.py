import pygame
import math
from enum import Enum

from animation import Animation, AnimationController, create_colored_frames


class EnemyState(Enum):
    IDLE = "idle"
    PATROL = "patrol"
    ALERT = "alert"
    ATTACK = "attack"
    COOLDOWN = "cooldown"
    DEAD = "dead"


class Enemy:
    """Base enemy class with state machine."""

    def __init__(self, pos, size=(16, 16)):
        self.rect = pygame.Rect(pos[0], pos[1], size[0], size[1])
        self.state = EnemyState.IDLE
        self.health = 1
        self.damage = 1
        self.facing_right = True
        self.state_timer = 0.0
        self.dead = False
        self.death_timer = 0.0

        # Animation
        self.anim = AnimationController()
        self._setup_animations()

    def _setup_animations(self):
        """Override in subclasses to set up specific animations."""
        pass

    def update(self, dt, player, solids):
        if self.dead:
            self.death_timer -= dt
            if self.death_timer <= 0:
                return True  # Remove enemy
            return False

        self.state_timer += dt
        self._update_state(dt, player, solids)
        self.anim.update(dt)
        return False

    def _update_state(self, dt, player, solids):
        """Override in subclasses for specific behavior."""
        pass

    def take_damage(self, amount=1):
        self.health -= amount
        if self.health <= 0:
            self.dead = True
            self.death_timer = 0.3
            self.state = EnemyState.DEAD

    def can_see_player(self, player, max_distance=80, check_direction=True):
        """Check if player is within detection range."""
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        distance = math.sqrt(dx * dx + dy * dy)

        if distance > max_distance:
            return False

        if check_direction:
            if self.facing_right and dx < 0:
                return False
            if not self.facing_right and dx > 0:
                return False

        return True

    def draw(self, surface, camera):
        cam_x, cam_y = camera.offset
        frame = self.anim.get_frame()
        if frame:
            surface.blit(frame, (self.rect.x - cam_x, self.rect.y - cam_y))
        else:
            # Fallback: draw colored rectangle
            color = (100, 100, 100) if self.dead else (200, 100, 100)
            pygame.draw.rect(surface, color,
                           (self.rect.x - cam_x, self.rect.y - cam_y,
                            self.rect.width, self.rect.height))


class Snake(Enemy):
    """Snake enemy - lies in wait, then strikes quickly."""

    def __init__(self, pos):
        super().__init__(pos, size=(16, 8))
        self.strike_range = 24
        self.detection_range = 50
        self.strike_speed = 4.0
        self.strike_distance = 0
        self.max_strike_distance = 32
        self.original_x = pos[0]
        self.strike_direction = 1

    def _setup_animations(self):
        # Placeholder colored frames
        idle_frames = create_colored_frames((80, 120, 60), (16, 8), 2, 10)
        alert_frames = create_colored_frames((100, 140, 60), (16, 8), 2, 15)
        attack_frames = create_colored_frames((120, 160, 60), (16, 8), 3, 20)

        self.anim.add("idle", Animation(idle_frames, 0.5))
        self.anim.add("alert", Animation(alert_frames, 0.15))
        self.anim.add("attack", Animation(attack_frames, 0.05))
        self.anim.add("cooldown", Animation(idle_frames, 0.3))

    def _update_state(self, dt, player, solids):
        if self.state == EnemyState.IDLE:
            self.anim.play("idle")
            if self.can_see_player(player, self.detection_range, check_direction=False):
                self.state = EnemyState.ALERT
                self.state_timer = 0
                # Face the player
                self.facing_right = player.rect.centerx > self.rect.centerx
                self.anim.flip_x = not self.facing_right

        elif self.state == EnemyState.ALERT:
            self.anim.play("alert")
            if self.state_timer > 0.4:
                self.state = EnemyState.ATTACK
                self.state_timer = 0
                self.strike_distance = 0
                self.strike_direction = 1 if self.facing_right else -1

        elif self.state == EnemyState.ATTACK:
            self.anim.play("attack")
            # Lunge forward
            move = self.strike_speed * self.strike_direction
            self.rect.x += int(move)
            self.strike_distance += abs(move)

            # Check collision with player
            if self.rect.colliderect(player.rect) and player.invuln_timer <= 0:
                player.take_damage(self.rect.centerx)

            if self.strike_distance >= self.max_strike_distance:
                self.state = EnemyState.COOLDOWN
                self.state_timer = 0

        elif self.state == EnemyState.COOLDOWN:
            self.anim.play("cooldown")
            # Return to original position
            if self.rect.x != self.original_x:
                direction = 1 if self.original_x > self.rect.x else -1
                self.rect.x += int(direction * 1.5)
                if abs(self.rect.x - self.original_x) < 2:
                    self.rect.x = self.original_x

            if self.state_timer > 1.5:
                self.state = EnemyState.IDLE
                self.state_timer = 0


class Boar(Enemy):
    """Boar enemy - patrols, then charges when player is spotted."""

    def __init__(self, pos, patrol_distance=48):
        super().__init__(pos, size=(24, 16))
        self.patrol_distance = patrol_distance
        self.patrol_speed = 0.8
        self.charge_speed = 3.5
        self.start_x = pos[0]
        self.detection_range = 100
        self.charge_distance = 0
        self.max_charge = 120
        self.vel_x = 0

    def _setup_animations(self):
        idle_frames = create_colored_frames((100, 80, 60), (24, 16), 2, 10)
        patrol_frames = create_colored_frames((110, 85, 65), (24, 16), 4, 8)
        alert_frames = create_colored_frames((140, 90, 60), (24, 16), 2, 20)
        charge_frames = create_colored_frames((160, 100, 70), (24, 16), 2, 15)

        self.anim.add("idle", Animation(idle_frames, 0.4))
        self.anim.add("patrol", Animation(patrol_frames, 0.15))
        self.anim.add("alert", Animation(alert_frames, 0.1))
        self.anim.add("charge", Animation(charge_frames, 0.08))
        self.anim.add("cooldown", Animation(idle_frames, 0.3))

        self.state = EnemyState.PATROL

    def _update_state(self, dt, player, solids):
        if self.state == EnemyState.PATROL:
            self.anim.play("patrol")

            # Patrol back and forth
            direction = 1 if self.facing_right else -1
            self.rect.x += int(self.patrol_speed * direction)

            # Turn around at patrol limits
            if abs(self.rect.x - self.start_x) > self.patrol_distance:
                self.facing_right = not self.facing_right
                self.anim.flip_x = not self.facing_right

            # Check for player
            if self.can_see_player(player, self.detection_range):
                self.state = EnemyState.ALERT
                self.state_timer = 0
                self.facing_right = player.rect.centerx > self.rect.centerx
                self.anim.flip_x = not self.facing_right

            # Collide with walls
            for solid in solids:
                if self.rect.colliderect(solid):
                    if self.facing_right:
                        self.rect.right = solid.left
                    else:
                        self.rect.left = solid.right
                    self.facing_right = not self.facing_right
                    self.anim.flip_x = not self.facing_right

        elif self.state == EnemyState.ALERT:
            self.anim.play("alert")
            # Brief pause before charging
            if self.state_timer > 0.5:
                self.state = EnemyState.ATTACK
                self.state_timer = 0
                self.charge_distance = 0

        elif self.state == EnemyState.ATTACK:
            self.anim.play("charge")
            direction = 1 if self.facing_right else -1
            move = self.charge_speed * direction
            self.rect.x += int(move)
            self.charge_distance += abs(move)

            # Check collision with player
            if self.rect.colliderect(player.rect) and player.invuln_timer <= 0:
                player.take_damage(self.rect.centerx)

            # Check collision with walls or max distance
            hit_wall = False
            for solid in solids:
                if self.rect.colliderect(solid):
                    if self.facing_right:
                        self.rect.right = solid.left
                    else:
                        self.rect.left = solid.right
                    hit_wall = True
                    break

            if hit_wall or self.charge_distance >= self.max_charge:
                self.state = EnemyState.COOLDOWN
                self.state_timer = 0

        elif self.state == EnemyState.COOLDOWN:
            self.anim.play("cooldown")
            if self.state_timer > 1.0:
                self.state = EnemyState.PATROL
                self.state_timer = 0
                self.start_x = self.rect.x  # New patrol center


class InsectSwarm(Enemy):
    """Insect swarm - chases player temporarily, then disperses."""

    def __init__(self, pos):
        super().__init__(pos, size=(12, 12))
        self.chase_speed = 1.2
        self.chase_duration = 3.0
        self.damage_cooldown = 0.0
        self.bob_timer = 0.0

    def _setup_animations(self):
        frames = create_colored_frames((60, 60, 40), (12, 12), 4, 15)
        self.anim.add("swarm", Animation(frames, 0.05))

    def _update_state(self, dt, player, solids):
        self.anim.play("swarm")
        self.bob_timer += dt

        # Simple chase behavior
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        dist = math.sqrt(dx * dx + dy * dy) or 1

        # Normalize and apply speed
        self.rect.x += int((dx / dist) * self.chase_speed)
        self.rect.y += int((dy / dist) * self.chase_speed)

        # Bob up and down
        self.rect.y += int(math.sin(self.bob_timer * 8) * 0.5)

        # Damage cooldown
        if self.damage_cooldown > 0:
            self.damage_cooldown -= dt

        # Check collision with player
        if self.rect.colliderect(player.rect) and player.invuln_timer <= 0 and self.damage_cooldown <= 0:
            player.take_damage(self.rect.centerx)
            self.damage_cooldown = 0.8

        # Despawn after duration
        self.state_timer += dt
        if self.state_timer > self.chase_duration:
            self.dead = True
            self.death_timer = 0

    def draw(self, surface, camera):
        cam_x, cam_y = camera.offset
        # Draw multiple small dots for swarm effect
        base_x = self.rect.x - cam_x
        base_y = self.rect.y - cam_y
        for i in range(5):
            offset_x = int(math.sin(self.bob_timer * 10 + i) * 4)
            offset_y = int(math.cos(self.bob_timer * 12 + i * 2) * 3)
            pygame.draw.circle(surface, (50, 50, 30),
                             (base_x + 6 + offset_x, base_y + 6 + offset_y), 2)
