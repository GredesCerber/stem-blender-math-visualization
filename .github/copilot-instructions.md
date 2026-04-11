# Copilot instructions for this repository

## Обязательное чтение перед изменениями

Перед любой работой сначала просмотрите:

1. `README.md`
2. `GETTING_STARTED.md`
3. `scripts\README.md`
4. `docs\README.md`
5. `docs\ai-agent\AI_AGENT_HANDOFF.md`
6. `docs\ai-agent\AI_AGENT_ACCEPTANCE_CHECKLIST.md`
7. `docs\ai-agent\AI_AGENT_EXECUTION_PLAN.md`

`docs\ai-agent\*.md` — это stubs-навигация; актуальный контекст по документации и scope смотрите через `docs\README.md` и `docs\metodichka\VISION_V2.md`.

## Команды build / test / lint

Запускать из корня репозитория.

```powershell
# Полный прогон тестов
python -m unittest discover -s tests

# Один тестовый файл
python -m unittest tests\test_function_library.py
python -m unittest tests\test_pathfinding.py
python -m unittest tests\test_labyrinth.py

# Один тест по имени (пример)
python -m unittest discover -s tests -p "test_pathfinding.py" -k test_path_avoids_circle_obstacle
```

```powershell
# Сборка методички DOCX
python scripts\build_metodichka_docx.py

# Генерация готовых .blend-файлов
blender --background --python scripts\create_individual_blend_files.py
blender --background --python scripts\create_visualizer_blend.py

# Batch-render пресетов (сначала dry-run)
python scripts\batch_render.py --dry-run --output-dir assets\renders
python scripts\batch_render.py --blender-exe "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" --output-dir assets\renders
```

Отдельной lint-конфигурации в репозитории нет (`ruff`/`flake8`/`mypy`/`black` files отсутствуют).

## High-level архитектура

### 1) Единое ядро математики и CLI
- `scripts\function_library.py` — источник истины для формул (`FUNCTION_REGISTRY`), параметров (`SurfaceConfig`), валидации (`validate_surface_config`) и общего CLI (`build_common_parser`, `parse_common_cli_args`).
- Все surface/pathfinding-скрипты строятся поверх этого ядра, чтобы не дублировать формулы и аргументы.

### 2) Генерация и визуализация поверхностей
- `scripts\visualize_function.py` — базовый pipeline: геометрия + colormap + optional PNG.
- `scripts\generate_surface_mesh.py` — mesh-вариант через `bmesh`.
- `scripts\setup_geometry_nodes_surface.py` — интерактивный GN-режим (поддерживает только `--function wave`).
- `scripts\enhanced_camera_utils.py` — общие пресеты камеры/света и автонаведение камеры по bbox (`aim_camera_at_bbox`, `mesh_world_bbox`).

### 3) Поиск пути по 3D-поверхности
- `scripts\pathfinding\terrain_graph.py` превращает `generate_surface_grid(...)` в граф узлов с blocked/risk.
- `scripts\pathfinding\cost_functions.py` и `scripts\pathfinding\search.py` реализуют стоимость ребра + Dijkstra/A*.
- `scripts\pathfinding\visualize_path_in_blender.py` связывает CLI, расчет маршрута, экспорт CSV и Blender-визуализацию маршрута.

### 4) Лабиринтный сценарий на том же движке
- `scripts\pathfinding\labyrinth.py` генерирует 2D-лабиринт и адаптирует его в `TerrainGraph`, переиспользуя A*/Dijkstra + bidirectional BFS.
- `scripts\pathfinding\visualize_labyrinth_in_blender.py` использует этот же слой для ASCII/CSV/Blender-визуализации.

### 5) Пайплайн учебных артефактов
- `scripts\create_individual_blend_files.py` и `scripts\create_visualizer_blend.py` собирают демонстрационные `.blend`-артефакты.
- `scripts\batch_render.py` массово запускает Blender-рендеры и пишет manifest (JSON/CSV).
- `scripts\export_experiment_table.py` строит сводные таблицы экспериментов (CSV/Markdown).

### 6) Покрытие тестами
- Тесты на Python `unittest`: `tests\test_function_library.py`, `tests\test_pathfinding.py`, `tests\test_labyrinth.py`.
- Blender-интеграционные сценарии (`bpy`) в CI не прогоняются автоматически.

## Ключевые conventions проекта

- Не дублируйте формулы/дефолты/CLI: переиспользуйте `function_library.py`.
- Для Blender CLI-скриптов сохраняйте паттерн `blender --background --python <script> -- <args>` и разбор аргументов через `extract_user_argv()`.
- При добавлении запускаемых скриптов сохраняйте bootstrap `SCRIPT_DIR`/`sys.path`, чтобы импорты работали и в Blender, и вне Blender.
- Стандартный entrypoint для CLI-скриптов: `main()` под `if __name__ == "__main__":`, `ValueError` -> `[ERROR] ...` -> `SystemExit(2)`.
- Для скриптов с optional Blender-режимом сохраняйте graceful fallback при отсутствии `bpy` (preview/ASCII/CSV вместо падения).
- В pathfinding-лабиринте координаты узлов трактуются как `(col, row)`; при выводе в сцену используйте `maze_path_to_scene_points(...)`, чтобы не перепутать оси.
- Не меняйте без запроса имена `FunctionVisualizer*.blend` и не удаляйте `scripts\enhanced_camera_utils.py`.
- Не добавляйте новые математические функции без явного запроса (сначала закрывается текущий scope).
- Держите команды и названия артефактов синхронизированными между `README.md`, `GETTING_STARTED.md`, `scripts\README.md` и `docs\README.md`.
- Проект Windows-first: в инструкциях используйте Windows-пути и команды.
- В русскоязычных файлах сохраняйте русские пользовательские сообщения/формулировки.
