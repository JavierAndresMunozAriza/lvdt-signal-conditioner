"""Build the PDF of the application note from its Markdown source.

Handles the Markdown subset the note uses: headings, paragraphs, bullet and numbered lists,
pipe tables, images, fenced code, **bold**, *italic*, `code`, <sub> and links. Relative links
become links to the file on GitHub. Needs reportlab and Pillow; fonts are Windows' Arial.
Usage: python build_pdf.py   (writes AN-01_lvdt_signal_conditioner.pdf next to this script)
"""
import io
import re
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, ListFlowable, ListItem, Paragraph,
                                Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle)

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
SRC = HERE / "AN-01_lvdt_signal_conditioner.md"
OUT = HERE / "AN-01_lvdt_signal_conditioner.pdf"
GITHUB = "https://github.com/JavierAndresMunozAriza/lvdt-signal-conditioner/blob/main/"

for name, f in (("Ar", "arial"), ("Ar-B", "arialbd"), ("Ar-I", "ariali"), ("Ar-BI", "arialbi"),
                ("Mono", "consola")):
    pdfmetrics.registerFont(TTFont(name, f"C:/Windows/Fonts/{f}.ttf"))
pdfmetrics.registerFontFamily("Ar", normal="Ar", bold="Ar-B", italic="Ar-I", boldItalic="Ar-BI")

INK, GRID, HEAD = colors.HexColor("#1a1a1a"), colors.HexColor("#c8c8c8"), colors.HexColor("#efefef")
body = ParagraphStyle("body", fontName="Ar", fontSize=9.8, leading=13.6, textColor=INK, spaceAfter=5)
cell = ParagraphStyle("cell", parent=body, fontSize=8.6, leading=11, spaceAfter=0)
cap = ParagraphStyle("cap", parent=body, fontName="Ar-I", fontSize=8.6, leading=11, alignment=TA_CENTER, spaceAfter=8)
h1 = ParagraphStyle("h1", parent=body, fontName="Ar-B", fontSize=17, leading=21, spaceAfter=4)
h2 = ParagraphStyle("h2", parent=body, fontName="Ar-B", fontSize=12.5, leading=16, spaceBefore=8, spaceAfter=4, keepWithNext=1)
h3 = ParagraphStyle("h3", parent=body, fontName="Ar-B", fontSize=10.6, leading=14, spaceBefore=5, spaceAfter=3, keepWithNext=1)
code = ParagraphStyle("code", fontName="Mono", fontSize=8.8, leading=11.5, textColor=INK,
                      backColor=colors.HexColor("#f4f4f4"), borderPadding=5, spaceBefore=3, spaceAfter=9)
WIDTH = A4[0] - 4 * cm
KNOWN_TAGS = r"/?(?:sub|sup|b|i|a|font|br)\b"


def inline(s):
    """Markdown inline syntax to reportlab's mini-HTML."""
    s = re.sub(r"&(?!(?:lt|gt|amp);)", "&amp;", s)
    s = re.sub(rf"<(?!{KNOWN_TAGS})", "&lt;", s)
    s = re.sub(r"(?<=\s)>(?=\s)", "&gt;", s)
    s = re.sub(r"`([^`]+)`", r'<font face="Mono">\1</font>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![*\w])\*([^*]+)\*(?![*\w])", r"<i>\1</i>", s)

    def link(m):
        text, url = m.group(1), m.group(2)
        if not url.startswith("http"):
            url = GITHUB + (HERE / url).resolve().relative_to(REPO).as_posix()
        return f'<a href="{url}" color="#1f5fa8">{text}</a>'
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, s)


def compact(path, max_px=1700):
    """Downscale for the PDF: photos as JPEG, drawings as PNG on white."""
    im = PILImage.open(path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA"); bg = PILImage.new("RGB", im.size, "white"); bg.paste(im, mask=im.getchannel("A")); im = bg
    else:
        im = im.convert("RGB")
    if im.width > max_px:
        im = im.resize((max_px, round(im.height * max_px / im.width)), PILImage.LANCZOS)
    buf = io.BytesIO()
    photo = path.suffix.lower() in (".jpg", ".jpeg", ".webp")
    im.save(buf, "JPEG" if photo else "PNG", **({"quality": 82} if photo else {"optimize": True}))
    buf.seek(0)
    return buf


def image(src, caption):
    path = (HERE / src).resolve()
    w, h = PILImage.open(path).size
    hmax = 7.5 * cm if h > w else 9.5 * cm          # portrait photos smaller
    width, height = WIDTH, WIDTH * h / w
    if height > hmax:
        height, width = hmax, hmax * w / h
    return KeepTogether([Image(compact(path), width=width, height=height), Spacer(1, 3),
                         Paragraph(inline(caption), cap)])


def table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    align = cells.pop(1)
    data = [[Paragraph(("<b>%s</b>" if i == 0 else "%s") % inline(c), cell) for c in r]
            for i, r in enumerate(cells)]
    n = len(cells[0])
    first = 0.34 if n == 3 else (0.22 if n == 2 else 0.4)
    widths = [WIDTH * first] + [WIDTH * (1 - first) / (n - 1)] * (n - 1)
    st = [("GRID", (0, 0), (-1, -1), 0.4, GRID), ("BACKGROUND", (0, 0), (-1, 0), HEAD),
          ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 2.5),
          ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
    for j, a in enumerate(align):
        if a.strip().endswith(":") and not a.strip().startswith(":"):
            for row in data:
                row[j].style = ParagraphStyle("r", parent=cell, alignment=2)
    t = Table(data, colWidths=widths, repeatRows=1, style=TableStyle(st))
    return [t, Spacer(1, 8)]


def flowables(md):
    lines, out, i = md.splitlines(), [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("```"):
            j = i + 1
            while not lines[j].startswith("```"):
                j += 1
            out.append(Preformatted("\n".join(lines[i + 1:j]), code)); i = j + 1
        elif line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            out.append(Paragraph(inline(line.lstrip("# ")), (h1, h2, h3)[min(level, 3) - 1])); i += 1
        elif m := re.match(r"!\[([^\]]*)\]\(([^)]+)\)", line):
            out.append(image(m.group(2), m.group(1))); i += 1
        elif line.startswith("|"):
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            out += table(lines[i:j]); i = j
        elif re.match(r"(- |\d+\. )", line):
            numbered = not line.startswith("- ")
            items, j = [], i
            while j < len(lines) and re.match(r"(- |\d+\. )", lines[j]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[j])); j += 1
            out.append(ListFlowable([ListItem(Paragraph(inline(t), body), leftIndent=14) for t in items],
                                    bulletType="1" if numbered else "bullet", start="1" if numbered else "•",
                                    bulletFontName="Ar", bulletFontSize=9.5, bulletFormat="%s." if numbered else None, leftIndent=14))
            out.append(Spacer(1, 4)); i = j
        else:
            j = i
            while j < len(lines) and lines[j].strip() and not re.match(r"(#|\||!\[|- |\d+\. |```)", lines[j]):
                j += 1
            out.append(Paragraph(inline(" ".join(lines[i:j])), body)); i = j
    return keep_headings(out)


def keep_headings(items):
    """Glue every heading to the block after it, so no heading ends a page."""
    out, i = [], 0
    while i < len(items):
        f = items[i]
        if isinstance(f, Paragraph) and f.style.name in ("h2", "h3") and i + 1 < len(items):
            group = [f]
            while i + 1 < len(items) and isinstance(items[i + 1], Paragraph) and items[i + 1].style.name in ("h2", "h3"):
                i += 1; group.append(items[i])
            if i + 1 < len(items):
                i += 1; group.append(items[i])
            out.append(KeepTogether(group))
        else:
            out.append(f)
        i += 1
    return out


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Ar", 7.8); canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawString(2 * cm, 1.2 * cm, "AN-01 · LVDT signal conditioner · github.com/JavierAndresMunozAriza/lvdt-signal-conditioner")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, str(doc.page))
    canvas.restoreState()


doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm,
                        bottomMargin=1.9 * cm, title="AN-01 · Phase-sensitive signal conditioner for a hand-wound LVDT",
                        author="Javier Andrés Muñoz Ariza and Samantha Morales Melchor")
doc.build(flowables(SRC.read_text(encoding="utf-8")), onFirstPage=footer, onLaterPages=footer)
print("wrote", OUT.name)
