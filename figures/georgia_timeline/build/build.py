#!/usr/bin/env python3
"""build.py: draws the Georgia timeline (figures/georgia_timeline/georgia_timeline.png of the analysis repository) from its
record, build/inputs/record.tsv, only: every string on the figure is the `text` of one record row. Renders the page in a headless
Chromium through Playwright at 1500 x 1500 CSS pixels and device scale 2 (3000 x 3000 pixels), and writes into --out:
  georgia_timeline.png   the picture
  figure.html            the page that was rendered
  elements.tsv           every text element on the figure with the record id it comes from (the columns of the published one)
Run from anywhere (the repository root is found from this file's place unless --analysis is given):
  python3 -I figures/georgia_timeline/build/build.py --out <a folder that does not exist yet>
Options: --analysis <root of the analysis repository>; --record <record.tsv> (default build/inputs/record.tsv beside this file);
--out <folder> (default <analysis>/figures/georgia_timeline/build/rebuilt; refused when it exists, so nothing is ever written over
the published picture); --system-fonts (use the machine's fontconfig, as the drawing lane did, instead of the pack's fonts).
Fonts: by default the browser sees only the font files in build/fonts/ (the files it opened when the picture was drawn), through a
fontconfig file written to a temporary folder with the rendering settings of the machine the picture was drawn on (hintstyle
hintslight, rgba rgb, antialias true, lcdfilter lcddefault). Reads nothing but the record and the fonts; the page text and tables
the record rests on are checked by ../check_figure.py.
Repackaged for the analysis repository from the drawing lane's build.py (2026-12-07): the page, its styles and the render are the
lane's, unchanged; only the paths, the arguments, the fonts and the final comparison with the published picture are new. The 1200-
and 560-pixel copies the lane also wrote are not made here (they are not published).
Licence of this script: MIT (LICENSE.md of the repository).
"""
import argparse, csv, hashlib, html, os, re, shutil, sys, tempfile
from pathlib import Path

H = Path(__file__).resolve().parent            # figures/georgia_timeline/build
PACK = H.parent                                # figures/georgia_timeline
NAME = 'georgia_timeline'
PW_HOME = None                                 # a temporary folder for the browser's HOME and TMPDIR (set in main)
COL_BREAK = 8          # layout only: the first move drawn in the right-hand column
W = 1500               # CSS pixels; rendered at device scale 2 -> 3000 x 3000

INK, INK2, INK3 = '#191919', '#55554f', '#76766e'
PAPER, CARD = '#f6f3ee', '#ecebe5'
RED, GREEN = '#c62f2b', '#178f6a'                       # validated pair (dataviz validator, light, surface #f6f3ee)
GRADE = {'PAID FOR': '#0e3d7e', 'DONE': '#1b64be'}       # the owner's ordinal ramp (paid for, done)


def load(p):
    with open(p, encoding='utf-8') as f:
        return [r for r in csv.DictReader(f, delimiter='\t') if r['shown'] == 'yes']


def esc(s):
    return html.escape(s, quote=False)


def el(r, tag='span', cls='', inner=None):
    t = esc(r['text']) if inner is None else inner
    c = f' class="{cls}"' if cls else ''
    return f'<{tag}{c} data-el="{r["id"]}">{t}</{tag}>'


def lead_split(r):
    """Bold the words before the first colon (a lead such as "Where it landed, in the review's words:")."""
    t = r['text']
    i = t.find(':')
    return f'<b>{esc(t[:i + 1])}</b>{esc(t[i + 1:])}' if i > 0 else esc(t)


def page(rec):
    by = {r['id']: r for r in rec}
    moves = sorted({r['element'].split('.')[0] for r in rec if re.fullmatch(r'm\d\d\.num', r['element'])})
    nums = {m: int(by[f'{m}.num']['text']) for m in moves}
    moves.sort(key=lambda m: nums[m])
    acc = {m for m in moves if by[f'{m}.num']['note'] == 'accent'}
    years = {m: by[f'{m}.num']['sort'][:4] for m in moves}

    def card(m):
        rs = [r for r in rec if r['id'].startswith(m + '.')]
        g = by[f'{m}.badge']['text']
        parts = [f'<div class="mv{" acc" if m in acc else ""}"><div class="rail">{el(by[m + ".num"], "div", "disc")}</div><div class="card">',
                 f'<div class="top">{el(by[m + ".date"], "span", "date")}{el(by[m + ".badge"], "span", "badge" + (" done" if g == "DONE" else ""), esc(g))}</div>']
        blocks = [('line', f'{el(by[m + ".bold"], "b", "bold")} {el(by[m + ".what"], "span", "what")}')]
        blocks += [('q', el(r, 'span')) for r in rs if r['element'].endswith('.quote')]
        blocks += [('landed', el(r, 'span', '', lead_split(r))) for r in rs if r['element'].endswith('.landed')]
        blocks += [('cav', el(r, 'span', '', lead_split(r))) for r in rs if r['element'].endswith('.caveat')]
        chips = [r for r in rs if r['element'].endswith('.chip')]
        if chips:
            blocks.append(('chips', ''.join(el(r, 'span', 'chip', lead_split(r)) for r in chips)))
        blocks += [('umb', el(r, 'span', '', lead_split(r))) for r in rs if r['element'].endswith('.umb')]
        doc = el(by[m + '.doc'], 'span', 'doc')
        for i, (cls, inner) in enumerate(blocks):
            tail = doc if i == len(blocks) - 1 else ''
            parts.append(f'<div class="{cls}">{inner}{tail}</div>')
        parts.append('</div></div>')
        return ''.join(parts)

    def year_tag(m, prev):
        y = years[m]
        return '' if y == prev else f'<div class="yr"><span data-el="yr.{y}.{m}">{y}</span></div>'

    fb = [r for r in rec if r['element'].startswith('fb.')]
    fb_html = ('<div class="lane fb">' + el(by['fb.head'], 'div', 'lanehead') + el(by['fb.date'], 'div', 'date') +
               ''.join(el(r, 'div', 'fbt') for r in fb if r['element'] == 'fb.text') + '</div>')
    u = [r for r in rec if r['element'].startswith('u1.')]
    ub = {r['element']: r for r in u}
    und_html = ('<div class="lane und">' + el(by['u.head'], 'div', 'lanehead') +
                f'<div class="top">{el(ub["u1.date"], "span", "date")}{el(ub["u1.badge"], "span", "badge" + (" done" if ub["u1.badge"]["text"] == "DONE" else ""), esc(ub["u1.badge"]["text"]))}</div>' +
                f'<div class="line">{el(ub["u1.bold"], "b", "bold")} {el(ub["u1.what"], "span", "what")}</div>' +
                '<div class="q">' + el(ub['u1.quote'], 'span') + el(ub['u1.doc'], 'span', 'doc') + '</div></div>')

    col1, col2, prev = [fb_html], [], None
    for m in moves:
        tgt = col1 if nums[m] < COL_BREAK else col2
        if tgt is col2 and not col2:
            prev = None                      # repeat the year at the head of the second column
        tgt.append(year_tag(m, prev))
        prev = years[m]
        tgt.append(card(m))
    col2.append(und_html)

    legend = [r for r in rec if r['element'] == 'legend']
    marks = {'lg.disc': '<i class="mk disc0"></i>', 'lg.red': '<i class="mk disc0 red"></i>',
             'lg.paid': '<i class="mk bdg" style="background:#0e3d7e"></i>', 'lg.done': '<i class="mk bdg" style="background:#1b64be"></i>',
             'lg.fb': '<i class="mk sq fbk"></i>', 'lg.und': '<i class="mk sq unk"></i>'}
    leg_html = ''.join(f'<div class="lg">{marks[r["id"]]}{el(r)}</div>' for r in legend)
    foot = [r for r in rec if r['element'] == 'foot']
    css = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{W}px;background:{PAPER};font-family:Inter,sans-serif;color:{INK};-webkit-font-smoothing:antialiased}}
body{{padding:34px 40px 0 40px;position:relative}}
.kicker{{font-size:13px;font-weight:600;letter-spacing:.14em;color:{INK3}}}
h1{{font-size:35px;font-weight:700;line-height:1.13;letter-spacing:-.012em;margin:8px 0 9px;max-width:1400px}}
.sub{{font-size:15.5px;line-height:1.42;color:{INK2};max-width:1400px}}
.legend{{display:flex;flex-wrap:wrap;gap:5px 22px;margin:11px 0 12px;font-size:12px;color:{INK2};max-width:1420px}}
.lg{{display:flex;align-items:center;gap:7px}}
.mk{{display:inline-block;flex:none}}
.disc0{{width:14px;height:14px;border-radius:50%;background:{INK}}}
.disc0.red{{background:{RED}}}
.bdg{{width:22px;height:11px;border-radius:2px}}
.sq{{width:14px;height:12px;border-radius:2px;border:1.6px dashed}}
.fbk{{border-color:{GREEN};background:#e1efe9}}
.unk{{border-color:#9a9a92;background:#efeeea}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:0 26px;position:relative}}
.col{{position:relative;display:flex;flex-direction:column;gap:4px}}
.rl{{position:absolute;left:15px;width:2px;background:#c9c5bb;z-index:0}}
.mv{{display:flex;gap:9px;position:relative;z-index:1}}
.rail{{flex:none;width:32px;display:flex;justify-content:center;padding-top:6px}}
.disc{{width:32px;height:32px;border-radius:50%;background:{INK};color:#fff;font-size:15px;font-weight:700;display:flex;align-items:center;justify-content:center}}
.acc .disc{{background:{RED}}}
.card{{flex:1;background:{CARD};border-radius:6px;padding:5px 12px 6px 12px;min-width:0}}
.acc .card{{box-shadow:inset 3px 0 0 {RED}}}
.top{{display:flex;justify-content:space-between;align-items:baseline;gap:10px}}
.date{{font-size:11.5px;font-weight:600;color:{INK3};line-height:1.3}}
.badge{{flex:none;font-size:9.5px;font-weight:700;letter-spacing:.07em;color:#fff;padding:2px 6px 1px;border-radius:3px;background:{GRADE['PAID FOR']}}}
.badge.done{{background:{GRADE['DONE']}}}
.line{{font-size:14.5px;line-height:1.27;margin-top:2px}}
.bold{{font-weight:700}}
.q{{font-size:13.5px;line-height:1.29;color:#2c2c29;margin-top:2px}}
.landed{{font-size:13.5px;line-height:1.29;margin-top:3px;color:{INK}}}
.landed b{{color:{RED}}}
.cav{{font-size:12.5px;line-height:1.3;margin-top:3px;color:{INK2}}}
.cav b{{font-weight:600}}
.chips{{display:flex;flex-wrap:wrap;gap:4px;margin-top:3px}}
.chip{{font-size:11.5px;line-height:1.3;background:#e0e7f1;color:#1d2b3b;padding:2px 7px;border-radius:3px}}
.chip b{{font-weight:600}}
.umb{{font-size:11.5px;line-height:1.28;margin-top:3px;color:{INK2}}}
.umb b{{font-weight:600}}
.doc{{font-size:11px;color:{INK3};margin-left:9px;white-space:normal}}
.chips .doc{{align-self:center;margin-left:5px}}
.lane{{margin-left:41px;border-radius:6px;padding:8px 12px}}
.fb{{border:1.8px dashed {GREEN};background:#e6f1ec}}
.fb .lanehead{{color:{GREEN}}}
.und{{border:1.8px dashed #9a9a92;background:#efeeea;margin-top:4px}}
.lanehead{{font-size:11px;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:#6d6d66;margin-bottom:2px}}
.fbt{{font-size:13px;line-height:1.28;margin-top:2px}}
.yr{{position:relative;z-index:1;height:16px;margin:0 0 -2px 0}}
.yr span{{position:absolute;left:0;top:0;width:32px;text-align:center;font-size:11px;font-weight:700;color:{INK3};background:{PAPER};line-height:16px}}
footer{{position:absolute;left:40px;right:40px;bottom:22px;font-size:11.8px;line-height:1.42;color:{INK2}}}
footer .src{{margin-top:4px;color:{INK3}}}
footer b{{color:{INK}}}
"""
    js = """
function rails(){document.querySelectorAll('.col').forEach(c=>{const d=[...c.querySelectorAll('.disc')];if(!d.length)return;
 const cb=c.getBoundingClientRect();const a=d[0].getBoundingClientRect(),z=d[d.length-1].getBoundingClientRect();
 const l=document.createElement('div');l.className='rl';l.style.top=(a.top-cb.top+16)+'px';l.style.height=(z.top-a.top)+'px';c.prepend(l);});}
function overflow(){const bad=[];
 document.querySelectorAll('[data-el]').forEach(e=>{if(e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).display!=='inline')bad.push(e.dataset.el+':w')});
 const ft=document.querySelector('footer').getBoundingClientRect();
 const bot=c=>Math.max(...[...c.children].map(k=>k.getBoundingClientRect().bottom));
 document.querySelectorAll('.col').forEach((c,i)=>{const b=bot(c);if(b>ft.top-10)bad.push('col'+(i+1)+' runs into footer by '+Math.round(b-ft.top+10))});
 if(ft.bottom>1500-6)bad.push('footer below figure');
 const hb=document.querySelector('header').getBoundingClientRect();const cb=document.querySelector('.cols').getBoundingClientRect();
 if(hb.bottom>cb.top+1)bad.push('header overlaps columns');
 document.body.setAttribute('data-overflow',bad.join('|')||'none');
 const cs=[...document.querySelectorAll('.col')].map(c=>Math.round(bot(c)));
 document.body.setAttribute('data-cols',cs.join(',')+' footer-top '+Math.round(ft.top));
 document.body.setAttribute('data-font',document.fonts.check('700 35px Inter')?'inter':'nofont');}
"""
    head = (f'<header>{el(by["h.kicker"], "div", "kicker")}{el(by["h.title"], "h1")}'
            f'<p class="sub">{el(by["h.sub1"])} {el(by["h.sub2"])}</p><div class="legend">{leg_html}</div></header>')
    def lead_sentence(r):
        t = r['text']; i = t.find('. ')
        return f'<b>{esc(t[:i + 1])}</b>{esc(t[i + 1:])}'
    foot_html = ('<footer><div>' + ' '.join(el(r, 'span', '', lead_sentence(r) if r['id'] == 'f.sel' else None) for r in foot) +
                 '</div>' + el(by['f.src'], 'div', 'src') + '</footer>')
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>Georgia, move by move</title><style>{css}</style></head>'
            f'<body>{head}<main class="cols"><div class="col">{"".join(col1)}</div><div class="col">{"".join(col2)}</div></main>'
            f'{foot_html}<script>{js}</script></body></html>')


def render(url, png):
    """The lane's render, unchanged but for its temporary folder: Playwright's Chromium, viewport W x W, device scale 2."""
    os.environ['TMPDIR'] = str(PW_HOME)
    tempfile.tempdir = str(PW_HOME)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(env=dict(os.environ, HOME=str(PW_HOME), TMPDIR=str(PW_HOME)))
        pg = br.new_page(viewport={'width': W, 'height': W}, device_scale_factor=2)
        pg.goto(url)
        pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(300)
        pg.evaluate(f'(()=>{{{JS_CALL}}})()')
        ov, cols, ft = (pg.get_attribute('body', a) for a in ('data-overflow', 'data-cols', 'data-font'))
        pg.screenshot(path=str(png), clip={'x': 0, 'y': 0, 'width': W, 'height': W})
        version = br.version
        br.close()
    return ov, cols, ft, version


JS_CALL = 'rails();overflow();'


class _Els(__import__('html.parser').parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.texts, self.order = [], {}, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('script', 'style'):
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


def elements(doc_html, rec):
    by = {r['id']: r for r in rec}
    out = []
    for eid, inner in figure_texts(doc_html):
        if eid.startswith('yr.'):
            _, y, mv = eid.split('.')
            out.append((eid, 'year mark', inner, f'{mv}.num (sort key {by[mv + ".num"]["sort"]})'))
        else:
            out.append((eid, by[eid]['kind'], inner, eid))
    return out


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


FONTS_CONF = """<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
  <dir>{fonts}</dir>
  <cachedir>{cache}</cachedir>
  <match target="pattern"><edit name="hintstyle" mode="append"><const>hintslight</const></edit></match>
  <match target="pattern"><edit name="rgba" mode="append"><const>rgb</const></edit></match>
  <match target="pattern"><edit name="antialias" mode="append"><bool>true</bool></edit></match>
  <match target="pattern"><edit name="lcdfilter" mode="append"><const>lcddefault</const></edit></match>
</fontconfig>
"""


def use_pack_fonts(fonts, tmp):
    """Point the browser's fontconfig at the pack's font files only (FONTCONFIG_FILE, inherited by the browser)."""
    files = sorted(p.name for p in Path(fonts).glob('*') if p.suffix in ('.otf', '.ttf'))
    if not files:
        sys.exit(f'build: no font files in {fonts}')
    conf = Path(tmp) / 'fonts.conf'
    conf.write_text(FONTS_CONF.format(fonts=html.escape(str(Path(fonts).resolve())), cache=html.escape(str(Path(tmp) / 'fccache'))),
                    encoding='utf-8')
    os.environ['FONTCONFIG_FILE'] = str(conf)
    return files


def main():
    global PW_HOME
    ap = argparse.ArgumentParser(description='Draw the Georgia timeline from build/inputs/record.tsv.')
    ap.add_argument('--analysis', default=str(PACK.parent.parent), help='root of the analysis repository (default: found from this file)')
    ap.add_argument('--record', default=None, help='the record (default: build/inputs/record.tsv beside this script)')
    ap.add_argument('--out', default=None, help='a new folder for the outputs (default: build/rebuilt beside this script)')
    ap.add_argument('--system-fonts', action='store_true', help="use the machine's fonts instead of build/fonts/")
    a = ap.parse_args()
    root = Path(a.analysis).resolve()
    pack = root / 'figures' / NAME
    rec_path = Path(a.record) if a.record else pack / 'build' / 'inputs' / 'record.tsv'
    out = Path(a.out) if a.out else pack / 'build' / 'rebuilt'
    if out.exists():
        sys.exit(f'build: {out} exists; nothing is written over it (give --out a folder that does not exist)')
    if out.resolve() == pack.resolve():
        sys.exit('build: --out is the published figure folder; refused')
    rec = load(rec_path)
    out.mkdir(parents=True)
    PW_HOME = Path(tempfile.mkdtemp(prefix='figure_build_'))
    try:
        fonts = 'the machine\'s fontconfig' if a.system_fonts else 'build/fonts/ only: ' + ', '.join(use_pack_fonts(pack / 'build' / 'fonts', PW_HOME))
        doc = page(rec)
        (out / 'figure.html').write_text(doc, encoding='utf-8')
        with open(out / 'elements.tsv', 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(['element', 'kind', 'text', 'record_id'])
            for row in elements(doc, rec):
                w.writerow(row)
        png = out / f'{NAME}.png'
        ov, cols, ft, version = render((out / 'figure.html').resolve().as_uri(), png)
    finally:
        shutil.rmtree(PW_HOME, ignore_errors=True)
    print('browser:', version)
    print('fonts:', fonts)
    print('layout:', ov, '| column bottoms:', cols, '| font:', ft)
    from PIL import Image
    with Image.open(png) as im:
        print('size:', im.size)
    print(f'record: {rec_path} sha256 {sha256(rec_path)}')
    for f, pub in ((png, pack / f'{NAME}.png'), (out / 'elements.tsv', pack / 'elements.tsv')):
        h = sha256(f)
        same = pub.exists() and h == sha256(pub)
        print(f'wrote {f} sha256 {h}: ' + ('EQUAL to the published ' if same else 'NOT equal to the published ') + pub.name)
    sys.exit(0 if ov == 'none' and ft == 'inter' else 1)


if __name__ == '__main__':
    main()
