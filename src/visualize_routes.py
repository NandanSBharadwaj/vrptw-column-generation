import matplotlib.pyplot as plt
import matplotlib.cm as cm
from route_generator import load_data

# The final optimal C101 solution (828.94, 10 vehicles)
routes = [
    [32,33,31,35,37,38,39,36,34],
    [13,17,18,19,15,16,14,12],
    [81,78,76,71,70,73,77,79,80],
    [57,55,54,53,56,58,60,59],
    [67,65,63,62,74,72,61,64,68,66,69],
    [90,87,86,83,82,84,85,88,89,91],
    [43,42,41,40,44,46,45,48,51,50,52,49,47],
    [98,96,95,94,92,93,97,100,99],
    [20,24,25,27,29,30,28,26,23,22,21],
    [5,3,7,8,10,11,9,6,4,2,1,75],
]

instance = load_data("../data/C101.txt")
coords = instance["node_coord"]

fig, ax = plt.subplots(figsize=(11, 9))

colors = cm.tab10.colors if len(routes) <= 10 else cm.tab20.colors

for i, route in enumerate(routes):
    full_path = [0] + route + [0]  # depot -> customers -> depot
    xs = [coords[node][0] for node in full_path]
    ys = [coords[node][1] for node in full_path]
    ax.plot(xs, ys, '-o', color=colors[i % len(colors)],
            linewidth=1.8, markersize=5, alpha=0.85,
            label=f"Vehicle {i+1} ({len(route)} stops)")

# Depot marker (drawn last so it's on top)
depot_x, depot_y = coords[0]
ax.scatter([depot_x], [depot_y], c='black', s=250, marker='*',
           zorder=5, label='Depot', edgecolors='white', linewidths=1)

ax.set_title("VRPTW Solution — Solomon C101 (100 customers)\n"
             "Total distance: 828.94  |  Vehicles: 10  |  Integrality gap: 0.0%\n"
             "Solved via Column Generation (heuristic + exact SPPRC pricing)",
             fontsize=13, fontweight='bold', pad=15)
ax.set_xlabel("X coordinate")
ax.set_ylabel("Y coordinate")
ax.legend(loc='center left', bbox_to_anchor=(1.02, 0.5), fontsize=8, frameon=True)
ax.grid(True, alpha=0.25)
ax.set_aspect('equal')

plt.tight_layout()
plt.savefig("c101_solution.png", dpi=200, bbox_inches='tight')
print("Saved: c101_solution.png")
