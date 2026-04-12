# -*- coding: utf-8 -*-
"""
expand_metodichka_assignments.py
=================================
Расширяет задания в методичке, добавляя уровни и подсказки.

Применяет шаблон: сделай → подумай → сравни → объясни

Запуск: python scripts/expand_metodichka_assignments.py
"""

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

# ========== ШАБЛОНЫ РАСШИРЕНИЯ ЗАДАНИЙ ==========

ASSIGNMENTS_TEMPLATES = {
    # Раздел 4.6 - Задания для лабиринта
    "4.6": {
        "title": "Задания для ученика",
        "levels": [
            {
                "name": "Уровень 1 — базовое",
                "items": [
                    ("Измените матрицу — нарисуйте свой лабиринт на бумаге и перенесите в код.", "Normal"),
                    ("Поставьте size=0.9 у кубов — появятся зазоры между стенами.", "Normal"),
                    ("Подсказка: измените параметр size в строке bpy.ops.mesh.primitive_cube_add", "Normal"),
                ]
            },
            {
                "name": "Уровень 2 — средний",
                "items": [
                    ("Увеличьте размер до 15×15 или 21×21.", "Normal"),
                    ("Вопрос: как изменится время выполнения скрипта? Почему?", "Normal"),
                    ("Добавьте второй тип стен с другой высотой (z=1.0 вместо 0.5).", "Normal"),
                ]
            },
            {
                "name": "Уровень 3 — продвинутый",
                "items": [
                    ("Создайте лабиринт процедурально (алгоритм Recursive Backtracking).", "Normal"),
                    ("Добавьте стартовую позицию как зелёный куб, финиш как красный.", "Normal"),
                    ("Оптимизируйте: вместо bpy.ops.primitive_cube_add() используйте mesh.from_pydata().", "Normal"),
                ]
            }
        ]
    },

    # Раздел 7.2 - Уровни заданий
    "7.2": {
        "title": "Задания по уровням",
        "levels": [
            {
                "name": "Уровень 1 (обязательный)",
                "expanded": True,
                "items": [
                    ("Изменить формулу в главе 3 и показать новую поверхность.", "Normal"),
                    ("Вопрос: как амплитуда A влияет на форму?", "Normal"),
                    ("Сравните N=20, N=50, N=100 — что изменилось?", "Normal"),
                ]
            },
            {
                "name": "Уровень 2 (средний)",
                "expanded": True,
                "items": [
                    ("Добавить параметр и сравнить результаты.", "Normal"),
                    ("Задание: сделайте график зависимости времени рендера от N.", "Normal"),
                    ("Сделайте маршрут визуально читаемым (другой цвет, размер маркеров).", "Normal"),
                ]
            },
            {
                "name": "Уровень 3 (продвинутый)",
                "expanded": True,
                "items": [
                    ("Реализовать A* и сравнить с BFS по числу посещённых клеток.", "Normal"),
                    ("Вывести: len(came_from) для BFS и A* - в чём разница?", "Normal"),
                    ("Визуализировать волну BFS: покрасить посещённые клетки по порядку обхода.", "Normal"),
                    ("Предложить показатель сложности лабиринта (например, процент стен).", "Normal"),
                ]
            }
        ]
    }
}


def set_cell_bg(cell, hex_color: str) -> None:
    """Установить цвет фона ячейки"""
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def find_section(doc, section_marker):
    """Найти раздел в документе"""
    for i, para in enumerate(doc.paragraphs):
        if section_marker in para.text:
            return i
    return None


def expand_assignments(doc, section_id, template):
    """Расширить задания в заданном разделе"""

    print(f"\n[+] Обработка раздела {section_id}...")

    start_idx = find_section(doc, section_id)
    if start_idx is None:
        print(f"    ПРОПУСК: раздел {section_id} не найден")
        return False

    # Ищем конец раздела
    end_idx = len(doc.paragraphs)
    base_section = section_id.split(".")[0]

    for i in range(start_idx + 1, len(doc.paragraphs)):
        para = doc.paragraphs[i]
        text = para.text.strip()

        # Если встретили новый раздел (следующий номер)
        if text.startswith(f"{int(base_section) + 1}.") or text.startswith("##"):
            end_idx = i
            break

    print(f"    Найден раздел: строки {start_idx}..{end_idx}")
    print(f"    Удаляю строки {start_idx + 1}..{end_idx - 1}")

    # Удаляем старый контент
    for idx in range(end_idx - 1, start_idx, -1):
        p = doc.paragraphs[idx]._element
        p.getparent().remove(p)

    # Добавляем новый контент
    print(f"    Добавляю {len(template['levels'])} уровней...")

    for level in template['levels']:
        # Заголовок уровня
        doc.add_paragraph(level['name'], style='Heading 3')

        # Пункты
        for item_text, style in level.get('items', []):
            if style == 'Normal':
                doc.add_paragraph(item_text, style='Normal')
            elif style == 'Heading 4':
                doc.add_paragraph(item_text, style='Heading 4')
            else:
                doc.add_paragraph(item_text, style='List Bullet')

        doc.add_paragraph()  # Пустой параграф для разделения
        print(f"      + {level['name']}")

    # Мини-вывод в конце
    doc.add_paragraph("Мини-вывод", style='Heading 3')
    doc.add_paragraph("Ответьте письменно (2–3 предложения):", style='Normal')
    doc.add_paragraph("Какой из способов показался самым эффективным?", style='List Number')
    doc.add_paragraph("Почему?", style='List Number')
    doc.add_paragraph("Что было сложнее всего?", style='List Number')
    doc.add_paragraph()

    return True


def main():
    print("=" * 60)
    print("РАСШИРЕНИЕ ЗАДАНИЙ В МЕТОДИЧКЕ")
    print("=" * 60)

    if not os.path.exists(DOCX_PATH):
        print(f"\nОшибка: файл не найден: {DOCX_PATH}")
        return

    print(f"\n[1] Загружаю документ...")
    doc = Document(DOCX_PATH)
    print(f"    Всего параграфов: {len(doc.paragraphs)}")

    # Расширяем каждый раздел
    updated_count = 0
    for section_id, template in ASSIGNMENTS_TEMPLATES.items():
        if expand_assignments(doc, section_id, template):
            updated_count += 1

    # Сохраняем
    print(f"\n[2] Сохраняю документ...")
    doc.save(DOCX_PATH)

    print("\n" + "=" * 60)
    print(f"ГОТОВО! Обновлено разделов: {updated_count}")
    print(f"Файл: {DOCX_PATH}")
    print("=" * 60)


if __name__ == "__main__":
    main()
