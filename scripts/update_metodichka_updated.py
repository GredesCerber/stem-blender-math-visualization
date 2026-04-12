"""
update_metodichka_updated.py
=============================
Обновляет раздел 5.8 в Методичка_updated.docx

Запуск: python scripts/update_metodichka_updated.py
"""
# -*- coding: utf-8 -*-

import os
import sys
import io
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCX_PATH = os.path.join(PROJECT_ROOT, "docs", "metodichka", "Методичка_updated.docx")

# Новый контент для 5.8
NEW_SECTION_5_8 = """### 5.8 Задания для ученика

#### Уровень 1 — базовое понимание

**Задание 1.1:** Поменяйте start и goal местами.

Измените строку:
start, goal = (9, 9), (1, 1)

Вопросы:
• Изменится ли длина пути? Почему?
• Сформируется ли путь вообще?

**Задание 1.2:** Установите новую цель.

start, goal = (1, 1), (5, 5)

Выполните:
1. Найдите путь
2. Определите его длину: print(f"Путь: {len(path)} клеток")
3. Сравните с предыдущим результатом

👉 Подсказка: Путь хранится в списке path. Его длина — len(path).

---

#### Уровень 2 — анализ алгоритма

**Задание 2.1:** Выведите статистику в консоль.

path = bfs(maze, start, goal)
print(f"📊 Статистика:")
print(f"  Длина пути: {len(path)}")
print(f"  Посещено клеток: {len(came_from)}")
print(f"  Соотношение: {len(came_from) / len(path):.1f}x")

Вопросы для анализа:
1. Что показывает len(path)?
2. Что показывает len(came_from)?
3. Почему len(came_from) больше? Когда и почему?

👉 Объяснение:
• came_from хранит все посещённые клетки (даже тупики)
• path — только итоговый маршрут
• Разница показывает, сколько «напрасных» шагов сделал алгоритм

**Задание 2.2:** Сравните разные цели.

for goal in [(5, 5), (9, 9), (3, 3)]:
    path = bfs(maze, start, goal)
    print(f"Goal {goal}: путь={len(path)}, посещено={len(came_from)}")

Вывод: Чем дальше цель, тем больше клеток посещено.

---

#### Уровень 3 — исследование

**Задание 3.1:** Модифицируйте лабиринт.

# Удалите несколько стен
maze[3][5] = 0  # Была стена, стала проход
maze[7][7] = 0

# Или добавьте новые стены
maze[5][5] = 1

Задание:
1. Предскажите: как изменится путь?
2. Запустите: проверьте результат
3. Проанализируйте: почему путь изменился именно так?

Вопрос: BFS всегда находит кратчайший путь? При каких условиях?

👉 Ответ: BFS гарантирует кратчайший путь ТОЛЬКО если все шаги имеют одинаковую «стоимость» (1 клетка = 1 шаг).

---

#### Уровень 4 — продвинутый (A*)

**Задание 4.1:** Реализуйте алгоритм A*.

import heapq

def a_star(grid, src, dst):
    """A* с манхэттенской эвристикой"""
    dist = {src: 0}
    came_from = {src: None}
    heap = [(0, src)]

    while heap:
        _, (r, c) = heapq.heappop(heap)

        if (r, c) == dst:
            break

        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc

            if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]):
                if grid[nr][nc] == 0 and (nr, nc) not in came_from:
                    g = dist[(r, c)] + 1
                    h = abs(nr - dst[0]) + abs(nc - dst[1])
                    f = g + h

                    dist[(nr, nc)] = g
                    came_from[(nr, nc)] = (r, c)
                    heapq.heappush(heap, (f, (nr, nc)))

    path, cur = [], dst
    while cur is not None:
        path.append(cur)
        cur = came_from.get(cur)
    return path[::-1]

**Задание 4.2:** Сравните BFS и A*.

# BFS
path_bfs = bfs(maze, start, goal)

# A*
path_astar = a_star(maze, start, goal)

print(f"BFS:  путь={len(path_bfs)}")
print(f"A*:   путь={len(path_astar)}")

Вопросы:
1. Одинакова ли длина пути? Почему?
2. У какого алгоритма посещено клеток меньше? Почему?
3. Какой быстрее и почему?

👉 BFS исследует много лишних клеток, A* использует эвристику и направляет поиск к цели.

---

#### 🧠 Мини-вывод

Ответьте письменно (2–3 предложения):

1. Почему BFS гарантирует кратчайший путь?
2. В чём слабость BFS?
3. Когда лучше использовать A* вместо BFS?
4. Что такое эвристика и зачем она нужна?
"""


def find_and_replace_section(doc, section_marker, new_content):
    """Найти и заменить раздел в документе"""
    found = False
    start_idx = None
    end_idx = None

    # Ищем начало раздела
    for i, para in enumerate(doc.paragraphs):
        if section_marker in para.text:
            start_idx = i
            found = True
            print(f"  ✓ Найден раздел на строке {i}: {para.text[:50]}")
            break

    if not found:
        print(f"  ❌ Раздел '{section_marker}' не найден")
        return False

    # Ищем конец раздела (следующий заголовок)
    for i in range(start_idx + 1, len(doc.paragraphs)):
        para = doc.paragraphs[i]
        # Если это новый заголовок (начинается с ##)
        if para.style.name.startswith('Heading'):
            end_idx = i
            break

    if end_idx is None:
        end_idx = len(doc.paragraphs)

    print(f"  Удаляю абзацы {start_idx + 1} ... {end_idx - 1}")

    # Удаляем старый контент (кроме заголовка)
    for i in range(end_idx - 1, start_idx, -1):
        p = doc.paragraphs[i]._element
        p.getparent().remove(p)

    print(f"  Добавляю новый контент...")

    # Парсим новый контент и добавляем
    lines = new_content.strip().split('\n')
    for line in lines:
        if line.startswith('####'):
            p = doc.paragraphs[start_idx]._p.addnext(doc.add_paragraph(line[5:], style='Heading 4')._p)
        elif line.startswith('###'):
            p = doc.paragraphs[start_idx]._p.addnext(doc.add_paragraph(line[4:], style='Heading 3')._p)
        elif line.startswith('**') and line.endswith('**'):
            text = line[2:-2]
            p = doc.add_paragraph(text, style='Normal')
            p.paragraph_format.space_before = Pt(6)
        elif line.startswith('•'):
            doc.add_paragraph(line[1:].strip(), style='List Bullet')
        elif line.startswith('1. ') or line.startswith('2. ') or line.startswith('3. '):
            doc.add_paragraph(line[3:], style='List Number')
        elif line.strip():
            doc.add_paragraph(line, style='Normal')
        else:
            doc.add_paragraph()

    return True


def main():
    print("[START] Обновление Методичка_updated.docx...\n")

    if not os.path.exists(DOCX_PATH):
        print(f"❌ Файл не найден: {DOCX_PATH}")
        return

    print(f"📖 Загружаю документ...")
    doc = Document(DOCX_PATH)

    print(f"\n🔍 Поиск раздела 5.8...\n")
    if find_and_replace_section(doc, "5.8", NEW_SECTION_5_8):
        print(f"\n💾 Сохраняю документ...")
        doc.save(DOCX_PATH)
        print(f"✅ Готово! Раздел 5.8 обновлён в {DOCX_PATH}")
    else:
        print(f"\n❌ Не удалось обновить раздел")


if __name__ == "__main__":
    main()
