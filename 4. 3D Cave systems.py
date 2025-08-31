import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation


### 3D CAVE SYSTEMS WITH PERLIN NOISE
### Manual 3D perlin noise implementation (slowr than using a library but illustrative)
### Turn on animation at your own risk (may take up to 10 minutes to render depending on 
###  your machine so make sure to get the parameters right first)
animate = False


# Parameters
repeat = 64 # maybe don't exceed 128
seed = 314158

# 3D Gradient vectors
np.random.seed(seed)
gradients = [
    (1,1,0), (-1,1,0), (1,-1,0), (-1,-1,0), 
    (1,0,1), (-1,0,1), (1,0,-1), (-1,0,-1), 
    (0,1,1), (0,-1,1), (0,1,-1), (0,-1,-1)
]

int_lattice = np.random.randint(len(gradients), size=(repeat, repeat, repeat))

# Fade function for smooth interpolation
def fade(t):
    return t * t * t * (t * (t * 6 - 15) + 10)

# Grid size and scaling
output_size = 30  # Your chosen resolution
scale = 0.1  # Your chosen scale

# 3D Noise grid
voxels = np.zeros((output_size, output_size, output_size))

# Generate Perlin noise
for i in range(output_size):
    for j in range(output_size):
        for k in range(output_size):
            x, y, z = i * scale, j * scale, k * scale
            x %= repeat
            y %= repeat
            z %= repeat

            x1, y1, z1 = int(x) % repeat, int(y) % repeat, int(z) % repeat
            x2, y2, z2 = (x1 + 1) % repeat, (y1 + 1) % repeat, (z1 + 1) % repeat

            dA = [x1 - x, y1 - y, z1 - z]
            dB = [x1 - x, y1 - y, z2 - z]
            dC = [x1 - x, y2 - y, z1 - z]
            dD = [x1 - x, y2 - y, z2 - z]
            dE = [x2 - x, y1 - y, z1 - z]
            dF = [x2 - x, y1 - y, z2 - z]
            dG = [x2 - x, y2 - y, z1 - z]
            dH = [x2 - x, y2 - y, z2 - z]

            gA, gB, gC, gD = (
                gradients[int_lattice[x1, y1, z1]],
                gradients[int_lattice[x1, y1, z2]],
                gradients[int_lattice[x1, y2, z1]],
                gradients[int_lattice[x1, y2, z2]]
            )
            gE, gF, gG, gH = (
                gradients[int_lattice[x2, y1, z1]],
                gradients[int_lattice[x2, y1, z2]],
                gradients[int_lattice[x2, y2, z1]],
                gradients[int_lattice[x2, y2, z2]]
            )

            dotA, dotB, dotC, dotD = np.dot(dA, gA), np.dot(dB, gB), np.dot(dC, gC), np.dot(dD, gD)
            dotE, dotF, dotG, dotH = np.dot(dE, gE), np.dot(dF, gF), np.dot(dG, gG), np.dot(dH, gH)

            u, v, w = fade(x - x1), fade(y - y1), fade(z - z1)

            tmp1 = u * dotE + (1 - u) * dotA
            tmp2 = u * dotF + (1 - u) * dotB
            tmp3 = u * dotG + (1 - u) * dotC
            tmp4 = u * dotH + (1 - u) * dotD

            tmp5 = v * tmp3 + (1 - v) * tmp1
            tmp6 = v * tmp4 + (1 - v) * tmp2

            pixel_value = w * tmp6 + (1 - w) * tmp5

            voxels[i, j, k] = pixel_value
print("3D Perlin noise generation complete.")

# Normalize and apply cave threshold
voxels = (voxels - np.min(voxels)) / (np.max(voxels) - np.min(voxels))
threshold = 0.52  # Your chosen threshold
cave_structure = voxels < threshold  # Make walls denser

# **Color Mapping**
# Walls = brown gradient, Air = dark blue/black
colors = np.empty(cave_structure.shape, dtype=object)
for i in range(output_size):
    for j in range(output_size):
        for k in range(output_size):
            if cave_structure[i, j, k]:
                colors[i, j, k] = (0.8, 0.5, 0.2, 0.8)  # Brown walls, slightly transparent
            else:
                colors[i, j, k] = (0.0, 0.0, 0.1, 0.1)  # Dark blue/black air, very transparent
print("Color mapping complete.")

# **3D Plot with Improved Visibility**
fig = plt.figure(figsize=(10, 10))
ax = fig.add_subplot(111, projection='3d')

# **Use Matplotlib's voxel function to create a cave-like structure**
ax.voxels(cave_structure, facecolors=colors, edgecolors=(0.2, 0.2, 0.2, 0.5))

## ANIMATION ADD ON ###

# hide axes and labels
ax.set_xticks([])
ax.set_yticks([])
ax.set_zticks([])
ax.grid(False)

if animate:

    # Initial view: looking down on the xy-plane
    elevation_start = 75  # Directly above
    elevation_end = -20  # Lowering to a more horizontal angle
    azimuth_start = 0

    # Animation parameters
    frames_descent = 100  # Frames for descending
    frames_orbit = 100  # Frames for final orbit
    total_frames = frames_descent + frames_orbit

    # Animation function
    def update(frame):
        if frame < frames_descent:
            # First phase: descending while orbiting
            elevation = elevation_start - (frame / frames_descent) * (elevation_start - elevation_end)
            azimuth = azimuth_start + (frame * 3.6)  # Rotate
        else:
            # Second phase: maintain elevation, continue orbiting
            elevation = elevation_end
            azimuth = azimuth_start + (frames_descent * 3.6) + ((frame - frames_descent) * 3.6)

        ax.view_init(elev=elevation, azim=azimuth)
        return ax,

    # Create animation
    ani = animation.FuncAnimation(fig, update, frames=total_frames, interval=50, blit=False)

    # Save animation as a GIF
    ani.save("orbit_animation.gif", writer=animation.PillowWriter(fps=20))

plt.show()