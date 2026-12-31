"""Draws CARD__v2.png and two previews: a sentence out of USAID’s answer to the White House, as printed."""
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
    c.text(220, 'USAID: NATO’s disinformation', 176, 650, serif=True)
    c.text(405, 'test misses facts that', 176, 650, serif=True)
    c.text(590, 'could be misrepresented', 176, 650, rust, True)
    c.text(712, 'USAID, America’s aid agency, in an answer to the White House, July 2022', 66, 520, sec)
    a, b = crop('heading.png', 1.19), crop('passage.png', 1.19)
    top = 800
    h = 70+a.height+50+b.height+70
    c.g.rectangle((L, top, R, top+h), fill='white', outline=rule, width=4)
    c.im.paste(a, (L+50-round(6*400/72*1.19), top+70))
    c.im.paste(b, (L+50-round(3*400/72*1.19), top+70+a.height+50))
    y = top+h
    c.text(y+104, 'USAID wrote that such facts could be “misrepresented”. It didn’t call them false.', 58, 500, sec)
    c.text(y+192, 'Source: USAID Files, “Information Integrity and Resilience IPC, USAID Response”, heading and one', 48, 500, sec)
    c.text(y+254, 'paragraph of page 1. NSC is the National Security Council at the White House. The yellow is ours.', 48, 500, sec)
    return c.im.crop((0, 0, W, y+330))


def pictures():
    im = draw()
    yield 'CARD__v2.png', im
    for w in (390, 1000):
        yield f'preview{w}__v2.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, i in pictures():
        i.save(ROOT/n)
