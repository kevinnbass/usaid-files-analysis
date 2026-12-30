"""Draws CARD.png and three previews: one official's words, day by day, around two elections, and the memo's paragraph."""
import csv
import sys
from datetime import date
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RUST, GREEN = '#faf9f5', '#141413', '#4a4843', '#6f6b62', '#b23a14', '#2f6b4a'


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

    def para(x, y, s, width, size=56, w=500, c=INK, serif=False, lead=1.2, a='l'):
        line = ''
        for word in s.split(' ')+[None]:
            new = (line+' '+word).strip() if word is not None else None
            if new is None or d.textlength(new, font=font(size, w, serif)) > width:
                t(x, y, line, size, w, c, a, serif)
                y += round(size*lead)
                line = word
            else:
                line = new
        return y

    def crop(name, x, y, width):
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            h = round(z.height*width/z.width)
            z = z.resize((width-6, h-6), Image.Resampling.LANCZOS)
        d.rectangle((x, y, x+width, y+h), fill='#bdb6a6')
        im.paste(z, (x+3, y+3))
        return y+h

    R = {r['key']: r for r in table('day_by_day')}
    V = table('two_elections')
    say = {k: '“'+r['words on the card']+'”' for k, r in R.items()}
    day = {k: date.fromisoformat(r['day']) for k, r in R.items() if r['day']}
    vote = [date.fromisoformat(v['day']) for v in V]
    size = 212
    while d.textlength('The USAID official who wrote “without', font=font(size, 600, True)) > RR-L:
        size -= 1
    z = t(L, 200, 'The USAID official who wrote ', size, 600, serif=True)
    t(L+z, 200, '“without', size, 600, RUST, serif=True)
    z = t(L, 400, 'any leaks!”', size, 600, RUST, serif=True)
    t(L+z, 400, ' now works for California.', size, 600, serif=True)
    t(L, 508, 'Vera Zakem led USAID’s council on disinformation. What she and the papers say, August 2022 to February 2025.', 64, 450, SEC, width=RR-L)
    d.line((L, 552, RR, 552), fill=INK, width=4)

    TX, DOT = 760, L+16

    def when(k, y, note=()):
        d.ellipse((DOT-17, y-40, DOT+17, y-6), fill=INK)
        t(L+66, y, R[k]['day in words'], 66, 760)
        for i, s in enumerate(note):
            t(L+66, y+68+i*62, s, 52, 480, SEC)

    def election(i, y):
        d.line((L, y, RR, y), fill=GREEN, width=9)
        s = V[i]['day in words']+': '+V[i]['election']
        n = d.textlength(s, font=font(64, 760))
        d.rectangle((TX-24, y-46, TX+n+24, y+46), fill=PAPER)
        t(TX, y+23, s, 64, 760, GREEN)

    def days(k):
        n = (vote[0]-day[k]).days
        return (f'{abs(n)} days', 'before the vote' if n > 0 else 'after the vote')

    # 1 the words around the midterms
    t(L, 650, '1  Before and after the midterms: no leaks, no “info” in her title', 78, 780)
    y0 = 766
    y = y0
    when('august', y, days('august'))
    t(TX, y, 'Her direct boss worries about announcing '+say['boss']+'. She answers:', 58, 480, SEC, width=RR-TX)
    t(TX, y+94, say['august'], 90, 560, serif=True, width=RR-TX)
    y += 236
    when('avoid', y, days('avoid'))
    t(TX, y, 'On starting the council. Its first meetings are planned for October, before the vote.', 58, 480, SEC, width=RR-TX)
    t(TX, y+90, say['avoid'], 90, 560, serif=True, width=RR-TX)
    z = t(TX, y+178, say['benign'], 78, 560, serif=True)
    z += t(TX+z+36, y+178, 'Six minutes later:', 58, 480, SEC)+36
    t(TX+z+22, y+178, say['away'], 78, 560, serif=True, width=RR-TX-z-22)
    y += 322
    when('leaks', y, days('leaks'))
    t(TX, y, 'The White House had sent USAID a news story about federal misinformation projects.', 58, 480, SEC, width=RR-TX)
    t(TX, y+68, 'She answers her colleagues. DHS is the Department of Homeland Security.', 58, 480, SEC, width=RR-TX)
    b = crop('email.png', TX, y+100, RR-TX)
    y = b+86
    election(0, y)
    y += 128
    when('title', y, days('title'))
    t(TX, y, 'To a colleague, on her new job title:', 58, 480, SEC)
    t(TX, y+90, say['title'], 90, 560, serif=True, width=RR-TX)
    t(TX, y+178, say['risk'], 78, 560, serif=True, width=RR-TX)
    t(TX, y+254, 'It becomes Chief Digital Democracy and Rights Officer, also to give her more weight in Washington.', 58, 480, SEC, width=RR-TX)
    d.line((DOT, y0-23, DOT, y-23), fill=INK, width=4)
    y += 306

    # 2 the memo
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 92
    t(L, y, '2  A year later: she backs keeping a paper on this work inside the government', 78, 780, width=RR-L)
    y += 40
    b = crop('memo.png', L, y, 2500)
    x = L+2500+56
    y += 54
    t(x, y, R['memo']['day in words'], 66, 760)
    y = para(x, y+70, 'A memo weighs a paper that explains the work, planned for June 2024. She is to lead it.', RR-x, 56, 480, SEC, lead=1.17)+22
    t(x, y, 'Whose words?', 58, 760)
    y = para(x, y+68, 'USAID’s planning office’s, not hers. It wants the paper public. She is the only supporter of this option that it names.', RR-x, 56, 480, SEC, lead=1.17)
    y = max(b, y-46)+44

    # 3 the House, the second election, California
    n = (day['house']-day['memo']).days
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 92
    z = t(L, y, '3  She tells House staff: we work only abroad', 78, 780)
    t(RR, y, R['house']['day in words']+f', {n} days after the memo', 58, 480, SEC, a='r', width=RR-L-z-60)
    t(L+66, y+102, say['house'], 90, 560, serif=True, width=RR-L-66)
    y += 200
    election(1, y)
    y += 130
    z = t(L, y, '4  In 2025 Governor Gavin Newsom gives her a job', 78, 780)
    t(RR, y, R['newsom']['day in words'], 58, 480, SEC, a='r', width=RR-L-z-60)
    t(L+66, y+102, 'California’s '+R['newsom']['words on the card']+', '+R['pay']['words on the card']+' a year', 90, 560, serif=True, width=RR-L-66)
    y += 160
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, wt, col in (('Nothing here shows her working on an American election. The e-mail doesn’t say what could leak.', 640, INK),
                       ('The memo names no election; June 2024 was five months before one. It isn’t signed: what was decided isn’t known.', 640, INK),
                       ('No paper here shows that Newsom knew of the e-mail. It came out in 2026.', 640, INK),
                       ('The words to House staff stand in USAID’s notes. Dashed line: something is left out there. The marks are ours.', 450, SEC),
                       ('Sources: USAID Files, usaid.gov, 2026; the governor’s release of Feb. 13, 2025. The state’s site still had her in the job on Dec. 29, 2026.', 450, MUTE)):
        y += 70
        t(L, y, s, 60, wt, col, width=RR-L)
    return im.crop((0, 0, W, int(y+52)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size, round(p.height/p.width, 3))
