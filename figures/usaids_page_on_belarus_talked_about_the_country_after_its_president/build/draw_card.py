"""Draws CARD.png and two previews from the cut-out, its yellow lines and the fonts beside this file.  python3 -IB build/draw_card.py --write"""
import csv
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
W, H, L, R = 3000, 3400, 130, 2870
PAPER, INK, SEC, MUTED, RUST = '#faf9f5', '#141413', '#4a4843', '#77736a', '#9a3e20'
YELLOW, EDGE = '#ffe27a', '#a39b8b'
TITLE = ('USAID helped Belarus’s opposition', 'offer a plan for “after-Lukashenko.”')
UNDER = 'Lukashenko is the president of Belarus. USAID was America’s foreign aid agency.'
ABOVE = 'USAID’s own page on its program in Belarus'
BELOW = 'The government’s spending site on the same award number'
SITE = ('OVERSEAS ASSISTANCE', '$24.6 million')
FOOT = ('An unfinished list, from 2021 and 2022. The page puts $5 million on this program and calls it part of a larger award.',
        'The second quotation is set in our type. Sources: USAID, “Disinformation Activity Data Sheet,” page 13;',
        'USAspending.gov, award 72011319LA00001, committed from April 2019 on.')


def font(n, w, serif=False):
    f = ImageFont.truetype(HERE/'fonts'/('newsreader.woff2' if serif else 'inter.woff2'), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    g = ImageDraw.Draw(im)

    def text(x, y, s, n, w, c, serif=False, right=False):
        f = font(n, w, serif)
        b = g.textbbox((x, y), s, font=f, anchor='rs' if right else 'ls')
        if n < 44 or b[0] < L-20 or b[2] > R+4 or b[3] > H-40:
            raise ValueError(f'out of bounds {s} {b}')
        g.text((x, y), s, font=f, anchor='rs' if right else 'ls', fill=c)
        return b

    text(L, 290, TITLE[0], 166, 650, INK, True)
    text(L, 488, TITLE[1], 166, 650, RUST, True)
    text(L, 612, UNDER, 66, 450, SEC)
    text(L, 778, ABOVE, 66, 650, INK)
    # the real print: black letters laid over the yellow
    crop = Image.open(HERE/'crops'/'page13.png').convert('L')
    pad = 46
    top = 822
    g.rectangle((L, top, R, top+crop.height+2*pad), fill='#ffffff', outline=EDGE, width=4)
    back = Image.new('RGB', crop.size, '#ffffff')
    b = ImageDraw.Draw(back)
    with (HERE/'crops'/'yellow.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            b.rectangle([int(r[k]) for k in ('x0', 'y0', 'x1', 'y1')], fill=YELLOW)
    im.paste(ImageChops.multiply(back, crop.convert('RGB')), (L+pad, top+pad))
    y = top+crop.height+2*pad
    text(L, y+128, BELOW, 66, 650, INK)
    g.rectangle((L, y+172, R, y+382), fill='#ffffff', outline=EDGE, width=4)
    text(L+pad+16, y+318, SITE[0], 120, 500, INK)
    text(R-pad-16, y+318, SITE[1], 120, 700, RUST, right=True)
    for i, s in enumerate(FOOT):
        text(L, H-196+i*64, s, 46, 450, MUTED)
    return im


def pictures():
    """the card and its two previews, as build/count.py asks for them"""
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/im.width)), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    if '--write' in sys.argv:
        for n, i in pictures():
            i.save(ROOT/n, optimize=True)
