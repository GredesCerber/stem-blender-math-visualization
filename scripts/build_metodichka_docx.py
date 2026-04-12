"""
build_metodichka_docx.py
========================
Генерирует docs/metodichka/Методичка.docx по VISION_V2:
- self-contained акты;
- запуск через Blender Scripting (без CLI в методичке);
- BFS в акте 3;
- код актов читается из examples/standalone/*.

Запуск:
    python scripts/build_metodichka_docx.py
"""

from __future__ import annotations

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
OUTPUT_PATH = os.path.join(PROJECT_ROOT, "docs", "metodichka", "Методичка.docx")
TITLE_IMAGE_PATH = os.path.join(PROJECT_ROOT, "assets", "metodichka", "title_image.png")
STANDALONE_DIR = os.path.join(PROJECT_ROOT, "examples", "standalone")
ACT1_CODE_PATH = os.path.join(STANDALONE_DIR, "act1_surface.py")
ACT2_CODE_PATH = os.path.join(STANDALONE_DIR, "act2_labyrinth.py")
ACT3_CODE_PATH = os.path.join(STANDALONE_DIR, "act3_pathfinding.py")


COLOR_DARK = RGBColor(0x1A, 0x1A, 0x2E)
COLOR_ACCENT = RGBColor(0x16, 0x21, 0x3E)
COLOR_BLUE = RGBColor(0x0F, 0x3C, 0x78)
COLOR_CODE_FG = RGBColor(0x1E, 0x3A, 0x5F)


def set_cell_bg(cell, hex_color: str) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def add_horizontal_rule(doc: Document) -> None:
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(4)
    para.paragraph_format.space_after = Pt(4)
    p_pr = para._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "C0C8D8")
    p_bdr.append(bottom)
    p_pr.append(p_bdr)


def h1(doc: Document, text: str) -> None:
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(24)
    para.paragraph_format.space_after = Pt(8)
    para.paragraph_format.keep_with_next = True
    run = para.add_run(text)
    run.bold = True
    run.font.size = Pt(18)
    run.font.color.rgb = COLOR_DARK
    add_horizontal_rule(doc)


def h2(doc: Document, text: str) -> None:
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(16)
    para.paragraph_format.space_after = Pt(6)
    para.paragraph_format.keep_with_next = True
    run = para.add_run(text)
    run.bold = True
    run.font.size = Pt(14)
    run.font.color.rgb = COLOR_ACCENT


def h3(doc: Document, text: str) -> None:
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(12)
    para.paragraph_format.space_after = Pt(4)
    para.paragraph_format.keep_with_next = True
    run = para.add_run(text)
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = COLOR_BLUE


def body(doc: Document, text: str, bold_parts: list[str] | None = None) -> None:
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(3)
    para.paragraph_format.space_after = Pt(6)
    para.paragraph_format.first_line_indent = Cm(0.75)

    if not bold_parts:
        run = para.add_run(text)
        run.font.size = Pt(11)
        return

    remaining = text
    while remaining:
        matches = []
        for part in bold_parts:
            idx = remaining.find(part)
            if idx >= 0:
                matches.append((idx, part))
        if not matches:
            r = para.add_run(remaining)
            r.font.size = Pt(11)
            break
        idx, token = min(matches, key=lambda x: x[0])
        if idx > 0:
            r = para.add_run(remaining[:idx])
            r.font.size = Pt(11)
        r2 = para.add_run(token)
        r2.bold = True
        r2.font.size = Pt(11)
        remaining = remaining[idx + len(token):]


def body_plain(doc: Document, text: str) -> None:
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(3)
    para.paragraph_format.space_after = Pt(6)
    run = para.add_run(text)
    run.font.size = Pt(11)


def bullet(doc: Document, text: str) -> None:
    para = doc.add_paragraph(style="List Bullet")
    para.paragraph_format.left_indent = Cm(0.75)
    para.paragraph_format.space_before = Pt(2)
    para.paragraph_format.space_after = Pt(2)
    run = para.add_run(text)
    run.font.size = Pt(11)


def numbered(doc: Document, text: str) -> None:
    para = doc.add_paragraph(style="List Number")
    para.paragraph_format.left_indent = Cm(0.75)
    para.paragraph_format.space_before = Pt(2)
    para.paragraph_format.space_after = Pt(2)
    run = para.add_run(text)
    run.font.size = Pt(11)


def code_block(doc: Document, lines: list[str], caption: str = "") -> None:
    if caption:
        cp = doc.add_paragraph()
        cp.paragraph_format.space_before = Pt(10)
        cp.paragraph_format.space_after = Pt(0)
        r = cp.add_run(f"  {caption}")
        r.italic = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0x55, 0x66, 0x77)

    for line in lines:
        para = doc.add_paragraph()
        para.paragraph_format.space_before = Pt(0)
        para.paragraph_format.space_after = Pt(0)
        para.paragraph_format.left_indent = Cm(0.5)
        para.paragraph_format.right_indent = Cm(0.5)
        p_pr = para._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "EEF2F8")
        p_pr.append(shd)
        run = para.add_run(line if line else " ")
        run.font.name = "Courier New"
        run.font.size = Pt(9)
        run.font.color.rgb = COLOR_CODE_FG

    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def note_box(doc: Document, text: str, prefix: str = "📌 Примечание") -> None:
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(8)
    para.paragraph_format.space_after = Pt(8)
    para.paragraph_format.left_indent = Cm(0.5)
    para.paragraph_format.right_indent = Cm(0.5)
    p_pr = para._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "FFF8DC")
    p_pr.append(shd)
    r1 = para.add_run(f"{prefix}:  ")
    r1.bold = True
    r1.font.size = Pt(10)
    r1.font.color.rgb = RGBColor(0x7A, 0x5C, 0x00)
    r2 = para.add_run(text)
    r2.font.size = Pt(10)
    r2.font.color.rgb = RGBColor(0x4A, 0x3C, 0x00)


def screenshot_placeholder(doc: Document, rel_path: str, caption: str) -> None:
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(12)
    para.paragraph_format.space_after = Pt(2)
    p_pr = para._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "E8F4FF")
    p_pr.append(shd)

    r1 = para.add_run("📸  МЕСТО ДЛЯ СКРИНШОТА\n")
    r1.bold = True
    r1.font.size = Pt(11)
    r1.font.color.rgb = RGBColor(0x0D, 0x47, 0xA1)

    r2 = para.add_run(f"Вставить файл: {rel_path}\n")
    r2.font.size = Pt(9)
    r2.font.color.rgb = RGBColor(0x1A, 0x5C, 0xAA)

    r3 = para.add_run(caption)
    r3.italic = True
    r3.font.size = Pt(9)
    r3.font.color.rgb = RGBColor(0x55, 0x66, 0x88)

    doc.add_paragraph().paragraph_format.space_after = Pt(10)


def setup_page(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.0)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)

    footer = section.footer
    footer_para = footer.paragraphs[0]
    footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_para.clear()
    run = footer_para.add_run("Страница ")
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x88, 0x88, 0x99)
    fld_char_1 = OxmlElement("w:fldChar")
    fld_char_1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.text = "PAGE"
    fld_char_2 = OxmlElement("w:fldChar")
    fld_char_2.set(qn("w:fldCharType"), "end")
    run2 = footer_para.add_run()
    run2.font.size = Pt(9)
    run2._r.append(fld_char_1)
    run2._r.append(instr_text)
    run2._r.append(fld_char_2)

    header = section.header
    header_para = header.paragraphs[0]
    header_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = header_para.add_run("Математика в 3D: от формулы к маршруту")
    r.font.size = Pt(8)
    r.italic = True
    r.font.color.rgb = RGBColor(0x88, 0x88, 0x99)


def read_code_lines(path: str) -> list[str]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Не найден файл кода для методички: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f.readlines()]


def build_title_page(doc: Document) -> None:
    doc.add_paragraph().paragraph_format.space_after = Pt(40)

    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = t.add_run("STEM-ПРОЕКТ")
    run.bold = True
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0x55, 0x66, 0x88)

    doc.add_paragraph().paragraph_format.space_after = Pt(10)

    t2 = doc.add_paragraph()
    t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run2 = t2.add_run("Математика в 3D:\nот формулы к маршруту")
    run2.bold = True
    run2.font.size = Pt(24)
    run2.font.color.rgb = COLOR_DARK

    doc.add_paragraph().paragraph_format.space_after = Pt(16)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = sub.add_run("Полное методическое пособие по Blender + Python")
    r.italic = True
    r.font.size = Pt(14)
    r.font.color.rgb = RGBColor(0x44, 0x55, 0x77)

    add_horizontal_rule(doc)
    doc.add_paragraph().paragraph_format.space_after = Pt(20)

    for line in [
        "Предмет: математика + информатика + 3D-технологии",
        "Класс: 10–11 / первый курс",
        "Инструменты: Blender 4.x/5.x, Python 3.10+",
        "Формат: 6–8 учебных часов, теория + 3 практических акта + самостоятельная работа",
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rr = p.add_run(line)
        rr.font.size = Pt(12)

    if os.path.exists(TITLE_IMAGE_PATH):
        img_para = doc.add_paragraph()
        img_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        img_para.paragraph_format.space_before = Pt(18)
        img_para.paragraph_format.space_after = Pt(6)
        run_img = img_para.add_run()
        run_img.add_picture(TITLE_IMAGE_PATH, width=Cm(15.0))

        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cr = cap.add_run("Иллюстрация: математика и 3D-визуализация в Blender")
        cr.italic = True
        cr.font.size = Pt(9)
        cr.font.color.rgb = RGBColor(0x55, 0x66, 0x88)

    doc.add_page_break()


def build_toc(doc: Document) -> None:
    h1(doc, "Оглавление")
    numbered(doc, "Введение. Актуальность и прикладной контекст")
    numbered(doc, "Глава 0. Зачем это всё?")
    numbered(doc, "Глава 1. Математическая база")
    numbered(doc, "Глава 2. Blender и Python: базовые принципы")
    numbered(doc, "Глава 3. Практический модуль (3 акта)")
    bullet(doc, "Акт 1. Формула становится формой")
    bullet(doc, "Акт 2. Лабиринт как мир из кубиков")
    bullet(doc, "Акт 3. Компьютер ищет выход (BFS)")
    numbered(doc, "Глава 4. Методические комментарии для преподавателя")
    numbered(doc, "Глава 5. Самостоятельная работа студента")
    numbered(doc, "Глава 6. Контроль и оценивание")
    numbered(doc, "Глава 7. Куда двигаться дальше")
    numbered(doc, "Приложение А. Типичные ошибки")
    numbered(doc, "Приложение Б. Глоссарий")

    add_horizontal_rule(doc)
    h2(doc, "Как читать эту методичку")
    bullet(doc, "Быстрый трек (1–2 занятия): глава 0 → глава 2 → акт 1 → акт 2 → акт 3 → глава 6.")
    bullet(doc, "Полный трек (6–8 часов): проходить главы и акты последовательно.")
    doc.add_page_break()


def build_introduction(doc: Document) -> None:
    h1(doc, "Введение. Актуальность и прикладной контекст")

    h2(doc, "Почему лучше визуализировать, а не только говорить о графиках")
    body(
        doc,
        "Когда графики обсуждаются только словами, студент запоминает формулу, "
        "но не понимает её форму и поведение. 3D-визуализация делает абстракцию "
        "наблюдаемой: сразу видно вершины, впадины и влияние параметров.",
    )
    body(
        doc,
        "Поэтому в этом курсе логика «от простого к сложному» начинается с визуального "
        "наблюдения и эксперимента, а затем переходит к формальному разбору.",
    )

    h2(doc, "Где это применяется на практике")
    bullet(doc, "Инженерия: анализ формы поверхностей и распределения нагрузок.")
    bullet(doc, "Робототехника и навигация: поиск маршрутов между стартом и финишем.")
    bullet(doc, "GameDev: генерация карт и pathfinding для агентов.")
    bullet(doc, "Научная визуализация: интерпретация сложных функций и данных.")

    screenshot_placeholder(
        doc,
        "assets\\metodichka\\intro_relevance.png",
        "Схема: формула -> 3D-поверхность -> маршрут start/goal.",
    )
    doc.add_page_break()


def build_chapter0(doc: Document) -> None:
    h1(doc, "Глава 0. Зачем это всё?")
    body(
        doc,
        "Школьная математика часто остаётся «плоской»: формулы есть, а живого образа нет. "
        "В этом пособии формулы сразу превращаются в объекты Blender, чтобы связь "
        "между математикой и практикой была видна с первого занятия.",
    )
    h2(doc, "0.1 Что решает курс")
    numbered(doc, "Понять, как из функции z = f(x, y) появляется 3D-поверхность.")
    numbered(doc, "Увидеть, как таблица 0/1 превращается в сцену из кубов.")
    numbered(doc, "Разобраться, как BFS находит кратчайший путь.")
    h2(doc, "0.2 Результаты обучения")
    bullet(doc, "Базовая работа с Blender Scripting.")
    bullet(doc, "Чтение и модификация коротких Python-скриптов.")
    bullet(doc, "Навык объяснять логику кода по шагам.")
    screenshot_placeholder(
        doc,
        "assets\\metodichka\\chapter0_intro.png",
        "Общий вид проекта в Blender: поверхность и учебная сцена.",
    )
    note_box(
        doc,
        "Ключевой принцип: каждый кодовый блок должен запускаться отдельно в Blender "
        "без дополнительных зависимостей и без CLI-команд.",
    )
    doc.add_page_break()


def build_chapter1(doc: Document) -> None:
    h1(doc, "Глава 1. Математическая база")
    h2(doc, "1.1 Что такое z = f(x, y)")
    body(
        doc,
        "Если функция зависит от одной переменной (y = f(x)), мы получаем линию на плоскости. "
        "Если функция зависит от двух переменных (z = f(x, y)), мы получаем поверхность в пространстве.",
        bold_parts=["z = f(x, y)"],
    )
    body(doc, "Интуиция:")
    bullet(doc, "x и y задают точку на «земле».")
    bullet(doc, "z задаёт высоту в этой точке.")
    bullet(doc, "Много точек вместе дают 3D-рельеф.")

    h2(doc, "1.2 Пять функций проекта")
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    header = table.rows[0].cells
    header[0].text = "Функция"
    header[1].text = "Формула"
    header[2].text = "Форма"
    header[3].text = "Пример применения"
    for cell in header:
        set_cell_bg(cell, "DCE6F2")
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
    rows = [
        ("paraboloid", "z = A*(x^2+y^2)", "чаша", "оптика, антенны"),
        ("saddle", "z = A*(x^2-y^2)", "седло", "инженерные оболочки"),
        ("wave", "z = A*sin(k*x)*cos(k*y)", "волна", "колебания, поля"),
        ("ripple", "z = A*sin(k*r)", "круги", "волна от точки"),
        ("gaussian", "z = A*exp(-(x^2+y^2)/sigma^2)", "купол", "статистика"),
    ]
    for name, formula, shape, area in rows:
        cells = table.add_row().cells
        cells[0].text = name
        cells[1].text = formula
        cells[2].text = shape
        cells[3].text = area

    h2(doc, "1.3 Градиент и уклон")
    body(doc, "Градиент указывает направление максимального роста функции.")
    body_plain(doc, "∇f = (∂f/∂x, ∂f/∂y)")
    body(
        doc,
        "Это связка с будущими задачами маршрутизации: путь можно выбирать не только "
        "по длине, но и по «цене подъёма».",
    )

    h2(doc, "1.4 Самостоятельное задание")
    numbered(doc, "Нарисуйте от руки 5 форм из таблицы.")
    numbered(doc, "Подпишите соответствующие формулы.")
    numbered(doc, "Сверьте гипотезу после запуска актов.")
    screenshot_placeholder(
        doc,
        "assets\\metodichka\\chapter1_shapes.png",
        "Сравнение гипотезы студента и результата в Blender.",
    )
    doc.add_page_break()


def build_chapter2(doc: Document) -> None:
    h1(doc, "Глава 2. Blender и Python: базовые принципы")

    h2(doc, "2.1 Из чего состоит 3D-объект")
    bullet(doc, "Vertex — точка в 3D.")
    bullet(doc, "Edge — связь между вершинами.")
    bullet(doc, "Face — грань между вершинами.")
    body(
        doc,
        "Поверхность строится из вершин и граней: сначала рассчитываем координаты, "
        "потом передаём их в mesh.from_pydata(...).",
    )

    h2(doc, "2.2 Минимальный пример: куб из Python")
    cube_lines = [
        "import bpy",
        "",
        "vertices = [",
        "    (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),",
        "    (-1, -1,  1), (1, -1,  1), (1, 1,  1), (-1, 1,  1),",
        "]",
        "faces = [",
        "    (0, 1, 2, 3), (4, 5, 6, 7),",
        "    (0, 1, 5, 4), (2, 3, 7, 6),",
        "    (0, 3, 7, 4), (1, 2, 6, 5),",
        "]",
        "mesh = bpy.data.meshes.new(\"Cube\")",
        "mesh.from_pydata(vertices, [], faces)",
        "obj = bpy.data.objects.new(\"CubeObject\", mesh)",
        "bpy.context.collection.objects.link(obj)",
    ]
    code_block(doc, cube_lines, caption="Минимальный учебный пример")

    h2(doc, "2.3 Как запускать код в Blender")
    numbered(doc, "Открыть Blender.")
    numbered(doc, "Перейти в workspace Scripting.")
    numbered(doc, "Нажать New, вставить код, нажать Run Script (Alt+P).")
    numbered(doc, "Выделить объект и нажать Numpad . для фокусировки камеры.")
    screenshot_placeholder(
        doc,
        "assets\\metodichka\\chapter2_scripting.png",
        "Вкладка Scripting и кнопка Run Script.",
    )

    h2(doc, "2.4 Самостоятельное задание")
    numbered(doc, "Модифицируйте куб в вытянутый прямоугольный блок.")
    numbered(doc, "Добавьте второй объект рядом.")
    numbered(doc, "Объясните, какие строки отвечают за форму, а какие — за позицию.")
    doc.add_page_break()


def build_chapter3_intro(doc: Document) -> None:
    h1(doc, "Глава 3. Практический модуль (3 акта)")
    body(
        doc,
        "Практический модуль состоит из трёх автономных актов. Каждый акт включает "
        "цель, идею, полный код, разбор по шагам и задания для ученика.",
    )
    numbered(doc, "Акт 1: из формулы строим поверхность.")
    numbered(doc, "Акт 2: из матрицы строим 3D-лабиринт.")
    numbered(doc, "Акт 3: BFS находит путь и визуализирует маршрут.")
    note_box(
        doc,
        "Рекомендуемая тактика: каждый акт сначала запускать «как есть», затем "
        "давать небольшую модификацию в парах.",
        prefix="📌 Для преподавателя",
    )
    doc.add_page_break()


def build_act1(doc: Document) -> None:
    h1(doc, "Акт 1. Формула становится формой")

    h2(doc, "1.1 Что мы увидим")
    body(
        doc,
        "Скрипт строит волновую поверхность по формуле z = sin(x) * cos(y). "
        "Результат — рельефная сетка из вершин и граней с цветом по высоте.",
    )

    screenshot_placeholder(
        doc,
        "assets\\metodichka\\act1_surface.png",
        "Результат акта 1 в 3D Viewport: поверхность целиком.",
    )

    h2(doc, "1.2 Математика / идея")
    numbered(doc, "Берём сетку точек (x, y) в квадрате [-5, 5].")
    numbered(doc, "Для каждой точки считаем z = f(x, y).")
    numbered(doc, "Передаём вершины и грани в Blender — получаем mesh.")
    numbered(doc, "Нормализуем высоту z и используем её как цветовой градиент.")

    h2(doc, "1.3 Код")
    code_block(doc, read_code_lines(ACT1_CODE_PATH), caption="examples/standalone/act1_surface.py")

    h2(doc, "1.4 Разбор по строкам")
    numbered(doc, "import bpy, import math — доступ к Blender API и тригонометрии.")
    numbered(doc, "N = 50 — плотность сетки.")
    numbered(doc, "f(x, y) — математическая формула.")
    numbered(doc, "xs — равномерный набор координат.")
    numbered(doc, "verts — список вершин (x, y, z).")
    numbered(doc, "faces — грани между соседними вершинами.")
    numbered(doc, "mesh.from_pydata(...) — сборка геометрии.")
    numbered(doc, "color_attributes.new(...) — создаём цветовой слой по вершинам.")
    numbered(doc, "ShaderNodeAttribute + Principled BSDF — подключаем цвет в материал.")
    numbered(doc, "objects.link(obj) — добавление объекта в сцену.")

    note_box(
        doc,
        "В этой главе важно проговорить переход от «графика функции» к «поверхности»: "
        "вторая переменная — это дополнительная координата, а не отдельная сложность.",
        prefix="📌 Для преподавателя",
    )

    h2(doc, "1.5 Как запустить")
    numbered(doc, "Откройте Blender.")
    numbered(doc, "Перейдите в workspace Scripting.")
    numbered(doc, "Нажмите New и вставьте код акта.")
    numbered(doc, "Нажмите Run Script (Alt+P).")
    numbered(doc, "Выделите объект и нажмите Numpad . чтобы центрировать вид.")

    h2(doc, "1.6 Задания для ученика")
    numbered(doc, "Замените формулу на x*x + y*y.")
    numbered(doc, "Замените формулу на x*x - y*y.")
    numbered(doc, "Увеличьте N до 100 и сравните скорость/качество.")
    numbered(doc, "Придумайте собственную формулу и объясните форму поверхности.")

    doc.add_page_break()


def build_act2(doc: Document) -> None:
    h1(doc, "Акт 2. Лабиринт как мир из кубиков")

    h2(doc, "2.1 Что мы увидим")
    body(
        doc,
        "Мы возьмём таблицу из нулей и единиц и превратим её в 3D-лабиринт. "
        "1 станет стеной (куб), 0 — проходом.",
    )

    screenshot_placeholder(
        doc,
        "assets\\metodichka\\act2_labyrinth.png",
        "Результат акта 2: лабиринт из кубиков (вид сверху и под углом).",
    )

    h2(doc, "2.2 Математика / идея")
    bullet(doc, "Вход: матрица значений.")
    bullet(doc, "Правило: 1 -> куб, 0 -> пусто.")
    bullet(doc, "Выход: готовая сцена Blender.")

    h2(doc, "2.3 Код")
    code_block(doc, read_code_lines(ACT2_CODE_PATH), caption="examples/standalone/act2_labyrinth.py")

    h2(doc, "2.4 Разбор по строкам")
    numbered(doc, "maze — исходные данные лабиринта.")
    numbered(doc, "rows, cols — размеры сетки.")
    numbered(doc, "primitive_plane_add(...) — пол под всей сценой.")
    numbered(doc, "Два цикла обходят каждую ячейку.")
    numbered(doc, "При cell == 1 ставится куб-стена.")

    note_box(
        doc,
        "Это хороший мост к теме структур данных: одна и та же матрица может быть "
        "картой, уровнем игры или планом помещения.",
        prefix="📌 Для преподавателя",
    )

    h2(doc, "2.5 Как запустить")
    numbered(doc, "Откройте Blender и перейдите в Scripting.")
    numbered(doc, "Вставьте код акта 2 в новый скрипт.")
    numbered(doc, "Нажмите Run Script (Alt+P).")
    numbered(doc, "Вращайте сцену и анализируйте проходы/стены.")

    h2(doc, "2.6 Задания для ученика")
    numbered(doc, "Измените матрицу и сделайте свой лабиринт.")
    numbered(doc, "Поставьте size=0.9 у кубов и посмотрите на зазоры.")
    numbered(doc, "Увеличьте размер лабиринта до 15x15 или 21x21.")
    numbered(doc, "Добавьте второй тип стены с другой высотой.")

    doc.add_page_break()


def build_act3(doc: Document) -> None:
    h1(doc, "Акт 3. Компьютер ищет выход (BFS)")

    h2(doc, "3.1 Что мы увидим")
    body(
        doc,
        "На том же лабиринте компьютер построит маршрут от старта к финишу. "
        "Путь будет показан цепочкой сфер поверх коридоров.",
    )

    screenshot_placeholder(
        doc,
        "assets\\metodichka\\act3_bfs_path.png",
        "Результат акта 3: лабиринт и найденный маршрут.",
    )

    h2(doc, "3.2 Математика / идея")
    numbered(doc, "Из старта расходится «волна» по соседним клеткам.")
    numbered(doc, "Первая волна, достигшая финиша, даёт кратчайший путь.")
    numbered(doc, "Словарь came_from хранит, из какой клетки мы пришли.")

    h2(doc, "3.3 Код")
    code_block(doc, read_code_lines(ACT3_CODE_PATH), caption="examples/standalone/act3_pathfinding.py")

    h2(doc, "3.4 Разбор по строкам")
    numbered(doc, "deque используется как очередь для BFS.")
    numbered(doc, "came_from хранит дерево обхода.")
    numbered(doc, "Проверяются 4 соседа: вверх/вниз/влево/вправо.")
    numbered(doc, "Движение разрешено только по проходам (0).")
    numbered(doc, "Путь восстанавливается от goal к start.")
    numbered(doc, "В Blender рисуются стены и точки маршрута.")

    note_box(
        doc,
        "На невзвешенной сетке BFS уже даёт кратчайший путь. "
        "A* можно дать как следующий шаг для ускорения на больших картах.",
        prefix="📌 Для преподавателя",
    )

    h2(doc, "3.5 Как запустить")
    numbered(doc, "Откройте Blender и перейдите в Scripting.")
    numbered(doc, "Вставьте код акта 3 в новый скрипт.")
    numbered(doc, "Нажмите Run Script (Alt+P).")
    numbered(doc, "Проверьте, что сферы образуют непрерывный путь по проходам.")

    h2(doc, "3.6 Задания для ученика")
    numbered(doc, "Поменяйте start и goal.")
    numbered(doc, "Измерьте len(path) для разных пар точек.")
    numbered(doc, "Выведите len(came_from) и оцените ширину поиска.")
    numbered(doc, "Продвинутый шаг: замените BFS на A* с манхэттенской эвристикой.")

    doc.add_page_break()


def build_chapter4(doc: Document) -> None:
    h1(doc, "Глава 4. Методические комментарии для преподавателя")
    h2(doc, "4.1 Рекомендуемый темп")
    numbered(doc, "Час 1: мотивация и математическая база.")
    numbered(doc, "Час 2: Blender Scripting и базовый mesh.")
    numbered(doc, "Час 3: Акт 1 + разбор.")
    numbered(doc, "Час 4: Акт 2 + практика.")
    numbered(doc, "Час 5: Акт 3 + обсуждение BFS.")
    numbered(doc, "Часы 6–8: самостоятельная работа и защита.")

    h2(doc, "4.2 Что важно проговаривать")
    bullet(doc, "Связь между формулой и геометрией.")
    bullet(doc, "Переход «данные -> сцена».")
    bullet(doc, "Почему BFS гарантирует кратчайший путь на невзвешенной сетке.")
    bullet(doc, "Как переносить подход в новые задачи.")

    h2(doc, "4.3 Точки затруднений")
    numbered(doc, "Путаница между (row, col) и (x, y).")
    numbered(doc, "Непонимание, зачем нужны и вершины, и грани.")
    numbered(doc, "Сложность восстановления пути через came_from.")
    screenshot_placeholder(
        doc,
        "assets\\metodichka\\chapter4_teacher_notes.png",
        "Схема ручного BFS на мини-лабиринте (для объяснения в классе).",
    )
    doc.add_page_break()


def build_chapter5(doc: Document) -> None:
    h1(doc, "Глава 5. Самостоятельная работа студента")

    h2(doc, "5.1 Формат мини-проекта")
    numbered(doc, "Выбрать одну из поверхностей и модифицировать код.")
    numbered(doc, "Провести 2–3 эксперимента с параметрами.")
    numbered(doc, "Подготовить краткий отчёт со скриншотами и выводами.")

    h2(doc, "5.2 Задания по уровням")
    h3(doc, "Уровень 1 (обязательный)")
    numbered(doc, "Изменить формулу в акте 1.")
    numbered(doc, "Изменить карту в акте 2.")
    numbered(doc, "Изменить start/goal в акте 3.")

    h3(doc, "Уровень 2 (средний)")
    numbered(doc, "Добавить параметр и сравнить результаты.")
    numbered(doc, "Сделать маршрут визуально более читаемым.")
    numbered(doc, "Сравнить два сценария по длине пути.")

    h3(doc, "Уровень 3 (продвинутый)")
    numbered(doc, "Реализовать A* и сравнить с BFS.")
    numbered(doc, "Предложить собственный показатель сложности лабиринта.")
    numbered(doc, "Добавить статистику в консольный вывод.")
    numbered(doc, "Ввести маркеры *S (start) и *G (goal) и искать кратчайшую связь между ними.")

    h2(doc, "5.3 Что должно быть в отчёте")
    numbered(doc, "Цель.")
    numbered(doc, "Что изменено в коде.")
    numbered(doc, "Скриншоты «до/после».")
    numbered(doc, "Короткие выводы.")
    screenshot_placeholder(
        doc,
        "assets\\metodichka\\chapter5_report_example.png",
        "Место для примера страницы студенческого отчёта.",
    )
    doc.add_page_break()


def build_chapter6(doc: Document) -> None:
    h1(doc, "Глава 6. Контроль и оценивание")

    h2(doc, "6.1 Рубрика оценки")
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    hdr[0].text = "Критерий"
    hdr[1].text = "0 баллов"
    hdr[2].text = "1 балл"
    hdr[3].text = "2 балла"
    for cell in hdr:
        set_cell_bg(cell, "DCE6F2")
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
    rubric_rows = [
        ("Понимание математики", "нет связи", "частично", "уверенно"),
        ("Работа с кодом", "не запускается", "запускается с помощью", "запускается и модифицируется"),
        ("Результат в Blender", "нет", "базовый", "базовый + анализ"),
        ("Объяснение BFS", "не объясняет", "частично", "пошагово"),
        ("Отчёт", "неструктурирован", "базовый", "ясный + выводы"),
    ]
    for criterion, s0, s1, s2 in rubric_rows:
        cells = table.add_row().cells
        cells[0].text = criterion
        cells[1].text = s0
        cells[2].text = s1
        cells[3].text = s2

    h2(doc, "6.2 Минимальный проходной результат")
    numbered(doc, "Запущены все 3 акта.")
    numbered(doc, "Сделана минимум 1 осмысленная модификация в каждом акте.")
    numbered(doc, "Студент объясняет логику BFS на своём примере.")

    h2(doc, "6.3 Формат защиты")
    bullet(doc, "5–7 минут демонстрации.")
    bullet(doc, "2–3 уточняющих вопроса.")
    bullet(doc, "Короткая рефлексия: что получилось и что было сложно.")
    doc.add_page_break()


def build_chapter7(doc: Document) -> None:
    h1(doc, "Глава 7. Куда двигаться дальше")

    h2(doc, "7.1 Развитие темы")
    numbered(doc, "На карте лабиринта явно задавать *S и *G и находить кратчайшую связь между ними.")
    numbered(doc, "Поиск пути на реальной поверхности z = f(x, y).")
    numbered(doc, "Сравнение BFS, Dijkstra и A* на общих сценариях.")
    numbered(doc, "Тепловые карты сложности маршрута.")

    h2(doc, "7.2 Инженерные расширения")
    bullet(doc, "Анимация движения по найденному маршруту.")
    bullet(doc, "Процедурная генерация лабиринтов.")
    bullet(doc, "Переход от точечной визуализации к линии/кривой.")

    h2(doc, "7.3 От простого к сложному")
    body(
        doc,
        "Рекомендуемая лестница сложности: сначала визуализация карты, затем BFS между "
        "start/goal, далее фиксированные роли *S/*G в данных, и только потом A* и 3D-маршрутизация.",
    )

    h2(doc, "7.4 Пара примеров новых функций")
    body(doc, "Кольцевая волна: z = sin(x² + y²) — даёт концентрические гребни.")
    body(doc, "Наклонное седло: z = 0.4·x·y + 0.2·(x² − y²) — смешанный рельеф.")
    body(
        doc,
        "Задание: выбрать одну функцию, визуализировать, объяснить, какие члены "
        "формулы отвечают за наклон, а какие — за локальный рельеф.",
    )

    h2(doc, "7.5 Bidirectional BFS как быстрое расширение")
    body(
        doc,
        "Поиск одновременно от старта и от финиша. Когда две волны встречаются — "
        "путь найден. Обычно посещается меньше клеток, чем в обычном BFS.",
    )

    screenshot_placeholder(
        doc,
        "assets\\metodichka\\chapter7_future.png",
        "Итоговый коллаж: поверхность, лабиринт, найденный путь.",
    )
    doc.add_page_break()


def build_appendix_a(doc: Document) -> None:
    h1(doc, "Приложение А. Типичные ошибки")

    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"

    hdr = table.rows[0].cells
    hdr[0].text = "Симптом"
    hdr[1].text = "Причина"
    hdr[2].text = "Решение"
    for cell in hdr:
        set_cell_bg(cell, "DCE6F2")
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True

    rows = [
        ("После Run Script ничего не видно", "Объект вне кадра", "Выделите объект и нажмите Numpad ."),
        ("NameError в консоли", "Опечатка в имени переменной", "Проверьте идентичность имён в коде."),
        ("IndexError в BFS", "Выход за границы матрицы", "Проверьте размеры и внешние стены лабиринта."),
        ("Blender подвисает", "Слишком большой N или карта", "Уменьшите параметры для первого запуска."),
        ("Маршрут проходит неверно", "start/goal задан в стене", "Используйте координаты проходов (ячейки со значением 0)."),
    ]
    for symptom, cause, fix in rows:
        cells = table.add_row().cells
        cells[0].text = symptom
        cells[1].text = cause
        cells[2].text = fix

    doc.add_page_break()


def build_appendix_b(doc: Document) -> None:
    h1(doc, "Приложение Б. Глоссарий")
    bullet(doc, "Mesh — полигональная геометрия (вершины + грани).")
    bullet(doc, "Vertex (вершина) — точка в 3D-координатах.")
    bullet(doc, "Face (грань) — полигон между вершинами.")
    bullet(doc, "Discretization — представление непрерывной функции на конечной сетке.")
    bullet(doc, "BFS — поиск в ширину, обход графа слоями.")
    bullet(doc, "Эвристика — приблизительная оценка расстояния до цели.")
    bullet(doc, "Scripting workspace — вкладка Blender для запуска Python-кода.")
    bullet(doc, "Viewport — рабочее окно 3D-сцены.")
    bullet(doc, "Amplitude — параметр, задающий высоту/амплитуду рельефа.")
    bullet(doc, "Frequency — параметр частоты колебаний поверхности.")
    bullet(doc, "Gradient — направление максимального роста функции.")


def build_docx() -> None:
    print("[START] Создание расширенной Методичка.docx...")

    doc = Document()
    setup_page(doc)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11)
    style.paragraph_format.line_spacing = Pt(14)

    build_title_page(doc)
    build_toc(doc)
    build_introduction(doc)
    build_chapter0(doc)
    build_chapter1(doc)
    build_chapter2(doc)
    build_chapter3_intro(doc)
    build_act1(doc)
    build_act2(doc)
    build_act3(doc)
    build_chapter4(doc)
    build_chapter5(doc)
    build_chapter6(doc)
    build_chapter7(doc)
    build_appendix_a(doc)
    build_appendix_b(doc)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    doc.save(OUTPUT_PATH)
    size_kb = os.path.getsize(OUTPUT_PATH) // 1024
    print(f"[DONE] Сохранено: {OUTPUT_PATH} ({size_kb} KB)")


if __name__ == "__main__":
    build_docx()
