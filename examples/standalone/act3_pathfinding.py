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
            if grid[nr][nc] == 0 and (nr, nc) not in came_from:
                came_from[(nr, nc)] = (r, c)
                queue.append((nr, nc))

    path, cur = [], dst
    while cur is not None:
        path.append(cur)
        cur = came_from[cur]
    return path[::-1]


path = bfs(maze, start, goal)

rows, cols = len(maze), len(maze[0])
bpy.ops.mesh.primitive_plane_add(size=max(rows, cols), location=((cols - 1) / 2, (rows - 1) / 2, 0))

for r, row in enumerate(maze):
    for c, cell in enumerate(row):
        if cell == 1:
            bpy.ops.mesh.primitive_cube_add(size=1, location=(c, r, 0.5))

for r, c in path:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(c, r, 1.2))
