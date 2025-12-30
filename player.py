import pygame

from settings import (
    PLAYER_SPEED,
    PLAYER_RUN_SPEED,
    PLAYER_ACCEL,
    PLAYER_FRICTION,
    AIR_ACCEL,
    AIR_FRICTION,
    GRAVITY,
    MAX_FALL_SPEED,
    JUMP_SPEED,
    COYOTE_TIME,
    JUMP_BUFFER_TIME,
    INVULN_TIME,
    HURT_KNOCKBACK_X,
    HURT_KNOCKBACK_Y,
    HURT_STUN_TIME,
    JUMP_RELEASE_MULT,
    JUMP_APEX_GRAVITY,
    ATTACK_RANGE,
    ATTACK_HEIGHT,
    ATTACK_DURATION,
    ATTACK_COOLDOWN,
    CROUCH_SPEED_MULT,
    SLIDE_SPEED,
    SLIDE_DURATION,
    SLIDE_COOLDOWN,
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
    """Player character with improved physics and controls."""

    def __init__(self, pos, image):
        self.base_image = image
        # Tighter hitbox for better feel
        self.rect = pygame.Rect(pos[0], pos[1], 12, 22)
        self.sprite_offset = (-10, -10)  # Offset to center sprite on hitbox
        self.vel = pygame.Vector2(0, 0)

        # Ground state
        self.on_ground = False
        self.was_on_ground = False
        self.ground_normal = (0, -1)  # For slopes later

        # Jump mechanics
        self.coyote_timer = 0.0
        self.jump_buffer = 0.0
        self.jump_held = False
        self.prev_jump = False
        self.is_jumping = False  # True while ascending from jump
        self.jumps_remaining = 1  # For potential double jump

        # Health
        self.health = 3
        self.max_health = 5
        self.invuln_timer = 0.0
        self.hurt_timer = 0.0

        # Movement state
        self.facing_right = True
        self.in_mud = False
        self.in_quicksand = False
        self.on_ladder = False
        self.climbing = False
        self.climb_speed = 1.8

        # Crouch/slide
        self.is_crouching = False
        self.is_sliding = False
        self.slide_timer = 0.0
        self.slide_cooldown = 0.0
        self.slide_direction = 1

        # Combat
        self.attacking = False
        self.attack_timer = 0.0
        self.attack_cooldown = 0.0
        self.attack_rect = pygame.Rect(0, 0, ATTACK_RANGE, ATTACK_HEIGHT)
        self.attack_hit_enemies = set()  # Track enemies hit this attack

        # Collectibles
        self.dogtags = 0
        self.ammo = 0

        # Status effects
        self.status_effects = {}

        # Level state
        self.reached_exit = False
        self.fell_in_pit = False
        self.checkpoint_pos = pos

        # Animation
        self.anim = AnimationController()
        self._setup_animations()

        # Particles
        self.run_dust_timer = 0.0

    def _setup_animations(self):
        """Set up player animations using the sprite sheet."""
        sprite_path = 'assets/sprites/player.png'
        frame_w, frame_h = 32, 32

        try:
            # Load animation frames from sprite sheet
            # Frame layout: 2 idle, 6 run, 1 jump, 1 fall, 2 climb, 3 attack, 1 hurt, 4 death
            idle_frames = load_spritesheet(sprite_path, frame_w, frame_h, 2)[:2]
            run_frames = load_spritesheet(sprite_path, frame_w, frame_h, 8)[2:8]
            jump_frames = load_spritesheet(sprite_path, frame_w, frame_h, 9)[8:9]
            fall_frames = load_spritesheet(sprite_path, frame_w, frame_h, 10)[9:10]
            climb_frames = load_spritesheet(sprite_path, frame_w, frame_h, 12)[10:12]
            attack_frames = load_spritesheet(sprite_path, frame_w, frame_h, 15)[12:15]
            hurt_frames = load_spritesheet(sprite_path, frame_w, frame_h, 16)[15:16]
            death_frames = load_spritesheet(sprite_path, frame_w, frame_h, 20)[16:20]

            self.anim.add("idle", Animation(idle_frames, 0.5))
            self.anim.add("run", Animation(run_frames, 0.08))  # Faster run animation
            self.anim.add("jump", Animation(jump_frames, 0.1, loop=False))
            self.anim.add("fall", Animation(fall_frames, 0.1, loop=False))
            self.anim.add("climb", Animation(climb_frames, 0.12))
            self.anim.add("attack", Animation(attack_frames, 0.06, loop=False))
            self.anim.add("hurt", Animation(hurt_frames, 0.15, loop=False))
            self.anim.add("death", Animation(death_frames, 0.2, loop=False))
        except Exception:
            # Fallback - animations will use base image
            pass

    def update(self, dt, solids, particles=None, level_height=None):
        """Main update loop with improved physics."""
        keys = pygame.key.get_pressed()

        # Store previous ground state
        self.was_on_ground = self.on_ground

        # Reset per-frame flags
        self.in_mud = False
        self.in_quicksand = False
        self.fell_in_pit = False

        # Update timers
        self._update_timers(dt)

        # Update status effects
        self._update_status_effects(dt)

        # Handle input based on state
        if self.hurt_timer <= 0:
            if self.on_ladder:
                self._handle_climbing(dt, keys)
            elif self.is_sliding:
                self._handle_sliding(dt, keys)
            else:
                self._handle_movement(dt, keys, solids)
                self._handle_attack(dt, keys)

        # Apply physics
        self._apply_physics(dt, solids)

        # Update animation
        self._update_animation()
        self.anim.update(dt)
        self.anim.flip_x = not self.facing_right

        # Spawn particles
        self._handle_particles(dt, particles)

        # Check pit fall
        if level_height is not None and self.rect.top > level_height:
            self.fell_in_pit = True

    def _update_timers(self, dt):
        """Update all timers."""
        # Invulnerability
        if self.invuln_timer > 0:
            self.invuln_timer = max(0.0, self.invuln_timer - dt)

        # Hurt stun
        if self.hurt_timer > 0:
            self.hurt_timer = max(0.0, self.hurt_timer - dt)

        # Attack cooldown
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt

        # Slide cooldown
        if self.slide_cooldown > 0:
            self.slide_cooldown -= dt

        # Coyote time
        if self.on_ground:
            self.coyote_timer = COYOTE_TIME
            self.jumps_remaining = 1
        else:
            self.coyote_timer = max(0.0, self.coyote_timer - dt)

        # Jump buffer
        if self.jump_buffer > 0:
            self.jump_buffer = max(0.0, self.jump_buffer - dt)

    def _handle_movement(self, dt, keys, solids):
        """Handle horizontal movement with improved feel."""
        move_dir = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move_dir -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move_dir += 1

        # Facing direction
        if move_dir != 0:
            self.facing_right = move_dir > 0

        # Calculate target speed
        is_running = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        target_speed = PLAYER_RUN_SPEED if is_running else PLAYER_SPEED

        # Apply modifiers
        if self.in_mud:
            target_speed *= 0.5
        if self.in_quicksand:
            target_speed *= 0.3
        if self.has_status("bleed"):
            target_speed *= 0.7
        if self.is_crouching:
            target_speed *= CROUCH_SPEED_MULT

        # Acceleration and friction based on ground state
        accel = PLAYER_ACCEL if self.on_ground else AIR_ACCEL
        friction = PLAYER_FRICTION if self.on_ground else AIR_FRICTION

        # Apply movement
        if move_dir != 0:
            self.vel.x += move_dir * accel
            # Clamp to target speed
            if abs(self.vel.x) > target_speed:
                self.vel.x = target_speed * (1 if self.vel.x > 0 else -1)
        else:
            # Apply friction
            if abs(self.vel.x) > friction:
                self.vel.x -= friction * (1 if self.vel.x > 0 else -1)
            else:
                self.vel.x = 0

        # Crouch handling
        self.is_crouching = (keys[pygame.K_s] or keys[pygame.K_DOWN]) and self.on_ground

        # Slide initiation
        if self.is_crouching and is_running and self.slide_cooldown <= 0 and abs(self.vel.x) > 1.5:
            self._start_slide()

        # Jump handling
        self._handle_jump(keys)

        # Quicksand escape
        if self.in_quicksand and keys[pygame.K_SPACE]:
            self.vel.y -= 0.8  # Help escape

    def _handle_jump(self, keys):
        """Handle jumping with coyote time and jump buffer."""
        jump_pressed = keys[pygame.K_SPACE]

        # Buffer jump input
        if jump_pressed and not self.prev_jump:
            self.jump_buffer = JUMP_BUFFER_TIME

        self.prev_jump = jump_pressed

        # Try to jump
        can_jump = self.coyote_timer > 0 or self.jumps_remaining > 0
        if self.jump_buffer > 0 and can_jump and not self.is_sliding:
            # Calculate jump power
            jump_power = JUMP_SPEED
            if self.in_quicksand:
                jump_power *= 0.5

            self.vel.y = jump_power
            self.jump_buffer = 0.0
            self.coyote_timer = 0.0
            self.jumps_remaining -= 1
            self.jump_held = True
            self.is_jumping = True
            self.on_ground = False

        # Variable jump height
        if not jump_pressed and self.jump_held and self.vel.y < 0:
            self.vel.y *= JUMP_RELEASE_MULT
            self.jump_held = False

        # No longer jumping once falling
        if self.vel.y >= 0:
            self.is_jumping = False

    def _start_slide(self):
        """Initiate a slide."""
        self.is_sliding = True
        self.slide_timer = SLIDE_DURATION
        self.slide_direction = 1 if self.facing_right else -1
        self.vel.x = SLIDE_SPEED * self.slide_direction

    def _handle_sliding(self, dt, keys):
        """Handle slide movement."""
        self.slide_timer -= dt

        # Maintain slide speed with some decay
        self.vel.x = SLIDE_SPEED * self.slide_direction * (self.slide_timer / SLIDE_DURATION)

        # End slide
        if self.slide_timer <= 0 or not self.on_ground:
            self.is_sliding = False
            self.slide_cooldown = SLIDE_COOLDOWN

    def _handle_climbing(self, dt, keys):
        """Handle ladder/vine climbing."""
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
            self.vel.y = JUMP_SPEED * 0.75
            self.jump_held = True
            self.is_jumping = True

        self.prev_jump = keys[pygame.K_SPACE]

    def _handle_attack(self, dt, keys):
        """Handle attack input and state."""
        # Start attack
        if keys[pygame.K_j] and not self.attacking and self.attack_cooldown <= 0:
            self.attacking = True
            self.attack_timer = ATTACK_DURATION
            self.attack_hit_enemies.clear()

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
                self.attack_cooldown = ATTACK_COOLDOWN

    def _apply_physics(self, dt, solids):
        """Apply gravity and collision."""
        # Apply gravity with apex modification for floatier jumps
        if not self.climbing:
            gravity = GRAVITY
            # Reduce gravity at jump apex for better control
            if self.is_jumping and abs(self.vel.y) < 1.5:
                gravity = JUMP_APEX_GRAVITY
            # Quicksand affects gravity
            if self.in_quicksand:
                gravity *= 0.3

            self.vel.y = min(self.vel.y + gravity, MAX_FALL_SPEED)

        # Apply velocity and collide
        # Horizontal
        self.rect.x += int(self.vel.x)
        self._collide(solids, axis="x")

        # Vertical
        self.rect.y += int(self.vel.y)
        self.on_ground = False
        self._collide(solids, axis="y")

    def _collide(self, solids, axis):
        """Handle collision with solid tiles."""
        for rect in solids:
            if self.rect.colliderect(rect):
                if axis == "x":
                    if self.vel.x > 0:
                        self.rect.right = rect.left
                    elif self.vel.x < 0:
                        self.rect.left = rect.right
                    self.vel.x = 0
                    # Stop slide on wall collision
                    if self.is_sliding:
                        self.is_sliding = False
                else:
                    if self.vel.y > 0:
                        self.rect.bottom = rect.top
                        self.on_ground = True
                        self.is_jumping = False
                    elif self.vel.y < 0:
                        self.rect.top = rect.bottom
                    self.vel.y = 0

    def _update_status_effects(self, dt):
        """Update active status effects."""
        effects_to_remove = []

        for name, effect in self.status_effects.items():
            expired, should_tick = effect.update(dt)

            if should_tick and effect.damage_per_tick > 0:
                self.health -= effect.damage_per_tick
                if self.health < 0:
                    self.health = 0

            if expired:
                effects_to_remove.append(name)

        for name in effects_to_remove:
            del self.status_effects[name]

    def _update_animation(self):
        """Update animation state based on player state."""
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
        elif abs(self.vel.x) > 0.5:
            self.anim.play("run")
        else:
            self.anim.play("idle")

    def _handle_particles(self, dt, particles):
        """Spawn particles for movement effects."""
        if particles is None:
            return

        # Landing dust
        if self.on_ground and not self.was_on_ground and self.vel.y > 2:
            particles.spawn_dust(self.rect.centerx, self.rect.bottom, 8)

        # Running dust
        if self.on_ground and abs(self.vel.x) > 1.5:
            self.run_dust_timer += dt
            if self.run_dust_timer > 0.12:
                particles.spawn_dust(self.rect.centerx, self.rect.bottom, 2)
                self.run_dust_timer = 0
        else:
            self.run_dust_timer = 0

        # Slide dust
        if self.is_sliding:
            particles.spawn_dust(self.rect.centerx, self.rect.bottom, 3)

    def take_damage(self, source_x, amount=1):
        """Take damage from a source."""
        if self.invuln_timer > 0:
            return False

        self.health -= amount
        self.invuln_timer = INVULN_TIME
        self.hurt_timer = HURT_STUN_TIME

        # Knockback away from source
        direction = -1 if self.rect.centerx < source_x else 1
        self.vel.x = direction * HURT_KNOCKBACK_X
        self.vel.y = HURT_KNOCKBACK_Y

        # Cancel actions
        self.attacking = False
        self.is_sliding = False
        self.climbing = False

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
        """Return attack hitbox if attacking in active frames."""
        # Only return hitbox during active attack frames
        if self.attacking and self.attack_timer > ATTACK_DURATION * 0.3:
            return self.attack_rect
        return None

    def heal(self, amount):
        """Heal the player."""
        self.health = min(self.health + amount, self.max_health)

    def respawn(self, pos):
        """Respawn the player at a position."""
        self.rect.topleft = pos
        self.vel.update(0, 0)
        self.health = 3
        self.invuln_timer = 0.5
        self.hurt_timer = 0.0
        self.reached_exit = False
        self.fell_in_pit = False
        self.attacking = False
        self.climbing = False
        self.is_sliding = False
        self.is_crouching = False
        self.status_effects.clear()

    def draw(self, surface, camera):
        """Draw the player."""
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
            # Fallback to colored rectangle
            pygame.draw.rect(surface, (100, 150, 100),
                           (self.rect.x - cam_x, self.rect.y - cam_y,
                            self.rect.width, self.rect.height))

        # Draw attack slash effect
        if self.attacking and self.attack_timer > ATTACK_DURATION * 0.3:
            self._draw_attack_effect(surface, camera)

    def _draw_attack_effect(self, surface, camera):
        """Draw the attack slash visual."""
        cam_x, cam_y = camera.offset
        attack_x = self.attack_rect.x - cam_x
        attack_y = self.attack_rect.y - cam_y

        # Draw arc slash
        color = (220, 220, 230)
        if self.facing_right:
            pygame.draw.arc(surface, color,
                          (attack_x - 4, attack_y - 4,
                           self.attack_rect.width + 8, self.attack_rect.height + 8),
                          -0.5, 1.5, 2)
        else:
            pygame.draw.arc(surface, color,
                          (attack_x - 4, attack_y - 4,
                           self.attack_rect.width + 8, self.attack_rect.height + 8),
                          1.6, 3.6, 2)
