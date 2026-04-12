import bpy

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

rows, cols = len(maze), len(maze[0])

# Плоскость базы, масштабированная под размер лабиринта
bpy.ops.mesh.primitive_plane_add(size=1, location=((cols - 1) / 2, (rows - 1) / 2, 0))
bpy.context.object.scale = (cols / 2, rows / 2, 1)

# Кубы для стен (X=col, Y=инвертированная строка, Z=0.5)
for r, row in enumerate(maze):
    for c, cell in enumerate(row):
        if cell == 1:
            bpy.ops.mesh.primitive_cube_add(size=1, location=(c, rows - 1 - r, 0.5))
