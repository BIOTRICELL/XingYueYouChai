import sys

from docx import Document
from docx.oxml.ns import qn


def font_info(font):
    element = font._element
    fonts = element.xpath("./w:rPr/w:rFonts")
    east_asia = fonts[0].get(qn("w:eastAsia")) if fonts else None
    return {
        "name": font.name,
        "east_asia": east_asia,
        "size": font.size.pt if font.size else None,
        "bold": font.bold,
        "color": font.color.rgb if font.color and font.color.rgb else None,
    }


document = Document(sys.argv[1])
for name in ["Normal", "项目", "任务", "三级一、", "图样式", "Normal Table"]:
    style = document.styles[name]
    paragraph = getattr(style, "paragraph_format", None)
    print(f"STYLE {name} type={style.type}")
    print(f"  font={font_info(style.font)}")
    if paragraph:
        print(
            "  paragraph="
            f"align={paragraph.alignment} "
            f"before={paragraph.space_before.pt if paragraph.space_before else None} "
            f"after={paragraph.space_after.pt if paragraph.space_after else None} "
            f"line={paragraph.line_spacing} "
            f"first={paragraph.first_line_indent.pt if paragraph.first_line_indent else None}"
        )

for table_index in [0, 8, 9, 11, 14, 17, 22]:
    table = document.tables[table_index]
    print(f"TABLE {table_index} rows={len(table.rows)} cols={len(table.columns)}")
    for row_index, row in enumerate(table.rows[:2]):
        for cell_index, cell in enumerate(row.cells[:2]):
            paragraph = cell.paragraphs[0]
            print(
                f"  r{row_index}c{cell_index} text={paragraph.text[:80]!r} "
                f"style={paragraph.style.name} align={paragraph.alignment}"
            )
            for run in paragraph.runs[:2]:
                print(f"    run={run.text[:40]!r} {font_info(run.font)}")
