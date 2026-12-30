"""Draws CARD.png and three previews: the slide, the talk, the test day by day, and the words of USAID on repetition."""
import csv
import sys
from datetime import date
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GREEN, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2f6b4a', '#e9b79f', '#ffe27a'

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


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=True, mark=''):
        """words in lines no wider than width; the words of mark stand on yellow"""
        words, f, line, lines = s.split(), font(size, w, serif), [], []
        a = b = -1
        if mark:
            m = mark.split()
            hits = [i for i in range(len(words)) if words[i:i+len(m)] == m]
            need(len(hits) == 1, 'mark: '+mark)
            a, b = hits[0], hits[0]+len(m)
        for i, z in enumerate(words):
            if line and d.textlength(' '.join(words[line[0]:i+1]), font=f) > width:
                lines.append(line)
                line = []
            line.append(i)
        for line in lines+[line]:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y-size*.86, x2+8, y+size*.28), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    S, P, Y, R = [table(n) for n in ('the_sentences', 'the_same_test_in_six_papers', 'the_test_day_by_day', 'the_request')]
    q = {r['key']: r['its words'] for r in S}
    need([r['has the words No overall effect'] for r in P] == ['yes']+['no']*5, 'one paper of six has the words')
    need('83 percent increase' in q['script'] and q['none'] == 'No overall effect.', 'the two passages')
    with (ROOT/'build/crops/yellow.tsv').open(encoding='utf-8') as f:
        yellow = list(csv.DictReader(f, delimiter='\t'))

    def cut(n, x, y, pad=0):
        """a cut-out of the original page with the yellow of the table laid over it"""
        with Image.open(ROOT/'build/crops'/(n+'.png')) as c:
            c = c.convert('RGB')
        o = Image.new('RGB', c.size, '#ffffff')
        g = ImageDraw.Draw(o)
        for r in yellow:
            if r['cut'] == n:
                g.rectangle([int(r[k]) for k in ('left', 'top', 'right', 'bottom')], fill=MARK)
        d.rectangle((x, y, x+c.width+pad-1, y+c.height-1), fill='#ffffff')
        im.paste(ImageChops.multiply(c, o), (x+pad, y))
        d.rectangle((x, y, x+c.width+pad-1, y+c.height-1), outline='#8d877a', width=4)
        return y+c.height

    t(L, 226, 'USAID bought ads praising USAID.', 222, 600, serif=True, width=RR-L)
    t(L, 446, 'Its own test found “No overall effect”', 222, 600, RUST, serif=True, width=RR-L)
    para(L, 556, 'Kenya, 2022. The ads told people there how USAID was helping them.', 72, RR-L, 520, SEC, 1.25, serif=False)
    d.line((L, 612, RR, 612), fill=INK, width=4)

    # 1: the slide, as wide as the card allows
    y = 706
    t(L, y, '1  USAID’s slide on the test, for a meeting on February 1, 2023', 82, 780, width=RR-L)
    low = cut('slide', L, y+40)
    X2 = L+2250+80
    need('did not yield a significant effect on most variables' in q['draft'], 'the draft report')
    t(X2, y+120, 'A draft of USAID’s report', 72, 640, SEC, width=RR-X2)
    para(X2, y+240, 'The test “did not yield a significant effect on most variables, possibly because of the short timeline of the campaign.”', 100, RR-X2, 560, INK, 1.22, mark='“did not yield a significant effect on most variables,')
    need(low > y+240, 'the slide')

    # 2: the talk
    y = low+46
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 98
    t(L, y, '2  The talk written for Samantha Power, who ran USAID, July 23, 2024', 82, 780, width=RR-L)
    low = cut('script', L, y+40, 34)
    X2 = L+1654+76
    t(X2, y+190, '“an 83 percent increase”', 176, 620, INK, serif=True, width=RR-X2)
    para(X2, y+330, '“No overall effect” isn’t in the talk.', 84, RR-X2, 720, RUST, 1.2, serif=False)
    need(q['reach'].startswith('In just two weeks') and 'six-week period' in q['sixweeks'], 'two weeks and six')
    para(X2, y+490, 'The “just two weeks” were the test. The ads for the millions ran about six weeks.', 76, RR-X2, 560, INK, 1.24, serif=False)
    need('As a result' in q['script'], 'the leap')
    para(X2, y+730, 'The talk goes from the millions to the 83 percent with “As a result”.', 76, RR-X2, 560, INK, 1.24, serif=False)
    y = low+46

    # 3: day by day
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+98, '3  The survey was over before the ads for the millions began', 82, 780, width=RR-L)
    days = [(date.fromisoformat(r['first day']), date.fromisoformat(r['last day'])) for r in Y]
    need(days[2][1] < days[3][0], 'the survey ended first')
    x0 = 1640
    k = (RR-x0)/((days[3][1]-days[0][0]).days+1)
    at = lambda v: round(x0+k*(v-days[0][0]).days)
    n = [int(r['people'] or 0) for r in Y]
    words = [f'{n[0]:,} people are surveyed', 'The ads are aimed at half of them', f'{n[2]:,} are surveyed again', f'Ads for all of Kenya: {n[3]/1e6:.1f} million*']
    short = lambda v: v.strftime('%b')+f' {v.day}'
    full = lambda v: short(v)+f', {v.year}'
    yy = y+130
    for i, (a, b) in enumerate(days):
        c = RUST if i == 3 else GREEN
        x, z = at(a), at(b)+round(k)
        d.line((L, yy+104, RR, yy+104), fill=RULE, width=3)
        d.rectangle((x, yy+8, z, yy+94), fill=c)
        t(L, yy+76, words[i], 80, 680, c, width=x0-L-40)
        s = f'{short(a) if a.year == b.year else full(a)} to {full(b)}'
        if i == 3:
            t((x+z)//2, yy+75, s, 72, 700, '#ffffff', a='m')
        else:
            t(z+24, yy+75, s, 72, 640, INK)
        yy += 108
    t(L, yy+64, 'Dates from the slides with the test. Another version says that the ads for the millions began on December 2.', 60, 500, SEC, width=RR-L)
    y = yy+100

    # 4: the answer, in the words of the slides and of the report
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+98, '4  USAID’s answer: repeat it', 82, 780, width=RR-L)
    X2 = 1500
    a, b, c = q['drum1'], q['illusory'], q['drum2']
    m = 'the more a person sees a piece of information, the more likely they are to believe it’s true.'
    e = 'USAID must create a constant drumbeat of positive, fact-based messages'
    need(m in b and e in c, 'the two sentences of the report')
    t(L, y+184, 'The same slides, 2023', 60, 640, SEC)
    t(X2, y+184, 'The final report, October 1, 2024', 60, 640, SEC)
    y1 = para(L, y+286, '“'+a+'”', 80, X2-L-90, 540, lh=1.15, mark='constant drumbeat')
    y2 = para(X2, y+286, '“… '+m+' That tells us that '+e+' …”', 80, RR-X2, 540, lh=1.15, mark='constant drumbeat')
    y = max(y1, y2)-30
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 8
    need('44 percent' in q['aware'] and '83 percent' in q['aware'], 'the other survey')
    for s, col, z in (('It was small, $50,000 in all, and open: USAID’s name and Kenya’s arms were on the ads. The staff called two weeks too short. In another survey, Kenyans naming the U.S. as a giver of aid rose from 44 percent in 2021 to 83 percent in 2023; the report doesn’t show that the ads did it. No paper I have says that the ads were false or shows what Power said aloud.', INK, 60),
                      ('* Reached, by USAID’s count. Source: the USAID Files on usaid.gov; addresses on the page. The yellow is mine.', MUTE, 50)):
        y = para(L, y+z*1.14, s, z, RR-L, 520 if col == INK else 470, col, lh=1.2, serif=False)-z*1.2+16
    return im.crop((0, 0, W, int(y+50)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
