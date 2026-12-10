from __future__ import annotations

import hashlib
import json
import argparse
from pathlib import Path

from docx import Document


def emu_to_cm(value):
    return None if value is None else round(value.cm, 3)


def inspect(path: Path):
    doc = Document(path)
    data = {
        "path": str(path),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "paragraph_count": len(doc.paragraphs),
        "table_count": len(doc.tables),
        "inline_shape_count": len(doc.inline_shapes),
        "sections": [],
        "styles": [],
        "paragraphs": [],
        "tables": [],
    }
    for i, section in enumerate(doc.sections):
        data["sections"].append({
            "index": i,
            "width_cm": emu_to_cm(section.page_width),
            "height_cm": emu_to_cm(section.page_height),
            "top_cm": emu_to_cm(section.top_margin),
            "bottom_cm": emu_to_cm(section.bottom_margin),
            "left_cm": emu_to_cm(section.left_margin),
            "right_cm": emu_to_cm(section.right_margin),
            "header_cm": emu_to_cm(section.header_distance),
            "footer_cm": emu_to_cm(section.footer_distance),
            "start_type": str(section.start_type),
        })
    for style in doc.styles:
        if style.type == 1:
            font = style.font
            pf = style.paragraph_format
            data["styles"].append({
                "name": style.name,
                "font": font.name,
                "size_pt": None if font.size is None else round(font.size.pt, 2),
                "bold": font.bold,
                "italic": font.italic,
                "alignment": None if pf.alignment is None else str(pf.alignment),
                "space_before_pt": None if pf.space_before is None else round(pf.space_before.pt, 2),
                "space_after_pt": None if pf.space_after is None else round(pf.space_after.pt, 2),
                "line_spacing": str(pf.line_spacing),
                "left_indent_cm": emu_to_cm(pf.left_indent),
                "first_line_indent_cm": emu_to_cm(pf.first_line_indent),
            })
    for i, p in enumerate(doc.paragraphs):
        txt = p.text.replace("\t", "\\t")
        if txt.strip() or p.style.name.startswith("Heading") or "标题" in p.style.name:
            data["paragraphs"].append({
                "index": i,
                "style": p.style.name,
                "text": txt,
                "alignment": None if p.alignment is None else str(p.alignment),
                "runs": [
                    {
                        "text": r.text,
                        "bold": r.bold,
                        "italic": r.italic,
                        "font": r.font.name,
                        "size_pt": None if r.font.size is None else round(r.font.size.pt, 2),
                    }
                    for r in p.runs
                    if r.text
                ],
            })
    for ti, table in enumerate(doc.tables):
        data["tables"].append({
            "index": ti,
            "style": table.style.name if table.style else None,
            "rows": [[cell.text for cell in row.cells] for row in table.rows],
        })
    return data


parser = argparse.ArgumentParser()
parser.add_argument("paths", nargs="+")
parser.add_argument("--output-dir")
args = parser.parse_args()

for arg in args.paths:
    p = Path(arg)
    payload = json.dumps(inspect(p), ensure_ascii=False, indent=2)
    if args.output_dir:
        out_dir = Path(args.output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / f"{p.stem}.json").write_text(payload, encoding="utf-8")
    else:
        print(payload)
