from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Iterable, List, Sequence

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


PROJECT_DIR = Path(__file__).resolve().parents[1]
SOURCE = PROJECT_DIR / "课程大作业实验报告.md"
OUTPUT = PROJECT_DIR / "output" / "pdf" / "Multi-Agent学术文献调研系统-课程大作业报告.pdf"
TEMP_DIR = PROJECT_DIR / "tmp" / "pdfs"

PAGE_WIDTH, PAGE_HEIGHT = A4
LEFT = 20 * mm
RIGHT = 20 * mm
TOP = 20 * mm
BOTTOM = 18 * mm
CONTENT_WIDTH = PAGE_WIDTH - LEFT - RIGHT

NAVY = colors.HexColor("#1F2A44")
BLUE = colors.HexColor("#315A8C")
LIGHT_BLUE = colors.HexColor("#EAF1F8")
RED = colors.HexColor("#E94B4B")
GREEN = colors.HexColor("#168447")
LIGHT_GREEN = colors.HexColor("#E7F4EC")
GRAY = colors.HexColor("#6C7380")
LIGHT_GRAY = colors.HexColor("#F4F6F8")
GRID = colors.HexColor("#C9D0D9")


def register_fonts() -> None:
    fonts = {
        "CJK": "/System/Library/Fonts/STHeiti Light.ttc",
        "CJK-Bold": "/System/Library/Fonts/STHeiti Medium.ttc",
    }
    for name, path in fonts.items():
        pdfmetrics.registerFont(TTFont(name, path, subfontIndex=0))


def inline_markup(text: str) -> str:
    text = html.escape(text.strip(), quote=False)
    text = re.sub(r"`([^`]+)`", r'<font color="#315A8C">\1</font>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r'<link href="\2" color="#315A8C">\1</link>', text)
    return text


def make_styles():
    base = getSampleStyleSheet()
    styles = {
        "body": ParagraphStyle(
            "BodyCN",
            parent=base["BodyText"],
            fontName="CJK",
            fontSize=10.2,
            leading=17,
            textColor=NAVY,
            alignment=TA_JUSTIFY,
            spaceAfter=5,
            wordWrap="CJK",
        ),
        "bullet": ParagraphStyle(
            "BulletCN",
            parent=base["BodyText"],
            fontName="CJK",
            fontSize=9.8,
            leading=15.5,
            textColor=NAVY,
            leftIndent=14,
            firstLineIndent=-10,
            spaceAfter=3,
            wordWrap="CJK",
        ),
        "h1": ParagraphStyle(
            "H1CN",
            parent=base["Heading1"],
            fontName="CJK-Bold",
            fontSize=18,
            leading=24,
            textColor=NAVY,
            spaceBefore=4,
            spaceAfter=11,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "H2CN",
            parent=base["Heading2"],
            fontName="CJK-Bold",
            fontSize=14,
            leading=20,
            textColor=BLUE,
            spaceBefore=10,
            spaceAfter=7,
            keepWithNext=True,
        ),
        "caption": ParagraphStyle(
            "CaptionCN",
            parent=base["BodyText"],
            fontName="CJK",
            fontSize=8.5,
            leading=12,
            textColor=GRAY,
            alignment=TA_CENTER,
            spaceBefore=5,
            spaceAfter=10,
        ),
        "table": ParagraphStyle(
            "TableCN",
            parent=base["BodyText"],
            fontName="CJK",
            fontSize=7.2,
            leading=10.5,
            textColor=NAVY,
            wordWrap="CJK",
        ),
        "table_header": ParagraphStyle(
            "TableHeaderCN",
            parent=base["BodyText"],
            fontName="CJK-Bold",
            fontSize=7.6,
            leading=11,
            textColor=colors.white,
            alignment=TA_CENTER,
            wordWrap="CJK",
        ),
        "toc": ParagraphStyle(
            "TOCCN",
            parent=base["BodyText"],
            fontName="CJK",
            fontSize=12,
            leading=22,
            textColor=NAVY,
            leftIndent=8 * mm,
        ),
    }
    return styles


def architecture_diagram() -> Drawing:
    width, height = CONTENT_WIDTH, 118 * mm
    d = Drawing(width, height)

    def box(x, y, w, h, title, subtitle, fill):
        d.add(Rect(x, y, w, h, 7, 7, fillColor=fill, strokeColor=BLUE, strokeWidth=0.8))
        d.add(String(x + w / 2, y + h - 13, title, fontName="CJK-Bold", fontSize=8.5, fillColor=NAVY, textAnchor="middle"))
        d.add(String(x + w / 2, y + 10, subtitle, fontName="CJK", fontSize=6.7, fillColor=GRAY, textAnchor="middle"))

    def arrow(x1, y1, x2, y2):
        d.add(Line(x1, y1, x2, y2, strokeColor=BLUE, strokeWidth=1.2))
        angle = 4
        if abs(x2 - x1) >= abs(y2 - y1):
            sign = 1 if x2 >= x1 else -1
            d.add(Polygon([x2, y2, x2 - sign * 6, y2 + angle, x2 - sign * 6, y2 - angle], fillColor=BLUE, strokeColor=BLUE))
        else:
            sign = 1 if y2 >= y1 else -1
            d.add(Polygon([x2, y2, x2 - angle, y2 - sign * 6, x2 + angle, y2 - sign * 6], fillColor=BLUE, strokeColor=BLUE))

    margin = 8
    gap = 10
    bw = (width - 2 * margin - 3 * gap) / 4
    bh = 32
    row1 = height - 52
    row2 = 34
    x = [margin + i * (bw + gap) for i in range(4)]

    box(x[0], row1, bw, bh, "用户输入", "Streamlit / CLI", LIGHT_BLUE)
    box(x[1], row1, bw, bh, "Orchestrator", "状态与任务编排", LIGHT_BLUE)
    box(x[2], row1, bw, bh, "Planner Agent", "DeepSeek API", LIGHT_GREEN)
    box(x[3], row1, bw, bh, "Search Agent", "并发工具调度", LIGHT_GREEN)
    for i in range(3):
        arrow(x[i] + bw, row1 + bh / 2, x[i + 1], row1 + bh / 2)

    tool_y = row1 - 34
    d.add(Rect(x[3], tool_y, bw, 22, 5, 5, fillColor=LIGHT_GRAY, strokeColor=GRID, strokeWidth=0.6))
    d.add(String(x[3] + bw / 2, tool_y + 12, "arXiv · OpenAlex · Tavily", fontName="CJK", fontSize=6.5, fillColor=NAVY, textAnchor="middle"))
    arrow(x[3] + bw / 2, row1, x[3] + bw / 2, tool_y + 22)

    box(x[0], row2, bw, bh, "RAG 知识库", "BGE-M3 + ChromaDB", LIGHT_BLUE)
    box(x[1], row2, bw, bh, "Analysis Agent", "LoRA Qwen2.5-1.5B", LIGHT_GREEN)
    box(x[2], row2, bw, bh, "Writer Agent", "DeepSeek API", LIGHT_GREEN)
    box(x[3], row2, bw, bh, "报告输出", "预览 · 下载 · 审计", colors.HexColor("#FDEDED"))
    for i in range(3):
        arrow(x[i] + bw, row2 + bh / 2, x[i + 1], row2 + bh / 2)
    arrow(x[3] + bw / 2, tool_y, x[1] + bw / 2, row2 + bh)
    arrow(x[1] + bw / 2, row1, x[0] + bw / 2, row2 + bh)

    d.add(String(width / 2, height - 12, "Multi-Agent 学术文献调研系统数据流", fontName="CJK-Bold", fontSize=12, fillColor=NAVY, textAnchor="middle"))
    return d


def table_widths(column_count: int, header: Sequence[str]) -> List[float]:
    joined = " ".join(header)
    if column_count == 5 and "编号" in joined:
        return [21, 43, 118, CONTENT_WIDTH - 21 - 43 - 118 - 35, 35]
    if column_count == 3:
        return [95, 115, CONTENT_WIDTH - 210]
    if column_count == 4:
        return [70, 100, 135, CONTENT_WIDTH - 305]
    if column_count == 2:
        return [CONTENT_WIDTH * 0.32, CONTENT_WIDTH * 0.68]
    return [CONTENT_WIDTH / column_count] * column_count


def build_table(rows: Sequence[Sequence[str]], styles) -> Table:
    header = rows[0]
    data = []
    for row_idx, row in enumerate(rows):
        style = styles["table_header"] if row_idx == 0 else styles["table"]
        data.append([Paragraph(inline_markup(cell), style) for cell in row])
    table = Table(data, colWidths=table_widths(len(header), header), repeatRows=1, hAlign="LEFT")
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.45, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    for row_idx in range(1, len(data)):
        if row_idx % 2 == 0:
            commands.append(("BACKGROUND", (0, row_idx), (-1, row_idx), LIGHT_GRAY))
    table.setStyle(TableStyle(commands))
    return table


def markdown_rows(lines: Sequence[str]) -> List[List[str]]:
    rows = []
    for line in lines:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        rows.append(cells)
    return rows


def image_flowable(path: Path, caption: str, styles):
    image = Image(str(path))
    max_width = CONTENT_WIDTH - 8 * mm
    max_height = 108 * mm
    scale = min(max_width / image.imageWidth, max_height / image.imageHeight, 1.0)
    image.drawWidth = image.imageWidth * scale
    image.drawHeight = image.imageHeight * scale
    image.hAlign = "CENTER"
    return KeepTogether([image, Paragraph(inline_markup(caption), styles["caption"])])


def content_story(markdown: str, styles) -> List[object]:
    lines = markdown.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("## 一、"))
    lines = lines[start:]
    story: List[object] = []
    paragraph_buffer: List[str] = []
    pending_image: Path | None = None
    in_mermaid = False
    major_seen = False

    def flush_paragraph() -> None:
        if paragraph_buffer:
            text = "".join(part.strip() for part in paragraph_buffer)
            story.append(Paragraph(inline_markup(text), styles["body"]))
            paragraph_buffer.clear()

    index = 0
    while index < len(lines):
        line = lines[index].rstrip()
        stripped = line.strip()
        if stripped.startswith("```mermaid"):
            flush_paragraph()
            in_mermaid = True
            index += 1
            continue
        if in_mermaid:
            if stripped == "```":
                in_mermaid = False
                story.extend([architecture_diagram(), Spacer(1, 4 * mm)])
            index += 1
            continue
        if not stripped:
            flush_paragraph()
            index += 1
            continue
        if stripped.startswith("## "):
            flush_paragraph()
            if major_seen:
                story.append(PageBreak())
            major_seen = True
            story.append(Paragraph(inline_markup(stripped[3:]), styles["h1"]))
            index += 1
            continue
        if stripped.startswith("### "):
            flush_paragraph()
            story.append(Paragraph(inline_markup(stripped[4:]), styles["h2"]))
            index += 1
            continue
        if stripped.startswith("| "):
            flush_paragraph()
            block = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                block.append(lines[index])
                index += 1
            rows = markdown_rows(block)
            story.extend([build_table(rows, styles), Spacer(1, 5 * mm)])
            continue
        image_match = re.fullmatch(r"!\[([^]]*)\]\(([^)]+)\)", stripped)
        if image_match:
            flush_paragraph()
            pending_image = PROJECT_DIR / image_match.group(2)
            index += 1
            continue
        if pending_image is not None and stripped.startswith("*图"):
            story.append(image_flowable(pending_image, stripped.strip("*"), styles))
            pending_image = None
            index += 1
            continue
        if stripped.startswith("- "):
            flush_paragraph()
            story.append(Paragraph("• " + inline_markup(stripped[2:]), styles["bullet"]))
            index += 1
            continue
        paragraph_buffer.append(stripped)
        index += 1
    flush_paragraph()
    return story


class CourseReportDocTemplate(BaseDocTemplate):
    def __init__(self, filename: str):
        super().__init__(
            filename,
            pagesize=A4,
            leftMargin=LEFT,
            rightMargin=RIGHT,
            topMargin=TOP,
            bottomMargin=BOTTOM,
            title="Multi-Agent 学术文献调研系统 - 课程大作业报告",
            author="课程项目",
            subject="大模型微调与优化课程大作业",
            pageCompression=1,
        )
        frame = Frame(LEFT, BOTTOM, CONTENT_WIDTH, PAGE_HEIGHT - TOP - BOTTOM, id="normal")
        self.addPageTemplates(
            [
                PageTemplate(id="report", frames=[frame], onPage=self.draw_header_footer),
            ]
        )

    def draw_header_footer(self, canvas, doc) -> None:
        canvas.saveState()
        if doc.page > 1:
            canvas.setStrokeColor(GRID)
            canvas.setLineWidth(0.5)
            canvas.line(LEFT, PAGE_HEIGHT - 13 * mm, PAGE_WIDTH - RIGHT, PAGE_HEIGHT - 13 * mm)
            canvas.setFont("CJK", 7.5)
            canvas.setFillColor(GRAY)
            canvas.drawString(LEFT, PAGE_HEIGHT - 10 * mm, "Multi-Agent 学术文献调研系统")
            canvas.drawRightString(PAGE_WIDTH - RIGHT, PAGE_HEIGHT - 10 * mm, "大模型微调与优化课程大作业")
        canvas.setStrokeColor(GRID)
        canvas.line(LEFT, 12 * mm, PAGE_WIDTH - RIGHT, 12 * mm)
        canvas.setFont("CJK", 8)
        canvas.setFillColor(GRAY)
        canvas.drawCentredString(PAGE_WIDTH / 2, 7.5 * mm, "第 {} 页".format(doc.page))
        canvas.restoreState()


def title_page(styles) -> List[object]:
    title = ParagraphStyle(
        "CoverTitle",
        fontName="CJK-Bold",
        fontSize=28,
        leading=40,
        textColor=NAVY,
        alignment=TA_CENTER,
    )
    subtitle = ParagraphStyle(
        "CoverSubtitle",
        fontName="CJK",
        fontSize=16,
        leading=24,
        textColor=BLUE,
        alignment=TA_CENTER,
    )
    meta_label = ParagraphStyle(
        "CoverMeta",
        fontName="CJK",
        fontSize=12,
        leading=25,
        textColor=NAVY,
        alignment=TA_LEFT,
    )
    tech = Table(
        [[Paragraph("Agent 工具调用", styles["table_header"]), Paragraph("RAG 增强", styles["table_header"]), Paragraph("LoRA 微调", styles["table_header"]), Paragraph("双模型架构", styles["table_header"])]],
        colWidths=[CONTENT_WIDTH / 4] * 4,
    )
    tech.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), BLUE), ("BOX", (0, 0), (-1, -1), 0.7, BLUE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    meta = Table(
        [
            [Paragraph("技术方向", meta_label), Paragraph("方向B · Agent工具调用", meta_label)],
            [Paragraph("项目形式", meta_label), Paragraph("个人独立项目", meta_label)],
            [Paragraph("学生姓名", meta_label), Paragraph("________________________", meta_label)],
            [Paragraph("学　　号", meta_label), Paragraph("________________________", meta_label)],
            [Paragraph("GitHub 地址", meta_label), Paragraph("________________________", meta_label)],
            [Paragraph("提交日期", meta_label), Paragraph("2026年6月23日", meta_label)],
        ],
        colWidths=[34 * mm, CONTENT_WIDTH - 34 * mm],
    )
    meta.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -2), 0.45, GRID), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return [
        Spacer(1, 28 * mm),
        Paragraph("Multi-Agent<br/>学术文献调研系统", title),
        Spacer(1, 10 * mm),
        Paragraph("大模型微调与优化课程大作业报告", subtitle),
        Paragraph("模式一：团队答辩（个人项目）", subtitle),
        Spacer(1, 20 * mm),
        tech,
        Spacer(1, 22 * mm),
        meta,
        Spacer(1, 18 * mm),
        Paragraph("规划 · 检索 · 分析 · 写作 · 审计", ParagraphStyle("Tagline", fontName="CJK", fontSize=10, textColor=GRAY, alignment=TA_CENTER)),
        PageBreak(),
    ]


def toc_page(styles) -> List[object]:
    items = [
        "一、项目背景与选题动机",
        "二、系统架构设计",
        "三、技术实现说明",
        "四、测试与评估",
        "五、遇到的问题与解决方法",
        "六、分工说明表",
    ]
    story: List[object] = [Paragraph("目录", styles["h1"]), Spacer(1, 7 * mm)]
    for idx, item in enumerate(items, 1):
        story.append(Paragraph("{:02d}　{}".format(idx, item), styles["toc"]))
        story.append(Spacer(1, 2 * mm))
    story.extend(
        [
            Spacer(1, 12 * mm),
            Table(
                [[Paragraph("报告证据", styles["table_header"]), Paragraph("228 条训练数据 · 29 项自动化测试 · 7 张项目截图", styles["table_header"])]],
                colWidths=[35 * mm, CONTENT_WIDTH - 35 * mm],
                style=TableStyle([("BACKGROUND", (0, 0), (-1, -1), BLUE), ("BOX", (0, 0), (-1, -1), 0.7, BLUE), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]),
            ),
            PageBreak(),
        ]
    )
    return story


def build() -> Path:
    register_fonts()
    styles = make_styles()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    markdown = SOURCE.read_text(encoding="utf-8")
    story = title_page(styles) + toc_page(styles) + content_story(markdown, styles)
    doc = CourseReportDocTemplate(str(OUTPUT))
    doc.build(story)
    return OUTPUT


if __name__ == "__main__":
    print(build())
