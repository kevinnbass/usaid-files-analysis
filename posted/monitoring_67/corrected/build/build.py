#!/usr/bin/env python3
"""build.py: draws the two images of the monitoring figure (posted/monitoring_67/) from record.tsv only: every string drawn is a
record row or a part of one; layout constants are the only other input. Renders monitoring_67_1.png (image 1 of 2) and
monitoring_67_2.png (image 2 of 2), each 3000 wide (1250 CSS pixels at device scale 2.4, full page), writes the HTML each is
rendered from and elements.tsv (every text element drawn, with the record id it comes from).
Repackaged for the analysis repository from the drawing lane's scripts/build.py. The page (HTML and CSS) is the lane's, byte for
byte; what changed: the arguments below; the output names (the lane wrote figure.png and figure_2.png, with 1600-, 1200- and
560-wide copies, which are left out here); the browser is chosen by --browser; nothing is overwritten.
Run:  python3 -I -B posted/monitoring_67/build/build.py [--record <record.tsv>] --out <new folder> [--browser chromium|chrome]
  --record   default: inputs/record.tsv beside this file (the record the pictures were drawn from)
  --out      a folder that does not hold the outputs yet (refused if it does)
  --browser  chrome (default): the installed Google Chrome through Playwright; chromium: Playwright's own Chromium
Needs Python with playwright and Pillow, and the Inter font installed where the browser finds it (REPRODUCE.md).
"""
import argparse, hashlib, json
import csv, html, os, re, sys, tempfile
from pathlib import Path
csv.field_size_limit(10**9)
HERE = Path(__file__).resolve().parent
_ap = argparse.ArgumentParser(description='draw the two images of the monitoring figure from record.tsv')
_ap.add_argument('--record', default=str(HERE / 'inputs' / 'record.tsv'))
_ap.add_argument('--out', required=__name__ == '__main__')
_ap.add_argument('--browser', choices=('chromium', 'chrome'), default='chrome')
_ARGS = _ap.parse_args() if __name__ == '__main__' else None
REC = Path(_ARGS.record) if _ARGS else HERE / 'inputs' / 'record.tsv'
OUT = Path(os.path.abspath(_ARGS.out)) if _ARGS else None
NAMES = ((1, 'monitoring_67_1'), (2, 'monitoring_67_2'))
BROWSER_VERSION = ['']
W = 1250
SCALE = 2.4
IMG1 = ('social', 'news')
INK, INK2, INK3 = '#191919', '#55554f', '#76766e'
PAPER, CARD = '#f6f3ee', '#ecebe5'
RED = '#c62f2b'
ACC = '#0e3d7e'
GRADE = {'paid_for': '#0e3d7e', 'done': '#1b64be', 'proposed': '#338ced', 'discussed': '#84b9f3'}
ORDER = ['social', 'news', 'hate', 'politicians', 'actors', 'elections', 'general', 'notsaid']
ELS = []   # (element id, text, record id, part)
HOLD = {'general': 8.828125}   # CSS px (565/64, the group's measured loss) under a group's rows, by style: the Mali row lost its note (corrected build); this keeps the group's
                           # height, so nothing below it moves and image 2 keeps its 7015 pixels


def load(p):
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


CUR = ['monitoring_67_1.png']


def e(eid, text, rid, part='whole', tag='span', cls='', wrap=None):
    ELS.append((CUR[0], eid, text, rid, part))
    shown = wrap(text) if wrap else text
    c = f' class="{cls}"' if cls else ''
    return f'<{tag}{c} data-el="{eid}">{html.escape(shown, quote=False)}</{tag}>'


CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;background:{PAPER};font-family:Inter,sans-serif;color:{INK};-webkit-font-smoothing:antialiased}}
body{{padding:30px 36px 24px}}
.kicker{{font-size:13px;font-weight:650;letter-spacing:.14em;color:{INK3}}}
h1{{font-size:36px;line-height:1.13;font-weight:780;letter-spacing:-.012em;margin:8px 0 9px;max-width:1420px}}
.sub{{font-size:16px;line-height:1.4;color:{INK2};max-width:1400px}}
.strip{{display:grid;grid-template-columns:1.05fr .75fr 1.25fr 1.35fr;gap:26px;margin:16px 0 6px;align-items:start}}
.sh{{font-size:12px;font-weight:750;letter-spacing:.1em;color:{INK3};border-top:3px solid #b9b4aa;padding-top:7px;margin-bottom:8px}}
.sh.on{{border-top:5px solid {ACC};color:{ACC}}}
.big{{font-size:76px;font-weight:820;line-height:.95;color:{ACC};letter-spacing:-.02em}}
.lab{{font-size:14px;line-height:1.3;color:{INK};margin-top:6px}}
.gb{{display:flex;height:14px;gap:2px;margin:4px 0 6px}}
.gb i{{display:block;height:14px;border-radius:2px}}
.gl{{font-size:13px;line-height:1.55;color:{INK2}}}
.gl b{{color:{INK};font-weight:750}}
.sw{{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}}
.fit{{font-size:13px;color:{INK2};margin-top:4px}}
.hb{{display:grid;grid-template-columns:200px 1fr 30px;align-items:center;gap:8px;margin:3px 0;font-size:13.5px}}
.hb .bn{{text-align:right;color:{INK}}}
.hb .bt{{height:13px;background:#dcd8cf;border-radius:2px;position:relative}}
.hb .bt i{{position:absolute;left:0;top:0;height:13px;border-radius:2px;background:{ACC}}}
.hb .bv{{font-weight:750}}
.hb.c{{grid-template-columns:130px 1fr 26px}}
.ones{{font-size:12.5px;line-height:1.45;color:{INK2};margin-top:6px}}
.ones b{{color:{INK};font-weight:700}}
.snote{{font-size:12px;line-height:1.4;color:{INK3};margin-top:6px}}
.strip2{{display:grid;grid-template-columns:.6fr 1.4fr;gap:26px;margin:14px 0 4px;align-items:start;max-width:900px}}
.legend{{font-size:13px;color:{INK2};margin:14px 0 0;display:flex;gap:28px;flex-wrap:wrap}}
.legend .rk{{display:inline-block;width:4px;height:13px;background:{RED};margin-right:7px;vertical-align:-2px}}
.grp{{margin-top:18px}}
.gh{{display:flex;align-items:baseline;gap:12px;border-bottom:2px solid {INK};padding-bottom:4px;margin-bottom:9px}}
.gh .gn{{font-size:26px;font-weight:820;color:{ACC}}}
.gh .gt{{font-size:18px;font-weight:780;letter-spacing:.06em;text-transform:uppercase}}
.gh .gd{{font-size:13px;color:{INK3}}}
.rows{{column-count:3;column-gap:12px}}
.r{{break-inside:avoid;background:{CARD};border-radius:5px;padding:8px 11px 7px;margin:0 0 8px;border-left:4px solid {CARD}}}
.r.red{{border-left-color:{RED}}}
.r .pl{{font-size:12.5px;font-weight:780;letter-spacing:.07em;text-transform:uppercase;color:{INK}}}
.r .q{{display:block;font-size:15.5px;line-height:1.36;margin-top:2px}}
.r .q2{{display:block;font-size:14px;line-height:1.34;margin-top:4px;color:{INK}}}
.r .q2.red{{color:{RED}}}
.r .nt{{display:block;font-size:12px;line-height:1.3;color:{INK2};font-style:italic;margin-top:3px}}
.r .meta{{display:block;font-size:11.5px;line-height:1.3;color:{INK3};margin-top:4px}}
.r .also{{color:{ACC};font-weight:650}}
footer{{margin-top:16px;border-top:1.5px solid #cfcac0;padding-top:10px;font-size:13px;line-height:1.45;color:{INK2}}}
footer b{{color:{INK}}}
footer .src{{margin-top:5px;color:{INK3};font-size:12px}}
"""


def page(rec, img):
    by = {r['id']: r for r in rec}
    T = lambda i: by[i]['text']
    acts = sorted({r['id'].split('.')[1] for r in rec if r['id'].startswith('a.')})
    out = []
    sfx = '' if img == 1 else '2'
    out.append(e('t.kicker' + sfx, T('t.kicker' + sfx), 't.kicker' + sfx, tag='div', cls='kicker'))
    out.append(e('t.title' + sfx, T('t.title' + sfx), 't.title' + sfx, tag='h1'))
    out.append(e('t.sub' + sfx, T('t.sub' + sfx), 't.sub' + sfx, tag='div', cls='sub'))
    # strip
    k1 = len(ELS)
    s1 = [e('t.strip1.h', T('t.strip1.h'), 't.strip1.h', tag='div', cls='sh')]
    tot = int(T('n.t2'))
    bars = ''.join(f'<i style="width:{100 * int(T("n.t2." + k)) / tot:.2f}%;background:{GRADE[k]}"></i>' for k in GRADE)
    s1.append(f'<div class="gb">{bars}</div><div class="gl">')
    for k in GRADE:
        s1.append(f'<span class="sw" style="background:{GRADE[k]}"></span>' + e(f'n.t2.{k}', T(f'n.t2.{k}'), f'n.t2.{k}', tag='b') + ' '
                  + e(f'n.t2.{k}.lab', k.replace('_', ' '), f'n.t2.{k}', part='grade') + '<br>')
    s1.append('</div>' + e('t.strip1.fit', T('t.strip1.fit'), 't.strip1.fit', tag='div', cls='fit'))
    k1e = len(ELS)
    s2 = [e('t.strip2.h', T('t.strip2.h'), 't.strip2.h', tag='div', cls='sh on'), e('t.strip2.n', T('t.strip2.n'), 't.strip2.n', tag='div', cls='big'),
          e('t.strip2.lab', T('t.strip2.lab'), 't.strip2.lab', tag='div', cls='lab')]
    s3 = [e('t.strip3.h', T('t.strip3.h'), 't.strip3.h', tag='div', cls='sh on')]
    cn = {k: int(T(f'n.class.{k}')) for k in ORDER}
    gorder = sorted(ORDER, key=lambda k: (-cn[k], ORDER.index(k)))
    mx = max(cn.values())
    for k in gorder:
        s3.append(f'<div class="hb">{e(f"c.{k}.bar", T(f"c.{k}.label"), f"c.{k}.label", cls="bn")}<div class="bt"><i style="width:{100 * cn[k] / mx:.1f}%"></i></div>'
                  f'{e(f"n.class.{k}.bar", str(cn[k]), f"n.class.{k}", cls="bv")}</div>')
    k4 = len(ELS)
    s4 = [e('t.strip4.h', T('t.strip4.h'), 't.strip4.h', tag='div', cls='sh')]
    places = sorted([r for r in rec if re.fullmatch(r'n\.u\.place\d+', r['id'])], key=lambda r: int(r['id'][9:]))
    pmx = max(int(r['text'].split('\t')[1]) for r in places)
    ones = {}
    for r in places:
        name, n = r['text'].split('\t'); n = int(n)
        if n >= 3:
            s4.append(f'<div class="hb c">{e(r["id"] + ".name", name, r["id"], "name", cls="bn")}<div class="bt"><i style="width:{100 * n / pmx:.1f}%;background:#4f6f99"></i></div>'
                      f'{e(r["id"] + ".n", str(n), r["id"], "n", cls="bv")}</div>')
        else:
            ones.setdefault(n, []).append(r)
    for n in sorted(ones, reverse=True):
        s4.append('<div class="ones">' + e(f'n.u.each{n}', str(n), f'n.u.each{n}', part='bucket', tag='b') + ' each: '
                  + ', '.join(e(r['id'] + '.name', r['text'].split('\t')[0], r['id'], 'name') for r in ones[n]) + '</div>')
    s4.append(e('t.strip4.note', T('t.strip4.note'), 't.strip4.note', tag='div', cls='snote'))
    if img == 2:
        del ELS[k4:]
        del ELS[k1:k1e]
    if img == 1:
        out.append('<div class="strip">' + ''.join('<div>' + ''.join(x) + '</div>' for x in (s1, s2, s3, s4)) + '</div>')
    else:
        out.append('<div class="strip2">' + ''.join('<div>' + ''.join(x) + '</div>' for x in (s2, s3)) + '</div>')
    red_leg = ('<span><span class="rk"></span>' + e('t.legend.red', T('t.legend.red'), 't.legend.red') + '</span>') if img == 1 else ''
    out.append('<div class="legend">' + red_leg + e('t.legend.class', T('t.legend.class'), 't.legend.class') + '</div>')
    # groups
    def pkey(i):
        p = T(f'a.{i}.place')
        return (p in ('Global', 'No place named') or not any(c.isupper() for c in p[:1]) or p in ('Asia; E&E', 'Europe and Eurasia', 'Southeast Asia; SEA', 'Southeast Asia'), p)
    for k in [k for k in gorder if (k in IMG1) == (img == 1)]:
        mem = sorted([i for i in acts if T(f'a.{i}.class') == k], key=pkey)
        if not mem:
            continue
        out.append(f'<div class="grp"><div class="gh">{e(f"n.class.{k}", str(cn[k]), f"n.class.{k}", cls="gn")}{e(f"c.{k}.label", T(f"c.{k}.label"), f"c.{k}.label", cls="gt")}'
                   f'{e(f"c.{k}.def", T(f"c.{k}.def"), f"c.{k}.def", cls="gd")}</div><div class="rows"' + (f' style="padding-bottom:{HOLD[k]}px"' if k in HOLD else '') + '>')
        for i in mem:
            red = f'a.{i}.q2' in by and by[f'a.{i}.q2']['kind'] == 'quotation_red'
            h = [e(f'a.{i}.place', T(f'a.{i}.place'), f'a.{i}.place', cls='pl'),
                 e(f'a.{i}.q', T(f'a.{i}.q'), f'a.{i}.q', cls='q', wrap=lambda s: f'"{s}"')]
            if f'a.{i}.q2' in by:
                h.append(e(f'a.{i}.q2', T(f'a.{i}.q2'), f'a.{i}.q2', cls='q2 red' if red else 'q2', wrap=lambda s: f'Same passage: "{s}"'))
            if f'a.{i}.paid' in by:   # the data owner's line under the quotation
                h.append(e(f'a.{i}.paid', T(f'a.{i}.paid'), f'a.{i}.paid', cls='nt'))
            if f'a.{i}.note' in by:
                h.append(e(f'a.{i}.note', T(f'a.{i}.note'), f'a.{i}.note', cls='nt'))
            if f'a.{i}.prog' in by:
                h.append(e(f'a.{i}.prog', T(f'a.{i}.prog'), f'a.{i}.prog', cls='nt'))
            others = [t for t in T(f'a.{i}.tags').split() if t != k]
            meta = ''
            if others:
                meta += e(f'a.{i}.also', 'also names ' + ', '.join(T(f'c.{t}.also') for t in others), f'a.{i}.tags', part='also', cls='also') + ' · '
            meta += e(f'a.{i}.doc', T(f'a.{i}.doc'), f'a.{i}.doc')
            h.append(f'<span class="meta">{meta}</span>')
            out.append(f'<div class="r{" red" if red else ""}">' + ''.join(h) + '</div>')
        out.append('</div></div>')
    f = ['<footer><div>' + e('t.foot.selection', T('t.foot.selection'), 't.foot.selection', tag='b') + ' '
         + ' '.join(e(x, T(x), x) for x in ('t.foot.passage', 't.foot.programs', 't.foot.t6', 't.foot.grades', 't.foot.classes')) + '</div>'
         + e('t.foot.src', T('t.foot.src'), 't.foot.src', tag='div', cls='src') + '</footer>']
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>USAID Files: monitoring roster</title><style>{CSS}</style></head>'
            f'<body>{"".join(out)}{"".join(f)}</body></html>')


def render(url, png):
    pw_home = tempfile.mkdtemp(prefix='pw-')     # the browser's own home and temporary folder (a short path: its socket lives there)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(env=dict(os.environ, HOME=pw_home, TMPDIR=pw_home),
                                **({'channel': 'chrome'} if not _ARGS or _ARGS.browser == 'chrome' else {}))
        BROWSER_VERSION[0] = br.version
        pg = br.new_page(viewport={'width': W, 'height': 900}, device_scale_factor=SCALE)
        pg.goto(url); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        h = pg.evaluate('document.body.scrollHeight')
        ov = pg.evaluate('Array.from(document.querySelectorAll("[data-el]")).filter(x=>x.scrollWidth>x.clientWidth+1 && getComputedStyle(x).overflow!="visible").length')
        pg.screenshot(path=str(png), full_page=True)
        br.close()
    return h, ov


if __name__ == '__main__':
    rec = load(REC)
    if any((OUT / f'{n}{x}').exists() for _, n in NAMES for x in ('.png', '.html')) or (OUT / 'elements.tsv').exists():
        sys.exit(f'STOP: {OUT} already holds the outputs; nothing is overwritten')
    OUT.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    info = {}
    for img, name in NAMES:
        CUR[0] = name + '.png'
        doc = page(rec, img)
        (OUT / f'{name}.html').write_text(doc, encoding='utf-8')
        h, ov = render((OUT / f'{name}.html').as_uri(), OUT / f'{name}.png')
        with Image.open(OUT / f'{name}.png') as im:
            size = im.size
        info[name] = {'css height': h, 'overflow': ov, 'size': list(size),
                      'sha256': hashlib.sha256((OUT / f'{name}.png').read_bytes()).hexdigest()}
    with open(OUT / 'elements.tsv', 'w', encoding='utf-8', newline='') as fo:
        w = csv.writer(fo, delimiter='\t', lineterminator='\n')
        w.writerow(['image', 'element', 'text', 'record_id', 'part'])
        for row in ELS:
            w.writerow(row)
    print(json.dumps({'images': info, 'elements': len(ELS), 'browser': BROWSER_VERSION[0], 'written to': str(OUT)}))
