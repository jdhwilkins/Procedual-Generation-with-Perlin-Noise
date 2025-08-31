import numpy as np
import matplotlib.pyplot as plt
from noise import pnoise2

# Set terrain size and Perlin noise parameters
width, height = 200, 200
zoom_level = 50.0  # Scale (zoom in/out)
detail_layers = 6  # Number of layers of detail
layer_strength = 0.5  # Influence of each added layer
frequency_multiplier = 1  # Detail increase per layer

# Generate Perlin noise heightmap
terrain = np.zeros((height, width))
moisture = np.zeros((height, width))  # Extra noise for biome variation

for y in range(height):
    for x in range(width):
        nx, ny = x / zoom_level, y / zoom_level
        
        # Terrain elevation
        elevation = pnoise2(nx, ny, octaves=detail_layers, persistence=layer_strength, 
                            lacunarity=frequency_multiplier)
        
        # Moisture (affects biome type)
        moisture_value = pnoise2(nx * 0.5, ny * 0.5, octaves=3, persistence=0.5, lacunarity=2.0)
        
        terrain[y][x] = elevation
        moisture[y][x] = moisture_value

# Normalize values between 0 and 1
terrain = (terrain - np.min(terrain)) / (np.max(terrain) - np.min(terrain))
moisture = (moisture - np.min(moisture)) / (np.max(moisture) - np.min(moisture))

# Define biome classification based on elevation & moisture
def get_biome(elev, moist):
    if elev < 0.3:  # Water
        return (0, 0, 0.5)  # Deep Blue
    elif elev < 0.4:  
        return (0, 0.2, 0.7)  # Shallow Water
    elif elev < 0.45:
        return (0.9, 0.8, 0.6)  # Beach (Sand)
    elif elev < 0.6:
        return (0.1, 0.6, 0.2) if moist > 0.5 else (0.5, 0.7, 0.2)  # Forest or Grassland
    elif elev < 0.75:
        return (0.4, 0.3, 0.2)  # Hills
    elif elev < 0.9:
        return (0.6, 0.6, 0.6)  # Mountains
    else:
        return (1, 1, 1)  # Snowy Peaks

# Create color map based on biomes
biome_colors = np.zeros((height, width, 3))
for y in range(height):
    for x in range(width):
        biome_colors[y, x] = get_biome(terrain[y, x], moisture[y, x])

# Create 3D meshgrid
X, Y = np.meshgrid(np.arange(width), np.arange(height))

# Plot 3D terrain with biome colors
fig = plt.figure(figsize=(12, 7))
ax = fig.add_subplot(111, projection='3d')

# Flatten data for surface plot
ax.plot_surface(X, Y, terrain, facecolors=biome_colors, rstride=1, cstride=1, antialiased=False)

# Set labels and title
ax.set_xlabel("X Coordinate")
ax.set_ylabel("Y Coordinate")
ax.set_zlabel("Height")
ax.set_title("Procedural Terrain with Biome Variations")

plt.show()

