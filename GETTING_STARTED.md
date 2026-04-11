# GETTING_STARTED

Короткий старт для демонстрации проекта на занятии.

## 1) Открыть готовую сцену

```powershell
blender FunctionVisualizer_Wave.blend
```

Далее в Blender:
1. Поверните сцену средней кнопкой мыши.
2. Нажмите `F12` для тестового рендера.

## 2) Запустить автономные акты из методички

```powershell
blender --background --python examples\standalone\act1_surface.py
blender --background --python examples\standalone\act2_labyrinth.py
blender --background --python examples\standalone\act3_pathfinding.py
```

## 3) Собрать DOCX-методичку

```powershell
python scripts\build_metodichka_docx.py
```

Результат: `docs\metodichka\Методичка.docx`

## 4) Проверить Python-тесты

```powershell
python -m unittest discover -s tests
```

