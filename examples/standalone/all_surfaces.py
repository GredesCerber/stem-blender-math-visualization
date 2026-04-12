"""
all_surfaces.py
===============
Визуализирует все 5 функций поверхностей в одной сцене Blender.

Запуск в Blender Scripting:
1. Создать новый файл
2. Вставить этот скрипт
3. Run Script (Alt+P)
4. Numpad . для центрирования
"""

import bpy
import math


# ============ ФУНКЦИИ ПОВЕРХНОСТЕЙ ============

def paraboloid(x, y, A=1.0, k=1.0):
    """z = A·(x² + y²) — чашевидная форма"""
    return A * (x**2 + y**2)


def saddle(x, y, A=1.0, k=1.0):
    """z = A·(x² − y²) — седло"""
    return A * (x**2 - y**2)


def wave(x, y, A=1.0, k=1.0):
    """z = A·sin(kx)·cos(ky) — волны"""
    return A * math.sin(k * x) * math.cos(k * y)


def ripple(x, y, A=1.0, k=1.0):
    """z = A·sin(k·r), где r = √(x² + y²) — круги"""
    r = math.sqrt(x**2 + y**2)
    return A * math.sin(k * r)


def gaussian(x, y, A=1.0, k=1.0, sigma=2.0):
    """z = A·exp(−(x²+y²)/σ²) — купол"""
    return A * math.exp(-(x**2 + y**2) / (sigma**2))


# ============ ПАРАМЕТРЫ ============

FUNCTIONS = [
    ("paraboloid", paraboloid, 0.3, 1.0),   # ↓ Уменьшено с 1.5
    ("saddle", saddle, 0.3, 1.0),          # ↓ Уменьшено с 1.5
    ("wave", wave, 1.0, 1.5),
    ("ripple", ripple, 1.0, 2.0),
    ("gaussian", gaussian, 1.5, 2.0),
]

N = 40  # Плотность сетки
BOUNDS = (-5, 5)  # Диапазон координат
SPACING = 12  # Расстояние между поверхностями


# ============ ГЕНЕРАТОР СЕТКИ ============

def make_surface(func, func_name, A, k, sigma=2.0, offset_x=0, offset_y=0):
    """Создает mesh для одной поверхности и возвращает объект"""

    lo, hi = BOUNDS
    xs = [lo + i * (hi - lo) / (N - 1) for i in range(N)]
    ys = xs[:]

    # Генерируем вершины
    verts = []
    for y in ys:
        for x in xs:
            if func_name == "gaussian":
                z = func(x, y, A, k, sigma)
            else:
                z = func(x, y, A, k)
            verts.append((x + offset_x, y + offset_y, z))

    # Генерируем грани
    faces = []
    for j in range(N - 1):
        for i in range(N - 1):
            v0 = j * N + i
            v1 = v0 + 1
            v2 = v0 + N + 1
            v3 = v0 + N
            faces.append((v0, v1, v2, v3))

    # Создаем mesh и объект
    mesh = bpy.data.meshes.new(f"Surface_{func_name}")
    mesh.from_pydata(verts, [], faces)
    mesh.update()

    obj = bpy.data.objects.new(f"Object_{func_name}", mesh)
    bpy.context.collection.objects.link(obj)

    # ============ РАСКРАСКА ПО ВЫСОТЕ ============

    z_values = [z for _, _, z in verts]
    z_min, z_max = min(z_values), max(z_values)
    z_span = (z_max - z_min) or 1.0

    # Цветовой слой
    color_layer = mesh.color_attributes.new(
        name="height_color", type="FLOAT_COLOR", domain="POINT")

    for i, z in enumerate(z_values):
        t = (z - z_min) / z_span  # нормализация 0..1
        # Градиент: синий (низ) -> красный (верх)
        color_layer.data[i].color = (t, 0.2, 1.0 - t, 1.0)

    # Материал с цветовым градиентом
    mat = bpy.data.materials.new(f"Material_{func_name}")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    nodes.clear()

    # Узлы: Attribute + BSDF + вывод
    attr_node = nodes.new("ShaderNodeAttribute")
    attr_node.attribute_name = "height_color"

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    output = nodes.new("ShaderNodeOutputMaterial")

    links.new(attr_node.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])

    obj.data.materials.append(mat)

    return obj


# ============ ГЛАВНОЕ ============

print("🎨 Создание 5 поверхностей...")

spacing_x = SPACING
spacing_y = SPACING

# Расположение в сетку: 3 в первой строке, 2 во второй
positions = [
    (-spacing_x, spacing_y, "paraboloid"),
    (0, spacing_y, "saddle"),
    (spacing_x, spacing_y, "wave"),
    (-spacing_x / 2, -spacing_y, "ripple"),
    (spacing_x / 2, -spacing_y, "gaussian"),
]

# Создаём каждую поверхность
for func_name, func, A, k in FUNCTIONS:
    # Ищем позицию для этой функции
    pos = next(p for p in positions if p[2] == func_name)
    offset_x, offset_y = pos[0], pos[1]

    sigma = 2.0 if func_name == "gaussian" else 1.0

    obj = make_surface(func, func_name, A, k, sigma, offset_x, offset_y)
    print(f"  ✓ {func_name}")

print("✅ Готово! Откройте 3D Viewport.")
print("\nПодсказка: Numpad . для центрирования | Средняя кнопка мыши для вращения")
