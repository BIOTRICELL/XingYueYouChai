import json
import sys
import zipfile
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph


def iter_block_items(document):
    body = document.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, document)
        elif child.tag == qn("w:tbl"):
            yield Table(child, document)


def paragraph_info(paragraph, index):
    runs = []
    for run in paragraph.runs:
        if not run.text and not run._element.xpath(".//w:drawing"):
            continue
        fonts = run._element.xpath("./w:rPr/w:rFonts")
        east_asia = fonts[0].get(qn("w:eastAsia")) if fonts else None
        runs.append(
            {
                "text": run.text,
                "bold": run.bold,
                "italic": run.italic,
                "size_pt": run.font.size.pt if run.font.size else None,
                "font": run.font.name,
                "east_asia_font": east_asia,
                "has_drawing": bool(run._element.xpath(".//w:drawing")),
            }
        )

    fmt = paragraph.paragraph_format
    return {
        "type": "paragraph",
        "index": index,
        "style": paragraph.style.name if paragraph.style else None,
        "text": paragraph.text,
        "alignment": str(paragraph.alignment),
        "left_indent_pt": fmt.left_indent.pt if fmt.left_indent else None,
        "first_line_indent_pt": fmt.first_line_indent.pt if fmt.first_line_indent else None,
        "space_before_pt": fmt.space_before.pt if fmt.space_before else None,
        "space_after_pt": fmt.space_after.pt if fmt.space_after else None,
        "line_spacing": str(fmt.line_spacing),
        "runs": runs,
    }


def table_info(table, index):
    rows = []
    for row in table.rows:
        rows.append([cell.text for cell in row.cells])
    return {
        "type": "table",
        "index": index,
        "style": table.style.name if table.style else None,
        "rows": rows,
        "row_count": len(table.rows),
        "column_count": len(table.columns),
    }


def main():
    source = Path(sys.argv[1])
    output = Path(sys.argv[2])
    document = Document(source)

    blocks = []
    paragraph_index = 0
    table_index = 0
    for block in iter_block_items(document):
        if isinstance(block, Paragraph):
            blocks.append(paragraph_info(block, paragraph_index))
            paragraph_index += 1
        else:
            blocks.append(table_info(block, table_index))
            table_index += 1

    sections = []
    for section in document.sections:
        sections.append(
            {
                "width_in": section.page_width.inches,
                "height_in": section.page_height.inches,
                "top_margin_in": section.top_margin.inches,
                "bottom_margin_in": section.bottom_margin.inches,
                "left_margin_in": section.left_margin.inches,
                "right_margin_in": section.right_margin.inches,
                "header_distance_in": section.header_distance.inches,
                "footer_distance_in": section.footer_distance.inches,
            }
        )

    with zipfile.ZipFile(source) as archive:
        package_parts = [
            {"path": item.filename, "size": item.file_size}
            for item in archive.infolist()
        ]

    result = {
        "source": str(source),
        "paragraph_count": len(document.paragraphs),
        "table_count": len(document.tables),
        "inline_shape_count": len(document.inline_shapes),
        "sections": sections,
        "blocks": blocks,
        "package_parts": package_parts,
    }
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
