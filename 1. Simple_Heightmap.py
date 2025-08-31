import numpy as np
import matplotlib.pyplot as plt

def generate_heightmap(output_size, scale):

    # interpolation function
    def fade(t):
        return t * t * t * (t * (t * 6 - 15) + 10)

    # output array
    heightmap = np.zeros((output_size, output_size))

    # iterate over each pixel in the output
    for i in range(output_size):
        for j in range(output_size):
            x = i * scale
            y = j * scale

            # Wrap within repeat range to avoid boundary issues
            x %= repeat
            y %= repeat

            # Grid cell coordinates
            x1, y1 = int(x) % repeat, int(y) % repeat
            x2, y2 = (x1 + 1) % repeat, (y1 + 1) % repeat

            # Distance vectors from the corners
            dA, dB, dC, dD = [x1 - x, y1 - y], \
                            [x1 - x, y2 - y], \
                            [x2 - x, y1 - y], \
                            [x2 - x, y2 - y]

            # Identify gradient vectors
            gA, gB, gC, gD = gradients[int_lattice[x1, y1]], \
                            gradients[int_lattice[x1, y2]], \
                            gradients[int_lattice[x2, y1]], \
                            gradients[int_lattice[x2, y2]] 

            # Compute dot products
            dotA, dotB, dotC, dotD = np.dot(dA, gA), \
                                    np.dot(dB, gB), \
                                    np.dot(dC, gC), \
                                    np.dot(dD, gD)

            # Compute fade values
            u, v = fade(x - x1), fade(y - y1)

            # Interpolation
            tmp1 = u * dotC + (1 - u) * dotA
            tmp2 = u * dotD + (1 - u) * dotB
            pixel_value = v * tmp2 + (1 - v) * tmp1  # Interpolating in the y-direction last

            heightmap[i, j] = pixel_value

    return heightmap

# MAIN
repeat = 128
seed =  123456
np.random.seed(seed)

gradients = [(1,1), (-1,1), (1,-1), (-1,-1), (1,0), (-1,0), (0,1), (0,-1)]
int_lattice = np.random.randint(8, size=(repeat, repeat))

# generate terrain
output_size = 128
scale = 0.03
heightmap = generate_heightmap(output_size, scale)

# Plot the terrain as a 3D surface
X, Y = np.meshgrid(np.arange(output_size), np.arange(output_size))
fig = plt.figure(figsize=(10, 6))
ax = fig.add_subplot(111, projection='3d')
ax.plot_surface(X, Y, heightmap, cmap='terrain')
ax.set_xticks([])
ax.set_yticks([])
ax.set_zticks([])
ax.grid(False)
plt.show()