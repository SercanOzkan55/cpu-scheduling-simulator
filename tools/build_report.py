from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image as RLImage
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "deliverables"
ASSETS = OUT / "report_assets"
DOCX = OUT / "Sercan_Ozkan_220611005_COE302_Assignment3_Report.docx"
PDF = OUT / "Sercan_Ozkan_220611005_COE302_Assignment3_Report.pdf"

BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
INK = RGBColor(25, 35, 48)
MUTED = RGBColor(88, 96, 110)
LIGHT_FILL = "F2F4F7"
CALL_FILL = "E8EEF5"
GRID = "D7DCE3"

PROCESS_COLORS = {
    "P1": "#2E86AB",
    "P2": "#F26430",
    "P3": "#7D52C7",
    "P4": "#27AE60",
    "IDLE": "#EEF1F5",
}

INPUT_ROWS = [
    ("P1", 0, "CPU:6, IO:4, CPU:5"),
    ("P2", 1, "CPU:3, IO:5, CPU:4"),
    ("P3", 2, "CPU:8, IO:3, CPU:2"),
    ("P4", 4, "CPU:4, IO:4, CPU:6"),
]

RESULTS = {
    "FCFS": {
        "cpu": [(0, 6, "P1"), (6, 9, "P2"), (9, 17, "P3"), (17, 21, "P4"), (21, 26, "P1"), (26, 30, "P2"), (30, 32, "P3"), (32, 38, "P4")],
        "io": [(0, 6, "IDLE"), (6, 10, "P1"), (10, 15, "P2"), (15, 17, "IDLE"), (17, 20, "P3"), (20, 21, "IDLE"), (21, 25, "P4"), (25, 38, "IDLE")],
        "metrics": [("P1", 26, 26, 11), ("P2", 30, 29, 16), ("P3", 32, 30, 17), ("P4", 38, 34, 20)],
        "avg_wait": 16.00,
        "cpu_util": 100.00,
        "makespan": 38,
    },
    "Round Robin (q=3)": {
        "cpu": [(0, 3, "P1"), (3, 6, "P2"), (6, 9, "P3"), (9, 12, "P1"), (12, 15, "P4"), (15, 18, "P3"), (18, 21, "P2"), (21, 22, "P4"), (22, 25, "P1"), (25, 27, "P3"), (27, 28, "P2"), (28, 30, "P1"), (30, 33, "P4"), (33, 35, "P3"), (35, 38, "P4")],
        "io": [(0, 6, "IDLE"), (6, 11, "P2"), (11, 12, "IDLE"), (12, 16, "P1"), (16, 22, "IDLE"), (22, 26, "P4"), (26, 27, "IDLE"), (27, 30, "P3"), (30, 38, "IDLE")],
        "metrics": [("P1", 30, 30, 15), ("P2", 28, 27, 15), ("P3", 35, 33, 20), ("P4", 38, 34, 20)],
        "avg_wait": 17.50,
        "cpu_util": 100.00,
        "makespan": 38,
    },
    "STCF": {
        "cpu": [(0, 1, "P1"), (1, 4, "P2"), (4, 8, "P4"), (8, 13, "P1"), (13, 17, "P2"), (17, 22, "P1"), (22, 28, "P4"), (28, 36, "P3"), (36, 39, "IDLE"), (39, 41, "P3")],
        "io": [(0, 4, "IDLE"), (4, 9, "P2"), (9, 13, "P4"), (13, 17, "P1"), (17, 36, "IDLE"), (36, 39, "P3"), (39, 41, "IDLE")],
        "metrics": [("P1", 22, 22, 7), ("P2", 17, 16, 4), ("P3", 41, 39, 26), ("P4", 28, 24, 9)],
        "avg_wait": 11.50,
        "cpu_util": 92.68,
        "makespan": 41,
    },
}

QUANTUM_ROWS = [
    (2, 38, 17.75, 100.00),
    (3, 38, 17.50, 100.00),
    (5, 38, 16.75, 100.00),
    (8, 38, 16.00, 100.00),
]

STUDENTS = [
    "Sercan Özkan | 220611005",
    "Ahmet Buğra Kuşçu | 220611013",
    "Efe İbrahim Dağ | 220611015",
    "Sinem Karakurt | 220611031",
    "Taha Yasin Bike | 220611033",
]

ALGORITHM_SUMMARY_ROWS = [
    ("FCFS", "16.00", "100.00%", "38", "Simple and predictable, but long early CPU bursts increase waiting time."),
    ("Round Robin (q=3)", "17.50", "100.00%", "38", "Fair CPU sharing, but repeated preemptions increase ready-queue waiting."),
    ("STCF", "11.50", "92.68%", "41", "Best average waiting time, but long jobs can be delayed by shorter bursts."),
]

COVER_LINES = [
    "ISTANBUL HEALTH AND TECHNOLOGY UNIVERSITY",
    "FACULTY OF ENGINEERING AND NATURAL SCIENCES",
    "DEPARTMENT OF COMPUTER ENGINEERING",
    "2025 - 2026 ACADEMIC YEAR",
    "3rd GRADE",
    "OPERATING SYSTEMS",
    "ASSIGNMENT 3: CPU SCHEDULING LOGIC AND DUAL-ROW GANTT VISUALIZATION",
]


def font(size=24, bold=False):
    candidates = [
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def font_from_candidates(size, candidates):
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return font(size)


def register_pdf_fonts():
    fonts = {
        "ArialCustom": "C:/Windows/Fonts/arial.ttf",
        "ArialCustom-Bold": "C:/Windows/Fonts/arialbd.ttf",
        "ArialCustom-Italic": "C:/Windows/Fonts/ariali.ttf",
    }
    for name, path in fonts.items():
        if Path(path).exists() and name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, path))


def draw_istun_logo():
    path = ASSETS / "istun_logo_generated.png"
    img = Image.new("RGBA", (430, 190), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    logo_font = font_from_candidates(88, [
        "C:/Windows/Fonts/segoescb.ttf",
        "C:/Windows/Fonts/segoeprb.ttf",
        "C:/Windows/Fonts/arialbi.ttf",
    ])
    subtitle_font = font_from_candidates(15, [
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/calibrib.ttf",
    ])
    word = "İSTÜN"
    bbox = draw.textbbox((0, 0), word, font=logo_font)
    x = (img.width - (bbox[2] - bbox[0])) // 2
    draw.text((x + 2, 18), word, font=logo_font, fill=(120, 120, 120, 75))
    draw.text((x, 14), word, font=logo_font, fill=(178, 23, 43, 255))
    draw.line((70, 127, 360, 127), fill=(185, 185, 185, 210), width=2)
    subtitle = "İSTANBUL SAĞLIK VE TEKNOLOJİ\nÜNİVERSİTESİ"
    lines = subtitle.split("\n")
    y = 131
    for line in lines:
        lb = draw.textbbox((0, 0), line, font=subtitle_font)
        draw.text(((img.width - (lb[2] - lb[0])) // 2, y), line, font=subtitle_font, fill=(150, 150, 150, 255))
        y += 18
    img.save(path)
    return path


def hex_to_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_border(cell, color=GRID):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_table_width(table, widths):
    table.autofit = False
    for row in table.rows:
        for idx, width in enumerate(widths):
            cell = row.cells[idx]
            cell.width = Inches(width)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in("w:tcW")
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(int(width * 1440)))
            tc_w.set(qn("w:type"), "dxa")


def style_cell(cell, fill=None, bold=False, color=INK, size=9.5, align=None):
    if fill:
        set_cell_shading(cell, fill)
    set_cell_border(cell)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    for paragraph in cell.paragraphs:
        if align:
            paragraph.alignment = align
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.1
        for run in paragraph.runs:
            run.font.name = "Calibri"
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = color


def add_table(doc, headers, rows, widths, header_fill=LIGHT_FILL):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = str(header)
        style_cell(cell, fill=header_fill, bold=True, color=INK, size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER)
    for row_data in rows:
        row = table.add_row()
        for i, value in enumerate(row_data):
            cell = row.cells[i]
            cell.text = str(value)
            align = WD_ALIGN_PARAGRAPH.CENTER if i != len(row_data) - 1 else None
            style_cell(cell, size=9.5, align=align)
    set_table_width(table, widths)
    doc.add_paragraph()
    return table


def draw_gantt(name, data):
    makespan = data["makespan"]
    scale = 32
    left = 110
    top = 54
    row_h = 58
    gap = 34
    width = left + makespan * scale + 60
    height = 280
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    title_font = font(26, True)
    label_font = font(20, True)
    cell_font = font(18, True)
    axis_font = font(13, False)

    draw.text((left, 14), name, fill=(31, 77, 120), font=title_font)
    for label, segments, y in (("CPU", data["cpu"], top), ("I/O", data["io"], top + row_h + gap)):
        draw.text((24, y + 18), label, fill=(45, 52, 62), font=label_font)
        for start, end, pid in segments:
            x0 = left + start * scale
            x1 = left + end * scale
            fill = hex_to_rgb(PROCESS_COLORS[pid])
            outline = (198, 205, 214)
            draw.rounded_rectangle((x0, y, x1, y + row_h), radius=8, fill=fill, outline=outline, width=2)
            text_color = "white" if pid != "IDLE" else (42, 50, 60)
            label_text = pid if end - start > 1 else ""
            bbox = draw.textbbox((0, 0), label_text, font=cell_font)
            tx = x0 + (x1 - x0 - (bbox[2] - bbox[0])) / 2
            ty = y + (row_h - (bbox[3] - bbox[1])) / 2 - 3
            draw.text((tx, ty), label_text, fill=text_color, font=cell_font)
        for tick in range(0, makespan + 1):
            x = left + tick * scale
            if tick % 2 == 0 or tick == makespan:
                draw.line((x, y + row_h + 5, x, y + row_h + 11), fill=(80, 88, 100), width=1)
                draw.text((x - 6, y + row_h + 14), str(tick), fill=(80, 88, 100), font=axis_font)

    legend_x = left
    legend_y = height - 34
    for pid, color in PROCESS_COLORS.items():
        draw.rounded_rectangle((legend_x, legend_y, legend_x + 18, legend_y + 18), radius=5, fill=hex_to_rgb(color), outline=(198, 205, 214))
        draw.text((legend_x + 24, legend_y - 1), pid, fill=(42, 50, 60), font=axis_font)
        legend_x += 88

    path = ASSETS / f"gantt_{name.lower().replace(' ', '_').replace('(', '').replace(')', '').replace('=', '')}.png"
    img.save(path)
    return path


def draw_quantum_chart():
    width, height = 920, 440
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    title_font = font(28, True)
    label_font = font(18, True)
    axis_font = font(15, False)
    draw.text((40, 28), "Round Robin Quantum Impact on Average Waiting Time", fill=(31, 77, 120), font=title_font)

    chart_left, chart_top = 90, 95
    chart_w, chart_h = 760, 260
    max_val = max(row[2] for row in QUANTUM_ROWS) + 2
    draw.line((chart_left, chart_top, chart_left, chart_top + chart_h), fill=(70, 78, 90), width=2)
    draw.line((chart_left, chart_top + chart_h, chart_left + chart_w, chart_top + chart_h), fill=(70, 78, 90), width=2)
    bar_w = 95
    gap = 85
    for idx, (q, makespan, avg, util) in enumerate(QUANTUM_ROWS):
        x = chart_left + 65 + idx * (bar_w + gap)
        bar_h = int((avg / max_val) * chart_h)
        y = chart_top + chart_h - bar_h
        draw.rounded_rectangle((x, y, x + bar_w, chart_top + chart_h), radius=8, fill=(46, 134, 171), outline=(31, 77, 120), width=2)
        draw.text((x + 18, y - 26), f"{avg:.2f}", fill=(42, 50, 60), font=axis_font)
        draw.text((x + 24, chart_top + chart_h + 14), f"q={q}", fill=(42, 50, 60), font=label_font)
    draw.text((35, chart_top + 104), "Average waiting", fill=(70, 78, 90), font=axis_font)
    draw.text((360, height - 34), "Time quantum", fill=(70, 78, 90), font=axis_font)
    path = ASSETS / "rr_quantum_impact.png"
    img.save(path)
    return path


def draw_loop_diagram():
    width, height = 1180, 420
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    title_font = font(28, True)
    box_font = font(18, True)
    small_font = font(15, False)
    draw.text((40, 24), "Discrete-Time Simulation Loop", fill=(31, 77, 120), font=title_font)
    boxes = [
        ("System Clock t", 70, 120, 220, 95),
        ("Arrivals / I-O Returns", 320, 120, 250, 95),
        ("Scheduler Decision", 620, 120, 240, 95),
        ("Run CPU + I/O for 1 Tick", 910, 120, 240, 95),
        ("Update Remaining Times", 620, 280, 240, 80),
        ("Record Metrics + Gantt", 320, 280, 250, 80),
    ]
    for text, x, y, w, h in boxes:
        draw.rounded_rectangle((x, y, x + w, y + h), radius=14, fill=(232, 238, 245), outline=(46, 116, 181), width=3)
        lines = text.split(" / ")
        if len(lines) == 1 and len(text) > 20:
            lines = ["Run CPU + I/O", "for 1 Tick"] if "Run" in text else [text]
        total_h = len(lines) * 23
        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=box_font)
            draw.text((x + (w - (bbox[2] - bbox[0])) / 2, y + (h - total_h) / 2 + i * 24), line, fill=(25, 35, 48), font=box_font)

    arrows = [((290, 168), (320, 168)), ((570, 168), (620, 168)), ((860, 168), (910, 168)), ((1030, 215), (740, 280)), ((620, 320), (570, 320)), ((320, 320), (180, 215))]
    for start, end in arrows:
        draw.line((start, end), fill=(70, 78, 90), width=4)
        ex, ey = end
        draw.polygon([(ex, ey), (ex - 11, ey - 7), (ex - 11, ey + 7)], fill=(70, 78, 90))
    draw.text((74, 242), "Loop continues until every process has completed its final CPU burst.", fill=(88, 96, 110), font=small_font)
    path = ASSETS / "simulation_loop.png"
    img.save(path)
    return path


def draw_screenshot_placeholder(name, details, filename):
    width, height = 1180, 520
    img = Image.new("RGB", (width, height), "#F7F9FC")
    draw = ImageDraw.Draw(img)
    title_font = font(28, True)
    body_font = font(21, False)
    small_font = font(17, False)
    draw.rounded_rectangle((30, 30, width - 30, height - 30), radius=18, fill="#F7F9FC", outline="#AAB3C2", width=4)
    # dashed inner border
    for x in range(60, width - 60, 28):
        draw.line((x, 78, min(x + 14, width - 60), 78), fill="#AAB3C2", width=2)
        draw.line((x, height - 78, min(x + 14, width - 60), height - 78), fill="#AAB3C2", width=2)
    for y in range(78, height - 78, 28):
        draw.line((60, y, 60, min(y + 14, height - 78)), fill="#AAB3C2", width=2)
        draw.line((width - 60, y, width - 60, min(y + 14, height - 78)), fill="#AAB3C2", width=2)
    draw.text((82, 112), f"INSERT APPLICATION SCREENSHOT: {name}", fill="#1F4D78", font=title_font)
    y = 176
    for line in details:
        draw.text((104, y), "- " + line, fill="#2A3340", font=body_font)
        y += 42
    draw.text((82, height - 120), "Replace this placeholder in the DOCX before final PDF export if your instructor requires live screenshots.", fill="#58606E", font=small_font)
    path = ASSETS / filename
    img.save(path)
    return path


def set_styles(doc):
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1

    for name, size, color, before, after in [
        ("Heading 1", 16, BLUE, 16, 8),
        ("Heading 2", 13, BLUE, 12, 6),
        ("Heading 3", 12, DARK_BLUE, 8, 4),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style.font.bold = True
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True


def add_run(paragraph, text, bold=False, italic=False, size=None, color=None):
    run = paragraph.add_run(text)
    run.font.name = "Calibri"
    if size:
        run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    run.bold = bold
    run.italic = italic
    return run


def add_callout(doc, label, text):
    table = doc.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    cell.text = ""
    set_cell_shading(cell, CALL_FILL)
    set_cell_border(cell, "B7C6D9")
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    add_run(p, label + ": ", bold=True, color=DARK_BLUE)
    add_run(p, text, color=INK)
    set_table_width(table, [6.35])
    doc.add_paragraph()


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(10)
    add_run(p, text, italic=True, size=9.5, color=MUTED)


def add_centered_docx_line(doc, text, size=11, bold=False, before=0, after=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    add_run(p, text, bold=bold, size=size, color=RGBColor(0, 0, 0))
    return p


def add_docx_cover(doc, logo_path):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(16)
    p.add_run().add_picture(str(logo_path), width=Inches(3.25))

    add_centered_docx_line(doc, COVER_LINES[0], size=11, after=14)
    add_centered_docx_line(doc, COVER_LINES[1], size=11, after=14)
    add_centered_docx_line(doc, COVER_LINES[2], size=11, after=36)
    add_centered_docx_line(doc, COVER_LINES[3], size=11, after=14)
    add_centered_docx_line(doc, COVER_LINES[4], size=11, after=34)
    add_centered_docx_line(doc, COVER_LINES[5], size=11, after=14)
    add_centered_docx_line(doc, COVER_LINES[6], size=10.5, after=34)

    add_centered_docx_line(doc, "Submitted by:", size=11, after=14)
    for student in STUDENTS:
        add_centered_docx_line(doc, student, size=11, after=10)

    add_centered_docx_line(doc, "Submitted to:", size=11, before=28, after=14)
    add_centered_docx_line(doc, "Instructor Kemal Çağrı Serdaroğlu", size=11, after=14)
    add_centered_docx_line(doc, "Date of Submission: June 7, 2026", size=11)
    doc.add_page_break()


def build_docx():
    OUT.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)

    logo_path = draw_istun_logo()
    gantt_paths = {name: draw_gantt(name, data) for name, data in RESULTS.items()}
    quantum_chart = draw_quantum_chart()
    loop_diagram = draw_loop_diagram()
    app_screenshot_dir = ASSETS / "app_screenshots"
    actual_screenshots = [
        app_screenshot_dir / "01_main_input_configuration.png",
        app_screenshot_dir / "02_round_robin_quantum_enabled.png",
        app_screenshot_dir / "03_completed_dual_row_gantt.png",
        app_screenshot_dir / "04_completed_metrics_panel.png",
    ]
    if all(path.exists() for path in actual_screenshots):
        screenshot_paths = actual_screenshots
        screenshots_are_real = True
    else:
        screenshot_paths = [
            draw_screenshot_placeholder(
                "Main Input Configuration",
                ["Process table with P1-P4 arrival and burst data visible.", "Algorithm selector visible.", "Start, Pause, Run to End, and Reset buttons visible."],
                "screenshot_input_placeholder.png",
            ),
            draw_screenshot_placeholder(
                "Round Robin Quantum Control",
                ["Round Robin selected.", "Quantum field enabled and set to q=3.", "A running or completed timeline visible."],
                "screenshot_rr_placeholder.png",
            ),
            draw_screenshot_placeholder(
                "Completed Dual-Row Gantt View",
                ["CPU row and I/O row both visible.", "Timeline labels visible.", "Process color legend visible."],
                "screenshot_gantt_placeholder.png",
            ),
            draw_screenshot_placeholder(
                "Statistics and Metrics Panel",
                ["Finish, turnaround, and waiting times visible.", "Average waiting time visible.", "CPU utilization visible."],
                "screenshot_metrics_placeholder.png",
            ),
        ]
        screenshots_are_real = False

    doc = Document()
    set_styles(doc)
    section = doc.sections[0]
    section.different_first_page_header_footer = True
    section.header.paragraphs[0].text = "COE 302 - Assignment 3 | CPU Scheduling Simulator"
    section.header.paragraphs[0].runs[0].font.size = Pt(9)
    section.header.paragraphs[0].runs[0].font.color.rgb = MUTED
    section.footer.paragraphs[0].text = "Sercan Ozkan - 220611005"
    section.footer.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
    section.footer.paragraphs[0].runs[0].font.size = Pt(9)
    section.footer.paragraphs[0].runs[0].font.color.rgb = MUTED

    add_docx_cover(doc, logo_path)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(2)
    add_run(p, "TECHNICAL REPORT", bold=True, size=11, color=MUTED)
    title = doc.add_paragraph()
    title.paragraph_format.space_after = Pt(4)
    add_run(title, "CPU Scheduling Logic and Dual-Row Gantt Visualization", bold=True, size=23, color=INK)
    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    add_run(subtitle, "COE 302 Operating Systems - Spring 2026 Assignment 3", size=14, color=MUTED)

    metadata = [
        ("Student", "Sercan Ozkan"),
        ("Student ID", "220611005"),
        ("Implementation", "Java Swing discrete-time simulator"),
        ("Algorithms", "FCFS, Round Robin, STCF"),
        ("Report status", "Actual Java Swing application screenshots included" if screenshots_are_real else "Application screenshot placeholders included for final replacement"),
    ]
    add_table(doc, ["Field", "Value"], metadata, [1.4, 5.0])
    add_callout(
        doc,
        "Visual evidence note",
        "The report contains generated Gantt charts from the simulator data and actual Java Swing application screenshots." if screenshots_are_real else "The report contains generated Gantt charts from the simulator data and four clearly marked screenshot placeholders. Replace those placeholders with screenshots from the Java application before exporting the final submission PDF if required."
    )

    doc.add_heading("1. Assignment Overview", level=1)
    doc.add_paragraph(
        "This project implements a CPU scheduling simulator for a single CPU and a single I/O device. "
        "Each process follows a CPU-I/O-CPU style burst sequence and enters the ready queue at its arrival time. "
        "The simulator advances by a virtual system clock rather than by Java threads, so every state transition is deterministic and repeatable."
    )
    doc.add_picture(str(loop_diagram), width=Inches(6.45))
    add_caption(doc, "Figure 1. Discrete-time simulation loop used by the implementation.")

    doc.add_page_break()
    doc.add_heading("2. Process Model and Simulation Engine", level=1)
    doc.add_paragraph(
        "Each process record stores process ID, arrival time, ordered burst list, current burst index, remaining time, ready-queue entry time, accumulated waiting time, and finish time. "
        "The engine keeps separate structures for the ready queue and the I/O queue. The CPU and I/O device are represented by independent current-process slots, which allows them to advance during the same tick."
    )
    add_table(doc, ["Process", "Arrival", "Burst sequence"], INPUT_ROWS, [1.0, 1.0, 4.4])

    doc.add_heading("3. Preemption Logic", level=1)
    doc.add_heading("3.1 Round Robin", level=2)
    doc.add_paragraph(
        "Round Robin uses a quantum counter that is reset every time a process receives the CPU. During each tick, the current CPU burst remaining time and the quantum counter are decremented/advanced together. "
        "If the CPU burst completes before the quantum expires, the process either moves to the I/O queue or exits. If the quantum expires first, the process is interrupted, its remaining CPU burst is preserved, and the process is appended to the back of the ready queue."
    )
    doc.add_paragraph(
        "In this discrete-time implementation, preemption is not a hardware interrupt. It is simulated by the scheduler loop at tick boundaries. After one CPU tick is executed, the engine checks whether rrQuantumSpent >= quantum. "
        "When the condition is true, the currently running process is removed from the CPU slot, its remaining current CPU burst is left unchanged, and the process is reinserted with enqueueReady(...), which is equivalent to ReadyQueue.add() at the back of the queue. "
        "The next tick then selects the next ready process, so the context switch is represented by a state transition in the virtual clock."
    )
    doc.add_heading("3.2 STCF", level=2)
    doc.add_paragraph(
        "STCF is implemented as a strictly preemptive scheduler. At the start of each tick, newly arrived processes and processes returning from I/O are inserted into the ready set. "
        "The scheduler compares the shortest ready process against the currently running CPU process. If the ready process has a smaller remaining current CPU burst, the running process is immediately preempted and returned to the ready set."
    )
    doc.add_paragraph(
        "The comparison is triggered whenever the ready set changes, including process arrivals and I/O completions. The scheduler examines the remaining CPU burst of the active process and the remaining CPU bursts of ready processes. "
        "If a ready process has a strictly smaller remaining time, the active process is pushed back into the ready set and the shorter process is placed into the CPU slot before the next tick is recorded. "
        "This models an operating-system interrupt with deterministic state changes rather than real concurrent Java threads."
    )

    doc.add_heading("4. Algorithm Comparison", level=1)
    doc.add_paragraph(
        "The same input data was executed under FCFS, Round Robin with q=3, and STCF. The following Gantt charts use two rows: the top row shows CPU ownership and the second row shows I/O device ownership."
    )
    for name, data in RESULTS.items():
        doc.add_heading(name, level=2)
        doc.add_picture(str(gantt_paths[name]), width=Inches(6.45))
        add_caption(doc, f"Figure. Dual-row Gantt chart for {name}.")
        rows = [(pid, finish, tat, wait) for pid, finish, tat, wait in data["metrics"]]
        add_table(doc, ["PID", "Finish time", "Turnaround", "Waiting"], rows, [1.0, 1.6, 1.6, 1.5])
        add_callout(
            doc,
            "Summary",
            f"Average waiting time = {data['avg_wait']:.2f}; CPU utilization = {data['cpu_util']:.2f}%; makespan = {data['makespan']} time units."
        )

    doc.add_heading("4.1 Comparative Metrics Discussion", level=2)
    add_table(doc, ["Algorithm", "Average waiting", "CPU utilization", "Makespan", "Interpretation"], ALGORITHM_SUMMARY_ROWS, [1.0, 1.1, 1.1, 0.8, 3.4])
    doc.add_paragraph(
        "STCF provides the best average waiting time in this workload because it prioritizes shorter remaining CPU bursts and therefore reduces queueing delay for short jobs. "
        "However, this advantage comes with a fairness trade-off: long CPU-bound processes can wait longer when shorter jobs keep arriving or returning from I/O, which is the classical starvation risk of shortest-job policies. "
        "Round Robin provides fairer sharing by limiting each CPU visit to a fixed quantum, but the q=3 run creates more preemption points and therefore a higher average waiting time than FCFS for this specific input. "
        "FCFS is easiest to reason about and reaches full CPU utilization here, but it does not react to shorter work arriving behind a longer burst."
    )

    doc.add_heading("5. Quantum Impact Analysis", level=1)
    doc.add_paragraph(
        "Round Robin was executed with four quantum values. Smaller quantum values create more preemption points, while larger quantum values behave closer to FCFS for long CPU bursts. "
        "For this workload, increasing the quantum gradually reduces average waiting time because fewer processes are repeatedly moved to the back of the ready queue before completing useful CPU progress."
    )
    add_table(doc, ["Quantum", "Makespan", "Average waiting", "CPU utilization"], QUANTUM_ROWS, [1.3, 1.5, 1.8, 1.8])
    doc.add_picture(str(quantum_chart), width=Inches(6.45))
    add_caption(doc, "Figure. Average waiting time under different Round Robin quantum values.")

    doc.add_heading("6. I/O Parallelism", level=1)
    doc.add_heading("6.1 I/O Parallelism Architecture", level=2)
    doc.add_paragraph(
        "The simulator does not block the CPU while an I/O burst is running. In each tick, the engine records both CPU and I/O ownership, then decrements the remaining time of both active devices. "
        "When a CPU burst finishes, the process moves to the I/O queue if another I/O burst exists. When an I/O burst finishes, the process returns to the ready queue for its next CPU burst. "
        "This explains why the Gantt charts can show one process on the CPU row while a different process is simultaneously active on the I/O row."
    )
    doc.add_paragraph(
        "For each virtual transition t -> t+1, the engine performs four non-blocking actions: first it admits new arrivals and I/O completions into the ready set; second it chooses a CPU process if the CPU slot is empty or if STCF requires preemption; third it starts or continues one I/O process if the I/O slot is available; finally it decrements both active remaining-time counters in the same tick. "
        "Because the CPU slot and I/O slot are updated independently, an I/O burst never freezes CPU scheduling. A process waiting for I/O uses the I/O device, while another ready process can simultaneously consume CPU time."
    )
    doc.add_paragraph(
        "The dual-row Gantt chart is a direct visualization of this architecture. For example, a CPU row block for one process can overlap in time with an I/O row block for another process, proving that the simulation loop models device parallelism even though the implementation itself is a deterministic single-threaded loop."
    )


    doc.add_heading("7. GUI Functionality Evidence", level=1)
    doc.add_paragraph(
        "The following screenshots document the running Java Swing application and show the input controls, Round Robin quantum behavior, dual-row Gantt chart, and final metrics panel."
    )
    for path in screenshot_paths:
        doc.add_picture(str(path), width=Inches(6.45))
        add_caption(doc, path.stem.replace("_", " ").title())

    doc.add_heading("8. Conclusion", level=1)
    doc.add_paragraph(
        "The implementation satisfies the assignment requirements by combining a deterministic scheduling engine, interactive Java Swing controls, a dynamic dual-row Gantt chart, and metrics for finish time, turnaround time, waiting time, average waiting time, and CPU utilization. "
        "The comparison confirms that STCF can reduce average waiting time for short bursts, but it may delay long processes. Round Robin provides fairer sharing, and its behavior depends strongly on the selected quantum."
    )

    doc.add_page_break()
    doc.add_heading("Appendix A. Screenshot Checklist", level=1)
    checklist = [
        ("A1", "Main input configuration panel after entering P1-P4."),
        ("A2", "Round Robin selected with quantum input enabled and set to 3."),
        ("A3", "Completed dual-row Gantt chart with CPU row, I/O row, timeline, and legend."),
        ("A4", "Statistics panel after the simulation completes."),
        ("A5", "Optional: Pause/resume state while the timer is running."),
    ]
    add_table(doc, ["ID", "Screenshot to capture"], checklist, [1.0, 5.4])

    doc.save(DOCX)
    build_pdf(gantt_paths, quantum_chart, loop_diagram, screenshot_paths)
    print(DOCX)
    print(PDF)


def pdf_image(path, width=6.45 * inch):
    with Image.open(path) as img:
        ratio = img.height / img.width
    image = RLImage(str(path), width=width, height=width * ratio)
    image.hAlign = "CENTER"
    return image


def pdf_table(headers, rows, col_widths):
    data = [[Paragraph(f"<b>{h}</b>", PDF_STYLES["CellHeader"]) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(value), PDF_STYLES["Cell"]) for value in row])
    table = Table(data, colWidths=[w * inch for w in col_widths], hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F2F4F7")),
        ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#D7DCE3")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def pdf_callout(label, text):
    table = Table(
        [[Paragraph(f"<b>{label}:</b> {text}", PDF_STYLES["Body"])]],
        colWidths=[6.45 * inch],
        hAlign="LEFT",
    )
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#E8EEF5")),
        ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#B7C6D9")),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return table


def pdf_caption(text):
    return Paragraph(text, PDF_STYLES["Caption"])


def add_pdf_cover(story, logo_path):
    story.append(Spacer(1, 0.05 * inch))
    story.append(pdf_image(logo_path, width=3.25 * inch))
    story.append(Spacer(1, 0.16 * inch))

    for idx, line in enumerate(COVER_LINES):
        if idx in (3, 5):
            story.append(Spacer(1, 0.18 * inch))
        story.append(Paragraph(line, PDF_STYLES["Cover"]))

    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph("Submitted by:", PDF_STYLES["CoverSmall"]))
    for student in STUDENTS:
        story.append(Paragraph(student, PDF_STYLES["CoverSmall"]))

    story.append(Spacer(1, 0.20 * inch))
    story.append(Paragraph("Submitted to:", PDF_STYLES["CoverSmall"]))
    story.append(Paragraph("Instructor Kemal Çağrı Serdaroğlu", PDF_STYLES["CoverSmall"]))
    story.append(Paragraph("Date of Submission: June 7, 2026", PDF_STYLES["CoverSmall"]))
    story.append(PageBreak())


def blank_first_page(canvas, doc):
    return None


def page_furniture(canvas, doc):
    canvas.saveState()
    canvas.setFont(PDF_REGULAR, 8.5)
    canvas.setFillColor(colors.HexColor("#58606E"))
    canvas.drawString(inch, 10.45 * inch, "COE 302 - Assignment 3 | CPU Scheduling Simulator")
    canvas.drawRightString(7.5 * inch, 0.55 * inch, f"Sercan Ozkan - 220611005 | Page {doc.page}")
    canvas.restoreState()


register_pdf_fonts()
PDF_REGULAR = "ArialCustom" if "ArialCustom" in pdfmetrics.getRegisteredFontNames() else "Helvetica"
PDF_BOLD = "ArialCustom-Bold" if "ArialCustom-Bold" in pdfmetrics.getRegisteredFontNames() else "Helvetica-Bold"
PDF_ITALIC = "ArialCustom-Italic" if "ArialCustom-Italic" in pdfmetrics.getRegisteredFontNames() else "Helvetica-Oblique"

BASE_STYLES = getSampleStyleSheet()
PDF_STYLES = {
    "Title": ParagraphStyle("TitleCustom", parent=BASE_STYLES["Title"], fontName=PDF_BOLD, fontSize=22, leading=27, textColor=colors.HexColor("#192330"), alignment=0, spaceAfter=6),
    "Subtitle": ParagraphStyle("SubtitleCustom", parent=BASE_STYLES["Normal"], fontName=PDF_REGULAR, fontSize=13, leading=17, textColor=colors.HexColor("#58606E"), spaceAfter=14),
    "Kicker": ParagraphStyle("KickerCustom", parent=BASE_STYLES["Normal"], fontName=PDF_BOLD, fontSize=9.5, leading=12, textColor=colors.HexColor("#58606E"), spaceBefore=10, spaceAfter=2),
    "H1": ParagraphStyle("H1Custom", parent=BASE_STYLES["Heading1"], fontName=PDF_BOLD, fontSize=16, leading=20, textColor=colors.HexColor("#2E74B5"), spaceBefore=14, spaceAfter=7),
    "H2": ParagraphStyle("H2Custom", parent=BASE_STYLES["Heading2"], fontName=PDF_BOLD, fontSize=13, leading=16, textColor=colors.HexColor("#2E74B5"), spaceBefore=10, spaceAfter=5),
    "Body": ParagraphStyle("BodyCustom", parent=BASE_STYLES["BodyText"], fontName=PDF_REGULAR, fontSize=10.5, leading=13.5, textColor=colors.HexColor("#192330"), spaceAfter=7),
    "Cell": ParagraphStyle("CellCustom", parent=BASE_STYLES["BodyText"], fontName=PDF_REGULAR, fontSize=8.7, leading=11, textColor=colors.HexColor("#192330")),
    "CellHeader": ParagraphStyle("CellHeaderCustom", parent=BASE_STYLES["BodyText"], fontName=PDF_BOLD, fontSize=8.8, leading=11, textColor=colors.HexColor("#192330"), alignment=TA_CENTER),
    "Caption": ParagraphStyle("CaptionCustom", parent=BASE_STYLES["BodyText"], fontName=PDF_ITALIC, fontSize=8.6, leading=11, textColor=colors.HexColor("#58606E"), alignment=TA_CENTER, spaceBefore=2, spaceAfter=9),
    "Cover": ParagraphStyle("CoverCustom", parent=BASE_STYLES["Normal"], fontName=PDF_REGULAR, fontSize=10.8, leading=14, alignment=TA_CENTER, spaceAfter=13),
    "CoverSmall": ParagraphStyle("CoverSmallCustom", parent=BASE_STYLES["Normal"], fontName=PDF_REGULAR, fontSize=10.2, leading=13, alignment=TA_CENTER, spaceAfter=9),
}


def build_pdf(gantt_paths, quantum_chart, loop_diagram, screenshot_paths):
    logo_path = ASSETS / "istun_logo_generated.png"
    doc = SimpleDocTemplate(
        str(PDF),
        pagesize=letter,
        leftMargin=inch,
        rightMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
        title="CPU Scheduling Logic and Dual-Row Gantt Visualization",
        author="Sercan Ozkan",
    )
    story = []

    add_pdf_cover(story, logo_path)
    story.append(Paragraph("TECHNICAL REPORT", PDF_STYLES["Kicker"]))
    story.append(Paragraph("CPU Scheduling Logic and Dual-Row Gantt Visualization", PDF_STYLES["Title"]))
    story.append(Paragraph("COE 302 Operating Systems - Spring 2026 Assignment 3", PDF_STYLES["Subtitle"]))
    story.append(pdf_table(
        ["Field", "Value"],
        [
            ("Student", "Sercan Ozkan"),
            ("Student ID", "220611005"),
            ("Implementation", "Java Swing discrete-time simulator"),
            ("Algorithms", "FCFS, Round Robin, STCF"),
            ("Report status", "Actual Java Swing application screenshots included" if all(Path(path).exists() for path in screenshot_paths) and "app_screenshots" in str(screenshot_paths[0]) else "Application screenshot placeholders included for final replacement"),
        ],
        [1.4, 5.0],
    ))
    story.append(Spacer(1, 8))
    story.append(pdf_callout(
        "Visual evidence note",
        "The report contains generated Gantt charts from the simulator data and actual Java Swing application screenshots." if all(Path(path).exists() for path in screenshot_paths) and "app_screenshots" in str(screenshot_paths[0]) else "The report contains generated Gantt charts from the simulator data and four clearly marked screenshot placeholders. Replace those placeholders with screenshots from the Java application before exporting the final submission PDF if required."
    ))

    story.append(Paragraph("1. Assignment Overview", PDF_STYLES["H1"]))
    story.append(Paragraph(
        "This project implements a CPU scheduling simulator for a single CPU and a single I/O device. Each process follows a CPU-I/O-CPU style burst sequence and enters the ready queue at its arrival time. The simulator advances by a virtual system clock rather than by Java threads, so every state transition is deterministic and repeatable.",
        PDF_STYLES["Body"],
    ))
    story.append(pdf_image(loop_diagram))
    story.append(pdf_caption("Figure 1. Discrete-time simulation loop used by the implementation."))

    story.append(PageBreak())
    story.append(Paragraph("2. Process Model and Simulation Engine", PDF_STYLES["H1"]))
    story.append(Paragraph(
        "Each process record stores process ID, arrival time, ordered burst list, current burst index, remaining time, ready-queue entry time, accumulated waiting time, and finish time. The engine keeps separate structures for the ready queue and the I/O queue. The CPU and I/O device are represented by independent current-process slots, which allows them to advance during the same tick.",
        PDF_STYLES["Body"],
    ))
    story.append(pdf_table(["Process", "Arrival", "Burst sequence"], INPUT_ROWS, [1.0, 1.0, 4.4]))

    story.append(Paragraph("3. Preemption Logic", PDF_STYLES["H1"]))
    story.append(Paragraph("3.1 Round Robin", PDF_STYLES["H2"]))
    story.append(Paragraph(
        "Round Robin uses a quantum counter that is reset every time a process receives the CPU. During each tick, the current CPU burst remaining time and the quantum counter are decremented/advanced together. If the CPU burst completes before the quantum expires, the process either moves to the I/O queue or exits. If the quantum expires first, the process is interrupted, its remaining CPU burst is preserved, and the process is appended to the back of the ready queue.",
        PDF_STYLES["Body"],
    ))
    story.append(Paragraph(
        "In this discrete-time implementation, preemption is not a hardware interrupt. It is simulated by the scheduler loop at tick boundaries. After one CPU tick is executed, the engine checks whether rrQuantumSpent >= quantum. When the condition is true, the currently running process is removed from the CPU slot, its remaining current CPU burst is left unchanged, and the process is reinserted with enqueueReady(...), which is equivalent to ReadyQueue.add() at the back of the queue. The next tick then selects the next ready process, so the context switch is represented by a state transition in the virtual clock.",
        PDF_STYLES["Body"],
    ))
    story.append(Paragraph("3.2 STCF", PDF_STYLES["H2"]))
    story.append(Paragraph(
        "STCF is implemented as a strictly preemptive scheduler. At the start of each tick, newly arrived processes and processes returning from I/O are inserted into the ready set. The scheduler compares the shortest ready process against the currently running CPU process. If the ready process has a smaller remaining current CPU burst, the running process is immediately preempted and returned to the ready set.",
        PDF_STYLES["Body"],
    ))
    story.append(Paragraph(
        "The comparison is triggered whenever the ready set changes, including process arrivals and I/O completions. The scheduler examines the remaining CPU burst of the active process and the remaining CPU bursts of ready processes. If a ready process has a strictly smaller remaining time, the active process is pushed back into the ready set and the shorter process is placed into the CPU slot before the next tick is recorded. This models an operating-system interrupt with deterministic state changes rather than real concurrent Java threads.",
        PDF_STYLES["Body"],
    ))

    story.append(Paragraph("4. Algorithm Comparison", PDF_STYLES["H1"]))
    story.append(Paragraph(
        "The same input data was executed under FCFS, Round Robin with q=3, and STCF. The following Gantt charts use two rows: the top row shows CPU ownership and the second row shows I/O device ownership.",
        PDF_STYLES["Body"],
    ))
    for name, data in RESULTS.items():
        story.append(Paragraph(name, PDF_STYLES["H2"]))
        story.append(pdf_image(gantt_paths[name]))
        story.append(pdf_caption(f"Figure. Dual-row Gantt chart for {name}."))
        story.append(pdf_table(["PID", "Finish time", "Turnaround", "Waiting"], data["metrics"], [1.0, 1.6, 1.6, 1.5]))
        story.append(Spacer(1, 6))
        story.append(pdf_callout(
            "Summary",
            f"Average waiting time = {data['avg_wait']:.2f}; CPU utilization = {data['cpu_util']:.2f}%; makespan = {data['makespan']} time units."
        ))
        story.append(Spacer(1, 4))

    story.append(Paragraph("4.1 Comparative Metrics Discussion", PDF_STYLES["H2"]))
    story.append(pdf_table(["Algorithm", "Average waiting", "CPU utilization", "Makespan", "Interpretation"], ALGORITHM_SUMMARY_ROWS, [1.0, 0.95, 1.0, 0.7, 2.8]))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "STCF provides the best average waiting time in this workload because it prioritizes shorter remaining CPU bursts and therefore reduces queueing delay for short jobs. However, this advantage comes with a fairness trade-off: long CPU-bound processes can wait longer when shorter jobs keep arriving or returning from I/O, which is the classical starvation risk of shortest-job policies. Round Robin provides fairer sharing by limiting each CPU visit to a fixed quantum, but the q=3 run creates more preemption points and therefore a higher average waiting time than FCFS for this specific input. FCFS is easiest to reason about and reaches full CPU utilization here, but it does not react to shorter work arriving behind a longer burst.",
        PDF_STYLES["Body"],
    ))

    story.append(Paragraph("5. Quantum Impact Analysis", PDF_STYLES["H1"]))
    story.append(Paragraph(
        "Round Robin was executed with four quantum values. Smaller quantum values create more preemption points, while larger quantum values behave closer to FCFS for long CPU bursts. For this workload, increasing the quantum gradually reduces average waiting time because fewer processes are repeatedly moved to the back of the ready queue before completing useful CPU progress.",
        PDF_STYLES["Body"],
    ))
    story.append(pdf_table(["Quantum", "Makespan", "Average waiting", "CPU utilization"], QUANTUM_ROWS, [1.3, 1.5, 1.8, 1.8]))
    story.append(Spacer(1, 6))
    story.append(pdf_image(quantum_chart))
    story.append(pdf_caption("Figure. Average waiting time under different Round Robin quantum values."))

    story.append(Paragraph("6. I/O Parallelism", PDF_STYLES["H1"]))
    story.append(Paragraph("6.1 I/O Parallelism Architecture", PDF_STYLES["H2"]))
    story.append(Paragraph(
        "The simulator does not block the CPU while an I/O burst is running. In each tick, the engine records both CPU and I/O ownership, then decrements the remaining time of both active devices. When a CPU burst finishes, the process moves to the I/O queue if another I/O burst exists. When an I/O burst finishes, the process returns to the ready queue for its next CPU burst. This explains why the Gantt charts can show one process on the CPU row while a different process is simultaneously active on the I/O row.",
        PDF_STYLES["Body"],
    ))
    story.append(Paragraph(
        "For each virtual transition t -> t+1, the engine performs four non-blocking actions: first it admits new arrivals and I/O completions into the ready set; second it chooses a CPU process if the CPU slot is empty or if STCF requires preemption; third it starts or continues one I/O process if the I/O slot is available; finally it decrements both active remaining-time counters in the same tick. Because the CPU slot and I/O slot are updated independently, an I/O burst never freezes CPU scheduling. A process waiting for I/O uses the I/O device, while another ready process can simultaneously consume CPU time.",
        PDF_STYLES["Body"],
    ))
    story.append(Paragraph(
        "The dual-row Gantt chart is a direct visualization of this architecture. For example, a CPU row block for one process can overlap in time with an I/O row block for another process, proving that the simulation loop models device parallelism even though the implementation itself is a deterministic single-threaded loop.",
        PDF_STYLES["Body"],
    ))

    story.append(PageBreak())
    story.append(Paragraph("7. GUI Functionality Evidence", PDF_STYLES["H1"]))
    story.append(Paragraph(
        "The following screenshots document the running Java Swing application and show the input controls, Round Robin quantum behavior, dual-row Gantt chart, and final metrics panel.",
        PDF_STYLES["Body"],
    ))
    for path in screenshot_paths:
        story.append(pdf_image(path))
        story.append(pdf_caption(path.stem.replace("_", " ").title()))

    story.append(Paragraph("8. Conclusion", PDF_STYLES["H1"]))
    story.append(Paragraph(
        "The implementation satisfies the assignment requirements by combining a deterministic scheduling engine, interactive Java Swing controls, a dynamic dual-row Gantt chart, and metrics for finish time, turnaround time, waiting time, average waiting time, and CPU utilization. The comparison confirms that STCF can reduce average waiting time for short bursts, but it may delay long processes. Round Robin provides fairer sharing, and its behavior depends strongly on the selected quantum.",
        PDF_STYLES["Body"],
    ))
    story.append(Paragraph("Appendix A. Screenshot Checklist", PDF_STYLES["H1"]))
    story.append(pdf_table(
        ["ID", "Screenshot to capture"],
        [
            ("A1", "Main input configuration panel after entering P1-P4."),
            ("A2", "Round Robin selected with quantum input enabled and set to 3."),
            ("A3", "Completed dual-row Gantt chart with CPU row, I/O row, timeline, and legend."),
            ("A4", "Statistics panel after the simulation completes."),
            ("A5", "Optional: Pause/resume state while the timer is running."),
        ],
        [1.0, 5.4],
    ))

    doc.build(story, onFirstPage=blank_first_page, onLaterPages=page_furniture)


if __name__ == "__main__":
    build_docx()
