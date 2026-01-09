"""
Example: Creating a simple snowflake sprite programmatically.
This shows how to define sprites with individual light bulbs.
"""
from sprite_manager import SpriteManager, LightSprite
import arcade

# Create a sprite manager
sprite_manager = SpriteManager()

# Create a snowflake sprite
snowflake = sprite_manager.add_sprite("snowflake_01", (500, 500))

# Define a simple 8-armed snowflake pattern
# Center bulb
snowflake.add_bulb(0, 0, (255, 255, 255))

# 8 arms extending outward
arms = []
arm_length = 5
for angle in range(0, 360, 45):  # 8 arms, 45 degrees apart
    import math
    for i in range(1, arm_length + 1):
        x = int(i * math.cos(math.radians(angle)))
        y = int(i * math.sin(math.radians(angle)))
        snowflake.add_bulb(x, y, (200, 200, 255))
        arms.append(len(snowflake.bulbs) - 1)

# Define parts for animation
snowflake.define_part("center", [0])
snowflake.define_part("arms", arms)

print(f"Created snowflake with {len(snowflake.bulbs)} bulbs")
print(f"Parts: center (1 bulb), arms ({len(arms)} bulbs)")
