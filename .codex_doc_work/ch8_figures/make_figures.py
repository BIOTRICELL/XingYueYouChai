from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(r'E:\unitywork\XingYueYouChai\.codex_doc_work\ch8_figures')
OUT.mkdir(parents=True, exist_ok=True)

REG = r'C:\Windows\Fonts\msyh.ttc'
BOLD = r'C:\Windows\Fonts\msyhbd.ttc'

def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, size)

INK = '#23344F'
MUTED = '#64748B'
BG = '#F5F8FC'
WHITE = '#FFFFFF'
LINE = '#D8E1ED'
BLUE = '#4278C8'
BLUE_PALE = '#E9F2FF'
VIOLET = '#7965B7'
VIOLET_PALE = '#F1ECFB'
TEAL = '#2D9B9A'
TEAL_PALE = '#E6F6F4'
AMBER = '#E5A043'
AMBER_PALE = '#FFF2DC'

def label(draw, xy, message, size, color=INK, bold=False, anchor=None):
    draw.text(xy, message, fill=color, font=font(size, bold), anchor=anchor)

def box(draw, rect, fill=WHITE, outline=LINE, radius=28, width=3, shadow=True):
    x0, y0, x1, y1 = rect
    if shadow:
        draw.rounded_rectangle((x0+8, y0+10, x1+8, y1+10), radius=radius, fill='#E6EBF3')
    draw.rounded_rectangle(rect, radius=radius, fill=fill, outline=outline, width=width)

def line_arrow(draw, points, color=BLUE, width=12, head=28):
    draw.line(points, fill=color, width=width, joint='curve')
    x0, y0 = points[-2]
    x1, y1 = points[-1]
    if x1 > x0:
        poly = [(x1, y1), (x1-head, y1-head//2), (x1-head, y1+head//2)]
    elif x1 < x0:
        poly = [(x1, y1), (x1+head, y1-head//2), (x1+head, y1+head//2)]
    elif y1 > y0:
        poly = [(x1, y1), (x1-head//2, y1-head), (x1+head//2, y1-head)]
    else:
        poly = [(x1, y1), (x1-head//2, y1+head), (x1+head//2, y1+head)]
    draw.polygon(poly, fill=color)

def header(draw, width, title, subtitle):
    draw.rectangle((0, 0, width, 220), fill='#26374F')
    draw.rectangle((0, 212, width, 220), fill=AMBER)
    label(draw, (100, 72), title, 82, WHITE, True)
    label(draw, (104, 158), subtitle, 39, '#D8E4F3')

def fig_8_1():
    w, h = 2800, 1720
    im = Image.new('RGB', (w, h), BG)
    d = ImageDraw.Draw(im)
    header(d, w, '动作事件与声音时间对齐', '同一时间刻度示意：一次性声音响应事件边沿，循环声音必须有结束节点')

    x0, step = 790, 222
    grid_top, grid_bottom = 345, 1490
    label(d, (135, 265), '游戏事件', 43, INK, True)
    label(d, (790, 250), '共同时间轴', 43, INK, True)
    for tick in range(9):
        x = x0 + tick * step
        d.line((x, grid_top, x, grid_bottom), fill='#D6DFEA', width=3)
        label(d, (x, 310), f't{tick}', 38, MUTED, anchor='mt')

    rows = [
        ('Jumped', '跳跃：单次动作', 1, None, BLUE, 'PlayOneShot', 'SFX_Player_Jump_01'),
        ('GlideStateChanged', '滑翔：进入 → 离开', 2, 5, VIOLET, 'Play', 'SFX_Player_Glide_Loop'),
        ('HealthChanged', '受伤：生命值下降', 3, None, BLUE, 'PlayOneShot', 'SFX_Player_Hurt_01'),
        ('AlertChanged', '机械鸟：进入警觉', 4, None, TEAL, 'Play', 'SFX_AutomatonBird_Alert_01'),
        ('ActiveChanged', 'vent：有效 → 结束', 6, 8, VIOLET, 'Play', 'SFX_Vent_Active_Loop'),
    ]
    for i, (event, detail, start, stop, color, method, clip) in enumerate(rows):
        top = 375 + i * 228
        bottom = top + 202
        box(d, (80, top, 2720, bottom), fill=WHITE, outline=LINE, radius=23, shadow=False)
        d.line((675, top + 26, 675, bottom - 26), fill=LINE, width=3)
        label(d, (122, top + 42), event, 54, INK, True)
        label(d, (122, top + 111), detail, 38, MUTED)

        sx = x0 + start * step
        event_y = top + 70
        sound_y = top + 136
        d.ellipse((sx-17, event_y-17, sx+17, event_y+17), fill=color, outline=WHITE, width=5)
        d.line((sx, event_y+20, sx, sound_y-25), fill=color, width=4)
        label(d, (sx + 30, top + 40),
              'true' if stop is not None else ('生命下降' if event == 'HealthChanged' else '触发'),
              35, color, True)

        if stop is None:
            bar_end = sx + 335
        else:
            bar_end = x0 + stop * step
        d.rounded_rectangle((sx, sound_y-27, bar_end, sound_y+31), radius=27, fill=color)
        label(d, (sx + 22, sound_y+1), method, 40, WHITE, True, anchor='lm')
        if stop is not None:
            d.ellipse((bar_end-17, event_y-17, bar_end+17, event_y+17), fill=AMBER, outline=WHITE, width=5)
            d.line((bar_end, event_y+20, bar_end, sound_y-29), fill=AMBER, width=4)
            label(d, (bar_end-14, top+40), 'false', 35, '#A96E18', True, anchor='rt')
            d.rounded_rectangle((bar_end-67, sound_y-29, bar_end+57, sound_y+33), radius=28,
                                fill=AMBER, outline=WHITE, width=4)
            label(d, (bar_end-5, sound_y+1), 'Stop', 37, WHITE, True, anchor='mm')

    d.line((80, 1537, 2720, 1537), fill=LINE, width=3)
    d.rounded_rectangle((125, 1581, 215, 1617), radius=18, fill=BLUE)
    label(d, (240, 1600), '事件短音：PlayOneShot', 35, INK, anchor='lm')
    d.rounded_rectangle((960, 1581, 1050, 1617), radius=18, fill=TEAL)
    label(d, (1075, 1600), '空间短音：Play 后销毁', 35, INK, anchor='lm')
    d.rounded_rectangle((1850, 1581, 1940, 1617), radius=18, fill=VIOLET)
    label(d, (1965, 1600), '状态循环：Play → Stop', 35, INK, anchor='lm')
    label(d, (1400, 1663), '时间点仅说明事件顺序，并非实测秒数', 32, MUTED, anchor='mm')
    im.save(OUT / '图8-1 动作事件与声音时间对齐.png', dpi=(300, 300), optimize=True)

def small_card(draw, rect, title, detail, accent, pale, title_size=50, detail_size=37):
    box(draw, rect, fill=WHITE, outline=accent, radius=24, width=4)
    x0, y0, x1, _ = rect
    draw.rounded_rectangle((x0+26, y0+31, x0+40, y0+100), radius=7, fill=accent)
    label(draw, (x0+65, y0+29), title, title_size, INK, True)
    label(draw, (x0+65, y0+105), detail, detail_size, MUTED)

def fig_8_4():
    w, h = 2800, 1900
    im = Image.new('RGB', (w, h), BG)
    d = ImageDraw.Draw(im)
    header(d, w, '项目实训成果包结构', '设计来源 → 工程工作副本 → 可运行场景 → 运行证据')

    # Connectors are painted first so they stay behind the cards.
    line_arrow(d, [(850, 415), (1005, 415)], VIOLET, 10, 27)
    line_arrow(d, [(1780, 415), (1930, 415)], VIOLET, 10, 27)
    line_arrow(d, [(2320, 560), (2320, 625), (480, 625), (480, 720)], VIOLET, 10, 27)
    line_arrow(d, [(480, 1375), (925, 1375)], BLUE, 13, 31)
    line_arrow(d, [(1970, 1375), (1880, 1375)], TEAL, 13, 31)
    line_arrow(d, [(1400, 1485), (1400, 1570)], AMBER, 13, 31)

    label(d, (110, 266), '01 设计与来源', 48, VIOLET, True)
    label(d, (2410, 266), '工程外留存', 34, VIOLET, anchor='rt')
    small_card(d, (100, 330, 850, 555), '声音需求表', '玩法事件 · 优先级 · 循环', VIOLET, VIOLET_PALE)
    small_card(d, (1020, 330, 1780, 555), 'AI 提示词', '事件 · 材质 · 时长 · 禁止项', VIOLET, VIOLET_PALE)
    small_card(d, (1950, 330, 2700, 555), 'WAV 原始副本', '素材来源与授权记录', VIOLET, VIOLET_PALE)

    # Left work-copy zone.
    box(d, (100, 720, 830, 1485), fill=BLUE_PALE, outline='#BED5F2', radius=35, width=4)
    label(d, (150, 766), '02 Unity 工程工作副本', 49, BLUE, True)
    box(d, (145, 868, 785, 1085), fill=WHITE, outline='#B8CEF0', radius=25, shadow=False)
    label(d, (180, 901), 'Assets/Art/Audio/', 50, INK, True)
    label(d, (180, 973), 'BGM/  ·  SFX/', 39, MUTED)
    label(d, (180, 1026), 'Audio_Catalog.csv', 38, MUTED)
    line_arrow(d, [(465, 1085), (465, 1152)], BLUE, 10, 27)
    box(d, (145, 1160, 785, 1355), fill=WHITE, outline='#B8CEF0', radius=25, shadow=False)
    label(d, (180, 1202), 'Unity AudioClip', 50, INK, True)
    label(d, (180, 1277), '导入后的声音资源', 39, MUTED)

    # Central runnable scenes.
    box(d, (925, 720, 1880, 1485), fill='#EAF7F4', outline='#A9DCD4', radius=35, width=4)
    label(d, (975, 766), '03 可运行场景', 49, TEAL, True)
    label(d, (975, 835), '声音配置与事件驱动汇入这里', 37, MUTED)
    box(d, (980, 918, 1825, 1110), fill=WHITE, outline='#9BD3CA', radius=28, shadow=False)
    label(d, (1403, 976), 'StartMenu', 64, INK, True, anchor='mt')
    label(d, (1403, 1050), '菜单 BGM 与界面反馈', 39, MUTED, anchor='mt')
    box(d, (980, 1175, 1825, 1380), fill=WHITE, outline='#9BD3CA', radius=28, shadow=False)
    label(d, (1403, 1237), 'SampleScene', 64, INK, True, anchor='mt')
    label(d, (1403, 1311), '玩家 · 交互 · 机械鸟 · 机关', 39, MUTED, anchor='mt')

    # Right logic zone.
    box(d, (1970, 720, 2700, 1485), fill=TEAL_PALE, outline='#A9DCD4', radius=35, width=4)
    label(d, (2020, 766), '事件与播放逻辑', 49, TEAL, True)
    box(d, (2015, 868, 2655, 1085), fill=WHITE, outline='#9BD3CA', radius=25, shadow=False)
    label(d, (2050, 901), 'GameAudioController', 48, INK, True)
    label(d, (2050, 983), 'AudioSource · Play/Stop', 37, MUTED)
    line_arrow(d, [(2335, 1150), (2335, 1092)], TEAL, 10, 27)
    box(d, (2015, 1160, 2655, 1355), fill=WHITE, outline='#9BD3CA', radius=25, shadow=False)
    label(d, (2050, 1202), '事件脚本', 51, INK, True)
    label(d, (2050, 1277), 'PlayerMotor · VentTrap 等', 36, MUTED)

    # Evidence zone.
    box(d, (100, 1580, 2700, 1835), fill=AMBER_PALE, outline='#F1CE91', radius=33, width=4)
    label(d, (150, 1617), '04 运行证据', 47, '#A56C1A', True)
    for x, title, detail in [
        (160, '测试记录', '13 条运行路径'),
        (1010, '截图与试听', '触发 · 空间 · 停止'),
        (1870, '问题复测', '音量与重叠修正'),
    ]:
        box(d, (x, 1685, x+760, 1795), fill=WHITE, outline='#E8C687', radius=23, shadow=False)
        label(d, (x+26, 1708), title, 43, INK, True)
        label(d, (x+340, 1717), detail, 34, MUTED)

    im.save(OUT / '图8-4 项目实训成果包结构.png', dpi=(300, 300), optimize=True)

if __name__ == '__main__':
    fig_8_1()
    fig_8_4()
    for path in sorted(OUT.glob('图8-*.png')):
        print(path, path.stat().st_size)
