#!/usr/bin/env python3
"""Generate a 16:9 PDF slide deck for the hackathon presentation.

WeasyPrint gives the nicest CSS rendering when its native dependencies are
available. On Windows machines without GTK/Pango DLLs, the script falls back to
ReportLab so the PDF can still be generated locally.
"""

from pathlib import Path
import argparse
import os
import re
from xml.sax.saxutils import escape

import markdown


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "PRESENTATION_HACKATHON_RAG_FLOU.md"
OUTPUT = ROOT / "PRESENTATION_HACKATHON_RAG_FLOU.pdf"


def split_slides(markdown_text: str) -> list[str]:
    """Split Markdown on horizontal-rule slide separators."""
    return [
        slide.strip()
        for slide in re.split(r"(?m)^\s*---\s*$", markdown_text)
        if slide.strip()
    ]


def render_markdown(slide_text: str) -> str:
    return markdown.markdown(
        slide_text,
        extensions=["tables", "fenced_code", "sane_lists"],
        output_format="html5",
    )


def build_html(slides: list[str]) -> str:
    sections = []
    for index, slide in enumerate(slides, start=1):
        content = render_markdown(slide)
        classes = "slide title-slide" if index == 1 else "slide"
        sections.append(
            f'<section class="{classes}">'
            f'<div class="slide-content">{content}</div>'
            f'<div class="slide-number">{index:02d}</div>'
            f"</section>"
        )

    body = "\n".join(sections)
    return f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Fuzzy RAG - IBM Bob Hackathon</title>
  <style>
    @page {{
      size: 13.333in 7.5in;
      margin: 0;
    }}

    :root {{
      --ink: #17212b;
      --muted: #566472;
      --paper: #f8fafc;
      --panel: #ffffff;
      --blue: #2563eb;
      --teal: #0f766e;
      --amber: #b45309;
      --line: #d9e2ec;
    }}

    * {{
      box-sizing: border-box;
    }}

    html, body {{
      margin: 0;
      padding: 0;
      color: var(--ink);
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 22px;
      line-height: 1.35;
      background: var(--paper);
    }}

    .slide {{
      position: relative;
      width: 13.333in;
      height: 7.5in;
      break-after: page;
      padding: 0.58in 0.72in;
      display: flex;
      align-items: center;
      background:
        linear-gradient(90deg, rgba(37, 99, 235, 0.08), transparent 34%),
        linear-gradient(180deg, #ffffff 0%, #f6f8fb 100%);
      overflow: hidden;
    }}

    .slide::before {{
      content: "";
      position: absolute;
      left: 0;
      top: 0;
      width: 0.14in;
      height: 100%;
      background: linear-gradient(180deg, var(--blue), var(--teal), var(--amber));
    }}

    .slide-content {{
      width: 100%;
      max-height: 100%;
    }}

    .title-slide {{
      background:
        linear-gradient(135deg, rgba(15, 118, 110, 0.14), transparent 44%),
        linear-gradient(180deg, #ffffff 0%, #eef5ff 100%);
    }}

    .slide-number {{
      position: absolute;
      right: 0.45in;
      bottom: 0.32in;
      color: #8795a3;
      font-size: 14px;
      letter-spacing: 0.04em;
    }}

    h1 {{
      margin: 0 0 0.24in;
      color: #0f2537;
      font-size: 48px;
      line-height: 1.05;
      letter-spacing: 0;
    }}

    h2 {{
      margin: 0 0 0.22in;
      color: var(--teal);
      font-size: 28px;
      font-weight: 650;
      letter-spacing: 0;
    }}

    p {{
      margin: 0 0 0.16in;
    }}

    strong {{
      color: #0f2537;
    }}

    ul, ol {{
      margin: 0.06in 0 0.08in;
      padding-left: 0.28in;
    }}

    li {{
      margin: 0.055in 0;
    }}

    code {{
      color: #11314a;
      background: #e8f0f8;
      border: 1px solid #d5e2ef;
      border-radius: 5px;
      padding: 0.02in 0.05in;
      font-family: Consolas, "Courier New", monospace;
      font-size: 0.82em;
    }}

    pre {{
      margin: 0.18in 0;
      padding: 0.22in 0.28in;
      border-left: 5px solid var(--teal);
      border-radius: 8px;
      color: #102334;
      background: #edf4f8;
      font-size: 20px;
      line-height: 1.32;
      white-space: pre-wrap;
    }}

    pre code {{
      border: 0;
      padding: 0;
      background: transparent;
      font-size: inherit;
    }}

    table {{
      width: 100%;
      margin: 0.14in 0 0.08in;
      border-collapse: collapse;
      font-size: 18px;
      background: var(--panel);
      box-shadow: 0 0 0 1px var(--line);
    }}

    th, td {{
      border: 1px solid var(--line);
      padding: 0.105in 0.12in;
      vertical-align: top;
    }}

    th {{
      color: #ffffff;
      background: #1f5fbf;
      font-weight: 650;
    }}

    tr:nth-child(even) td {{
      background: #f3f7fb;
    }}

    .title-slide h1 {{
      max-width: 9.8in;
      font-size: 62px;
      margin-bottom: 0.2in;
    }}

    .title-slide h2 {{
      max-width: 9.4in;
      color: var(--blue);
      font-size: 31px;
      margin-bottom: 0.42in;
    }}

    .title-slide p {{
      max-width: 9.6in;
      color: var(--muted);
      font-size: 24px;
    }}

    .title-slide strong {{
      color: var(--teal);
    }}

    blockquote {{
      margin: 0.18in 0;
      padding: 0.14in 0.2in;
      border-left: 5px solid var(--amber);
      background: #fff7ed;
      color: #4a341e;
    }}
  </style>
</head>
<body>
{body}
</body>
</html>
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a 16:9 PDF slide deck.")
    parser.add_argument(
        "source",
        nargs="?",
        default=str(SOURCE),
        help="Markdown slide source. Defaults to the French deck.",
    )
    parser.add_argument(
        "output",
        nargs="?",
        default=None,
        help="Output PDF path. Defaults to the source filename with .pdf.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    source = Path(args.source)
    if not source.is_absolute():
        source = ROOT / source

    output = Path(args.output) if args.output else source.with_suffix(".pdf")
    if not output.is_absolute():
        output = ROOT / output

    if not source.exists():
        raise FileNotFoundError(f"Source not found: {source}")

    markdown_text = source.read_text(encoding="utf-8")
    slides = split_slides(markdown_text)
    if os.environ.get("USE_WEASYPRINT") == "1":
        html = build_html(slides)
        try:
            from weasyprint import HTML

            HTML(string=html, base_url=str(source.parent)).write_pdf(output)
        except Exception as exc:
            print(f"WeasyPrint unavailable ({exc.__class__.__name__}: {exc})")
            print("Falling back to ReportLab rendering.")
            build_pdf_with_reportlab(slides, output)
    else:
        build_pdf_with_reportlab(slides, output)
    print(f"Generated {output.name} with {len(slides)} slides")


def inline_markdown_to_reportlab(text: str) -> str:
    """Convert the small inline Markdown subset used in the deck."""
    text = escape(text)
    text = re.sub(r"`([^`]+)`", r'<font name="Courier">\1</font>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    return text


def flush_paragraph(buffer: list[str], flowables: list, style) -> None:
    if not buffer:
        return
    from reportlab.platypus import Paragraph, Spacer

    text = " ".join(item.strip() for item in buffer if item.strip())
    if text:
        flowables.append(Paragraph(inline_markdown_to_reportlab(text), style))
        flowables.append(Spacer(1, 8))
    buffer.clear()


def parse_table(lines: list[str]) -> tuple[list[list[str]], list[int]]:
    table_rows: list[list[str]] = []
    consumed: list[int] = []
    for idx, line in enumerate(lines):
        if not line.strip().startswith("|"):
            break
        consumed.append(idx)
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        table_rows.append([inline_markdown_to_reportlab(cell) for cell in cells])
    return table_rows, consumed


def slide_to_flowables(slide: str, styles) -> list:
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.platypus import Paragraph, Preformatted, Spacer, Table, TableStyle

    flowables = []
    paragraph_buffer: list[str] = []
    lines = slide.splitlines()
    index = 0

    while index < len(lines):
        line = lines[index]
        stripped = line.strip()

        if not stripped:
            flush_paragraph(paragraph_buffer, flowables, styles["Body"])
            index += 1
            continue

        if stripped.startswith("```"):
            flush_paragraph(paragraph_buffer, flowables, styles["Body"])
            code_lines = []
            index += 1
            while index < len(lines) and not lines[index].strip().startswith("```"):
                code_lines.append(lines[index])
                index += 1
            flowables.append(Preformatted("\n".join(code_lines), styles["Code"]))
            flowables.append(Spacer(1, 10))
            index += 1
            continue

        if stripped.startswith("|"):
            flush_paragraph(paragraph_buffer, flowables, styles["Body"])
            rows, consumed = parse_table(lines[index:])
            if rows:
                table_data = [
                    [
                        Paragraph(cell, styles["TableHeader" if row_index == 0 else "TableCell"])
                        for cell in row
                    ]
                    for row_index, row in enumerate(rows)
                ]
                available_width = 11.893 * inch
                col_widths = [available_width / len(table_data[0])] * len(table_data[0])
                table = Table(table_data, colWidths=col_widths, repeatRows=1, hAlign="LEFT")
                table.setStyle(
                    TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F5FBF")),
                            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                            ("FONTSIZE", (0, 0), (-1, -1), 11),
                            ("LEADING", (0, 0), (-1, -1), 14),
                            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D9E2EC")),
                            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#FFFFFF")),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"),
                            ("LEFTPADDING", (0, 0), (-1, -1), 8),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                            ("TOPPADDING", (0, 0), (-1, -1), 6),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                        ]
                    )
                )
                flowables.append(table)
                flowables.append(Spacer(1, 10))
            index += max(1, len(consumed))
            continue

        if stripped.startswith("# "):
            flush_paragraph(paragraph_buffer, flowables, styles["Body"])
            flowables.append(Paragraph(inline_markdown_to_reportlab(stripped[2:]), styles["Title"]))
            flowables.append(Spacer(1, 8))
            index += 1
            continue

        if stripped.startswith("## "):
            flush_paragraph(paragraph_buffer, flowables, styles["Body"])
            flowables.append(Paragraph(inline_markdown_to_reportlab(stripped[3:]), styles["Subtitle"]))
            flowables.append(Spacer(1, 16))
            index += 1
            continue

        bullet_match = re.match(r"^-\s+(.*)$", stripped)
        ordered_match = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if bullet_match:
            flush_paragraph(paragraph_buffer, flowables, styles["Body"])
            flowables.append(
                Paragraph(
                    inline_markdown_to_reportlab(bullet_match.group(1)),
                    styles["Bullet"],
                    bulletText="-",
                )
            )
            index += 1
            continue
        if ordered_match:
            flush_paragraph(paragraph_buffer, flowables, styles["Body"])
            flowables.append(
                Paragraph(
                    inline_markdown_to_reportlab(ordered_match.group(2)),
                    styles["Bullet"],
                    bulletText=f"{ordered_match.group(1)}.",
                )
            )
            index += 1
            continue

        paragraph_buffer.append(stripped)
        index += 1

    flush_paragraph(paragraph_buffer, flowables, styles["Body"])
    return flowables


def build_pdf_with_reportlab(slides: list[str], output: Path) -> None:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import landscape
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.platypus import BaseDocTemplate, Frame, PageBreak, PageTemplate, Spacer

    page_size = landscape((7.5 * inch, 13.333 * inch))
    doc = BaseDocTemplate(
        str(output),
        pagesize=page_size,
        leftMargin=0.72 * inch,
        rightMargin=0.72 * inch,
        topMargin=0.58 * inch,
        bottomMargin=0.56 * inch,
    )

    frame = Frame(
        doc.leftMargin,
        doc.bottomMargin,
        doc.width,
        doc.height,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
    )

    def draw_background(canvas, document):
        width, height = page_size
        canvas.saveState()
        canvas.setFillColor(colors.HexColor("#F8FAFC"))
        canvas.rect(0, 0, width, height, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor("#2563EB"))
        canvas.rect(0, 0, 0.14 * inch, height, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor("#0F766E"))
        canvas.rect(0, 0, 0.14 * inch, height * 0.58, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor("#B45309"))
        canvas.rect(0, 0, 0.14 * inch, height * 0.2, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor("#8795A3"))
        canvas.setFont("Helvetica", 9)
        canvas.drawRightString(width - 0.45 * inch, 0.32 * inch, f"{document.page:02d}")
        canvas.restoreState()

    doc.addPageTemplates([PageTemplate(id="deck", frames=[frame], onPage=draw_background)])

    base = getSampleStyleSheet()
    styles = {
        "Title": ParagraphStyle(
            "SlideTitle",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=34,
            leading=38,
            textColor=colors.HexColor("#0F2537"),
            spaceAfter=5,
            alignment=TA_LEFT,
        ),
        "Subtitle": ParagraphStyle(
            "SlideSubtitle",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=21,
            leading=25,
            textColor=colors.HexColor("#0F766E"),
            spaceAfter=8,
        ),
        "Body": ParagraphStyle(
            "SlideBody",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=17,
            leading=22,
            textColor=colors.HexColor("#17212B"),
            spaceAfter=6,
        ),
        "Bullet": ParagraphStyle(
            "SlideBullet",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=16,
            leading=21,
            leftIndent=24,
            bulletIndent=6,
            textColor=colors.HexColor("#17212B"),
            spaceAfter=5,
        ),
        "Code": ParagraphStyle(
            "SlideCode",
            parent=base["Code"],
            fontName="Courier",
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#102334"),
            backColor=colors.HexColor("#EDF4F8"),
            borderColor=colors.HexColor("#0F766E"),
            borderWidth=0.75,
            borderPadding=8,
            spaceAfter=8,
        ),
        "TableHeader": ParagraphStyle(
            "TableHeader",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=colors.white,
        ),
        "TableCell": ParagraphStyle(
            "TableCell",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=11,
            leading=14,
            textColor=colors.HexColor("#17212B"),
        ),
    }

    story = []
    for slide_index, slide in enumerate(slides, start=1):
        slide_styles = styles.copy()
        if slide_index == 1:
            slide_styles["Title"] = ParagraphStyle(
                "TitleSlideTitle",
                parent=styles["Title"],
                fontSize=44,
                leading=48,
            )
            slide_styles["Subtitle"] = ParagraphStyle(
                "TitleSlideSubtitle",
                parent=styles["Subtitle"],
                fontSize=23,
                leading=28,
            )

        story.extend(slide_to_flowables(slide, slide_styles))
        if slide_index != len(slides):
            story.append(PageBreak())
        else:
            story.append(Spacer(1, 1))

    doc.build(story)


if __name__ == "__main__":
    main()
