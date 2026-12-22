"""Convert report/MANUSCRIPT.md and report/SUPPLEMENT.md to Word files, so the .docx files are
regenerated from the markdown instead of edited by hand.

Handles: ATX headings, paragraphs, pipe tables, bullet lists, block quotes, horizontal rules,
image links (embedded from report/figures), inline **bold**, *italic* and `code`.
Run: python -P src/build_docx.py
"""
import re, pathlib, sys
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPORT = ROOT / "report"
INLINE = re.compile(r"(\*\*\*[^*]+\*\*\*|\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\^[^\^\s][^\^]*\^)")


def add_runs(par, text):
    """Write text into a paragraph, honouring ***bold italic***, **bold**, *italic*, `code`
    and ^superscript^ (Nature-style citation markers)."""
    for piece in INLINE.split(text):
        if not piece:
            continue
        if piece.startswith("^") and piece.endswith("^") and len(piece) > 2:
            r = par.add_run(piece[1:-1])
            r.font.superscript = True
        elif piece.startswith("***") and piece.endswith("***"):
            r = par.add_run(piece[3:-3])
            r.bold = True
            r.italic = True
        elif piece.startswith("**") and piece.endswith("**"):
            par.add_run(piece[2:-2]).bold = True
        elif piece.startswith("`") and piece.endswith("`"):
            r = par.add_run(piece[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(9)
        elif piece.startswith("*") and piece.endswith("*"):
            par.add_run(piece[1:-1]).italic = True
        else:
            par.add_run(piece)


def split_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def convert(md_path, docx_path):
    lines = md_path.read_text(encoding="utf-8").splitlines()
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if line.strip() == "<!--pagebreak-->":
            doc.add_page_break()
            i += 1
            continue
        if not line.strip() or line.startswith("<!--"):
            i += 1
            continue
        # horizontal rule
        if re.fullmatch(r"-{3,}|\*{3,}", line.strip()):
            doc.add_paragraph().add_run().add_break()
            i += 1
            continue
        # image
        m = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", line.strip())
        if m:
            img = (REPORT / m.group(2)).resolve()
            if img.exists():
                doc.add_picture(str(img), width=Inches(6.0))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                doc.add_paragraph(f"[missing image: {m.group(2)}]")
            i += 1
            continue
        # heading
        m = re.match(r"(#{1,6})\s+(.*)", line)
        if m:
            doc.add_heading(re.sub(r"[*`]", "", m.group(2)), min(len(m.group(1)), 4))
            i += 1
            continue
        # table
        if line.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i])
                i += 1
            rows = [split_row(b) for b in block if not re.fullmatch(r"\|[\s:|-]+\|?", b.strip())]
            if rows:
                t = doc.add_table(rows=len(rows), cols=max(len(r) for r in rows))
                t.style = "Table Grid"
                for r, cells in enumerate(rows):
                    for c, val in enumerate(cells):
                        cell = t.cell(r, c)
                        cell.text = ""
                        add_runs(cell.paragraphs[0], val)
                        if r == 0:
                            for run in cell.paragraphs[0].runs:
                                run.bold = True
            continue
        # bullet / numbered list
        m = re.match(r"\s*([-*]|\d+\.)\s+(.*)", line)
        if m:
            style = "List Number" if m.group(1)[0].isdigit() else "List Bullet"
            add_runs(doc.add_paragraph(style=style), m.group(2))
            i += 1
            continue
        # block quote
        if line.startswith(">"):
            add_runs(doc.add_paragraph(style="Intense Quote"), line.lstrip("> "))
            i += 1
            continue
        # paragraph (join wrapped lines)
        para = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"\s*(#|\||!\[|>|[-*]\s|\d+\.\s|-{3,})", lines[i]):
            para.append(lines[i].rstrip())
            i += 1
        add_runs(doc.add_paragraph(), " ".join(para))
    # a table caption must not be left stranded at the foot of a page, away from its table
    for par in doc.paragraphs:
        if re.match(r"\s*Table\s+S?\d+\.", par.text):
            par.paragraph_format.keep_with_next = True
    doc.save(docx_path)
    print(f"{docx_path.name}: {docx_path.stat().st_size} bytes from {md_path.name} ({len(lines)} md lines)")


if __name__ == "__main__":
    targets = sys.argv[1:] or ["MANUSCRIPT", "SUPPLEMENT"]
    for name in targets:
        convert(REPORT / f"{name}.md", REPORT / f"{name}.docx")
