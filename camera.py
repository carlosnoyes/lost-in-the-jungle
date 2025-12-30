from settings import RENDER_WIDTH, RENDER_HEIGHT


class Camera:
    """Camera with smooth following and look-ahead."""

    def __init__(self, level_width, level_height):
        self._offset_x = 0.0
        self._offset_y = 0.0
        self.target_x = 0.0
        self.target_y = 0.0
        self.level_width = level_width
        self.level_height = level_height
        self.smoothing = 0.12  # Lower = smoother/slower

    @property
    def offset(self):
        """Return integer offset for pixel-perfect rendering."""
        return (int(self._offset_x), int(self._offset_y))

    def update(self, target_rect, vel_x, level_width, level_height):
        # Look-ahead based on movement direction
        if vel_x > 0.5:
            lookahead = 50
        elif vel_x < -0.5:
            lookahead = -30
        else:
            lookahead = 0

        # Calculate target camera position
        target_x = target_rect.centerx - (RENDER_WIDTH // 2 - lookahead)
        target_y = target_rect.centery - (RENDER_HEIGHT // 2) + 10  # Slight downward bias

        # Clamp to level bounds
        max_x = max(0, level_width - RENDER_WIDTH)
        max_y = max(0, level_height - RENDER_HEIGHT)

        self.target_x = min(max(target_x, 0), max_x)
        self.target_y = min(max(target_y, 0), max_y)

        # Smooth interpolation
        self._offset_x += (self.target_x - self._offset_x) * self.smoothing
        self._offset_y += (self.target_y - self._offset_y) * self.smoothing

        # Snap if very close (prevents jitter)
        if abs(self.target_x - self._offset_x) < 0.5:
            self._offset_x = self.target_x
        if abs(self.target_y - self._offset_y) < 0.5:
            self._offset_y = self.target_y

    def snap_to_target(self):
        """Instantly snap camera to target (for level transitions)."""
        self._offset_x = self.target_x
        self._offset_y = self.target_y
