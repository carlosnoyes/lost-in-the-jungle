"""
Analyze level completability based on player physics.
"""

from settings import (
    GRAVITY,
    JUMP_SPEED,
    LEVELS,
    PLAYER_RUN_SPEED,
    PLAYER_SPEED,
    TILE_SIZE,
)

PLAYER_HEIGHT_TILES = 2
SOLID_TILES = {"#", "P"}

# Calculate max jump height
# v^2 = u^2 + 2as, where final velocity = 0 at peak
# 0 = JUMP_SPEED^2 + 2 * GRAVITY * height
# height = -JUMP_SPEED^2 / (2 * GRAVITY)
max_jump_height = abs(JUMP_SPEED ** 2) / (2 * GRAVITY)
max_jump_tiles = max_jump_height / TILE_SIZE

# Calculate time to peak
# v = u + at
# 0 = JUMP_SPEED + GRAVITY * time
time_to_peak = -JUMP_SPEED / GRAVITY

# Calculate horizontal distance at different speeds
# Distance = speed * time_to_peak * 2 (up and down)
horizontal_walk = PLAYER_SPEED * time_to_peak * 2
horizontal_run = PLAYER_RUN_SPEED * time_to_peak * 2

horizontal_walk_tiles = horizontal_walk / TILE_SIZE
horizontal_run_tiles = horizontal_run / TILE_SIZE

print("PLAYER JUMP CAPABILITIES")
print("=" * 50)
print(f"Max jump height: {max_jump_height:.2f} pixels = {max_jump_tiles:.2f} tiles")
print(f"Time to peak: {time_to_peak:.2f} frames")
print(f"Horizontal distance (walk): {horizontal_walk:.2f} pixels = {horizontal_walk_tiles:.2f} tiles")
print(f"Horizontal distance (run): {horizontal_run:.2f} pixels = {horizontal_run_tiles:.2f} tiles")
print()
print("RULES OF THUMB:")
print(f"- Maximum vertical gap: {int(max_jump_tiles)} tiles")
print(f"- Maximum horizontal gap (walking): {int(horizontal_walk_tiles)} tiles")
print(f"- Maximum horizontal gap (running): {int(horizontal_run_tiles)} tiles")
print()
print("Safe gap sizes:")
print("- Horizontal gaps of 1-2 tiles: Easy")
print(f"- Horizontal gaps of 3-4 tiles: Medium (requires running)")
print(f"- Horizontal gaps of 5+ tiles: IMPOSSIBLE")
print(f"- Vertical gaps of 1-3 tiles up: Easy")
print(f"- Vertical gaps of 4+ tiles up: IMPOSSIBLE")
print(f"- Minimum headroom: {PLAYER_HEIGHT_TILES} tiles (1-tile tunnels are IMPOSSIBLE)")
print()

# Now analyze each level
def analyze_level(level_map, level_num):
    """Analyze a level for potential issues."""
    print(f"\nLEVEL {level_num} ANALYSIS")
    print("=" * 50)

    issues = []
    warnings = []

    # Find start position (C) and exit (E)
    start_pos = None
    exit_pos = None

    for y, row in enumerate(level_map):
        for x, tile in enumerate(row):
            if tile == 'C':
                start_pos = (x, y)
            if tile == 'E':
                exit_pos = (x, y)

    if start_pos:
        print(f"Start position: {start_pos}")
    else:
        issues.append("No checkpoint/start position found!")

    if exit_pos:
        print(f"Exit position: {exit_pos}")
    else:
        issues.append("No exit found!")

    # Check for problematic gaps
    for y in range(len(level_map)):
        row = level_map[y]
        x = 0
        while x < len(row):
            # Find solid tiles
            if row[x] in SOLID_TILES:
                # Look ahead for gaps
                solid_start = x
                x += 1
                while x < len(row) and row[x] in SOLID_TILES:
                    x += 1

                # Now we're at the end of solid ground, check gap
                if x < len(row):
                    gap_start = x
                    gap_size = 0
                    while x < len(row) and row[x] not in SOLID_TILES and row[x] != 'L':
                        gap_size += 1
                        x += 1

                    # Check if there's solid ground after gap
                    if x < len(row) and row[x] in SOLID_TILES:
                        # Check vertical alignment
                        same_height = row[x] in SOLID_TILES

                        if gap_size >= 5:
                            issues.append(
                                f"Line {y+1}, cols {gap_start}-{x}: "
                                f"Gap of {gap_size} tiles - IMPOSSIBLE TO CROSS"
                            )
                        elif gap_size == 4:
                            # Check if there's room to run
                            if solid_start + 3 < gap_start:
                                warnings.append(
                                    f"Line {y+1}, cols {gap_start}-{x}: "
                                    f"Gap of {gap_size} tiles - DIFFICULT (needs running jump)"
                                )
                            else:
                                issues.append(
                                    f"Line {y+1}, cols {gap_start}-{x}: "
                                    f"Gap of {gap_size} tiles - Need more runway!"
                                )
                        elif gap_size == 3:
                            warnings.append(
                                f"Line {y+1}, cols {gap_start}-{x}: "
                                f"Gap of {gap_size} tiles - Medium difficulty"
                            )
            else:
                x += 1

    # Check for vertical gaps that are too high
    for x in range(len(level_map[0])):
        for y in range(len(level_map) - 1):
            if x < len(level_map[y]):
                tile = level_map[y][x]
                if tile in SOLID_TILES:
                    # Check if there's a platform above
                    gap_size = 0
                    check_y = y - 1
                    while check_y >= 0 and x < len(level_map[check_y]) and level_map[check_y][x] not in SOLID_TILES and level_map[check_y][x] != 'L':
                        gap_size += 1
                        check_y -= 1

                    if check_y >= 0 and x < len(level_map[check_y]) and level_map[check_y][x] in SOLID_TILES:
                        if gap_size >= 4:
                            issues.append(
                                f"Column {x+1}, lines {check_y+1}-{y+1}: "
                                f"Vertical gap of {gap_size} tiles - TOO HIGH TO JUMP"
                            )

    # Check for 1-tile-high tunnels (player is 2 tiles tall)
    for y in range(2, len(level_map)):
        row = level_map[y]
        for x, tile in enumerate(row):
            if tile in SOLID_TILES:
                if x < len(level_map[y - 1]) and x < len(level_map[y - 2]):
                    if level_map[y - 1][x] not in SOLID_TILES and level_map[y - 2][x] in SOLID_TILES:
                        issues.append(
                            f"Line {y+1}, col {x+1}: "
                            "1-tile clearance under ceiling - player is 2 tiles tall"
                        )

    if issues:
        print("\nISSUES FOUND:")
        for issue in issues:
            print(f"  [X] {issue}")

    if warnings:
        print("\nWARNINGS:")
        for warning in warnings:
            print(f"  [!] {warning}")

    if not issues and not warnings:
        print("[OK] No issues found - level appears completable!")

    return len(issues) == 0

# Analyze all levels
all_ok = True
for i, level in enumerate(LEVELS):
    ok = analyze_level(level, i + 1)
    all_ok = all_ok and ok

print("\n" + "=" * 50)
if all_ok:
    print("[OK] ALL LEVELS APPEAR COMPLETABLE!")
else:
    print("[X] SOME LEVELS HAVE ISSUES - SEE ABOVE")
