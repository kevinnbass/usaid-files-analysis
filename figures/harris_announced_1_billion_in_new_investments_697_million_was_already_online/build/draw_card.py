"""Draws CARD.png and three previews: the nine names on the White House list of March 25, 2024 with their sums, five of them marked, and the bank's promise in three papers."""
import csv
import difflib
import re
import sys
from datetime import date
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5600, 100, 3500
PAPER, INK, SEC, MUTE, RUST, GRAY, LINE, TINT = '#faf9f5', '#141413', '#4a4843', '#6b675f', '#b23a14', '#b9b3a4', '#dcd6c8', '#f6cdba'
OLD = 'on the State Department’s page of September 22, 2023'
MILL = 'millions of dollars on the list'


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def say(day):
    d = date.fromisoformat(day)
    m = {1: 'Jan.', 2: 'Feb.', 8: 'Aug.', 9: 'Sept.', 10: 'Oct.', 11: 'Nov.', 12: 'Dec.'}.get(d.month, f'{d:%B}')
    return f'{m} {d.day}, {d.year}'


def money(r):
    return 0 if r[MILL] == 'none' else float(r[MILL])


def sums():
    N = table('the_nine_names')
    return tuple(round(sum(money(r) for r in N if r[OLD] == w), 1) for w in ('yes', 'no'))


def same(a, b):
    """The places of the words of a that stand in b too, in runs of at least three."""
    f = [[re.sub(r'[^\w$]', '', x).lower() for x in s.split()] for s in (a, b)]
    hot = set()
    for m in difflib.SequenceMatcher(None, *f, autojunk=False).get_matching_blocks():
        if m.size >= 3:
            hot |= set(range(m.a, m.a+m.size))
    return hot


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 44, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def words(x, y, text, hot, size, lead, width, w=500, red=False):
        """Sets a quotation in lines, the words in hot on a tint; gives the last base line."""
        f = font(size, w, True)
        sp = d.textlength(' ', font=f)
        lines, cur, cx = [], [], 0
        for i, s in enumerate(text.split()):
            k = d.textlength(s, font=f)
            if cur and cx+k > width:
                lines.append(cur)
                cur, cx = [], 0
            cur.append((i, s, cx, k))
            cx += k+sp
        lines.append(cur)
        for n, ln in enumerate(lines):
            by = y+n*lead
            for j, (i, s, a, k) in enumerate(ln):
                if i in hot and not red:
                    more = j+1 < len(ln) and ln[j+1][0] in hot
                    d.rectangle((x+a-6, by-size*.80, x+a+k+(sp if more else 6), by+size*.27), fill=TINT)
            for i, s, a, k in ln:
                d.text((x+a, by), s, fill=RUST if red and i in hot else INK, font=f, anchor='ls')
        return y+(len(lines)-1)*lead

    N, B, M = table('the_nine_names'), table('the_bank_in_three_papers'), table('metas_promise')
    old, rest = sums()
    total = round(old+rest, 1)
    yes, no = [sorted((r for r in N if r[OLD] == w), key=lambda r: -money(r)) for w in ('yes', 'no')]
    need((len(yes), len(no)) == (5, 4) and total >= 1000, 'five of nine, a billion')
    t(L, 230, 'Harris announced $1 billion in new investments.', 190, 600, serif=True, width=RR-L)
    t(L, 422, f'${int(old)} million was already online.', 190, 600, RUST, serif=True, width=RR-L)
    t(L, 542, 'It stood on the State Department’s page on Sept. 22, 2023, six months before Harris’s speech of March 25, 2024.', 66, 480, SEC, width=RR-L)
    y = 596
    d.line((L, y, RR, y), fill=INK, width=5)

    # 1 every name with its sum, one scale for all bars
    y += 98
    t(L, y, '1  Five of the nine names on the White House list were on that page', 76, 780, width=RR-L)
    bx, dx = L+700, RR-420
    k = (RR-L)/total
    y += 48
    cut = L+old*k
    d.rectangle((L, y, cut-4, y+150), fill=RUST)
    d.rectangle((cut+4, y, RR, y+150), fill=GRAY)
    t(L+36, y+99, f'${old:,.1f} million: already on the page', 72, 720, 'white', width=cut-L-60)
    t(cut+36, y+99, f'${rest:,.1f} million: not on it', 72, 720, INK, width=RR-cut-60)
    y += 256

    def row(r, c):
        v = money(r)
        d.line((L, y, RR, y), fill=LINE, width=3)
        t(L, y+78, r['name on the card'], 66, 720, width=bx-L-30)
        e, tw = bx, 590
        if v:
            for a in [float(p[MILL]) for p in table('the_promises_in_both_papers') if p['name'] == r['name on the list']]:
                z = e+max(a*k, 10)
                d.rectangle((e, y+26, z-(5 if z-e > 40 else 0), y+90), fill=c)
                e = z
            tw = t(e+22, y+80, f'${v:g} million', 66, 760, INK if c == GRAY else c, width=dx-e-50)
        else:
            t(bx, y+78, 'no sum on the list', 60, 500, SEC)
        if c == GRAY:
            t(bx+(e-bx+22+tw+44 if v else 590), y+80, r['what for, in short'], 56, 480, SEC, width=RR-e-22-tw-44)
        else:
            t(bx, y+146, r['what for, in short'], 56, 480, SEC, width=dx-bx-40)
        if r['days before the list']:
            t(dx, y+78, say(r['earliest public day we found']), 60, 720, c, width=RR-dx)
            t(dx, y+148, f"{r['days before the list']} days before", 54, 480, SEC, width=RR-dx)

    t(L, y, 'Already on the State Department’s page', 66, 780, RUST)
    t(dx, y, 'public by', 60, 720, RUST)
    y += 30
    for r in yes:
        row(r, RUST)
        y += 170
    d.line((L, y, RR, y), fill=LINE, width=3)
    y += 92
    kn = t(L, y, 'Not on that page', 66, 780, SEC)
    t(L+kn+40, y, 'whether they were public earlier, we don’t know', 56, 480, SEC)
    y += 30
    for r in no:
        row(r, GRAY)
        y += 116

    # 2 the two papers
    d.line((L, y, RR, y), fill=INK, width=5)
    y += 98
    k2 = t(L, y, '2  The bank Ficohsa’s promise in both papers', 76, 780)
    lx = L+k2+130
    d.rectangle((lx, y-50, lx+60, y+10), fill=TINT)
    t(lx+82, y, 'the same words, marked by us', 58, 500, SEC, width=RR-lx-82)
    y += 46
    cw, gap = 1670, 60
    ends = []
    for i in (0, 1):
        x = L+i*(cw+gap)
        ends.append((x, B[i], words(x+44, y+206, '“'+B[i]['the words']+'”', same(B[i]['the words'], B[1-i]['the words']), 66, 90, cw-88)))
    b = max(e for *_, e in ends)+58
    for x, r, e in ends:
        d.rectangle((x, y, x+cw, b), outline='#bdb6a6', width=4)
        t(x+44, y+96, f"{say(r['day'])}: {r['paper'].replace('the ', '', 1)}", 60, 740, RUST if x == L else INK, width=cw-88)
    y = b+104
    f = B[2]['the words'].split()
    at = {i for i, s in enumerate(f) if s == 'reiterated'}
    need(len(at) == 1 and f[1] == 'yesterday', 'the bank’s word')
    t(L, y, f"{say(B[2]['day'])}, the bank itself:", 60, 740)
    y = words(L, y+108, '“'+' '.join(f[:f.index('portfolio')+1])+' ...”', at, 90, 116, RR-L, w=560, red=True)

    # 3 Meta
    y += 62
    d.line((L, y, RR, y), fill=INK, width=5)
    y += 98
    last = int(M[-1]['days after the e-mail'])
    t(L, y, f'3  Meta’s promise was the oldest: {last} days', 76, 780)
    ly = y+222
    x0, x1 = L+28, RR-28
    d.line((x0, ly, x1, ly), fill=RUST, width=14)
    for r in M:
        x = x0+(x1-x0)*int(r['days after the e-mail'])/last
        end = r is M[-1]
        t(RR if end else x-28, ly-122, say(r['day']), 60, 720, a='r' if end else 'l')
        t(RR if end else x-28, ly-54, r['what'], 54, 480, SEC, a='r' if end else 'l')
        d.ellipse((x-28, ly-28, x+28, ly+28), fill=RUST)
    y = ly+68
    d.line((L, y, RR, y), fill=INK, width=5)
    y += 10
    for s, wt, col in (('None of the nine was on Harris’s list before this one, of February 2023. No paper here shows a dollar counted twice.', 620, INK),
                       ('The list gives the sums, some as “more than”, and we added them. $490 million is planned growth in a bank’s loans.', 620, INK),
                       ('Sources: White House. State Department page, saved by the Internet Archive. Ficohsa. EFE. Partnership for Central America. USAID Files.', 450, MUTE)):
        y += 72
        t(L, y, s, 56, wt, col, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size, round(p.height/p.width, 3))
