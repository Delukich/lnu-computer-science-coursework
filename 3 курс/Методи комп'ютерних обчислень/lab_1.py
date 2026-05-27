nx = int(input("Кількість елементів по OX: "))
ny = int(input("Кількість елементів по OY: "))
L = float(input("Загальна довжина по OX: "))
H = float(input("Загальна висота по OY: "))

dx = L / (nx * 2)
dy = H / (ny * 2)

valid_nodes = []
for i in range(2 * nx + 1):
    for j in range(2 * ny + 1):
        if i % 2 == 0 or j % 2 == 0:
            valid_nodes.append((i, j))

if nx <= ny:
    valid_nodes.sort(key=lambda item: (item[1], item[0]))
    element_loop = [(ex, ey) for ey in range(ny) for ex in range(nx)]
else:
    valid_nodes.sort(key=lambda item: (item[0], item[1]))
    element_loop = [(ex, ey) for ex in range(nx) for ey in range(ny)]

node_map = {}
nodes_coords = []
for node_id, (i, j) in enumerate(valid_nodes, start=1):
    node_map[(i, j)] = node_id
    nodes_coords.append([i * dx, j * dy])

elements = []
for ex, ey in element_loop:
    cx = ex * 2
    cy = ey * 2

    el = [
        node_map[(cx, cy)],
        node_map[(cx + 1, cy)],
        node_map[(cx + 2, cy)],
        node_map[(cx + 2, cy + 1)],
        node_map[(cx + 2, cy + 2)],
        node_map[(cx + 1, cy + 2)],
        node_map[(cx, cy + 2)],
        node_map[(cx, cy + 1)]
    ]
    elements.append(el)

print(f"\nКількість вузлів: {len(nodes_coords)}")
print(f"Кількість скінченних елементів: {len(elements)}\n")

print("МАТРИЦЯ КООРДИНАТ ВУЗЛІВ")
print(" Вузол |   X   |   Y  ")
print("-" * 25)
for index, coord in enumerate(nodes_coords):
    print(f" {index + 1:4d}  | {coord[0]:5.2f} | {coord[1]:5.2f}")

print("\nМАТРИЦЯ ЗВ'ЯЗНОСТІ")
for index, el in enumerate(elements):
    nodes_str = "  ".join(f"{n:2d}" for n in el)
    print(f"  {index + 1:2d}  | {nodes_str}")