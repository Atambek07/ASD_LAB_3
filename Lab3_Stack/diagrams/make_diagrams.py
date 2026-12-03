#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Построение схем и блок-схем для отчёта по лабораторной работе №3.

Изображения создаются в PNG (200 dpi) и встраиваются в DOCX.
Стандартные обозначения: овал — начало/конец, прямоугольник — действие,
ромб — условие, параллелограмм — ввод/вывод.

Рисунки 1–3 описывают структуру динамического и статического стека,
рисунок 4 — декомпозицию программы статического стека, рисунки 5–14 —
блок-схемы алгоритмов статического стека (массив фиксированной ёмкости,
индекс вершины top_). Ключ элемента имеет тип char и вводится пользователем;
его уникальность проверяется при добавлении. Поиск по значению выводит все
совпадения, а удаление по значению выполняется с выбором нужного элемента.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
W = 1600
BG = "white"
LINE = (30, 30, 30)
FILL = (242, 244, 247)
FILL_IO = (232, 240, 248)
FILL_TERM = (235, 235, 235)
FILL_HEAD = (228, 235, 244)
NOTE = (70, 70, 70)

FONT_CANDIDATES = [
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
]
for _regular, _bold in FONT_CANDIDATES:
    if Path(_regular).exists() and Path(_bold).exists():
        FONT_PATH, FONT_BOLD_PATH = _regular, _bold
        break
else:  # pragma: no cover - резервный вариант
    FONT_PATH = FONT_BOLD_PATH = "arial.ttf"

_font_cache = {}


def font(size, bold=False):
    key = (size, bold)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(
            FONT_BOLD_PATH if bold else FONT_PATH, size)
    return _font_cache[key]


def text_width(draw, text, f):
    box = draw.textbbox((0, 0), text, font=f)
    return box[2] - box[0]


def wrap(draw, text, f, max_width):
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            candidate = cur + " " + word
            if text_width(draw, candidate, f) <= max_width:
                cur = candidate
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def fit_text(draw, text, max_width, max_height, bold=False, start=28):
    for size in range(start, 15, -2):
        f = font(size, bold)
        lines = wrap(draw, text, f, max_width)
        line_h = int(size * 1.25)
        words_fit = all(text_width(draw, word, f) <= max_width
                        for line in text.split("\n") for word in line.split())
        if words_fit and len(lines) * line_h <= max_height:
            return f, lines, line_h
    f = font(16, bold)
    lines = wrap(draw, text, f, max_width)
    return f, lines, 20


def put_text(draw, cx, cy, text, max_width, max_height, bold=False, start=28):
    f, lines, line_h = fit_text(draw, text, max_width, max_height, bold, start)
    total = len(lines) * line_h
    y = cy - total / 2 + line_h / 2
    for line in lines:
        draw.text((cx, y), line, font=f, fill=LINE, anchor="mm")
        y += line_h


def arrow(draw, points, label=None, label_offset=(0, 0), width=3):
    pts = [tuple(p) for p in points]
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i + 1]], fill=LINE, width=width)
    # arrowhead on the last segment
    x1, y1 = pts[-2]
    x2, y2 = pts[-1]
    dx, dy = x2 - x1, y2 - y1
    length = max((dx * dx + dy * dy) ** 0.5, 1)
    ux, uy = dx / length, dy / length
    size = 14
    left = (x2 - ux * size - uy * size * 0.55, y2 - uy * size + ux * size * 0.55)
    right = (x2 - ux * size + uy * size * 0.55, y2 - uy * size - ux * size * 0.55)
    draw.polygon([(x2, y2), left, right], fill=LINE)
    if label:
        mx = (pts[0][0] + pts[1][0]) / 2 + label_offset[0]
        my = (pts[0][1] + pts[1][1]) / 2 + label_offset[1]
        draw.text((mx, my), label, font=font(20), fill=LINE, anchor="mm")


def terminator(draw, cx, cy, w, h, text):
    draw.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                           radius=h / 2, fill=FILL_TERM, outline=LINE, width=3)
    put_text(draw, cx, cy, text, w - 30, h - 12, bold=False)


def process(draw, cx, cy, w, h, text, bold=False, start=28):
    draw.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                   fill=FILL, outline=LINE, width=3)
    put_text(draw, cx, cy, text, w - 22, h - 12, bold=bold, start=start)


def decision(draw, cx, cy, w, h, text):
    pts = [(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)]
    draw.polygon(pts, fill="white", outline=LINE)
    draw.line(pts + [pts[0]], fill=LINE, width=3)
    put_text(draw, cx, cy, text, w * 0.66, h * 0.66)


def io_shape(draw, cx, cy, w, h, text):
    off = 26
    pts = [(cx - w / 2 + off, cy - h / 2), (cx + w / 2, cy - h / 2),
           (cx + w / 2 - off, cy + h / 2), (cx - w / 2, cy + h / 2)]
    draw.polygon(pts, fill=FILL_IO, outline=LINE)
    draw.line(pts + [pts[0]], fill=LINE, width=3)
    put_text(draw, cx, cy, text, w - 2 * off - 14, h - 12)


def note(draw, x, y, text, size=21, fill=NOTE, anchor="la", align="left"):
    draw.multiline_text((x, y), text, font=font(size), fill=fill,
                        anchor=anchor, align=align, spacing=8)


def canvas(height, width=W):
    img = Image.new("RGB", (width, height), BG)
    return img, ImageDraw.Draw(img)


def save(img, name):
    path = OUT / name
    img.save(path, "PNG", dpi=(200, 200))
    print("saved", path)


# ---------------------------------------------------------------------------
# Рисунок 1. Структура звена динамического стека
# ---------------------------------------------------------------------------
def fig_node():
    img, d = canvas(580, 1250)
    d.text((625, 45), "Звено динамического стека (Node)", font=font(30, True),
           fill=LINE, anchor="mm")

    x, y, w, h = 200, 150, 560, 170
    d.rectangle([x, y, x + w, y + h], fill=FILL, outline=LINE, width=3)
    d.line([x + 140, y, x + 140, y + h], fill=LINE, width=3)
    d.line([x + 380, y, x + 380, y + h], fill=LINE, width=3)
    d.text((x + 70, y + 45), "key", font=font(26, True), fill=LINE, anchor="mm")
    d.text((x + 70, y + 115), "c", font=font(34), fill=LINE, anchor="mm")
    d.text((x + 260, y + 45), "data", font=font(26, True), fill=LINE, anchor="mm")
    d.text((x + 260, y + 115), "30", font=font(32), fill=LINE, anchor="mm")
    d.text((x + 470, y + 45), "next", font=font(26, True), fill=LINE, anchor="mm")
    d.text((x + 470, y + 115), "•", font=font(42), fill=LINE, anchor="mm")

    # стрелка к следующему звену
    arrow(d, [(x + w, y + h / 2), (840, y + h / 2)])
    d.rectangle([840, y + 30, 1100, y + 140], fill="white", outline=LINE, width=2)
    d.text((970, y + 85), "следующее\nзвено", font=font(22), fill=LINE, anchor="mm",
           align="center")

    # пояснения к полям
    arrow(d, [(x + 70, y + h), (x + 70, y + h + 60)])
    d.text((x + 70, y + h + 85), "уникальный\nключ (char)",
           font=font(20), fill=LINE, anchor="ma", align="center")

    arrow(d, [(x + 260, y + h), (x + 260, y + h + 60)])
    d.text((x + 260, y + h + 85), "значение\n(int)",
           font=font(20), fill=LINE, anchor="ma", align="center")

    arrow(d, [(x + 470, y + h), (x + 470, y + h + 60)])
    d.text((x + 470, y + h + 85), "адрес\nследующего\nзвена (Node*)",
           font=font(20), fill=LINE, anchor="ma", align="center")

    d.text((625, 535), "NULL в поле next означает конец стека (дно)",
           font=font(20), fill=(80, 80, 80), anchor="mm")
    save(img, "fig01_node.png")


# ---------------------------------------------------------------------------
# Рисунок 2. Динамический связный стек
# ---------------------------------------------------------------------------
def fig_dynamic():
    img, d = canvas(620, 1450)
    d.text((725, 45), "Динамический связный стек", font=font(30, True),
           fill=LINE, anchor="mm")

    # указатель top
    d.rectangle([80, 120, 230, 195], fill=FILL_TERM, outline=LINE, width=3)
    d.text((155, 157), "top", font=font(26, True), fill=LINE, anchor="mm")

    ys = 250
    node_w, node_h = 280, 140
    xs = [300, 630, 960]
    keys = ["c", "b", "a"]
    values = ["30", "20", "10"]

    arrow(d, [(155, 195), (155, 230), (300, 230), (300, ys)])
    d.text((205, 210), "вершина", font=font(20), fill=LINE, anchor="lm")

    for i, (x, key, value) in enumerate(zip(xs, keys, values)):
        d.rectangle([x, ys, x + node_w, ys + node_h], fill=FILL, outline=LINE, width=3)
        d.line([x + 80, ys, x + 80, ys + node_h], fill=LINE, width=3)
        d.line([x + 220, ys, x + 220, ys + node_h], fill=LINE, width=3)
        d.text((x + 40, ys + node_h / 2), key, font=font(34), fill=LINE, anchor="mm")
        d.text((x + 150, ys + node_h / 2), value, font=font(32), fill=LINE, anchor="mm")
        d.text((x + 250, ys + node_h / 2), "•", font=font(40), fill=LINE, anchor="mm")
        if i < len(xs) - 1:
            arrow(d, [(x + node_w, ys + node_h / 2), (xs[i + 1], ys + node_h / 2)])
        else:
            arrow(d, [(x + node_w, ys + node_h / 2), (1320, ys + node_h / 2)])
            d.text((1355, ys + node_h / 2), "NULL", font=font(26), fill=LINE, anchor="lm")

    # подписи
    d.text((440, 425), "вершина стека\n(первый узел)", font=font(20), fill=LINE,
           anchor="ma", align="center")
    d.text((1100, 425), "дно стека\n(последний узел)", font=font(20), fill=LINE,
           anchor="ma", align="center")

    # пояснение обхода
    d.text((725, 520), "Каждый узел хранит уникальный ключ, значение и указатель next",
           font=font(21), fill=(70, 70, 70), anchor="mm")
    d.text((725, 565), "Обход: top → [c] 30 → [b] 20 → [a] 10 → NULL",
           font=font(21), fill=(70, 70, 70), anchor="mm")
    save(img, "fig02_dynamic_stack.png")


# ---------------------------------------------------------------------------
# Рисунок 3. Статический стек на основе массива
# ---------------------------------------------------------------------------
def fig_static():
    img, d = canvas(690, 1600)
    d.text((800, 45), "Статический стек на основе массива", font=font(30, True),
           fill=LINE, anchor="mm")

    x0, y, cw, ch = 95, 290, 140, 140
    tx = x0 + 3 * cw + cw / 2

    # указатель top — над ячейкой 3
    d.rectangle([tx - 110, 105, tx + 110, 180], fill=FILL_TERM, outline=LINE, width=3)
    d.text((tx, 142), "top = 3", font=font(26, True), fill=LINE, anchor="mm")
    arrow(d, [(tx, 180), (tx, y)])

    values = ["15", "42", "8", "99", "", "", "", "", "", ""]
    keys = ["a", "b", "c", "d", "", "", "", "", "", ""]
    for i in range(10):
        x = x0 + i * cw
        fill = FILL if i <= 3 else (250, 250, 250)
        d.rectangle([x, y, x + cw, y + ch], fill=fill, outline=LINE, width=2)
        d.line([x, y + 52, x + cw, y + 52], fill=LINE, width=1)
        if values[i]:
            d.text((x + cw / 2, y + 26), "ключ " + keys[i], font=font(28),
                   fill=(60, 60, 60), anchor="mm")
            d.text((x + cw / 2, y + 96), values[i], font=font(42), fill=LINE,
                   anchor="mm")
        else:
            d.text((x + cw / 2, y + 26), "—", font=font(26), fill=(150, 150, 150),
                   anchor="mm")
            d.text((x + cw / 2, y + 96), "—", font=font(30), fill=(150, 150, 150),
                   anchor="mm")

    # индексы — под ячейками
    for i in range(10):
        x = x0 + i * cw + cw / 2
        d.text((x, y + ch + 28), str(i), font=font(26), fill=LINE, anchor="mm")
    d.text((x0 - 15, y + ch + 28), "индекс", font=font(20), fill=(80, 80, 80),
           anchor="rm")

    # скобки активной и свободной частей
    by = y + ch + 85
    d.line([x0, by, x0 + 4 * cw, by], fill=LINE, width=2)
    d.line([x0, by - 10, x0, by + 10], fill=LINE, width=2)
    d.line([x0 + 4 * cw, by - 10, x0 + 4 * cw, by + 10], fill=LINE, width=2)
    d.text((x0 + 2 * cw, by + 32), "активная часть: count = top + 1 = 4",
           font=font(21), fill=LINE, anchor="mm")

    d.line([x0 + 4 * cw, by, x0 + 10 * cw, by], fill=LINE, width=2)
    d.line([x0 + 10 * cw, by - 10, x0 + 10 * cw, by + 10], fill=LINE, width=2)
    d.text((x0 + 7 * cw, by + 32), "свободная часть (резерв)",
           font=font(21), fill=LINE, anchor="mm")

    d.text((800, 625), "MAX_SIZE = 10; top = −1 — стек пуст; top = MAX_SIZE − 1 — стек полон",
           font=font(22), fill=(70, 70, 70), anchor="mm")
    save(img, "fig03_static_stack.png")


# ---------------------------------------------------------------------------
# Рисунок 4. Декомпозиция программы статического стека
# ---------------------------------------------------------------------------
def decomp_box(draw, cx, cy, w, h, title):
    """Блок декомпозиции: рамка и название ветви."""
    draw.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                   fill="white", outline=LINE, width=3)
    put_text(draw, cx, cy, title, w - 18, h - 14, start=26)


def fig_decomposition():
    """Декомпозиция: меню — корень, операции — ветви, уточнения — подветви."""
    width = 1600
    img, d = canvas(1005, width)
    d.text((width / 2, 40), "Декомпозиция программы",
           font=font(30, True), fill=LINE, anchor="mm")

    # корень
    root_x, root_y, root_w, root_h = width / 2, 118, 220, 84
    d.rectangle([root_x - root_w / 2, root_y - root_h / 2,
                 root_x + root_w / 2, root_y + root_h / 2],
                fill=FILL_HEAD, outline=LINE, width=3)
    d.text((root_x, root_y), "МЕНЮ", font=font(30, True), fill=LINE, anchor="mm")

    # ветви первого уровня
    branches = ["Инициализация", "Ввод/вывод", "Проверка", "Добавление",
                "Удаление", "Поиск", "Количество", "Очистка"]
    pitch = 195.4
    centers = [round(116 + pitch * i) for i in range(len(branches))]

    bus1, top1, row1_cy, row1_h = 210, 246, 300, 108
    d.line([root_x, root_y + root_h / 2, root_x, bus1], fill=LINE, width=3)
    d.line([centers[0], bus1, centers[-1], bus1], fill=LINE, width=3)
    for cx in centers:
        arrow(d, [(cx, bus1), (cx, top1)])

    for cx, title in zip(centers, branches):
        decomp_box(d, cx, row1_cy, 172, row1_h, title)

    # подветви второго уровня (каждой ветви — отдельный ряд, чтобы не пересекались)
    children = {
        2: ["на пустоту", "на переполнение"],          # Проверка
        4: ["с вершины", "по значению (с выбором)"],    # Удаление
        5: ["по ключу", "по значению (все)", "максимума"],  # Поиск
    }
    row_start, row_step = 500, 130
    for k, index in enumerate([2, 4, 5]):
        labels = children[index]
        parent = centers[index]
        bus = row_start - 34 + k * row_step
        top = row_start + 22 + k * row_step
        cy = row_start + 60 + k * row_step
        h = 96
        d.line([parent, row1_cy + row1_h / 2, parent, bus], fill=LINE, width=3)
        if len(labels) == 2:
            sub = [parent - 95, parent + 95]
        else:
            sub = [parent - 175, parent, parent + 175]
        d.line([sub[0], bus, sub[-1], bus], fill=LINE, width=3)
        for scx, label in zip(sub, labels):
            arrow(d, [(scx, bus), (scx, top)])
            decomp_box(d, scx, cy, 150, h, label)

    save(img, "fig04_decomposition.png")


# ---------------------------------------------------------------------------
# Рисунок 5. Создание статического стека
# ---------------------------------------------------------------------------
def fig_create():
    img, d = canvas(500, 900)
    cx = 450
    terminator(d, cx, 55, 190, 78, "Начало")
    arrow(d, [(cx, 94), (cx, 143)])
    process(d, cx, 185, 440, 84, "top = −1")
    arrow(d, [(cx, 227), (cx, 273)])
    terminator(d, cx, 315, 440, 84, "Количество\nэлементов = 0")
    arrow(d, [(cx, 357), (cx, 406)])
    terminator(d, cx, 445, 190, 78, "Конец")
    save(img, "fig05_create.png")


# ---------------------------------------------------------------------------
# Рисунок 6. Добавление элемента (push) в статический стек
# ---------------------------------------------------------------------------
def fig_push():
    img, d = canvas(1250, 1250)
    cx = 330
    terminator(d, cx, 50, 190, 76, "Начало")
    arrow(d, [(cx, 88), (cx, 128)])
    io_shape(d, cx, 166, 420, 76, "Ввод value, key")
    arrow(d, [(cx, 204), (cx, 245)])
    decision(d, cx, 320, 520, 150, "top = MAX_SIZE − 1?")
    # ветвь «да» — переполнение
    arrow(d, [(cx + 260, 320), (785, 320)], "да", (0, -24))
    io_shape(d, 950, 320, 330, 76, "Вывод: стек переполнен")
    arrow(d, [(950, 358), (950, 422)])
    terminator(d, 950, 460, 190, 76, "Конец")

    # ветвь «нет»
    arrow(d, [(cx, 395), (cx, 432)], "нет", (44, 0))
    decision(d, cx, 500, 460, 140, "key уже занят?")
    arrow(d, [(cx + 230, 500), (700, 500)], "да", (0, -24))
    io_shape(d, 860, 500, 360, 76, "Вывод: ключ занят")
    arrow(d, [(860, 538), (860, 660)])
    io_shape(d, 860, 700, 360, 76, "Ввод нового key")
    arrow(d, [(860, 738), (860, 872)])
    arrow(d, [(860, 872), (560, 872)])
    arrow(d, [(560, 872), (560, 570)])

    # ветвь «нет» (ключ свободен)
    arrow(d, [(cx, 570), (cx, 620)], "нет", (44, 0))
    process(d, cx, 670, 460, 76, "top = top + 1")
    arrow(d, [(cx, 708), (cx, 752)])
    process(d, cx, 800, 500, 76, "data[top] = {key, value}")
    arrow(d, [(cx, 838), (cx, 882)])
    io_shape(d, cx, 920, 460, 76, "Вывод: key и value")
    arrow(d, [(cx, 958), (cx, 1002)])
    terminator(d, cx, 1040, 190, 76, "Конец")
    save(img, "fig06_push.png")


# ---------------------------------------------------------------------------
# Рисунок 7. Удаление элемента (pop) из статического стека
# ---------------------------------------------------------------------------
def fig_pop():
    img, d = canvas(880, 1150)
    cx = 380
    terminator(d, cx, 50, 190, 76, "Начало")
    arrow(d, [(cx, 88), (cx, 128)])
    decision(d, cx, 198, 360, 140, "top = −1?")
    arrow(d, [(cx + 180, 198), (790, 198)], "да", (0, -24))
    io_shape(d, 950, 198, 320, 76, "Вывод: стек пуст")
    arrow(d, [(950, 236), (950, 300)])
    terminator(d, 950, 338, 190, 76, "Конец")

    arrow(d, [(cx, 268), (cx, 308)], "нет", (44, 0))
    process(d, cx, 346, 440, 76, "key = data[top].key")
    arrow(d, [(cx, 384), (cx, 426)])
    process(d, cx, 464, 440, 76, "value = data[top].value")
    arrow(d, [(cx, 502), (cx, 544)])
    process(d, cx, 582, 440, 76, "top = top − 1")
    arrow(d, [(cx, 620), (cx, 662)])
    io_shape(d, cx, 700, 440, 76, "Вывод: key и value")
    arrow(d, [(cx, 738), (cx, 780)])
    terminator(d, cx, 818, 190, 76, "Конец")
    save(img, "fig07_pop.png")


# ---------------------------------------------------------------------------
# Рисунок 8. Поиск по уникальному ключу в статическом стеке
# ---------------------------------------------------------------------------
def fig_search():
    img, d = canvas(880, 1380)
    cx = 380
    terminator(d, cx, 50, 190, 76, "Начало")
    arrow(d, [(cx, 88), (cx, 128)])
    io_shape(d, cx, 166, 380, 76, "Ввод key")
    arrow(d, [(cx, 204), (cx, 242)])
    process(d, cx, 280, 380, 76, "i = top")
    arrow(d, [(cx, 318), (cx, 358)])
    decision(d, cx, 428, 360, 140, "i ≥ 0?")
    arrow(d, [(cx, 498), (cx, 540)], "да", (44, 0))
    decision(d, cx, 610, 440, 140, "data[i].key = key?")
    arrow(d, [(cx, 680), (cx, 720)], "нет", (44, 0))
    process(d, cx, 758, 380, 76, "i = i − 1")

    # цикл возврата к проверке i ≥ 0
    d.line([cx, 796, cx, 830], fill=LINE, width=3)
    d.line([cx, 830, 100, 830], fill=LINE, width=3)
    d.line([100, 830, 100, 428], fill=LINE, width=3)
    arrow(d, [(100, 428), (200, 428)])

    # ветвь «ключ не найден»
    arrow(d, [(cx + 180, 428), (740, 428)], "нет", (0, -24))
    io_shape(d, 900, 428, 300, 76, "Ключ не найден")
    arrow(d, [(1050, 428), (1135, 428)])
    terminator(d, 1230, 428, 190, 76, "Конец")

    # ветвь «ключ найден»
    arrow(d, [(cx + 220, 610), (730, 610)], "да", (0, -24))
    io_shape(d, 900, 610, 340, 96, "Вывод: value и позиция top − i + 1")
    arrow(d, [(900, 658), (900, 690)])
    terminator(d, 900, 728, 190, 76, "Конец")
    save(img, "fig08_search.png")


# ---------------------------------------------------------------------------
# Рисунок 9. Поиск по значению в статическом стеке (все совпадения)
# ---------------------------------------------------------------------------
def fig_position():
    img, d = canvas(900, 1500)
    cx = 380
    terminator(d, cx, 50, 190, 76, "Начало")
    arrow(d, [(cx, 88), (cx, 128)])
    io_shape(d, cx, 166, 400, 76, "Ввод value")
    arrow(d, [(cx, 204), (cx, 242)])
    process(d, cx, 280, 380, 76, "i = top, count = 0")
    arrow(d, [(cx, 318), (cx, 358)])
    decision(d, cx, 428, 360, 140, "i ≥ 0?")
    arrow(d, [(cx, 498), (cx, 540)], "да", (44, 0))
    decision(d, cx, 610, 460, 140, "data[i].value = value?")
    arrow(d, [(cx, 680), (cx, 720)], "нет", (44, 0))
    process(d, cx, 758, 380, 76, "i = i − 1")

    # цикл возврата к проверке i ≥ 0
    d.line([cx, 796, cx, 830], fill=LINE, width=3)
    d.line([cx, 830, 1300, 830], fill=LINE, width=3)
    d.line([1300, 830, 1300, 760], fill=LINE, width=3)

    # ветвь «значение совпало»: печать совпадения и продолжение цикла
    arrow(d, [(cx + 230, 610), (660, 610)], "да", (0, -24))
    process(d, 900, 610, 340, 96,
            "count = count + 1\nВывод: ключ, позиция")
    d.line([900 + 0, 658, 900 + 0, 830], width=0)
    arrow(d, [(900, 658), (900, 830)])

    # ветвь «нет» (i < 0): вывод количества совпадений
    arrow(d, [(cx + 180, 428), (800, 428)], "нет", (0, -24))
    io_shape(d, 1000, 428, 380, 96, "Вывод: count совпадений\n(count = 0 — не найдено)")
    arrow(d, [(1000, 476), (1000, 520)])
    terminator(d, 1000, 558, 190, 76, "Конец")

    note(d, 1330, 600, "Выводится весь список\nсовпадений, а не только\nпервый из них",
         anchor="la", size=21)
    save(img, "fig09_position.png")


# ---------------------------------------------------------------------------
# Рисунок 10. Поиск максимального значения в статическом стеке
# ---------------------------------------------------------------------------
def fig_max():
    img, d = canvas(1040, 1300)
    cx = 380
    terminator(d, cx, 50, 190, 76, "Начало")
    arrow(d, [(cx, 88), (cx, 128)])
    decision(d, cx, 198, 360, 140, "top = −1?")
    arrow(d, [(cx + 180, 198), (790, 198)], "да", (0, -24))
    io_shape(d, 950, 198, 320, 76, "Вывод: стек пуст")
    arrow(d, [(950, 236), (950, 300)])
    terminator(d, 950, 338, 190, 76, "Конец")

    arrow(d, [(cx, 268), (cx, 308)], "нет", (44, 0))
    process(d, cx, 346, 460, 76, "max = data[0].value")
    arrow(d, [(cx, 384), (cx, 426)])
    process(d, cx, 464, 380, 76, "i = 1")
    arrow(d, [(cx, 502), (cx, 542)])
    decision(d, cx, 612, 360, 140, "i ≤ top?")
    arrow(d, [(cx, 682), (cx, 722)], "да", (44, 0))
    decision(d, cx, 792, 460, 140, "data[i].value > max?")
    arrow(d, [(cx + 230, 792), (670, 792)], "да", (0, -24))
    process(d, 820, 792, 300, 76, "max = data[i].value")

    # обновлённый максимум возвращается к шагу i = i + 1
    d.line([820, 830, 820, 942], fill=LINE, width=3)
    arrow(d, [(820, 942), (574, 942)])

    arrow(d, [(cx, 862), (cx, 904)], "нет", (44, 0))
    process(d, cx, 942, 380, 76, "i = i + 1")

    # цикл возврата к проверке i ≤ top
    d.line([cx, 980, cx, 1008], fill=LINE, width=3)
    d.line([cx, 1008, 100, 1008], fill=LINE, width=3)
    d.line([100, 1008, 100, 612], fill=LINE, width=3)
    arrow(d, [(100, 612), (200, 612)])

    # ветвь «просмотрены все элементы»
    arrow(d, [(cx + 180, 612), (880, 612)], "нет", (0, -24))
    io_shape(d, 1030, 612, 300, 76, "Вывод max")
    arrow(d, [(1030, 650), (1030, 862)])
    terminator(d, 1030, 900, 190, 76, "Конец")
    save(img, "fig10_max.png")


# ---------------------------------------------------------------------------
# Рисунок 11. Количество элементов в статическом стеке
# ---------------------------------------------------------------------------
def fig_count():
    img, d = canvas(470, 1150)
    cx = 380
    terminator(d, cx, 50, 190, 76, "Начало")
    arrow(d, [(cx, 88), (cx, 135)])
    process(d, cx, 175, 420, 80, "n = top + 1")
    arrow(d, [(cx, 215), (cx, 262)])
    io_shape(d, cx, 300, 380, 76, "Вывод n")
    arrow(d, [(cx, 338), (cx, 382)])
    terminator(d, cx, 420, 190, 76, "Конец")
    note(d, 640, 200,
         "Количество элементов хранится\nв индексе вершины, поэтому\n"
         "операция выполняется за O(1)", size=21)
    save(img, "fig11_count.png")


# ---------------------------------------------------------------------------
# Рисунок 12. Очистка статического стека
# ---------------------------------------------------------------------------
def fig_clear():
    img, d = canvas(520, 1080)
    cx = 360
    terminator(d, cx, 50, 190, 76, "Начало")
    arrow(d, [(cx, 88), (cx, 135)])
    process(d, cx, 175, 380, 80, "top = −1")
    arrow(d, [(cx, 215), (cx, 262)])
    io_shape(d, cx, 300, 420, 76, "Вывод: стек очищен")
    arrow(d, [(cx, 338), (cx, 382)])
    terminator(d, cx, 420, 190, 76, "Конец")
    note(d, 610, 150,
         "Память не освобождается:\nмассив является полем объекта.\n"
         "Ключи задаются пользователем\nи не сбрасываются.", size=21)
    save(img, "fig12_clear.png")


# ---------------------------------------------------------------------------
# Рисунок 13. Удаление элемента по значению в статическом стеке (с выбором)
# ---------------------------------------------------------------------------
def fig_delete():
    img, d = canvas(980, 1350)
    cx = 380
    terminator(d, cx, 50, 190, 76, "Начало")
    arrow(d, [(cx, 88), (cx, 128)])
    io_shape(d, cx, 166, 400, 76, "Ввод value")
    arrow(d, [(cx, 204), (cx, 242)])
    process(d, cx, 280, 380, 76, "i = top")
    arrow(d, [(cx, 318), (cx, 358)])
    decision(d, cx, 428, 360, 140, "i ≥ 0?")
    arrow(d, [(cx, 498), (cx, 540)], "да", (44, 0))
    decision(d, cx, 610, 440, 140, "data[i].value = value?")
    arrow(d, [(cx, 680), (cx, 720)], "да", (44, 0))
    io_shape(d, cx, 758, 380, 96, "Сохранить ключ,\nвывести в список")
    arrow(d, [(cx, 806), (cx, 850)])
    process(d, cx, 890, 380, 76, "i = i − 1")
    arrow(d, [(cx, 928), (cx, 970)])
    decision(d, cx, 1040, 420, 140, "i ≥ 0?")

    # ветвь выхода из цикла
    arrow(d, [(cx + 210, 1040), (700, 1040)], "нет")
    decision(d, 900, 1040, 360, 130, "совпадений больше 1?")
    arrow(d, [(900, 1105), (900, 1130)], "да")
    io_shape(d, 1120, 1155, 360, 96, "Вывод списка с ключами,\nввод номера")
    arrow(d, [(1120, 1203), (1120, 1225)])
    process(d, 1120, 1265, 380, 76, "Удаление выбранного элемента")
    arrow(d, [(1120, 1303), (1120, 1325)])
    terminator(d, 1120, 1365, 190, 76, "Конец")

    # ветвь «совпадение единственное»
    arrow(d, [(900, 1040), (700, 1040)], "нет")
    io_shape(d, 700, 1155, 300, 76, "Удаление найденного элемента")
    arrow(d, [(700, 1193), (700, 1215)])
    terminator(d, 700, 1255, 190, 76, "Конец")

    # цикл возврата
    d.line([cx, 966, cx, 1000], fill=LINE, width=3)
    d.line([cx, 1000, 100, 1000], fill=LINE, width=3)
    d.line([100, 1000, 100, 428], fill=LINE, width=3)
    arrow(d, [(100, 428), (200, 428)])

    note(d, 1350, 600,
         "Если найдено несколько\nодинаковых значений,\n"
         "программа просит выбрать\nномер элемента по ключу.",
         anchor="la", size=21)
    save(img, "fig13_delete.png")


# ---------------------------------------------------------------------------
# Рисунок 14. Главное меню программы статического стека
# ---------------------------------------------------------------------------
def fig_menu():
    img, d = canvas(960, 1150)
    cx = 450
    terminator(d, cx, 50, 190, 76, "Начало")
    arrow(d, [(cx, 88), (cx, 132)])
    process(d, cx, 180, 520, 96,
            "stack = пустой статический стек\n(top = −1)")
    arrow(d, [(cx, 228), (cx, 277)])
    io_shape(d, cx, 315, 360, 76, "Вывод меню")
    arrow(d, [(cx, 353), (cx, 392)])
    io_shape(d, cx, 430, 400, 76, "Ввод пункта меню")
    arrow(d, [(cx, 468), (cx, 512)])
    process(d, cx, 560, 480, 96, "Выполнение операции\n(switch: пункты 1–10)")
    arrow(d, [(cx, 608), (cx, 655)])
    decision(d, cx, 725, 360, 140, "пункт = 0?")
    arrow(d, [(cx, 795), (cx, 862)], "да", (44, 0))
    terminator(d, cx, 900, 190, 76, "Конец")

    # цикл возврата к выводу меню
    d.line([cx - 180, 725, 110, 725], fill=LINE, width=3)
    d.line([110, 725, 110, 315], fill=LINE, width=3)
    arrow(d, [(110, 315), (cx - 180, 315)])
    d.text((205, 700), "нет", font=font(20), fill=LINE, anchor="lm")
    save(img, "fig14_menu.png")


if __name__ == "__main__":
    fig_node()
    fig_dynamic()
    fig_static()
    fig_decomposition()
    fig_create()
    fig_push()
    fig_pop()
    fig_search()
    fig_position()
    fig_max()
    fig_count()
    fig_clear()
    fig_delete()
    fig_menu()
