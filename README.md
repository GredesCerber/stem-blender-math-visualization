# STEM Blender Math Visualization

Учебный проект по визуализации функций `z = f(x, y)` в Blender и базовому поиску пути.

## Главные документы

- `docs\README.md` — единая карта всей документации (центральный вход).
- `GETTING_STARTED.md` — быстрый запуск за несколько минут.
- `docs\metodichka\Методичка.docx` — итоговое методическое пособие.
- `docs\metodichka\методичка.md` — markdown-исходник методички.
- `docs\metodichka\VISION_V2.md` — зафиксированная структура и требования.

Исторические версии и архивные материалы:

- `docs\metodichka\old\`
- `old\`

## Быстрый запуск

```powershell
# Открыть готовую интерактивную сцену
blender FunctionVisualizer_Wave.blend

# Запустить автономные акты
blender --background --python examples\standalone\act1_surface.py
blender --background --python examples\standalone\act2_labyrinth.py
blender --background --python examples\standalone\act3_pathfinding.py
```

## Сборка методички DOCX

```powershell
python scripts\build_metodichka_docx.py
```

Результат: `docs\metodichka\Методичка.docx`

## Тесты

```powershell
python -m unittest discover -s tests
```

## Ключевые сценарии проекта

1. Визуализация поверхности по формуле (`examples\standalone\act1_surface.py`)
2. Визуализация лабиринта из матрицы (`examples\standalone\act2_labyrinth.py`)
3. Поиск пути BFS с визуализацией (`examples\standalone\act3_pathfinding.py`)

## Возможные расширения (кратко)

- Цвет по высоте для поверхности (быстрый colormap в акте 1).
- Bidirectional BFS для лабиринта как лёгкий прикладной апгрейд поиска.
- Сравнение алгоритмов по длине пути и числу посещённых узлов.

