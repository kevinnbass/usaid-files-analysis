"""Draws CARD.png and two previews: one sentence of a USAID e-mail of 2022, word for word."""
import csv, sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, L, R = 3000, 130, 2870
paper, ink, sec, muted, edge = '#faf9f5', '#141413', '#4a4843', '#6b675f', '#a39b8b'
rust, yellow = '#9a3e20', '#ffe27a'


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(n, w, serif=False):
    f = ImageFont.truetype(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2'), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def wrap(g, words, f, wide):
    lines, cur = [], ''
    for w in words.split(' '):
        t = (cur+' '+w).strip()
        if cur and g.textlength(t, font=f) > wide:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines+[cur]


def text(g, y, words, n, w, c=ink, serif=False, gap=1.3, x=L, wide=R-L):
    """lines of text from the baseline y on; gives the last baseline"""
    need(n >= 44, 'too small')
    f = font(n, w, serif)
    for i, l in enumerate(wrap(g, words, f, wide)):
        need(g.textlength(l, font=f) <= wide, 'too wide: '+l)
        if i:
            y += round(n*gap)
        g.text((x, y), l, font=f, anchor='ls', fill=c)
    return y


TITLE_LINES = ('The foreign aid agency had people at', 'the Pentagon working on disinformation')
TITLE = ' '.join(TITLE_LINES)
MARK = ('the crew working on Disinformation', 'our folks in DC, the Pentagon,', 'disinformation/technology/security/governance space every day.')


def draw():
    im = Image.new('RGB', (W, 2600), paper)
    g = ImageDraw.Draw(im)
    for i, l in enumerate(TITLE_LINES):
        y = 236+i*158
        need(text(g, y, l, 142, 640, serif=True) == y, 'title too long')
    row = next(r for r in table('the_words') if r['key'] == 'the sentence')
    y += 226
    g.text((L, y), '2022', font=font(150, 700, True), anchor='ls', fill=rust)
    x = L+round(g.textlength('2022', font=font(150, 700, True)))+50
    text(g, y-68, 'The director of USAID’s office for working with the military,', 56, 640, x=x, wide=R-x)
    text(g, y, 'in an e-mail to a new colleague on May 11', 56, 500, sec, x=x, wide=R-x)
    top = y+80
    # the passage, word for word, in our type
    words = '... '+row['words']
    n, lead, pad = 98, 152, 74
    f = font(n, 460)
    hot = []
    for m in MARK:
        need(words.count(m) == 1, 'mark: '+m)
        hot.append((words.index(m), words.index(m)+len(m)))
    lines, cur, at = [[]], 0, 0
    pieces = []
    for w in words.split(' '):  # the long word of the e-mail may break behind a slash, as it does there
        bits = [b+'/' for b in w.split('/')[:-1]]+[w.split('/')[-1]] if w.count('/') > 2 else [w]
        pieces += [(b, i == len(bits)-1) for i, b in enumerate(bits)]
    for w, space in pieces:
        z = g.textlength(w, font=f)
        if cur and cur+z > R-L-2*pad:
            lines.append([])
            cur = 0
        lines[-1].append((w, cur, z, any(a <= at < b for a, b in hot)))
        cur += z+(g.textlength(' ', font=f) if space else 0)
        at += len(w)+(1 if space else 0)
    bottom = top+pad+lead*len(lines)+pad-34
    g.rectangle((L, top, R, bottom), fill='#ffffff', outline=edge, width=5)
    for i, l in enumerate(lines):
        yy = top+pad+n-8+i*lead
        for k, (w, xx, z, h) in enumerate(l):
            if h:
                to = l[k+1][1] if k+1 < len(l) and l[k+1][3] else xx+z+8
                g.rectangle((L+pad+xx-8, yy-n+4, L+pad+to, yy+34), fill=yellow)
        for w, xx, z, h in l:
            g.text((L+pad+xx, yy), w, font=f, anchor='ls', fill=ink)
    y = text(g, bottom+104, 'DOD is the Defense Department. The COCOMs are its combatant commands. The office was USAID’s link to the military; the e-mail doesn’t say what the work was.', 52, 450, sec, gap=1.36)
    y = text(g, y+86, 'Source: USAID Files, “New Senior Advisor for Technology and Democracy”, PDF page 1. Set in our type.', 46, 450, muted)
    end = y+110
    need(end <= 2600 and end <= 1.2*W, 'too high '+str(end))
    return im.crop((0, 0, W, end))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    if '--write' in sys.argv:
        for name, im in pictures():
            im.save(ROOT/name)
            print(name, im.size)
