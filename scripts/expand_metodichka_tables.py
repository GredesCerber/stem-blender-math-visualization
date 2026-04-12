"""
expand_metodichka_tables.py
===========================
Расширяет таблицы в методичке:
- Приложение А (типичные ошибки)
- Приложение Б (глоссарий)

Запуск: python scripts/expand_metodichka_tables.py
"""

import os
import sys
import io

# Фиксим UTF-8 на Windows
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCX_PATH = os.path.join(PROJECT_ROOT, "docs", "metodichka", "Методичка_updated.docx")

# Новые строки для таблиц
ERRORS_TO_ADD = [
    ("Плоскость (пол) меньше лабиринта", "Неправильное масштабирование",
     "Используйте scale = (cols, rows, 1), а не (cols/2, rows/2, 1)"),
    ("Координаты X,Y перепутаны", "Выход за границы или неверная ориентация",
     "Используйте location=(c, rows-1-r, z) для правильной инверсии Y"),
    ("Пол наложился на объект", "Плоскость создана после кубов",
     "Создавайте плоскость ДО цикла кубов"),
]

GLOSSARY_TO_ADD = [
    ("Координаты", "система (x, y, z) в трёхмерном пространстве; x — влево-вправо, y — вперёд-назад, z — вверх-вниз"),
    ("Амплитуда (A)", "параметр функции, контролирующий высоту поверхности"),
    ("Частота (k)", "параметр функции, контролирующий «густоту» волн и осцилляций"),
    ("Приоритетная очередь", "структура данных для алгоритма Dijkstra; элементы извлекаются по приоритету (наименьшей стоимости)"),
    ("Стоимость пути", "величина, связанная с переходом из одной клетки в другую (используется в Dijkstra вместо шагов в BFS)"),
    ("Цветовой градиент", "плавный переход между двумя цветами; используется для визуализации по высоте (синий → красный)"),
    ("Нормализация", "преобразование величины в диапазон [0, 1] делением на максимум; нужна для распределения цветов"),
    ("Blender API", "профессиональный интерфейс программирования; позволяет управлять всем в Blender из Python"),
    ("FIFO", "First In First Out — первый пришёл, первый ушёл; принцип работы очереди в BFS"),
    ("Эвристика A*", "функция, оценивающая расстояние от текущей клетки до цели; например, манхэттенское расстояние"),
]


def set_cell_bg(cell, hex_color: str) -> None:
    """Установить цвет фона ячейки"""
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def add_row_to_table(table, cells_data, is_header=False):
    """Добавить строку в таблицу"""
    row = table.add_row()
    for i, text in enumerate(cells_data):
        cell = row.cells[i]
        cell.text = text

        # Форматирование
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(10)
                if is_header:
                    run.font.bold = True
                    run.font.color.rgb = RGBColor(255, 255, 255)
            if is_header:
                paragraph.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                set_cell_bg(cell, "0F3C78")

    return row


def find_table_by_title(doc, title_keyword):
    """Найти таблицу по ключевому слову в предыдущем абзаце"""
    for i, para in enumerate(doc.paragraphs):
        if title_keyword in para.text:
            # Ищем таблицу после этого абзаца
            for j in range(i, min(i + 5, len(doc.paragraphs))):
                # Таблицы хранятся отдельно от параграфов
                pass

    # Альтернативный способ - ищем таблицу по содержимому
    for table in doc.tables:
        if table.rows[0].cells:
            first_cell_text = table.rows[0].cells[0].text
            if any(kw in first_cell_text for kw in ["Симптом", "Термин"]):
                # Проверяем, это ли нужная таблица
                if title_keyword.lower() in str(table.rows[0].cells[0].text).lower() or \
                   (len(table.rows) > 1 and title_keyword.lower() in str(table.rows[1].cells[0].text).lower()):
                    continue
                return table
    return None


def main():
    print("[START] Расширение таблиц в методичке...")

    if not os.path.exists(DOCX_PATH):
        print(f"❌ Файл не найден: {DOCX_PATH}")
        return

    doc = Document(DOCX_PATH)

    # ============ ТАБЛИЦА ОШИБОК ============
    print("\n📋 Поиск таблицы ошибок...")
    errors_table = None

    for table_idx, table in enumerate(doc.tables):
        if table.rows and len(table.rows) > 0:
            first_text = " ".join(cell.text for cell in table.rows[0].cells)
            if "Симптом" in first_text and "Решение" in first_text:
                errors_table = table
                print(f"  ✓ Найдена таблица ошибок (таблица #{table_idx})")
                break

    if errors_table:
        print(f"  Текущее количество строк: {len(errors_table.rows)}")
        print(f"  Добавляю {len(ERRORS_TO_ADD)} новых ошибок...")

        for error_data in ERRORS_TO_ADD:
            add_row_to_table(errors_table, error_data)
            print(f"    ✓ {error_data[0]}")

        print(f"  Новое количество строк: {len(errors_table.rows)}")
    else:
        print("  ⚠️ Таблица ошибок не найдена")

    # ============ ТАБЛИЦА ГЛОССАРИЯ ============
    print("\n📚 Поиск таблицы глоссария...")
    glossary_table = None

    for table_idx, table in enumerate(doc.tables):
        if table.rows and len(table.rows) > 0:
            first_text = " ".join(cell.text for cell in table.rows[0].cells)
            if "Термин" in first_text and "Определение" in first_text:
                glossary_table = table
                print(f"  ✓ Найдена таблица глоссария (таблица #{table_idx})")
                break

    if glossary_table:
        print(f"  Текущее количество строк: {len(glossary_table.rows)}")
        print(f"  Добавляю {len(GLOSSARY_TO_ADD)} новых терминов...")

        for term_data in GLOSSARY_TO_ADD:
            add_row_to_table(glossary_table, term_data)
            print(f"    ✓ {term_data[0]}")

        print(f"  Новое количество строк: {len(glossary_table.rows)}")
    else:
        print("  ⚠️ Таблица глоссария не найдена")

    # ============ СОХРАНЕНИЕ ============
    print("\n💾 Сохранение документа...")
    doc.save(DOCX_PATH)
    print(f"✅ Готово! Таблицы расширены в {DOCX_PATH}")


if __name__ == "__main__":
    main()
