#!/usr/bin/env python3
"""Convert a Markdown file to a Word (.docx) file with Urdu paragraphs set right-to-left.

Usage:
    pip install python-docx        # pandoc must also be installed
    python3 md_to_word_rtl.py input.md output.docx

Paragraphs that are mostly Urdu/Arabic script get RTL direction, right alignment and an Urdu
complex-script font (Jameel Noori Nastaleeq, if installed in Word). Tables get light borders.
In Markdown, end a line with a backslash to keep a hard line break (useful for descriptions).
"""
import re
import subprocess
import sys
import tempfile

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

AR = re.compile(r"[\u0600-\u06FF]")
LAT = re.compile(r"[A-Za-z]")


def fix(p):
    t = p.text
    if not t.strip():
        return
    a, l = len(AR.findall(t)), len(LAT.findall(t))
    if a > l:  # mostly Urdu paragraph
        p._p.get_or_add_pPr().append(OxmlElement("w:bidi"))
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for r in p.runs:
        if AR.search(r.text):
            rPr = r._r.get_or_add_rPr()
            fonts = rPr.find(qn("w:rFonts"))
            if fonts is None:
                fonts = OxmlElement("w:rFonts"); rPr.append(fonts)
            fonts.set(qn("w:cs"), "Jameel Noori Nastaleeq")
            if a > l:
                rPr.append(OxmlElement("w:rtl"))
            sz = OxmlElement("w:szCs"); sz.set(qn("w:val"), "28"); rPr.append(sz)


def main(src, dst):
    with tempfile.NamedTemporaryFile(suffix=".docx") as tmp:
        subprocess.run(["pandoc", src, "-o", tmp.name], check=True)
        d = Document(tmp.name)
    st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
    for p in d.paragraphs:
        fix(p)
    for tb in d.tables:
        borders = OxmlElement("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement("w:" + side)
            e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "999999")
            borders.append(e)
        tb._tbl.tblPr.append(borders)
        for row in tb.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    fix(p)
    d.save(dst)
    print("wrote", dst)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
