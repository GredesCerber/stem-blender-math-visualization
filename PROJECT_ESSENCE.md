# Суть проекта STEM Blender Math Visualization

## 🎯 Главная идея

**Превратить абстрактную математику в интерактивную 3D-визуализацию в Blender.**

Проект — это образовательная методичка в формате **трёх учебных актов**, где ученики пишут простой Python-код прямо в Blender Scripting и видят результат в реальном времени:

1. **Акт 1:** Функция двух переменных `z = f(x, y)` превращается в волнистую поверхность
2. **Акт 2:** Матрица 0/1 (лабиринт) становится лабиринтом из кубиков в 3D
3. **Акт 3:** Алгоритм поиска пути прокладывает маршрут и визуализирует его красной линией

---

## 📚 Структура проекта (что должно быть)

### 1. Документация (docs/)

```
docs/
├── README.md                          # Единая карта документации
├── metodichka/
│   ├── методичка.md                   # Основной markdown-источник
│   ├── Методичка.docx                 # Печатная версия (собирается из .md)
│   ├── VISION_V2.md                   # Требования к структуре методики
│   ├── SCREENSHOTS.md                 # Плейсхолдеры для изображений
│   └── old/                           # Архив старых версий
└── guides/                            # Доп. материалы для преподавателя
```

**Ключевая идея:** Методичка самодостаточна
- Ученик открывает DOCX
- Копирует код из методички
- Вставляет в `Blender → Scripting → New → Paste → Run Script`
- Видит результат в Viewport
- Выполняет задания для ученика

**Метаданные:** Методичка собирается из `методичка.md` в DOCX с помощью `scripts\build_metodichka_docx.py`

---

### 2. Исходные скрипты (scripts/)

#### 2.1 Математическое ядро

```
scripts/
├── function_library.py                # Источник истины для формул и дефолтов
│                                      # (FUNCTION_REGISTRY, SurfaceConfig, валидация)
├── visualize_function.py              # Визуализация функции z=f(x,y) + colormap
├── generate_surface_mesh.py           # Mesh-генерация (bmesh-вариант)
├── setup_geometry_nodes_surface.py    # Интерактивный GN-режим (wave только)
└── enhanced_camera_utils.py           # Утилиты камеры/света и автонаведение
```

#### 2.2 Поиск пути (pathfinding/)

```
scripts/pathfinding/
├── terrain_graph.py                   # Конвертирует сетку в граф узлов
├── cost_functions.py                  # Стоимость ребра (евклидова, манхэттенская и т.д.)
├── search.py                          # Dijkstra, A*, поиск маршрута
├── labyrinth.py                       # Генератор лабиринта (Recursive Backtracking)
├── visualize_labyrinth_in_blender.py  # Лабиринт + путь в Blender (CLI + Blender-режим)
└── visualize_path_in_blender.py       # Поиск пути на поверхности (CLI + Blender-режим)
```

#### 2.3 Артефакты учебных материалов

```
scripts/
├── create_individual_blend_files.py   # Генерирует готовые .blend примеры
├── create_visualizer_blend.py         # Создаёт интерактивную сцену FunctionVisualizer_*.blend
├── batch_render.py                    # Массовый рендер сцен (PNG + manifest JSON/CSV)
└── export_experiment_table.py         # Сводные таблицы экспериментов (CSV/Markdown)
```

#### 2.4 Сборка

```
scripts/
└── build_metodichka_docx.py           # Компилирует методичка.md → Методичка.docx
```

---

### 3. Примеры (examples/)

```
examples/standalone/
├── act1_surface.py            # ~15 строк: функция → поверхность (работает без репо)
├── act2_labyrinth.py          # ~25 строк: лабиринт → 3D-кубики
└── act3_pathfinding.py        # ~30 строк: BFS-алгоритм → поиск пути
```

**Назначение:** Вставляются в Blender Scripting и работают автономно. Это же ядро переиспользуется в методичке.

---

### 4. Тесты (tests/)

```
tests/
├── test_function_library.py    # Формулы, параметры, валидация
├── test_pathfinding.py         # Граф, Dijkstra, A*
└── test_labyrinth.py           # Генератор лабиринта, поиск пути
```

**Команды:**
```powershell
python -m unittest discover -s tests
python -m unittest tests\test_labyrinth.py
```

---

### 5. Готовые артефакты (assets/)

```
assets/
├── metodichka/                 # Печатная методичка (DOCX)
├── renders/                    # PNG-рендеры (сетки лабиринтов, поверхностей)
│   └── render_manifest.json    # Метаданные рендеров
└── screenshots/                # Скриншоты для методички (плейсхолдеры)
```

---

### 6. Корневое содержимое

```
README.md                      # Общий обзор, быстрый запуск
GETTING_STARTED.md            # За 5 минут до первого рендера
PROJECT_ESSENCE.md            # Этот файл: суть и архитектура
.github/copilot-instructions.md  # Правила для AI-agent
```

---

## 🏗️ Архитектурные принципы

### 1. Единое ядро для формул и параметров

**Источник истины:** `function_library.py`

- `FUNCTION_REGISTRY` — каталог всех математических функций
- `SurfaceConfig` — стандартная структура параметров
- `validate_surface_config()` — валидация
- `build_common_parser()` — общий CLI-парсер
- Все скрипты переиспользуют это ядро → **нет дублирования**

### 2. Graceful fallback (без Blender)

Каждый скрипт работает **и с Blender, и без Blender:**
- С `bpy` → полная визуализация в Blender + PNG-рендер
- Без `bpy` → ASCII-вывод + CSV (маршруты, координаты точек)

Пример:
```python
try:
    import bpy
    HAS_BPY = True
except ImportError:
    HAS_BPY = False
    print("[INFO] bpy не найден — ASCII и CSV только")
```

### 3. Трёхуровневая визуализация

Каждый объект поддерживает три режима:

1. **Предпросмотр** → ASCII (консоль)
2. **Экспорт** → CSV (координаты точек, маршруты)
3. **Финал** → Blender PNG-рендер (красивые картинки)

### 4. Координаты в лабиринте: (col, row)

**Важно:** В путях и маршрутах лабиринта используется `(col, row)`, а **не** `(row, col)`.

При экспорте в Blender используется `maze_path_to_scene_points()` для корректного преобразования в world coordinates.

---

## 🎓 Три акта методички

### Акт 1. Функция становится формой (15 строк кода)

**Тема:** `z = f(x, y)` как поверхность

**Где:** Scripting → вставить → run

**Что видит ученик:** волнистая поверхность, которая меняется при изменении формулы

**Задания:**
- Замени `sin(x)*cos(y)` на `x*x + y*y` (парабала)
- Замени на `x*x - y*y` (седло)
- Попробуй `exp(-(x*x+y*y)/3)` (гауссова гора)

---

### Акт 2. Лабиринт как мир (25 строк кода)

**Тема:** Матрица 0/1 → 3D сцена

**Где:** Scripting → вставить → run (или фиксированный лабиринт 11×11)

**Что видит ученик:** лабиринт из кубиков, где стены = 1, проход = 0

**Задания:**
- Добавь свой лабиринт (отредактируй матрицу)
- Раскрась стены и пол разными цветами
- Добавь маркеры старта (зелёный) и финиша (жёлтый)

---

### Акт 3. Поиск пути (30-40 строк кода)

**Тема:** BFS/A* алгоритм прокладывает маршрут

**Где:** Scripting → вставить → run

**Что видит ученик:** красная линия тянется от старта к финишу, показывая найденный путь

**Задания:**
- Сравни BFS и A* по длине пути
- Добавь препятствия и посмотри, как алгоритм их обходит
- Попробуй нарушить маршрут (удалить куб стены) → алгоритм найдёт другой путь

---

## ✅ Что должно быть завершено

### ✅ Обязательно

- [x] `function_library.py` — ядро формул и параметров
- [x] `visualize_function.py` — базовая визуализация `z = f(x, y)`
- [x] `pathfinding/terrain_graph.py` — конвертер сетки → граф
- [x] `pathfinding/search.py` — Dijkstra, A*
- [x] `pathfinding/labyrinth.py` — генератор лабиринта + поиск пути
- [x] `visualize_labyrinth_in_blender.py` — лабиринт в Blender с маршрутом
- [x] `examples/standalone/act*.py` — три автономных примера
- [x] Тесты в `tests/`
- [x] README.md, GETTING_STARTED.md
- [x] Документация в `docs/`
- [x] Методичка: markdown-источник в `docs/metodichka/методичка.md`
- [x] Скрипт сборки DOCX: `build_metodichka_docx.py`

### ⏳ Опционально (расширения)

- [ ] Colormap для поверхности (цвет по высоте) — easy win
- [ ] Bidirectional BFS для лабиринта — прикладное расширение
- [ ] Интерактивные GN-сцены для других функций (волна есть, нужны ещё)
- [ ] Оптимизация рендеров больших лабиринтов (50×50+)
- [ ] WebGL-экспорт сцен

---

## 🚀 Быстрый запуск (повторение)

### Для студента: Работа в Blender Scripting

```
1. Открой Blender
2. Перейди на вкладку "Scripting"
3. Создай новый скрипт (New)
4. Скопируй код из методички
5. Нажми "Run Script"
6. Смотри результат в Viewport
```

### Для разработчика: Команды в PowerShell

```powershell
# Полный прогон тестов
python -m unittest discover -s tests

# Один тест
python -m unittest tests\test_pathfinding.py

# Сборка методички DOCX
python scripts\build_metodichka_docx.py

# Генерация готовых .blend-файлов
blender --background --python scripts\create_individual_blend_files.py

# Рендер лабиринта 21×21 с A*
blender --background --python scripts\pathfinding\visualize_labyrinth_in_blender.py -- --rows 21 --cols 21 --seed 42 --algorithm astar --output assets\renders\labyrinth_far_with_path.png

# Batch-рендер (сначала dry-run)
python scripts\batch_render.py --dry-run --output-dir assets\renders
python scripts\batch_render.py --blender-exe "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" --output-dir assets\renders
```

---

## 📖 Основные документы (в порядке чтения)

1. **[README.md](README.md)** — общий обзор
2. **[GETTING_STARTED.md](GETTING_STARTED.md)** — быстрый старт
3. **[docs/README.md](docs/README.md)** — карта документации
4. **[docs/metodichka/методичка.md](docs/metodichka/методичка.md)** — основная методичка
5. **[docs/metodichka/VISION_V2.md](docs/metodichka/VISION_V2.md)** — требования структуры
6. **[scripts/README.md](scripts/README.md)** — техническая карта скриптов
7. **[.github/copilot-instructions.md](.github/copilot-instructions.md)** — правила для AI

---

## 🎨 Визуальный стиль методички

Методичка в DOCX формате:
- **Заголовки:** крупные, с горизонтальными линиями
- **Код:** моноширинный шрифт, серый фон, цветное выделение синтаксиса
- **Врезки:** жёлтые boxes («Для преподавателя»), красные alerts
- **Структура:** каждый акт = одна глава с одной темой и одним кодом
- **Скриншоты:** плейсхолдеры, ученик вставляет свои при выполнении

---

## 🔧 Правила разработки

1. **Не дублируй формулы** → переиспользуй `function_library.py`
2. **Graceful fallback:** работает и с `bpy`, и без (ASCII/CSV)
3. **Для Blender CLI:** используй `blender --background --python <script> -- <args>`
4. **Bootstrap скрипт:** всегда установи `sys.path` для импортов
5. **Стандартный entrypoint:** `main()` под `if __name__ == "__main__"`, `ValueError` → `[ERROR]`
6. **Координаты лабиринта:** используй `(col, row)`, при экспорте преобразуй `maze_path_to_scene_points()`
7. **Windows-first:** пути и команды для Windows
8. **Русский язык:** сообщения об ошибках на русском

---

## 💡 Главная ценность проекта

> **Ученик видит, как абстрактная математика и алгоритмы оживают в 3D.** 
> 
> Не "запомни формулу", а "напиши 15 строк кода → видишь результат".
> 
> Расширяет кругозор STEM: математика + программирование + 3D-графика.

---

*Последнее обновление: 2026-04-12*
