from __future__ import annotations

import re
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
)


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "PROJECT_REPORT.md"
OUTPUT = ROOT / "output" / "pdf" / "agentic_rag_project_report.pdf"


def inline_markup(text: str) -> str:
    text = escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r'<font name="Courier">\1</font>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    return text


def build_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle", parent=styles["Title"], fontName="Helvetica-Bold",
        fontSize=25, leading=31, alignment=TA_CENTER, textColor=colors.HexColor("#102A43"),
        spaceAfter=10,
    ))
    styles.add(ParagraphStyle(
        name="Subtitle", parent=styles["Normal"], fontName="Helvetica",
        fontSize=12, leading=17, alignment=TA_CENTER, textColor=colors.HexColor("#486581"),
        spaceAfter=22,
    ))
    styles.add(ParagraphStyle(
        name="Section", parent=styles["Heading1"], fontName="Helvetica-Bold",
        fontSize=16, leading=21, textColor=colors.HexColor("#0B5CAD"),
        spaceBefore=14, spaceAfter=7,
    ))
    styles.add(ParagraphStyle(
        name="Subsection", parent=styles["Heading2"], fontName="Helvetica-Bold",
        fontSize=12.5, leading=17, textColor=colors.HexColor("#1F4E79"),
        spaceBefore=10, spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="BodyReport", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=9.5, leading=14, textColor=colors.HexColor("#243B53"),
        spaceAfter=7,
    ))
    styles.add(ParagraphStyle(
        name="BulletReport", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=9.3, leading=13.5, leftIndent=14, firstLineIndent=0,
        textColor=colors.HexColor("#243B53"), spaceAfter=3,
    ))
    styles.add(ParagraphStyle(
        name="CodeLabel", parent=styles["Normal"], fontName="Courier",
        fontSize=7.7, leading=10.5, leftIndent=9, rightIndent=9,
        textColor=colors.HexColor("#102A43"), backColor=colors.HexColor("#F0F4F8"),
        borderPadding=8, spaceBefore=4, spaceAfter=8,
    ))
    return styles


def footer(canvas, document):
    canvas.saveState()
    width, _ = A4
    canvas.setStrokeColor(colors.HexColor("#D9E2EC"))
    canvas.line(18 * mm, 13 * mm, width - 18 * mm, 13 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(colors.HexColor("#627D98"))
    canvas.drawString(18 * mm, 8 * mm, "Solo Agentic RAG System")
    canvas.drawRightString(width - 18 * mm, 8 * mm, f"Page {document.page}")
    canvas.restoreState()


def make_story(styles):
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    story = [
        Spacer(1, 24 * mm),
        Paragraph("Solo Agentic RAG System", styles["ReportTitle"]),
        Paragraph("A classmate-friendly explanation of the project", styles["Subtitle"]),
        HRFlowable(width="70%", thickness=2, color=colors.HexColor("#2F80ED"), hAlign="CENTER"),
        Spacer(1, 12 * mm),
        Paragraph("This report explains how the application ingests documents, retrieves evidence, coordinates nine AI agents, generates cited answers, and evaluates agentic RAG against simpler baselines.", styles["BodyReport"]),
        PageBreak(),
    ]
    in_code = False
    code_lines: list[str] = []
    bullets: list[str] = []

    def flush_bullets():
        nonlocal bullets
        if bullets:
            story.append(ListFlowable([ListItem(Paragraph(inline_markup(item), styles["BulletReport"])) for item in bullets], bulletType="bullet", start="circle", leftIndent=15))
            story.append(Spacer(1, 3))
            bullets = []

    def flush_code():
        nonlocal code_lines
        if code_lines:
            story.append(Preformatted("\n".join(code_lines), styles["CodeLabel"], maxLineLength=100))
            code_lines = []

    for raw in lines:
        line = raw.rstrip()
        if line.strip().startswith("```"):
            flush_bullets()
            if in_code:
                flush_code()
            in_code = not in_code
            continue
        if in_code:
            code_lines.append(line)
            continue
        if not line.strip():
            flush_bullets()
            story.append(Spacer(1, 2))
            continue
        if line.startswith("- "):
            bullets.append(line[2:])
            continue
        flush_bullets()
        if line.startswith("# "):
            text = line[2:]
            if text == "Solo Agentic RAG System":
                continue
            story.append(Paragraph(inline_markup(text), styles["Section"]))
        elif line.startswith("## "):
            story.append(Paragraph(inline_markup(line[3:]), styles["Section"]))
        elif line.startswith("### "):
            story.append(Paragraph(inline_markup(line[4:]), styles["Subsection"]))
        elif line.startswith("> "):
            story.append(Paragraph(f'<i>{inline_markup(line[2:])}</i>', styles["BodyReport"]))
        else:
            story.append(Paragraph(inline_markup(line), styles["BodyReport"]))
    flush_bullets()
    flush_code()
    return story


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    styles = build_styles()
    doc = SimpleDocTemplate(
        str(OUTPUT), pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm,
        topMargin=17 * mm, bottomMargin=18 * mm, title="Solo Agentic RAG System",
        author="KBAI Project Team",
    )
    doc.build(make_story(styles), onFirstPage=footer, onLaterPages=footer)
    print(OUTPUT)


if __name__ == "__main__":
    main()
