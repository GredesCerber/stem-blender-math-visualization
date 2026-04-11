import bpy
import math

N = 50


def f(x, y):
    return math.sin(x) * math.cos(y)


xs = [-5 + i * 10 / (N - 1) for i in range(N)]
verts = [(x, y, f(x, y)) for x in xs for y in xs]
faces = [
    (i * N + j, i * N + j + 1, (i + 1) * N + j + 1, (i + 1) * N + j)
    for i in range(N - 1)
    for j in range(N - 1)
]

mesh = bpy.data.meshes.new("Surface")
mesh.from_pydata(verts, [], faces)
mesh.update()
obj = bpy.data.objects.new("Surface", mesh)
bpy.context.collection.objects.link(obj)

# Быстрый colormap по высоте (низ -> синий, верх -> красный)
z_values = [z for _, _, z in verts]
z_min = min(z_values)
z_max = max(z_values)
z_span = (z_max - z_min) or 1.0

color_layer = mesh.color_attributes.new(
    name="height_color",
    type="FLOAT_COLOR",
    domain="POINT",
)
for index, z in enumerate(z_values):
    t = (z - z_min) / z_span
    color_layer.data[index].color = (t, 0.2, 1.0 - t, 1.0)

mat = bpy.data.materials.new("HeightColor")
mat.use_nodes = True
nodes = mat.node_tree.nodes
links = mat.node_tree.links
bsdf = nodes["Principled BSDF"]
attr = nodes.new("ShaderNodeAttribute")
attr.attribute_name = "height_color"
links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
obj.data.materials.append(mat)
