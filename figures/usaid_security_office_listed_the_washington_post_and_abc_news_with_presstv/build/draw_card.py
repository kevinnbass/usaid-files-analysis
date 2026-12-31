"""Draws CARD.png and two previews: a list of news outlets out of a report of USAID’s Office of Security, as printed."""
import csv, sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, L, R = 3000, 110, 2890
paper, ink, sec, rule, rust, yellow = '#faf9f5', '#141413', '#4a4843', '#cfc9bb', '#9a3e20', '#ffe27a'


@lru_cache(None)
def font(n, w, serif):
    f = ImageFont.truetype(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2'), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def crop(name, scale):
    """the real print, the marks laid under the letters"""
    with Image.open(ROOT/'build/crops'/name) as f:
        im = f.convert('RGB')
    with (ROOT/'build/crops/yellow.tsv').open(encoding='utf8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['crop'] == name:
                box = tuple(int(r[k]) for k in ('left', 'top', 'right', 'bottom'))
                part = im.crop(box)
                im.paste(ImageChops.multiply(part, Image.new('RGB', part.size, yellow)), box)
    return im.resize((round(im.width*scale), round(im.height*scale)), Image.Resampling.LANCZOS)


class Card:
    def __init__(self):
        self.im = Image.new('RGB', (W, 3700), paper)
        self.g = ImageDraw.Draw(self.im)

    def text(self, y, s, n, w=500, c=ink, serif=False, x=L):
        f = font(n, w, serif)
        b = self.g.textbbox((x, y), s, font=f, anchor='ls')
        if b[2] > R:
            raise ValueError('too wide: '+s)
        self.g.text((x, y), s, font=f, anchor='ls', fill=c)


def draw():
    c = Card()
    c.text(220, 'USAID listed The Washington Post', 164, 650, serif=True)
    c.text(400, 'and ABC News with Iran’s PressTV', 164, 650, rust, True)
    c.text(520, 'A report of USAID’s Office of Security, on claims that USAID staff in Yemen were spies', 62, 520, sec)
    s = 1.0
    a, b = crop('page_16.png', s), crop('page_17.png', s)
    top = 610
    h = 60+a.height+76+b.height+60
    c.g.rectangle((L, top, R, top+h), fill='white', outline=rule, width=4)
    x = L+50
    c.im.paste(a, (x, top+60))
    y = top+60+a.height+34
    for k in range(L+40, R-40, 40):
        c.g.line((k, y, k+20, y), fill=rule, width=4)
    c.im.paste(b, (x, top+60+a.height+76))
    y = top+h
    c.text(y+100, 'The office called the claims false. By its report they spread “primarily through foreign news outlets,', 54, 500, sec)
    c.text(y+172, 'with rare moments of national sites amplifying the stories.”', 54, 500, sec)
    c.text(y+262, 'Source: USAID Files, “FMI engagement content A/AID”, pages 16 and 17. Dashes: the page turns. The yellow is ours.', 46, 500, sec)
    return c.im.crop((0, 0, W, y+340))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, i in pictures():
        i.save(ROOT/n)
