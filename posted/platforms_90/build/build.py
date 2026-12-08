#!/usr/bin/env python3
"""build.py: draws the two platform images from record.tsv only (every string on them is a record row; layout constants are the
only other input), renders platforms_90_1.png (image 1 of 2) and platforms_90_2.png (image 2 of 2), each 2600 wide and no taller
than 1.6 times that, writes the HTML each is rendered from, and elements.tsv (every text element drawn, with the record id it comes
from).
Repackaged for the analysis repository from the drawing lane's out/platforms/build.py. The page (HTML and CSS) is the lane's, byte for
byte; what changed: the arguments below; the output names (the lane wrote figure.png and figure_2.png, and 1200- and 560-wide copies,
which are left out here); the browser is chosen by --browser instead of the lane's fixed browser folder; nothing is overwritten.
Run:  python3 -I -B posted/platforms_90/build/build.py [--record <record.tsv>] [--out <folder>] [--browser chromium|chrome]
  --record   default: inputs/record.tsv beside this file (the record the published pictures were drawn from)
  --out      default: a new folder ./platforms_90_build (with -2, -3 ... added if it exists); refused if it already holds the outputs
  --browser  chromium (default): Playwright's own Chromium, as the drawing lane used; chrome: the installed Google Chrome
Needs Python with playwright and Pillow, and the Inter font installed where the browser finds it (REPRODUCE.md).
"""
import argparse, csv, hashlib, html, json, os, re, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
_ap = argparse.ArgumentParser(description='draw the two images of the platforms figure from record.tsv')
_ap.add_argument('--record', default=str(HERE / 'inputs' / 'record.tsv'))
_ap.add_argument('--out')
_ap.add_argument('--browser', choices=('chromium', 'chrome'), default='chromium')
_ARGS = _ap.parse_args() if __name__ == '__main__' else None


def _new_folder(base):
    p, n = base, 2
    while os.path.exists(p):
        p, n = f'{base}-{n}', n + 1
    return Path(p)


REC = Path(_ARGS.record) if _ARGS else HERE / 'inputs' / 'record.tsv'
OUT = (Path(os.path.abspath(_ARGS.out)) if _ARGS and _ARGS.out else _new_folder(os.path.abspath('platforms_90_build')))
NAMES = ((1, 'platforms_90_1'), (2, 'platforms_90_2'))
W = 1300                      # CSS pixels; rendered at device scale 2 -> 2600 wide
HMAX = int(W * 1.6)           # CSS pixels; 4160 tall at most
INK, INK2, INK3 = '#191919', '#55554f', '#76766e'
PAPER, CARD = '#f6f3ee', '#ecebe5'
RED = '#c62f2b'
GRADE = {'PAID FOR': '#0e3d7e', 'DONE': '#1b64be', 'PROPOSED': '#338ced', 'DISCUSSED': '#84b9f3'}   # the owner's ordinal blues
GROUP_KEYS = ['meta', 'goog', 'tw', 'none']


def load(p):
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def esc(s):
    return html.escape(s, quote=False)


def el(r, tag='span', cls='', inner=None):
    t = esc(r['text']) if inner is None else inner
    c = f' class="{cls}"' if cls else ''
    return f'<{tag}{c} data-el="{r["id"]}">{t}</{tag}>'


def lead_colon(r):
    """Bold the words up to the first colon of an extra line (its attribution), the rest plain."""
    t = r['text']
    i = t.find(':')
    return f'<b>{esc(t[:i + 1])}</b>{esc(t[i + 1:])}' if 0 < i < 110 else esc(t)


CSS = f"""
@page{{margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;background:{PAPER};font-family:Inter,sans-serif;color:{INK};-webkit-font-smoothing:antialiased}}
body{{padding:28px 34px 22px}}
.kicker{{font-size:12.5px;font-weight:600;letter-spacing:.14em;color:{INK3}}}
h1{{font-size:33px;line-height:1.14;font-weight:750;letter-spacing:-.012em;margin:7px 0 8px;max-width:1220px}}
.sub{{font-size:15px;line-height:1.4;color:{INK2};max-width:1200px}}
.strip{{display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:16px;margin:10px 0 4px}}
.striphead{{font-size:12.5px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:{INK3};margin-top:14px}}
.tile{{border-top:4px solid {INK};padding-top:7px}}
.tile{{border-top:3px solid #b9b4aa}}
.tile.on{{border-top:5px solid {INK}}}
.tile .n{{font-size:50px;font-weight:800;line-height:1;letter-spacing:-.02em}}
.tile .lab{{font-size:15px;font-weight:650;line-height:1.25;margin-top:4px}}
.bar{{display:flex;height:9px;margin:8px 0 5px;gap:2px}}
.bar i{{display:block;height:9px;border-radius:2px}}
.tile .g{{font-size:11px;color:{INK2};line-height:1.35;white-space:nowrap}}
.sw{{display:inline-block;width:9px;height:9px;border-radius:2px;margin:0 3px 0 0;vertical-align:-1px}}
.snote{{font-size:12px;color:{INK2};margin-top:6px}}
.sline{{font-size:14px;line-height:1.4;color:{INK};margin-top:10px;max-width:1200px}}
.sec{{margin-top:16px;border-top:1.5px solid #cfcac0;padding-top:10px}}
.sec h2{{font-size:19px;font-weight:750;line-height:1.2}}
.seccount{{font-size:12.5px;color:{INK2};margin-top:3px;max-width:1220px}}
.legend{{display:flex;flex-wrap:wrap;gap:4px 22px;margin:8px 0 2px;font-size:12px;color:{INK2}}}
.legend .lk{{display:inline-block;width:12px;height:12px;border-radius:2px;margin-right:6px;vertical-align:-2px}}
.legend .lk.hollow{{background:{PAPER};border:1.6px solid {GRADE['PROPOSED']}}}
.legend .lk.red{{width:4px;background:{RED};border-radius:1px}}
.grp{{margin-top:9px}}
.gh{{font-size:12.5px;font-weight:750;letter-spacing:.1em;color:{INK};border-bottom:1.5px solid {INK};padding-bottom:3px;margin-bottom:8px}}
.gh .gsub{{font-weight:500;letter-spacing:0;text-transform:none;color:{INK3};margin-left:8px;font-size:12px}}
.cards{{column-count:3;column-gap:12px}}
.band{{display:grid;grid-template-columns:2fr 1fr;gap:12px;margin-top:4px}}
.ph{{font-size:11px;font-weight:750;letter-spacing:.1em;text-transform:uppercase;color:{GRADE['DONE']};margin:2px 0 6px}}
.card{{break-inside:avoid;background:{CARD};border-radius:6px;padding:7px 10px 6px 12px;margin-bottom:7px;border-left:4px solid transparent}}
.card.red{{border-left-color:{RED}}}
.card.prop{{background:{PAPER};border:1.5px dashed #8f8b82;border-left:1.5px dashed #8f8b82}}
.top{{display:flex;justify-content:space-between;align-items:flex-start;gap:8px}}
.place{{font-size:11.5px;font-weight:750;letter-spacing:.06em;text-transform:uppercase;color:{INK}}}
.badge{{flex:none;font-size:9.5px;font-weight:750;letter-spacing:.07em;color:#fff;padding:2px 6px 1px;border-radius:3px;background:{GRADE['PAID FOR']}}}
.badge.done{{background:{GRADE['DONE']}}}
.badge.prop{{background:{PAPER};color:{GRADE['DONE']};border:1.5px solid {GRADE['PROPOSED']};padding:1px 5px 0}}
.date{{font-size:11px;font-weight:600;color:{INK3};line-height:1.3;margin-top:1px}}
.lead{{font-size:13px;font-weight:700;line-height:1.3;margin-top:4px}}
.q{{font-size:13px;line-height:1.29;color:#2a2a27;margin-top:2px}}
.x{{font-size:12px;line-height:1.28;margin-top:3px;color:{INK2}}}
.x.red{{color:{RED}}}
.x.red b{{color:{RED}}}
.x b{{color:{INK}}}
.tag{{font-size:11px;line-height:1.3;margin-top:4px;color:{INK2};background:#e0e7f1;border-radius:3px;padding:1px 6px;display:inline-block}}
.doc{{font-size:10.5px;color:{INK3};margin-top:4px;line-height:1.3}}
footer{{margin-top:6px;border-top:1.5px solid #cfcac0;padding-top:7px;font-size:11.6px;line-height:1.33;color:{INK2}}}
footer b{{color:{INK}}}
footer .src{{margin-top:4px;color:{INK3}}}
"""

JS = """
(()=>{const bad=[];
 document.querySelectorAll('[data-el]').forEach(e=>{if(e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).display!=='inline')bad.push(e.dataset.el+':w')});
 const h=document.documentElement.scrollHeight;
 if(h>%d)bad.push('page taller than 1.6 x width: '+h);
 document.body.setAttribute('data-overflow',bad.join('|')||'none');
 document.body.setAttribute('data-h',String(h));
 document.body.setAttribute('data-font',document.fonts.check('700 35px Inter')?'inter':'nofont');})()
""" % HMAX


def card_html(cid, by):
    rs = {k.split('.', 1)[1]: v for k, v in by.items() if k.startswith(cid + '.')}
    meta = json.loads(rs['meta']['text'])
    prop = meta['grade'] == 'proposed'
    cls = 'card' + (' prop' if prop else '') + (' red' if meta['red'] else '')
    b = rs['badge']['text']
    bcls = 'badge' + {'DONE': ' done', 'PROPOSED': ' prop'}.get(b, '')
    parts = [f'<div class="{cls}"><div class="top">{el(rs["place"], "span", "place")}{el(rs["badge"], "span", bcls)}</div>',
             el(rs['date'], 'div', 'date'), el(rs['lead'], 'div', 'lead'), el(rs['q'], 'div', 'q')]
    for k in sorted(k for k in rs if re.fullmatch(r'q\d', k)):
        parts.append(el(rs[k], 'div', 'q'))
    for k in sorted(k for k in rs if re.fullmatch(r'x\d', k)):
        r = rs[k]
        red = r['kind'] == 'red'
        parts.append(el(r, 'div', 'x red' if red else 'x', lead_colon(r) if r['kind'] in ('red', 'ctx', 'owner') else None))
    if 'also' in rs:
        parts.append(el(rs['also'], 'div', 'tag'))
    if 'tag' in rs:
        parts.append(el(rs['tag'], 'div', 'tag'))
    parts.append(el(rs['doc'], 'div', 'doc'))
    parts.append('</div>')
    return ''.join(parts)


def page(rec, img):
    by = {r['id']: r for r in rec if r['image'] == str(img)}
    k = f'i{img}'
    cards = sorted({r['id'].split('.')[0] for r in rec if r['image'] == str(img) and re.fullmatch(r'c\d\d\.meta', r['id'])})
    groups = {g: [] for g in GROUP_KEYS}
    KEYOF = {'Facebook, Instagram, WhatsApp (Meta)': 'meta', 'Google, YouTube': 'goog', 'Twitter': 'tw'}
    for c in cards:
        groups[KEYOF.get(json.loads(by[c + '.meta']['text'])['group'], 'none')].append(c)
    head = [el(by[f'{k}.kicker'], 'div', 'kicker'), el(by[f'{k}.title'], 'h1'),
            f'<p class="sub">{el(by[f"{k}.sub1"])} {el(by[f"{k}.sub2"])}</p>']
    tiles = []
    for g in (GROUP_KEYS if img == 1 else []):
        gm = re.findall(r'(\d+) (paid for|done|proposed|discussed)', by[f's{img}.{g}.g']['text'])
        segs = ''.join(f'<i style="width:{int(v) / 41 * 100:.2f}%;background:{GRADE[w.upper()]}"></i>' for v, w in gm if int(v))
        gtxt = ' \u00b7 '.join(f'<span class="sw" style="background:{GRADE[w.upper()]}"></span>{v} {w}' for v, w in gm)
        on = ' on' if groups[g] else ''
        tiles.append(f'<div class="tile {g}{on}">{el(by[f"s{img}.{g}.n"], "div", "n")}{el(by[f"s{img}.{g}.lab"], "div", "lab")}'
                     f'<div class="bar">{segs}</div>{el(by[f"s{img}.{g}.g"], "div", "g", gtxt)}</div>')
    if img == 1:
        head += [el(by[f'{k}.strip.head'], 'div', 'striphead'), f'<div class="strip">{"".join(tiles)}</div>', el(by[f'{k}.strip.note'], 'div', 'snote')]
    else:
        head += [el(by[f'{k}.strip.line'], 'div', 'sline')]
    leg = (f'<span><i class="lk" style="background:{GRADE["PAID FOR"]}"></i>{el(by[f"{k}.lg.paid"])}</span>'
           f'<span><i class="lk" style="background:{GRADE["DONE"]}"></i>{el(by[f"{k}.lg.done"])}</span>'
           f'<span><i class="lk hollow"></i>{el(by[f"{k}.lg.prop"])}</span>'
           f'<span><i class="lk red"></i>{el(by[f"{k}.lg.red"])}</span>')
    head += [f'<div class="sec">{el(by[f"{k}.sec"], "h2")}{el(by[f"{k}.rule"], "div", "seccount")}<div class="legend">{leg}</div></div>']

    def prop_of(c):
        return json.loads(by[c + '.meta']['text'])['grade'] == 'proposed'

    def grp(g, ncol=3):
        if not groups[g]:
            return ''
        sub = el(by[f'g{img}.{g}.sub'], 'span', 'gsub') if f'g{img}.{g}.sub' in by else ''
        solid = [c for c in groups[g] if not prop_of(c)]
        props = [c for c in groups[g] if prop_of(c)]
        out = f'<div class="grp"><div class="gh">{el(by[f"g{img}.{g}"])}{sub}</div>'
        if solid:
            out += f'<div class="cards" style="column-count:{ncol}">{"".join(card_html(c, by) for c in solid)}</div>'
        if props:
            if f'g{img}.{g}.prop' in by:
                out += el(by[f'g{img}.{g}.prop'], 'div', 'ph')
            out += f'<div class="cards" style="column-count:{ncol}">{"".join(card_html(c, by) for c in props)}</div>'
        return out + '</div>'
    body = []
    if groups['meta']:
        body.append(grp('meta'))
    small = [g for g in ('goog', 'tw') if groups[g]]
    if len(small) == 2:
        body.append(f'<div class="band">{grp("goog", 2)}{grp("tw", 1)}</div>')
    else:
        body += [grp(g) for g in small]
    if groups['none']:
        body.append(grp('none'))
    foot = [by[f'f{img}.{x}'] for x in ('sel', 'cuts', 'red', 'prog', 'prog90', 'aud', 'drawn', 'ver')]
    foot_html = ('<footer><div>' + ' '.join(el(r, 'span', '', f'<b>{esc(r["text"])}</b>' if r['id'].endswith('.sel') else None) for r in foot)
                 + '</div>' + el(by[f'f{img}.src'], 'div', 'src') + '</footer>')
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>USAID Files: the platforms, image {img} of 2</title><style>{CSS}</style></head>'
            f'<body><header>{"".join(head)}</header><main>{"".join(body)}</main>{foot_html}</body></html>')


def render(url, png):
    PW_HOME = tempfile.mkdtemp(prefix='pw-home-')     # the browser's own home and temporary folder, outside --out
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(env=dict(os.environ, HOME=str(PW_HOME), TMPDIR=str(PW_HOME)),
                                **({'channel': 'chrome'} if _ARGS and _ARGS.browser == 'chrome' else {}))
        global BROWSER_VERSION
        BROWSER_VERSION = br.version
        pg = br.new_page(viewport={'width': W, 'height': 800}, device_scale_factor=2)
        pg.goto(url)
        pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(300)
        pg.evaluate(JS)
        ov, h, ft = (pg.get_attribute('body', a) for a in ('data-overflow', 'data-h', 'data-font'))
        pg.screenshot(path=str(png), full_page=True)
        br.close()
    return ov, h, ft


class _Els(__import__('html.parser').parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.texts, self.order = [], {}, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('script', 'style', 'title'):
            self.stack.append(('__skip__', tag)); return
        eid = a.get('data-el')
        self.stack.append((eid, tag))
        if eid:
            self.texts[eid] = ''; self.order.append(eid)

    def handle_endtag(self, tag):
        while self.stack:
            eid, t = self.stack.pop()
            if t == tag:
                break

    def handle_data(self, data):
        for eid, _ in reversed(self.stack):
            if eid == '__skip__':
                return
            if eid:
                self.texts[eid] += data
                return


def figure_texts(doc_html):
    p = _Els(); p.feed(doc_html)
    return [(e, re.sub(r'\s+', ' ', p.texts[e]).strip()) for e in p.order]


def stray_text(doc_html):
    """Text nodes outside any data-el element (must be none: everything drawn is a record row)."""
    class P(_Els):
        def __init__(self):
            super().__init__(); self.stray = []

        def handle_data(self, data):
            if data.strip() and not any(e for e, _ in self.stack if e):
                if not any(e == '__skip__' for e, _ in self.stack):
                    self.stray.append(data.strip())
            super().handle_data(data)
    p = P(); p.feed(doc_html)
    return p.stray


BROWSER_VERSION = ''

if __name__ == '__main__':
    rec = load(REC)
    by = {r['id']: r for r in rec}
    OUT.mkdir(parents=True, exist_ok=True)
    for f in [n + x for _, n in NAMES for x in ('.png', '.html')] + ['elements.tsv']:
        if (OUT / f).exists():
            sys.exit(f'STOP: {OUT / f} exists; nothing is overwritten (give a new --out)')
    rows_out = []
    from PIL import Image
    for img, name in NAMES:
        doc = page(rec, img)
        (OUT / f'{name}.html').write_text(doc, encoding='utf-8')
        st = stray_text(doc)
        if st:
            sys.exit(f'stray text outside the record on image {img}: {st[:5]}')
        for eid, inner in figure_texts(doc):
            rows_out.append((name + '.png', eid, by[eid]['kind'], inner, eid, by[eid].get('draft_basis', '')))
        ov, h, ft = render((OUT / f'{name}.html').as_uri(), OUT / f'{name}.png')
        with Image.open(OUT / f'{name}.png') as im:
            size = im.size
        sha = hashlib.sha256((OUT / f'{name}.png').read_bytes()).hexdigest()
        print(f'image {img}: layout {ov} | css height {h} | font {ft} | size {size} | ratio {size[1] / size[0]:.3f} | browser {BROWSER_VERSION} | {name}.png sha256 {sha}')
    with open(OUT / 'elements.tsv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['image', 'element', 'kind', 'text', 'record_id', 'draft_basis'])
        for row in rows_out:
            w.writerow(row)
    print('elements:', len(rows_out), '| written to', OUT)
