import pygame

from settings import (
    PLAYER_SPEED,
    PLAYER_RUN_SPEED,
    GRAVITY,
    MAX_FALL_SPEED,
    JUMP_SPEED,
    COYOTE_TIME,
    JUMP_BUFFER_TIME,
    INVULN_TIME,
    HURT_KNOCKBACK_X,
    HURT_KNOCKBACK_Y,
)
from animation import Animation, AnimationController, load_spritesheet


class StatusEffect:
    """Represents a timed status effect on the player."""

    def __init__(self, name, duration, tick_interval=1.0, damage_per_tick=1):
        self.name = name
        self.duration = duration
        self.remaining = duration
        self.tick_interval = tick_interval
        self.tick_timer = 0.0
        self.damage_per_tick = damage_per_tick

    def update(self, dt):
        self.remaining -= dt
        self.tick_timer += dt
        should_tick = False

        if self.tick_timer >= self.tick_interval:
            self.tick_timer = 0.0
            should_tick = True

        return self.remaining <= 0, should_tick


class Player:
    def __init__(self, pos, image):
        self.base_image = image
        self.rect = pygame.Rect(pos[0], pos[1], 14, 24)  # Smaller hitbox than sprite
        self.sprite_offset = (-9, -8)  # Offset to center sprite on hitbox
        self.vel = pygame.Vector2(0, 0)
        self.on_ground = False
        self.coyote_timer = 0.0
        self.jump_buffer = 0.0
        self.jump_held = False
        self.prev_jump = False
        self.invuln_timer = 0.0
        self.hurt_timer = 0.0
        self.health = 3
        self.max_health = 5
        self.reached_exit = False
        self.facing_right = True
        self.checkpoint_pos = pos
        self.fell_in_pit = False

        # Movement modifiers
        self.in_mud = False
        self.in_quicksand = False
        self.on_ladder = False
        self.escaping_quicksand = False
        self.climbing = False
        self.climb_speed = 1.5

        # Combat
        self.attacking = False
        self.attack_timer = 0.0
        self.attack_duration = 0.25
        self.attack_cooldown = 0.0
        self.attack_rect = pygame.Rect(0, 0, 20, 16)
        self.dogtags = 0
        self.ammo = 0

        # Status effects
        self.status_effects = {}

        # Animation
        self.anim = AnimationController()
        self._setup_animations()

        # State tracking for particles
        self.was_on_ground = False
        self.run_dust_timer = 0.0

    def _setup_animations(self):
        """Set up player animations using the sprite sheet."""
        sprite_path = 'assets/sprites/player.png'
        frame_w, frame_h = 32, 32

        # Load animation frames from sprite sheet
        # Animation frame map (from create_player_sprite.py):
        # idle: 2 frames (starting at frame 0)
        # run: 6 frames (starting at frame 2)
        # jump: 1 frame (starting at frame 8)
        # fall: 1 frame (starting at frame 9)
        # climb: 2 frames (starting at frame 10)
        # attack: 3 frames (starting at frame 12)
        # hurt: 1 frame (starting at frame 15)
        # death: 4 frames (starting at frame 16)

        # Load each animation's frames
        idle_frames = load_spritesheet(sprite_path, frame_w, frame_h, 2)[:2]
        run_frames = load_spritesheet(sprite_path, frame_w, frame_h, 8)[2:8]
        jump_frames = load_spritesheet(sprite_path, frame_w, frame_h, 9)[8:9]
        fall_frames = load_spritesheet(sprite_path, frame_w, frame_h, 10)[9:10]
        climb_frames = load_spritesheet(sprite_path, frame_w, frame_h, 12)[10:12]
        attack_frames = load_spritesheet(sprite_path, frame_w, frame_h, 15)[12:15]
        hurt_frames = load_spritesheet(sprite_path, frame_w, frame_h, 16)[15:16]
        death_frames = load_spritesheet(sprite_path, frame_w, frame_h, 20)[16:20]

        self.anim.add("idle", Animation(idle_frames, 0.4))
        self.anim.add("run", Animation(run_frames, 0.1))
        self.anim.add("jump", Animation(jump_frames, 0.1, loop=False))
        self.anim.add("fall", Animation(fall_frames, 0.1, loop=False))
        self.anim.add("climb", Animation(climb_frames, 0.15))
        self.anim.add("attack", Animation(attack_frames, 0.08, loop=False))
        self.anim.add("hurt", Animation(hurt_frames, 0.15, loop=False))
        self.anim.add("death", Animation(death_frames, 0.2, loop=False))

    def update(self, dt, solids, particles=None, level_height=None):
        keys = pygame.key.get_pressed()

        # Reset per-frame flags
        self.in_mud = False
        self.in_quicksand = False
        self.on_ladder = False
        self.escaping_quicksand = False
        self.fell_in_pit = False

        # Update status effects
        self._update_status_effects(dt)

        # Update attack
        self._update_attack(dt, keys)

        # Handle climbing
        if self.on_ladder:
            self._handle_climbing(dt, keys)
        else:
            self.climbing = False
            self._handle_movement(dt, keys, solids)

        # Update position
        self.rect.x += int(self.vel.x)
        self._collide(solids, axis="x")

        self.rect.y += int(self.vel.y)
        old_on_ground = self.on_ground
        self.on_ground = False
        self._collide(solids, axis="y")

        # Landing dust
        if self.on_ground and not old_on_ground and particles and self.vel.y > 2:
            particles.spawn_dust(self.rect.centerx, self.rect.bottom, 8)

        # Running dust
        if self.on_ground and abs(self.vel.x) > 1:
            self.run_dust_timer += dt
            if self.run_dust_timer > 0.15 and particles:
                particles.spawn_dust(self.rect.centerx, self.rect.bottom, 2)
                self.run_dust_timer = 0

        # Update invulnerability
        if self.invuln_timer > 0:
            self.invuln_timer = max(0.0, self.invuln_timer - dt)

        # Update animation state
        self._update_animation()

        self.anim.update(dt)
        self.anim.flip_x = not self.facing_right

        self.was_on_ground = self.on_ground

        # Check if player fell into a pit (below level bounds)
        if level_height is not None and self.rect.top > level_height:
            self.fell_in_pit = True

    def _handle_movement(self, dt, keys, solids):
        move_dir = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move_dir -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move_dir += 1

        # Facing direction
        if move_dir != 0:
            self.facing_right = move_dir > 0

        # Speed modifiers
        speed = PLAYER_RUN_SPEED if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] else PLAYER_SPEED

        # Apply mud slowdown
        if self.in_mud:
            speed *= 0.4

        # Apply quicksand slowdown
        if self.in_quicksand:
            speed *= 0.3
            # Mashing jump helps escape
            if keys[pygame.K_SPACE]:
                self.escaping_quicksand = True
                self.vel.y -= 0.5

        # Apply bleed slowdown
        if self.has_status("bleed"):
            speed *= 0.7

        if self.hurt_timer > 0:
            self.hurt_timer = max(0.0, self.hurt_timer - dt)
            self.vel.x *= 0.95
        else:
            accel = 0.4
            friction = 0.25
            if move_dir != 0:
                self.vel.x += move_dir * accel
                self.vel.x = max(-speed, min(speed, self.vel.x))
            else:
                if self.vel.x > 0:
                    self.vel.x = max(0.0, self.vel.x - friction)
                elif self.vel.x < 0:
                    self.vel.x = min(0.0, self.vel.x + friction)

        # Jump handling
        if keys[pygame.K_SPACE] and not self.prev_jump:
            self.jump_buffer = JUMP_BUFFER_TIME
        self.prev_jump = keys[pygame.K_SPACE]

        if self.on_ground:
            self.coyote_timer = COYOTE_TIME
        else:
            self.coyote_timer = max(0.0, self.coyote_timer - dt)

        if self.jump_buffer > 0:
            self.jump_buffer = max(0.0, self.jump_buffer - dt)

        if self.jump_buffer > 0 and self.coyote_timer > 0 and self.hurt_timer == 0:
            jump_power = JUMP_SPEED
            if self.in_quicksand:
                jump_power *= 0.5  # Weaker jump in quicksand

            self.vel.y = jump_power
            self.jump_buffer = 0.0
            self.coyote_timer = 0.0
            self.jump_held = True

        # Variable jump height
        if not keys[pygame.K_SPACE] and self.jump_held and self.vel.y < 0:
            self.vel.y *= 0.5
            self.jump_held = False

        # Gravity
        gravity = GRAVITY
        if self.in_quicksand:
            gravity *= 0.3  # Slower falling in quicksand

        self.vel.y = min(self.vel.y + gravity, MAX_FALL_SPEED)

    def _handle_climbing(self, dt, keys):
        self.climbing = True
        self.vel.x *= 0.5
        self.vel.y = 0

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.vel.y = -self.climb_speed
        elif keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.vel.y = self.climb_speed

        # Jump off ladder
        if keys[pygame.K_SPACE] and not self.prev_jump:
            self.climbing = False
            self.on_ladder = False
            self.vel.y = JUMP_SPEED * 0.8
            self.jump_held = True

        self.prev_jump = keys[pygame.K_SPACE]

    def _update_attack(self, dt, keys):
        # Cooldown
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt

        # Start attack (J key for knife)
        if keys[pygame.K_j] and not self.attacking and self.attack_cooldown <= 0:
            self.attacking = True
            self.attack_timer = self.attack_duration

        # Update attack
        if self.attacking:
            self.attack_timer -= dt

            # Position attack hitbox
            if self.facing_right:
                self.attack_rect.midleft = self.rect.midright
            else:
                self.attack_rect.midright = self.rect.midleft

            if self.attack_timer <= 0:
                self.attacking = False
                self.attack_cooldown = 0.3

    def _update_status_effects(self, dt):
        effects_to_remove = []

        for name, effect in self.status_effects.items():
            expired, should_tick = effect.update(dt)

            if should_tick and effect.damage_per_tick > 0:
                # Take damage from effect
                self.health -= effect.damage_per_tick
                if self.health < 0:
                    self.health = 0

            if expired:
                effects_to_remove.append(name)

        for name in effects_to_remove:
            del self.status_effects[name]

    def _update_animation(self):
        if self.health <= 0:
            self.anim.play("death")
        elif self.hurt_timer > 0:
            self.anim.play("hurt")
        elif self.attacking:
            self.anim.play("attack")
        elif self.climbing:
            self.anim.play("climb")
        elif not self.on_ground:
            if self.vel.y < 0:
                self.anim.play("jump")
            else:
                self.anim.play("fall")
        elif abs(self.vel.x) > 0.3:
            self.anim.play("run")
        else:
            self.anim.play("idle")

    def _collide(self, solids, axis):
        for rect in solids:
            if self.rect.colliderect(rect):
                if axis == "x":
                    if self.vel.x > 0:
                        self.rect.right = rect.left
                    elif self.vel.x < 0:
                        self.rect.left = rect.right
                    self.vel.x = 0
                else:
                    if self.vel.y > 0:
                        self.rect.bottom = rect.top
                        self.on_ground = True
                    elif self.vel.y < 0:
                        self.rect.top = rect.bottom
                    self.vel.y = 0

    def take_damage(self, source_x, amount=1):
        if self.invuln_timer > 0:
            return False

        self.health -= amount
        self.invuln_timer = INVULN_TIME
        self.hurt_timer = 0.15
        direction = -1 if self.rect.centerx < source_x else 1
        self.vel.x = direction * HURT_KNOCKBACK_X
        self.vel.y = HURT_KNOCKBACK_Y
        return True

    def apply_status(self, name, duration, tick_interval=1.0, damage=1):
        """Apply a status effect to the player."""
        self.status_effects[name] = StatusEffect(name, duration, tick_interval, damage)

    def remove_status(self, name):
        """Remove a status effect."""
        if name in self.status_effects:
            del self.status_effects[name]

    def has_status(self, name):
        """Check if player has a status effect."""
        return name in self.status_effects

    def get_attack_rect(self):
        """Return attack hitbox if attacking."""
        if self.attacking and self.attack_timer > self.attack_duration * 0.3:
            return self.attack_rect
        return None

    def respawn(self, pos):
        self.rect.topleft = pos
        self.vel.update(0, 0)
        self.health = 3
        self.invuln_timer = 0.5
        self.hurt_timer = 0.0
        self.reached_exit = False
        self.fell_in_pit = False
        self.attacking = False
        self.climbing = False
        self.status_effects.clear()

    def draw(self, surface, camera):
        cam_x, cam_y = camera.offset

        # Invulnerability flicker
        if self.invuln_timer > 0 and int(self.invuln_timer * 10) % 2 == 0:
            return

        # Get animation frame or use base image
        frame = self.anim.get_frame()
        if frame:
            x = self.rect.x + self.sprite_offset[0] - cam_x
            y = self.rect.y + self.sprite_offset[1] - cam_y
            surface.blit(frame, (x, y))
        else:
            surface.blit(self.base_image, (self.rect.x - cam_x, self.rect.y - cam_y))

        # Draw attack effect
        if self.attacking:
            attack_x = self.attack_rect.x - cam_x
            attack_y = self.attack_rect.y - cam_y
            # Draw slash effect
            pygame.draw.arc(surface, (200, 200, 200),
                          (attack_x - 5, attack_y - 5, self.attack_rect.width + 10, self.attack_rect.height + 10),
                          0.5 if self.facing_right else 2.5,
                          2.5 if self.facing_right else 5.5, 2)
