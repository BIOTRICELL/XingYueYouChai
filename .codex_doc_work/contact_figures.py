from pathlib import Path
from PIL import Image, ImageDraw

root = Path('E:/unitywork/XingYueYouChai/.codex_doc_work/qa_figures')
for chapter in ('ch5-real', 'ch10-real'):
    pages = sorted(root.glob(f'{chapter}-*.png'))
    tw, th = 350, 500
    sheet = Image.new('RGB', (tw * 5, (th + 24) * 3), 'white')
    draw = ImageDraw.Draw(sheet)
    for i, page in enumerate(pages):
        image = Image.open(page).convert('RGB')
        image.thumbnail((tw - 12, th - 12))
        x, y = (i % 5) * tw + 6, (i // 5) * (th + 24)
        sheet.paste(image, (x, y))
        draw.text((x, y + th), f'Page {i+1}', fill='black')
    target = root / f'{chapter}-contact.png'
    sheet.save(target)
    print(target)
