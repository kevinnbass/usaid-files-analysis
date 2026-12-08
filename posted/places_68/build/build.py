#!/usr/bin/env python3
"""Draw the places roster from record.tsv (and nothing typed that is not in it, except layout words listed in LAYOUT).

Writes places_68.html (the rendered source), places_68.png (2600 wide) and elements.tsv (every text element with the record ids
it comes from). Render through Chromium (Playwright).
Repackaged for the analysis repository from the drawing lane's build.py: the page (HTML and CSS) is the lane's, byte for byte; what
changed: the arguments below; the output names (the lane wrote figure.html, figure.png, and 1200- and 560-wide copies, which are left
out here); the browser is chosen by --browser; nothing is overwritten.
Run:  python3 -I -B posted/places_68/build/build.py [--record <record.tsv>] [--out <folder>] [--browser chromium|chrome]
  --record   default: inputs/record.tsv beside this file (the record the published picture was drawn from)
  --out      default: a new folder ./places_68_build (with -2, -3 ... added if it exists)
  --browser  chromium (default): Playwright's own Chromium, as the drawing lane used; chrome: the installed Google Chrome
Needs Python with playwright and Pillow, and the Inter font installed where the browser finds it (REPRODUCE.md).
"""
import argparse, csv, hashlib, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
_ap = argparse.ArgumentParser(description='draw the places figure from record.tsv')
_ap.add_argument('--record', default=os.path.join(HERE, 'inputs', 'record.tsv'))
_ap.add_argument('--out')
_ap.add_argument('--browser', choices=('chromium', 'chrome'), default='chromium')
_args = _ap.parse_args()


def _new_folder(base):
    p, n = base, 2
    while os.path.exists(p):
        p, n = f'{base}-{n}', n + 1
    return p


OUT = os.path.abspath(_args.out) if _args.out else _new_folder(os.path.abspath('places_68_build'))
for _f in ('places_68.html', 'places_68.png', 'elements.tsv'):
    if os.path.exists(os.path.join(OUT, _f)):
        sys.exit(f'STOP: {OUT}/{_f} exists; nothing is overwritten (give a new --out)')
W = 2600
BLUE = {'paid for': '#0e3d7e', 'done': '#1b64be', 'proposed': '#338ced', 'discussed': '#84b9f3'}  # the lead figure's RAMP
GRADE_WORD = {'paid for': 'Paid for', 'done': 'Done', 'proposed': 'Proposed', 'discussed': 'Discussed'}  # its legend words
GR = ['paid for', 'done', 'proposed', 'discussed']
INK, INK2, INK3, RULE, PAPER = '#191919', '#4d4d4d', '#6b6b6b', '#e4e1da', '#fcfbf8'

rec = {r['id']: r for r in csv.DictReader(open(_args.record, newline='', encoding='utf-8'), delimiter='\t')}
V = lambda i: rec[i]['value']
elements = []  # (id, kind, text, record ids)


def el(eid, kind, text, refs, tag='span', cls='', style=''):
    """Register an element and return its HTML; text is escaped once here and appears verbatim in the HTML source."""
    elements.append((eid, kind, text, refs))
    c = f' class="{cls}"' if cls else ''
    s = f' style="{style}"' if style else ''
    return f'<{tag} data-el="{eid}"{c}{s}>{html.escape(text, quote=False)}</{tag}>'


places = [k[2:-6] for k in rec if k.startswith('P:') and k.endswith(':total')]
clines = [p for p in places if V(f'P:{p}:kind') in ('country', 'territory')]
regions = [p for p in places if V(f'P:{p}:kind') == 'region']
groups = [p for p in places if V(f'P:{p}:kind') == 'group not named by country']
cnt = lambda p: int(V(f'P:{p}:total'))
lead = [p for p in clines if cnt(p) >= 10]
mid = [p for p in clines if 3 <= cnt(p) <= 9]
two = [p for p in clines if cnt(p) == 2]
one = [p for p in clines if cnt(p) == 1]
assert len(lead) == int(V('N:12lead')) and len(mid) == int(V('N:27mid')) and len(two) == int(V('N:12two')) and len(one) == int(V('N:17one'))
MAXN = max(cnt(p) for p in clines)
BAR_W = 470
UNIT = BAR_W / MAXN


def bar(p, h):
    segs, x = [], 0
    for g in GR:
        n = int(V(f'P:{p}:{g}'))
        if n:
            segs.append(f'<div class="seg" style="width:{n * UNIT - 2:.1f}px;height:{h}px;background:{BLUE[g]};margin-right:2px"></div>')
    return '<div class="bar">' + ''.join(segs) + '</div>'


def split_words(p, eid):
    parts, refs = [], []
    if int(V(f'P:{p}:paid for')) == 0:
        parts.append('none paid for'); refs.append(f'P:{p}:paid for')
    for g in GR:
        n = int(V(f'P:{p}:{g}'))
        if n:
            parts.append(f'{n} {g}'); refs.append(f'P:{p}:{g}')
    return el(eid, 'grade split', ' · '.join(parts), refs, cls='split')


DRAFT_BASIS = {}   # element id -> the basis of the word "draft" it shows (owner F3)


def doc_of(p):
    return re.search(r'document (\S+) ', rec[f'Q:{p}']['source']).group(1)


def cite_text(p, eid=None):
    """'(draft)' only where the record holds a basis found by script (D:<document>); a title that says draft needs no suffix."""
    t = V(f'Q:{p}:cite')
    basis = rec.get('D:' + doc_of(p), {}).get('value', '')
    draft = ' (draft)' if V(f'Q:{p}:status') == 'draft' and basis and 'draft' not in t.lower() else ''
    if eid and (draft or 'draft' in t.lower()):
        DRAFT_BASIS[eid] = basis or 'MISSING'
    return f'{t}{draft}, p. {V(f"Q:{p}:page")}'


# ---------------------------------------------------------------- page
H = []
H.append(el('E001', 'kicker', 'THE USAID FILES · EVERY PLACE THE ACTIVITIES NAME', ['LAYOUT'], cls='kicker', tag='div'))
title = f"Activities catalogued from the USAID Files name {V('N:68')} countries and territories, led by Ukraine and Georgia"
H.append(el('E002', 'title', title, ['N:68', 'P:Ukraine:total', 'P:Georgia:total'], tag='h1'))
sub = (f"Every country and territory named in the quoted passages of the {V('N:610')} activities that meet at least one of six tests, "
       f"counting every fit ({V('N:391')} if every pair the documents leave in doubt were one), ranked by how many activities name it. "
       f"From the {V('N:459')} files the administration posted on usaid.gov as the \"USAID Files\".")
H.append(el('E003', 'subtitle', sub, ['N:610', 'N:391', 'N:459'], tag='div', cls='sub'))
# strip: the 610 split three ways
n327, n47, n236 = int(V('N:327')), int(V('N:283')) - int(V('N:236')), int(V('N:236'))
assert n47 == int(V('N:47only')) == int(V('N:only_region')) + int(V('N:only_group')) + int(V('N:only_global'))
sw = W - 180
SPARTS = [('E004', n327, f'{n327} of the {V("N:610")} activities name a country or territory', ['N:327', 'N:610'], '#3a3a3a', '#ffffff'),
          ('E005', n47, f'{n47} name only a region, a group not named by country or "global"', ['N:47only', 'N:only_region', 'N:only_group', 'N:only_global'], '#a9a6a0', '#111111'),
          ('E006', n236, f'{n236} name no place', ['N:236'], '#dcd9d2', '#111111')]
strip = ['<div class="strip">']
for eid, n, label, refs, col, fg in SPARTS:
    strip.append(f'<div class="sblock" style="width:{n / int(V("N:610")) * sw - 4:.1f}px;background:{col};color:{fg}">' +
                 el(eid + 'n', 'strip number', str(n), refs[:1]) + '</div>')
strip.append('</div><div class="skeys">')
for eid, n, label, refs, col, fg in SPARTS:
    strip.append(f'<span class="key"><span class="sw small" style="background:{col}"></span>' + el(eid, 'strip key', label, refs) + '</span>')
strip.append('</div>')
H.append(''.join(strip))
# legend
leg = ['<div class="legend">', el('E007', 'legend title', V('S:legend'), ['S:legend'], cls='legt')]
for i, g in enumerate(GR):
    leg.append(f'<span class="key"><span class="sw" style="background:{BLUE[g]}"></span>' + el(f'E{8 + i:03d}', 'legend', GRADE_WORD[g], ['S:gloss']) + '</span>')
leg.append(el('E012', 'legend note', "(each activity's strongest grade)", ['LAYOUT'], cls='legn'))
leg.append('</div>')
H.append(''.join(leg))
# section A
H.append(el('E013', 'section head', f'NAMED BY 10 OR MORE ACTIVITIES ({len(lead)} PLACES), EACH WITH ONE LINE FROM THE DOCUMENTS',
            ['N:12lead'], tag='div', cls='shead'))
H.append('<div class="lead">')
for i, p in enumerate(lead):
    k = f'{i + 1:02d}'
    H.append('<div class="lrow">')
    H.append('<div class="lname">' + el(f'A{k}n', 'place', p, [f'P:{p}:total'], cls='pname') + '</div>')
    H.append('<div class="lbarcol"><div class="lbar">' + bar(p, 38) + el(f'A{k}c', 'count', V(f'P:{p}:total'), [f'P:{p}:total'], cls='cnt') +
             '</div>' + split_words(p, f'A{k}s') + '</div>')
    g = V(f'Q:{p}:grade')
    H.append(f'<div class="lquote" style="border-left:6px solid {BLUE[g]}">' +
             el(f'A{k}q', 'quotation', ('"' + V(f'Q:{p}') + '"') if V(f'Q:{p}:form') == 'sentence' else V(f'Q:{p}'),
                [f'Q:{p}'] + [x for x in rec if x.startswith(f'Q:{p}:span')], tag='div', cls='q') +
             '<div class="cite">' + el(f'A{k}d', 'document and page', cite_text(p, f'A{k}d'),
                                       [f'Q:{p}:cite', f'Q:{p}:page', f'Q:{p}:status'] + (['D:' + doc_of(p)] if 'D:' + doc_of(p) in rec else [])) +
             f'<span class="gchip"><span class="sw small" style="background:{BLUE[g]}"></span>' +
             el(f'A{k}g', 'grade of the passage', GRADE_WORD[g], [f'Q:{p}:grade']) + '</span></div></div>')
    H.append('</div>')
H.append('</div>')
# section B
H.append(el('E014', 'section head', f'NAMED BY 3 TO 9 ACTIVITIES ({len(mid)} PLACES)', ['N:27mid'], tag='div', cls='shead'))
H.append('<div class="mid">')
per_col = (len(mid) + 2) // 3
for c in range(3):
    H.append('<div class="mcol">')
    for j, p in enumerate(mid[c * per_col:(c + 1) * per_col]):
        k = f'{c * per_col + j + 1:02d}'
        H.append('<div class="mrow">' + el(f'B{k}n', 'place', p, [f'P:{p}:total'], cls='mname') + bar(p, 28) +
                 el(f'B{k}c', 'count', V(f'P:{p}:total'), [f'P:{p}:total'], cls='mcnt') + '</div>')
    H.append('</div>')
H.append('</div>')
# sections C and D side by side
H.append('<div class="cd"><div class="ccol">')
H.append(el('E015', 'section head', f'NAMED BY 1 OR 2 ACTIVITIES ({len(two) + len(one)} PLACES)', ['N:29small', 'N:12two', 'N:17one'], tag='div', cls='shead'))
H.append('<div class="small">' + el('E016', 'list label', '2 each:', ['N:12two'], cls='ll') + ' ' +
         el('E017', 'place list', ', '.join(two), [f'P:{p}:total' for p in two]) + '</div>')
H.append('<div class="small">' + el('E018', 'list label', '1 each:', ['N:17one'], cls='ll') + ' ' +
         el('E019', 'place list', ', '.join(one), [f'P:{p}:total' for p in one]) + '</div>')
# section D
H.append('</div><div class="dcol">')
H.append(el('E020', 'section head', 'NOT COUNTRIES, COUNTED APART AS THE TABLE GIVES THEM', ['LAYOUT'], tag='div', cls='shead'))
H.append('<div class="small">' + el('E021', 'list label', f'{len(regions)} regions:', ['N:13regions'], cls='ll') + ' ' +
         el('E022', 'region list', ' · '.join(f'{p} {V(f"P:{p}:total")}' for p in regions), [f'P:{p}:total' for p in regions]) + '</div>')
H.append('<div class="small">' + el('E023', 'list label', f'{len(groups)} groups not named by country, 1 each:', ['N:6groups'] + [f'P:{p}:total' for p in groups], cls='ll') + ' ' +
         el('E024', 'group list', ' · '.join(groups), [f'P:{p}:total' for p in groups]) + '</div>')
H.append('<div class="small">' + el('E025', 'list label', '"global":', ['LAYOUT'], cls='ll') + ' ' +
         el('E026', 'count', V('P:global:total'), ['P:global:total']) + ' &nbsp;·&nbsp; ' +
         el('E027', 'list label', 'no place named:', ['LAYOUT'], cls='ll') + ' ' +
         el('E028', 'count', V('P:no place named:total'), ['P:no place named:total']) + '</div>')
H.append('</div></div>')
# foot
foot1 = ('What this does not show. ' + V('S:selection') + ' ' + V('S:rows') + ' ' +
         f"{V('N:283')} of the {V('N:610')} activities name no country or territory: {V('N:236')} name no place at all, "
         f"{V('N:only_region')} only a region, {V('N:only_group')} only a group not named by country and {V('N:only_global')} only \"global\". " +
         V('S:programs') + ' ' +
         'A place counts where an activity\'s rows print it as where the activity takes place or whom it concerns; a count is of activities '
         'documented in the posted files, not of USAID\'s presence, programs or spending in a country. ' + V('S:parts') + ' ' + V('S:us'))
H.append(el('E029', 'foot', foot1, ['S:selection', 'S:rows', 'N:283', 'N:610', 'N:236', 'N:only_region', 'N:only_group', 'N:only_global',
                                    'S:programs', 'S:parts', 'S:us', 'N:68', 'N:418', 'N:327'], tag='div', cls='foot'))
rule = ('Quoted lines, chosen by a written rule: for each place named by 10 or more activities, a passage that names the place, from '
        'its activity with the firmest grade that the readers found a plain fit to a test, skipping passages whose grade is under a '
        'follow-up check; a passage naming an amount or a program first; then the catalogue\'s order. The grade beside a line is that '
        'passage\'s own. Each line is whole sentences as the page prints them, with words broken at a line end joined, except the '
        'United States line: the chart of six tests\' wording for UkraineNow, two spans of its page with our words between them, '
        'not one whole sentence.')
H.append('<div class="foot">' + el('E030', 'foot', V('S:gloss'), ['S:gloss']) + ' ' + el('E031', 'foot', rule, ['N:12lead']) + '</div>')
H.append(el('E032', 'sources', 'Sources: USAID Files, batches 1 and 2, usaid.gov; author\'s table of quoted passages, published version of '
            'Dec. 7, 2026, the same as in the chart of six tests (every count resolves to document, page and quotation).', ['LAYOUT'], tag='div', cls='src'))

CSS = f"""
@font-face {{ font-family: 'Inter'; src: local('Inter'); }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ width: {W}px; background: {PAPER}; font-family: 'Inter', sans-serif; color: {INK}; }}
.page {{ padding: 64px 90px 52px 90px; }}
.kicker {{ font-size: 30px; letter-spacing: 4px; font-weight: 700; color: {BLUE['paid for']}; margin-bottom: 18px; }}
h1 {{ font-size: 82px; line-height: 1.06; font-weight: 800; letter-spacing: -1px; margin-bottom: 20px; max-width: 2300px; }}
.sub {{ font-size: 33px; line-height: 1.38; color: {INK2}; max-width: 2420px; margin-bottom: 28px; }}
.strip {{ display: flex; gap: 4px; margin-bottom: 12px; }}
.skeys {{ display: flex; gap: 40px; font-size: 27px; color: {INK2}; margin-bottom: 26px; }}
.skeys .key {{ font-weight: 500; }}
.sblock {{ height: 56px; border-radius: 4px; display: flex; align-items: center; padding: 0 16px; font-size: 30px; font-weight: 700; white-space: nowrap; overflow: visible; }}
.legend {{ display: flex; align-items: center; gap: 30px; font-size: 30px; margin-bottom: 8px; padding-bottom: 22px; border-bottom: 2px solid {RULE}; }}
.legt {{ color: {INK2}; margin-right: 6px; }}
.legn {{ color: {INK3}; font-size: 26px; }}
.key {{ display: inline-flex; align-items: center; gap: 10px; font-weight: 600; }}
.sw {{ display: inline-block; width: 44px; height: 26px; border-radius: 3px; }}
.sw.small {{ width: 24px; height: 16px; }}
.shead {{ font-size: 26px; letter-spacing: 3px; font-weight: 700; color: {INK3}; margin: 26px 0 10px 0; }}
.lrow {{ display: grid; grid-template-columns: 330px 600px 1490px; align-items: start; padding: 14px 0 15px 0; border-top: 1px solid {RULE}; }}
.lbarcol {{ display: flex; flex-direction: column; gap: 4px; }}
.lname {{ display: flex; flex-direction: column; gap: 6px; padding-top: 0px; }}
.pname {{ font-size: 40px; font-weight: 700; line-height: 1.1; }}
.split {{ font-size: 23px; color: {INK3}; line-height: 1.3; white-space: nowrap; }}
.lbar {{ display: flex; align-items: center; gap: 16px; padding-top: 2px; }}
.bar {{ display: flex; align-items: center; }}
.seg {{ border-radius: 0; }}
.seg:last-child {{ border-radius: 0 4px 4px 0; }}
.cnt {{ font-size: 42px; font-weight: 800; }}
.lquote {{ padding-left: 22px; }}
.q {{ font-size: 29px; line-height: 1.32; color: #222; }}
.cite {{ font-size: 23px; color: {INK3}; margin-top: 6px; display: flex; gap: 22px; align-items: center; }}
.gchip {{ display: inline-flex; align-items: center; gap: 8px; color: {INK2}; font-weight: 600; }}
.mid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 0 60px; }}
.mrow {{ display: flex; align-items: center; gap: 14px; height: 47px; border-top: 1px solid {RULE}; }}
.mname {{ font-size: 30px; font-weight: 600; width: 360px; white-space: nowrap; }}
.mcnt {{ font-size: 30px; font-weight: 800; }}
.small {{ font-size: 28px; line-height: 1.42; color: #262626; margin-bottom: 4px; }}
.cd {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0 70px; }}
.ll {{ font-weight: 700; color: {INK2}; }}
.foot {{ font-size: 25px; line-height: 1.42; color: {INK2}; margin-top: 14px; max-width: 2420px; }}
.foot[data-el=E029] {{ margin-top: 30px; padding-top: 20px; border-top: 2px solid {RULE}; }}
.src {{ font-size: 23px; color: {INK3}; margin-top: 18px; padding-top: 16px; border-top: 1px solid {RULE}; }}
"""
doc = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>places</title><style>{CSS}</style></head>'
       f'<body><div class="page">' + '\n'.join(H) + '<div class="footspace"></div></div></body></html>')
os.makedirs(OUT, exist_ok=True)
open(OUT + '/places_68.html', 'w', encoding='utf-8').write(doc)
with open(OUT + '/elements.tsv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['element', 'kind', 'text', 'record_ids', 'draft_basis'])
    for e in elements:
        w.writerow([e[0], e[1], e[2], ' ; '.join(e[3]), DRAFT_BASIS.get(e[0], '')])

from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    import tempfile
    pw_home = tempfile.mkdtemp(prefix='pw-home-')   # the browser's own home and temporary folder, outside --out
    b = pw.chromium.launch(env=dict(os.environ, HOME=pw_home, TMPDIR=pw_home), **({'channel': 'chrome'} if _args.browser == 'chrome' else {}))
    browser_version = b.version
    pg = b.new_page(viewport={'width': W, 'height': 1200}, device_scale_factor=1)
    pg.set_content(doc, wait_until='load')
    pg.evaluate('document.fonts.ready')
    fam = pg.evaluate("getComputedStyle(document.querySelector('h1')).fontFamily")
    hgt = pg.evaluate('document.documentElement.scrollHeight')
    # layout faults: any element wider than its box, or any strip label wider than its block
    faults = pg.evaluate("""() => { const out = [];
      document.querySelectorAll('[data-el]').forEach(e => { if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline') out.push(e.dataset.el); });
      document.querySelectorAll('.sblock').forEach(e => { const s = e.querySelector('span'); if (s.getBoundingClientRect().width > e.getBoundingClientRect().width - 8) out.push('strip:' + s.dataset.el); });
      document.querySelectorAll('.mname').forEach(e => { if (e.scrollWidth > e.clientWidth + 1) out.push('mname:' + e.dataset.el); });
      return out; }""")
    pg.screenshot(path=OUT + '/places_68.png', full_page=True)
    b.close()
from PIL import Image
im = Image.open(OUT + '/places_68.png').convert('RGB')
im.save(OUT + '/places_68.png', optimize=True)
print(json.dumps({'size': [im.width, im.height], 'max_height': int(1.6 * W), 'font': fam, 'elements': len(elements), 'layout_faults': faults,
                  'browser': browser_version, 'places_68.png sha256': hashlib.sha256(open(OUT + '/places_68.png', 'rb').read()).hexdigest(), 'written to': OUT}))
if im.height > 1.6 * W:
    sys.exit('TOO TALL')
