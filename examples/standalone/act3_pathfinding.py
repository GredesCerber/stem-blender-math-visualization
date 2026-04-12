import bpy
from collections import deque

maze = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1],
    [1, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
]
start, goal = (1, 1), (9, 9)


def bfs(grid, src, dst):
    queue = deque([src])
    came_from = {src: None}
    while queue:
        r, c = queue.popleft()
        if (r, c) == dst:
            break
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]):
                if grid[nr][nc] == 0 and (nr, nc) not in came_from:
                    came_from[(nr, nc)] = (r, c)
                    queue.append((nr, nc))

    path, cur = [], dst
    if dst in came_from or dst == src:
        while cur is not None:
            path.append(cur)
            cur = came_from.get(cur)
        return path[::-1]
    return []


path = bfs(maze, start, goal)

rows, cols = len(maze), len(maze[0])

# Плоскость базы, масштабированная под размер лабиринта
bpy.ops.mesh.primitive_plane_add(size=1, location=((cols - 1) / 2, (rows - 1) / 2, 0))
bpy.context.object.scale = (cols / 2, rows / 2, 1)

# Кубы для стен (X=col, Y=инвертированная строка, Z=0.5)
for r, row in enumerate(maze):
    for c, cell in enumerate(row):
        if cell == 1:
            bpy.ops.mesh.primitive_cube_add(size=1, location=(c, rows - 1 - r, 0.5))

# Сферы для пути (согласованные координаты)
for r, c in path:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(c, rows - 1 - r, 1.2))

print(f"Путь найден: {len(path)} клеток")

