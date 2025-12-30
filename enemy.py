import pygame
import math
from enum import Enum

from animation import Animation, AnimationController, load_spritesheet, create_colored_frames


class EnemyState(Enum):
    IDLE = "idle"
    PATROL = "patrol"
    ALERT = "alert"
    ATTACK = "attack"
    COOLDOWN = "cooldown"
    DEAD = "dead"


class Enemy:
    """Base enemy class with improved state machine."""

    def __init__(self, pos, size=(16, 16)):
        self.rect = pygame.Rect(pos[0], pos[1], size[0], size[1])
        self.sprite_offset = (0, 0)
        self.state = EnemyState.IDLE
        self.health = 1
        self.max_health = 1
        self.damage = 1
        self.facing_right = True
        self.state_timer = 0.0
        self.dead = False
        self.death_timer = 0.0

        # Movement
        self.vel = pygame.Vector2(0, 0)
        self.gravity = 0.3
        self.on_ground = False

        # Combat
        self.damage_cooldown = 0.0
        self.hit_flash_timer = 0.0

        # Animation
        self.anim = AnimationController()
        self._setup_animations()

    def _setup_animations(self):
        """Override in subclasses to set up specific animations."""
        pass

    def update(self, dt, player, solids):
        """Update enemy state and physics."""
        if self.dead:
            self.death_timer -= dt
            if self.death_timer <= 0:
                return True  # Remove enemy
            return False

        # Update timers
        self.state_timer += dt
        if self.damage_cooldown > 0:
            self.damage_cooldown -= dt
        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= dt

        # Update state
        self._update_state(dt, player, solids)

        # Update animation
        self.anim.update(dt)
        self.anim.flip_x = not self.facing_right

        return False

    def _update_state(self, dt, player, solids):
        """Override in subclasses for specific behavior."""
        pass

    def _apply_gravity(self, solids):
        """Apply gravity and ground collision."""
        self.vel.y += self.gravity
        self.vel.y = min(self.vel.y, 5.0)

        self.rect.y += int(self.vel.y)
        self.on_ground = False

        for solid in solids:
            if self.rect.colliderect(solid):
                if self.vel.y > 0:
                    self.rect.bottom = solid.top
                    self.on_ground = True
                elif self.vel.y < 0:
                    self.rect.top = solid.bottom
                self.vel.y = 0

    def take_damage(self, amount=1, source_x=None):
        """Take damage and possibly die."""
        self.health -= amount
        self.hit_flash_timer = 0.1

        # Knockback
        if source_x is not None:
            direction = 1 if self.rect.centerx > source_x else -1
            self.vel.x = direction * 2
            self.vel.y = -2

        if self.health <= 0:
            self.dead = True
            self.death_timer = 0.4
            self.state = EnemyState.DEAD

    def can_see_player(self, player, max_distance=80, check_direction=True, check_vertical=True):
        """Check if player is within detection range."""
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        distance = math.sqrt(dx * dx + dy * dy)

        if distance > max_distance:
            return False

        # Check vertical range
        if check_vertical and abs(dy) > 40:
            return False

        # Check facing direction
        if check_direction:
            if self.facing_right and dx < 0:
                return False
            if not self.facing_right and dx > 0:
                return False

        return True

    def get_distance_to_player(self, player):
        """Get distance to player."""
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        return math.sqrt(dx * dx + dy * dy)

    def face_player(self, player):
        """Turn to face the player."""
        self.facing_right = player.rect.centerx > self.rect.centerx

    def draw(self, surface, camera):
        """Draw the enemy."""
        cam_x, cam_y = camera.offset

        # Hit flash effect
        if self.hit_flash_timer > 0:
            # Draw white flash
            pygame.draw.rect(surface, (255, 255, 255),
                           (self.rect.x - cam_x, self.rect.y - cam_y,
                            self.rect.width, self.rect.height))
            return

        frame = self.anim.get_frame()
        if frame:
            x = self.rect.x + self.sprite_offset[0] - cam_x
            y = self.rect.y + self.sprite_offset[1] - cam_y
            surface.blit(frame, (x, y))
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
        self.sprite_offset = (0, 0)
        self.strike_range = 28
        self.detection_range = 60
        self.strike_speed = 5.0
        self.strike_distance = 0
        self.max_strike_distance = 36
        self.original_x = pos[0]
        self.strike_direction = 1
        self.coil_timer = 0.0  # For idle animation

    def _setup_animations(self):
        """Load snake animations."""
        try:
            frames = load_spritesheet('assets/sprites/snake.png', 16, 8, 8)
            self.anim.add("idle", Animation(frames[0:2], 0.5))
            self.anim.add("alert", Animation(frames[2:4], 0.1))
            self.anim.add("attack", Animation(frames[4:7], 0.05))
            self.anim.add("dead", Animation(frames[7:8], 0.1, loop=False))
        except Exception:
            # Fallback
            idle_frames = create_colored_frames((80, 120, 60), (16, 8), 2, 10)
            self.anim.add("idle", Animation(idle_frames, 0.5))
            self.anim.add("alert", Animation(idle_frames, 0.15))
            self.anim.add("attack", Animation(idle_frames, 0.05))
            self.anim.add("dead", Animation(idle_frames[:1], 0.1, loop=False))

    def _update_state(self, dt, player, solids):
        """Snake behavior: wait, detect, coil, strike, return."""
        self.coil_timer += dt

        if self.state == EnemyState.IDLE:
            self.anim.play("idle")

            # Subtle idle movement
            self.rect.y += int(math.sin(self.coil_timer * 3) * 0.3)

            # Detect player (can see in both directions when idle)
            if self.can_see_player(player, self.detection_range, check_direction=False):
                self.state = EnemyState.ALERT
                self.state_timer = 0
                self.face_player(player)

        elif self.state == EnemyState.ALERT:
            self.anim.play("alert")

            # Coiling animation - raise up slightly
            if self.state_timer < 0.3:
                self.rect.y -= 0.5

            # Strike after coiling
            if self.state_timer > 0.5:
                self.state = EnemyState.ATTACK
                self.state_timer = 0
                self.strike_distance = 0
                self.strike_direction = 1 if self.facing_right else -1

        elif self.state == EnemyState.ATTACK:
            self.anim.play("attack")

            # Lunge forward quickly
            move = self.strike_speed * self.strike_direction
            self.rect.x += int(move)
            self.strike_distance += abs(move)

            # Damage player on contact
            if self.rect.colliderect(player.rect) and self.damage_cooldown <= 0:
                if player.take_damage(self.rect.centerx):
                    self.damage_cooldown = 0.5

            # End strike
            if self.strike_distance >= self.max_strike_distance:
                self.state = EnemyState.COOLDOWN
                self.state_timer = 0

        elif self.state == EnemyState.COOLDOWN:
            self.anim.play("idle")

            # Return to original position
            if abs(self.rect.x - self.original_x) > 1:
                direction = 1 if self.original_x > self.rect.x else -1
                self.rect.x += int(direction * 1.5)
            else:
                self.rect.x = self.original_x

            # Return to idle
            if self.state_timer > 1.5:
                self.state = EnemyState.IDLE
                self.state_timer = 0


class Boar(Enemy):
    """Boar enemy - patrols, then charges when player is spotted."""

    def __init__(self, pos, patrol_distance=48):
        super().__init__(pos, size=(22, 14))
        self.sprite_offset = (-1, -1)
        self.patrol_distance = patrol_distance
        self.patrol_speed = 0.9
        self.charge_speed = 4.0
        self.start_x = pos[0]
        self.detection_range = 100
        self.charge_distance = 0
        self.max_charge = 150
        self.snort_timer = 0.0
        self.health = 2
        self.max_health = 2

    def _setup_animations(self):
        """Load boar animations."""
        try:
            frames = load_spritesheet('assets/sprites/boar.png', 24, 16, 10)
            self.anim.add("idle", Animation(frames[0:2], 0.4))
            self.anim.add("patrol", Animation(frames[2:6], 0.12))
            self.anim.add("alert", Animation(frames[6:8], 0.08))
            self.anim.add("charge", Animation(frames[8:10], 0.06))
        except Exception:
            idle_frames = create_colored_frames((100, 80, 60), (24, 16), 2, 10)
            self.anim.add("idle", Animation(idle_frames, 0.4))
            self.anim.add("patrol", Animation(idle_frames, 0.15))
            self.anim.add("alert", Animation(idle_frames, 0.1))
            self.anim.add("charge", Animation(idle_frames, 0.08))

        self.state = EnemyState.PATROL

    def _update_state(self, dt, player, solids):
        """Boar behavior: patrol, detect, snort, charge."""
        if self.state == EnemyState.PATROL:
            self.anim.play("patrol")

            # Patrol movement
            direction = 1 if self.facing_right else -1
            self.rect.x += int(self.patrol_speed * direction)

            # Check patrol bounds
            if abs(self.rect.x - self.start_x) > self.patrol_distance:
                self.facing_right = not self.facing_right

            # Wall collision
            self.rect.x += int(self.vel.x)
            for solid in solids:
                if self.rect.colliderect(solid):
                    if direction > 0:
                        self.rect.right = solid.left
                    else:
                        self.rect.left = solid.right
                    self.facing_right = not self.facing_right

            # Detect player
            if self.can_see_player(player, self.detection_range):
                self.state = EnemyState.ALERT
                self.state_timer = 0
                self.snort_timer = 0
                self.face_player(player)

            # Apply gravity
            self._apply_gravity(solids)

        elif self.state == EnemyState.ALERT:
            self.anim.play("alert")
            self.snort_timer += dt

            # Snorting/preparing animation
            # Scrape ground
            if int(self.snort_timer * 4) % 2 == 0:
                self.rect.y -= 1
            else:
                self.rect.y += 1

            # Start charge
            if self.state_timer > 0.6:
                self.state = EnemyState.ATTACK
                self.state_timer = 0
                self.charge_distance = 0

            self._apply_gravity(solids)

        elif self.state == EnemyState.ATTACK:
            self.anim.play("charge")

            # Charge movement
            direction = 1 if self.facing_right else -1
            self.rect.x += int(self.charge_speed * direction)
            self.charge_distance += self.charge_speed

            # Damage player
            if self.rect.colliderect(player.rect) and self.damage_cooldown <= 0:
                if player.take_damage(self.rect.centerx, 2):  # Extra damage
                    self.damage_cooldown = 0.5

            # Wall collision - stun on impact
            hit_wall = False
            for solid in solids:
                if self.rect.colliderect(solid):
                    if direction > 0:
                        self.rect.right = solid.left
                    else:
                        self.rect.left = solid.right
                    hit_wall = True
                    break

            # End charge
            if hit_wall or self.charge_distance >= self.max_charge:
                self.state = EnemyState.COOLDOWN
                self.state_timer = 0
                # Stunned briefly after hitting wall
                if hit_wall:
                    self.state_timer = -0.5  # Extra cooldown

            self._apply_gravity(solids)

        elif self.state == EnemyState.COOLDOWN:
            self.anim.play("idle")

            if self.state_timer > 1.2:
                self.state = EnemyState.PATROL
                self.state_timer = 0
                self.start_x = self.rect.x

            self._apply_gravity(solids)


class InsectSwarm(Enemy):
    """Insect swarm - chases player, buzzes around."""

    def __init__(self, pos):
        super().__init__(pos, size=(12, 12))
        self.chase_speed = 1.4
        self.chase_duration = 4.0
        self.bob_timer = 0.0
        self.buzz_offset = pygame.Vector2(0, 0)
        self.health = 1
        self.gravity = 0  # Flies

    def _setup_animations(self):
        """Load insect animations."""
        try:
            frames = load_spritesheet('assets/sprites/insects.png', 12, 12, 4)
            self.anim.add("swarm", Animation(frames, 0.04))
        except Exception:
            frames = create_colored_frames((60, 60, 40), (12, 12), 4, 15)
            self.anim.add("swarm", Animation(frames, 0.05))

        self.state = EnemyState.ATTACK

    def _update_state(self, dt, player, solids):
        """Swarm behavior: chase player erratically."""
        self.anim.play("swarm")
        self.bob_timer += dt

        # Erratic buzzing movement
        self.buzz_offset.x = math.sin(self.bob_timer * 12) * 2
        self.buzz_offset.y = math.cos(self.bob_timer * 10) * 1.5

        # Chase player
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        dist = max(1, math.sqrt(dx * dx + dy * dy))

        # Normalize and apply speed
        target_x = (dx / dist) * self.chase_speed + self.buzz_offset.x
        target_y = (dy / dist) * self.chase_speed + self.buzz_offset.y

        # Smooth movement
        self.vel.x += (target_x - self.vel.x) * 0.1
        self.vel.y += (target_y - self.vel.y) * 0.1

        self.rect.x += int(self.vel.x)
        self.rect.y += int(self.vel.y)

        # Damage player
        if self.rect.colliderect(player.rect) and self.damage_cooldown <= 0:
            if player.take_damage(self.rect.centerx):
                self.damage_cooldown = 1.0

        # Despawn after duration
        if self.state_timer > self.chase_duration:
            self.dead = True
            self.death_timer = 0

    def draw(self, surface, camera):
        """Draw swarm as multiple particles."""
        cam_x, cam_y = camera.offset
        base_x = self.rect.centerx - cam_x
        base_y = self.rect.centery - cam_y

        # Draw multiple insects
        for i in range(6):
            offset_x = int(math.sin(self.bob_timer * 10 + i * 1.5) * 5)
            offset_y = int(math.cos(self.bob_timer * 12 + i * 2) * 4)
            pygame.draw.circle(surface, (50, 50, 35),
                             (base_x + offset_x, base_y + offset_y), 2)
            # Wings
            if i % 2 == 0:
                pygame.draw.circle(surface, (80, 80, 70),
                                 (base_x + offset_x + 1, base_y + offset_y - 1), 1)


class Soldier(Enemy):
    """Soldier enemy - patrols, shoots at player."""

    def __init__(self, pos, patrol_distance=64):
        super().__init__(pos, size=(16, 22))
        self.sprite_offset = (-2, -1)
        self.patrol_distance = patrol_distance
        self.patrol_speed = 0.7
        self.start_x = pos[0]
        self.detection_range = 120
        self.shoot_range = 100
        self.health = 3
        self.max_health = 3

        # Shooting
        self.shoot_cooldown = 0.0
        self.shoot_delay = 1.5
        self.aim_time = 0.5
        self.bullets = []

    def _setup_animations(self):
        """Load soldier animations."""
        try:
            frames = load_spritesheet('assets/sprites/soldier.png', 20, 24, 12)
            self.anim.add("idle", Animation(frames[0:2], 0.4))
            self.anim.add("patrol", Animation(frames[2:6], 0.15))
            self.anim.add("alert", Animation(frames[6:8], 0.1))
            self.anim.add("shoot", Animation(frames[8:10], 0.1, loop=False))
            self.anim.add("dead", Animation(frames[10:12], 0.2, loop=False))
        except Exception:
            idle_frames = create_colored_frames((60, 75, 55), (20, 24), 2, 10)
            self.anim.add("idle", Animation(idle_frames, 0.4))
            self.anim.add("patrol", Animation(idle_frames, 0.15))
            self.anim.add("alert", Animation(idle_frames, 0.1))
            self.anim.add("shoot", Animation(idle_frames, 0.1, loop=False))
            self.anim.add("dead", Animation(idle_frames[:1], 0.2, loop=False))

        self.state = EnemyState.PATROL

    def _update_state(self, dt, player, solids):
        """Soldier behavior: patrol, detect, aim, shoot."""
        # Update bullets
        self._update_bullets(dt, player, solids)

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= dt

        if self.state == EnemyState.PATROL:
            self.anim.play("patrol")

            # Patrol movement
            direction = 1 if self.facing_right else -1
            self.rect.x += int(self.patrol_speed * direction)

            # Check patrol bounds
            if abs(self.rect.x - self.start_x) > self.patrol_distance:
                self.facing_right = not self.facing_right

            # Wall/edge detection
            for solid in solids:
                if self.rect.colliderect(solid):
                    if direction > 0:
                        self.rect.right = solid.left
                    else:
                        self.rect.left = solid.right
                    self.facing_right = not self.facing_right

            # Detect player
            if self.can_see_player(player, self.detection_range):
                self.state = EnemyState.ALERT
                self.state_timer = 0
                self.face_player(player)

            self._apply_gravity(solids)

        elif self.state == EnemyState.ALERT:
            self.anim.play("alert")

            # Keep facing player
            self.face_player(player)

            # Aim and prepare to shoot
            if self.state_timer > self.aim_time and self.shoot_cooldown <= 0:
                self.state = EnemyState.ATTACK
                self.state_timer = 0

            # Lost sight of player
            if not self.can_see_player(player, self.detection_range + 20):
                if self.state_timer > 2.0:
                    self.state = EnemyState.PATROL
                    self.state_timer = 0
                    self.start_x = self.rect.x

            self._apply_gravity(solids)

        elif self.state == EnemyState.ATTACK:
            self.anim.play("shoot")

            # Fire bullet at start of animation
            if self.state_timer < 0.1:
                self._shoot(player)

            # Return to alert
            if self.state_timer > 0.3:
                self.state = EnemyState.ALERT
                self.state_timer = 0
                self.shoot_cooldown = self.shoot_delay

            self._apply_gravity(solids)

        elif self.state == EnemyState.COOLDOWN:
            self.anim.play("idle")
            self._apply_gravity(solids)

            if self.state_timer > 1.0:
                self.state = EnemyState.PATROL
                self.state_timer = 0

    def _shoot(self, player):
        """Fire a bullet toward the player."""
        # Calculate direction
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        dist = max(1, math.sqrt(dx * dx + dy * dy))

        speed = 4.0
        vx = (dx / dist) * speed
        vy = (dy / dist) * speed

        # Spawn bullet
        bullet_x = self.rect.right if self.facing_right else self.rect.left - 6
        bullet_y = self.rect.centery - 2
        self.bullets.append(Bullet(bullet_x, bullet_y, vx, vy))

    def _update_bullets(self, dt, player, solids):
        """Update all bullets."""
        bullets_to_remove = []

        for bullet in self.bullets:
            if bullet.update(dt, player, solids):
                bullets_to_remove.append(bullet)

        for bullet in bullets_to_remove:
            self.bullets.remove(bullet)

    def draw(self, surface, camera):
        """Draw soldier and bullets."""
        super().draw(surface, camera)

        # Draw bullets
        for bullet in self.bullets:
            bullet.draw(surface, camera)


class Bullet:
    """Projectile fired by soldiers."""

    def __init__(self, x, y, vx, vy):
        self.rect = pygame.Rect(x, y, 5, 3)
        self.vx = vx
        self.vy = vy
        self.lifetime = 3.0
        self.image = None
        self._load_image()

    def _load_image(self):
        """Load bullet sprite."""
        try:
            self.image = pygame.image.load('assets/sprites/bullet.png').convert_alpha()
        except Exception:
            self.image = None

    def update(self, dt, player, solids):
        """Update bullet position and check collisions."""
        self.lifetime -= dt
        if self.lifetime <= 0:
            return True

        # Move
        self.rect.x += int(self.vx)
        self.rect.y += int(self.vy)

        # Hit player
        if self.rect.colliderect(player.rect):
            player.take_damage(self.rect.centerx)
            return True

        # Hit wall
        for solid in solids:
            if self.rect.colliderect(solid):
                return True

        return False

    def draw(self, surface, camera):
        """Draw bullet."""
        cam_x, cam_y = camera.offset
        x = self.rect.x - cam_x
        y = self.rect.y - cam_y

        if self.image:
            surface.blit(self.image, (x, y))
        else:
            pygame.draw.rect(surface, (200, 180, 100), (x, y, 5, 3))
            # Muzzle trail
            pygame.draw.rect(surface, (255, 220, 150), (x - 2, y + 1, 3, 1))
