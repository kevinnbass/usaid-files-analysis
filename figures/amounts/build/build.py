#!/usr/bin/env python3
"""build.py: draws the two images of the amounts the documents print (figures/amounts/amounts_1_paid_for.png and
amounts_2_proposed.png of the analysis repository), posted together: image A the activities with a line graded paid for, image B
those graded proposed. Every text drawn is the `text` of one row of build/inputs/record.tsv (by id); the lines, their order, their
badges and scope marks come from version 2026-12-07c's amounts.v2.tsv, catalogue_activities.tsv and catalogue_rows.tsv, the kept-apart
pairs of that version (activities/pairs_kept_apart_or_merged.tsv), the documents' page text (text/ of the data repository) and the
lane's hand-written files in build/inputs/ (quotes.tsv, left_out_lines.tsv, fold.tsv, scope_reasons.tsv), through build/lib.py.
Renders each page in a headless Chromium through Playwright, 2625 CSS pixels wide at device scale 1, as tall as the list needs
(at most 4096), with the lane's tightened spacing, and writes into --out:
  amounts_1_paid_for.png, amounts_2_proposed.png   the two pictures
  amounts_1_paid_for.html, amounts_2_proposed.html the pages that were rendered
  amounts_1_paid_for_dom.json, amounts_2_proposed_dom.json   each element's text and boxes as rendered
  elements.tsv     every text element and mark of the two images with its record row, that row's source and the image (the columns
                   of the published one)
Run from anywhere (the analysis repository is found from this file's place unless --analysis is given):
  python3 -I figures/amounts/build/build.py --data <root of the data repository> --out <a folder that does not exist yet>
Options: --analysis <root of the analysis repository>; --data <root of the data repository> (default: usaid-files-data beside the
analysis repository); --out <folder> (default <analysis>/figures/amounts/build/rebuilt; refused when it exists, so nothing is ever
written over the published pictures); --system-fonts (use the machine's fontconfig, as the drawing lane did, instead of the pack's
fonts); --order size|place (the one parameter of the order inside each grade group; size, the owner's ruling, is the published one);
--plant-overlap (control: pulls the subtitle onto the title; the layout check must refuse to save); --look PNG (save the pictures
even with layout faults, to look at them). Stops when a pinned table of version 2026-12-07c differs from its pin.
Fonts: by default the browser sees only the font files in build/fonts/ (the files it opened when the pictures were drawn), through a
fontconfig file written to a temporary folder with the rendering settings of the machine the pictures were drawn on (hintstyle
hintslight, rgba rgb, antialias true, lcdfilter lcddefault).
Repackaged for the analysis repository from the drawing lane's build.py and lib.py (2026-12-07): the pages, their styles, the
tightened spacing, the layout check and the render are the lane's, unchanged but for a temporary HOME given to the browser; the
lines and their order are the lane's functions (build/lib.py); only the paths, the arguments, the fonts, the file names of the
outputs and the final comparison with the published pictures are new. The single tall figure the lane drew first, its 1200- and
560-pixel copies and its build.json are not made here (they are not published).
Licence of this script: MIT (LICENSE.md of the repository).
"""
import argparse
import csv
import hashlib
import html
import importlib.util
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent         # figures/amounts/build
PACK = HERE.parent                             # figures/amounts
NAME = 'amounts'
OUTNAMES = {'A': 'amounts_1_paid_for', 'B': 'amounts_2_proposed'}
TMP = None                                     # the browser's temporary HOME and TMPDIR (set in main)
spec = importlib.util.spec_from_file_location('lib', HERE / 'lib.py')
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)


# ---------------------------------------------------------------- the lane's pages, styles and layout check (unchanged)
W = 2625
NAVY, BLUE = '#0e3d7e', '#338ced'      # the owner's blues for Paid for and Proposed (house.py RAMP)

CSS = """
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: #fbfaf6; }
body { width: %(W)dpx; }
#page { width: %(W)dpx; padding: 64px 84px 50px; font-family: 'Inter', sans-serif; color: #191919; }
.kicker { font-size: 24px; font-weight: 650; letter-spacing: 0.12em; color: #6a6a6a; }
.title { font-size: 70px; font-weight: 750; line-height: 1.06; margin-top: 12px; letter-spacing: -0.015em; max-width: 2440px; }
.sub { font-size: 27px; line-height: 1.38; color: #4f4f4f; margin-top: 18px; max-width: 2380px; }
.key { margin-top: 28px; padding: 18px 22px 16px; background: #ffffff; box-shadow: 0 0 0 1px #dcd8ce inset;
       display: grid; grid-template-columns: 1.05fr 1fr 1.15fr; column-gap: 40px; }
.key .kt { grid-column: 1 / -1; font-size: 21px; font-weight: 750; letter-spacing: 0.06em; color: #333; margin-bottom: 10px; }
.key .kc > div { font-size: 19.5px; line-height: 1.38; color: #333; margin-bottom: 10px; }
.key .kc > div.sc { margin: -4px 0 6px 22px; font-size: 19.5px; font-weight: 600; }
.key .kb { display: flex; gap: 14px; align-items: flex-start; }
.key .gray { color: #8f8f8f; }
.body { margin-top: 30px; column-count: 2; column-gap: 76px; column-rule: 1px solid #dcd8ce; }
.ghead { break-inside: avoid; break-after: avoid; margin: 0 0 16px; padding: 10px 16px 12px; }
.ghead.paid { background: %(NAVY)s; color: #fff; }
.ghead.prop { background: #fff; color: #191919; box-shadow: 0 0 0 4px %(BLUE)s inset; margin-top: 26px; }
.ghead .gw { font-size: 38px; font-weight: 800; letter-spacing: 0.04em; }
.ghead .gd { font-size: 20px; line-height: 1.32; margin-top: 4px; }
.ghead .gn { font-size: 18px; line-height: 1.3; margin-top: 4px; font-style: italic; opacity: 0.92; }
.sec { break-after: avoid; font-size: 21px; font-weight: 750; letter-spacing: 0.05em; color: #555; text-transform: uppercase;
       border-bottom: 2px solid #191919; padding: 10px 0 6px; margin: 8px 0 14px; }
.run { position: relative; }
.run.br { break-inside: avoid; }
.run.br::before { content: ''; position: absolute; left: -22px; top: 8px; bottom: 18px; width: 10px; border: 3px solid #4a4a4a;
                  border-right: none; border-radius: 3px 0 0 3px; }
.act { break-inside: avoid; margin-bottom: 14px; }
.act.d1 { margin-left: 38px; padding-left: 16px; border-left: 3px solid #c9c6bd; }
.lab { font-size: 25px; font-weight: 700; line-height: 1.22; }
.pn { display: inline-block; min-width: 31px; height: 31px; border-radius: 16px; border: 2.5px solid #333; font-size: 18px; font-weight: 750;
      line-height: 26px; text-align: center; color: #222; background: #fff; padding: 0 4px; margin-right: 8px; vertical-align: 3px; }
.tg { display: inline-block; font-size: 17px; font-weight: 650; color: #6b4a14; background: #f1e7d2; padding: 1px 8px; border-radius: 3px;
      margin-left: 8px; vertical-align: 4px; }
.tests { font-size: 17px; font-weight: 500; color: #707070; margin-left: 12px; white-space: nowrap; }
.line { margin-top: 6px; }
.amtrow { display: flex; flex-wrap: wrap; align-items: baseline; column-gap: 14px; row-gap: 4px; }
.badge { font-size: 32px; font-weight: 800; line-height: 1.12; padding: 0 10px; border-radius: 5px; letter-spacing: 0.02em; white-space: nowrap; }
.badge.paid { background: %(NAVY)s; color: #fff; box-shadow: 0 0 0 3.5px %(NAVY)s inset; }
.badge.prop { background: transparent; color: #191919; box-shadow: 0 0 0 3.5px %(BLUE)s inset; }
.amt { font-size: 32px; font-weight: 750; line-height: 1.12; letter-spacing: -0.005em; }
.sc { font-size: 19px; color: #4f4f4f; }
.why { font-size: 18px; color: #7a7a7a; font-style: italic; }
.also { font-size: 19px; color: #4f4f4f; }
.gnote { font-size: 18px; color: #6b4a14; background: #f1e7d2; padding: 0 6px; border-radius: 3px; }
.lnote { font-size: 18px; color: #6b4a14; background: #f1e7d2; padding: 0 6px; border-radius: 3px; }
.q { font-family: 'Noto Serif', serif; font-size: 22.5px; line-height: 1.3; color: #1d1d1d; margin-top: 5px; }
.src { font-family: 'Inter', sans-serif; font-size: 18px; color: #686868; margin-left: 12px; }
.line.larger .amt, .line.larger .qt { color: #9a9a9a; }
.line.larger .sc { color: #8a8a8a; font-style: italic; }
.line.larger .badge.paid { background: #8a9bb3; box-shadow: 0 0 0 3.5px #8a9bb3 inset; }
footer { margin-top: 26px; padding-top: 16px; border-top: 2px solid #191919; font-size: 21px; line-height: 1.45; color: #4a4a4a; }
footer .fh { font-weight: 750; color: #222; }
footer .src2 { margin-top: 8px; font-size: 18px; color: #6a6a6a; }
"""


class Fig:
    def __init__(self, record, prefix=''):
        self.R = record
        self.els = []
        self.marks = []
        self.p = prefix           # '' for the single figure; 'A-' or 'B-' for the two images posted together

    def t(self, rid, kind, cls='', tag='span', inner=None):
        if rid not in self.R:
            sys.exit(f'build: no record row {rid}')
        text = self.R[rid]['text']
        eid = f'{self.p}E{len(self.els) + 1:03d}'
        self.els.append((eid, kind, text, rid))
        body = inner if inner is not None else html.escape(text, quote=False)
        c = f' class="{cls}"' if cls else ''
        return f'<{tag}{c} data-el="{eid}" data-rec="{rid}">{body}</{tag}>'

    def mark(self, kind, value, rid):
        mid = f'{self.p}M{len(self.marks) + 1:03d}'
        self.marks.append((mid, kind, str(value), rid))
        return f' data-mark="{mid}" data-value="{html.escape(str(value))}"'


def badge(F, r, grade, rid_word):
    cls = 'paid' if grade == 'paid for' else 'prop'
    return F.t(rid_word, 'badge', f'badge {cls}').replace('<span ', f'<span{F.mark("badge", grade, f"B_{r}")} ', 1)


def sections(D, out, order):
    """Split each grade group into (heading id, entries): size: ordered blocks, then the blocks set apart; place: one section."""
    res = {}
    for g, es in out.items():
        if order == 'place':
            res[g] = [('W_S_PLACE', es)]
            continue
        cut = len(es)
        for i, e in enumerate(es):
            if e['role'] == 'top' and L.block_size(D, out, i, g) is None:
                cut = i
                break
        res[g] = [(h, part) for h, part in (('W_S_ORD', es[:cut]), ('W_S_APART', es[cut:])) if part]
    return res


VARIANTS = {'single': dict(groups=list(L.GRADES), title='W_TITLE', sub='W_SUB', prefix=''),
            'A': dict(groups=['paid for'], title='W_TITLE_A', sub='W_SUB_A', prefix='A-', name='figure_A_paid_for'),
            'B': dict(groups=['proposed'], title='W_TITLE_B', sub='W_SUB_B', prefix='B-', name='figure_B_proposed')}


def build_html(R, D, order, variant='single'):
    VA = VARIANTS[variant]
    F = Fig(R, VA['prefix'])
    out, parent, comps, comp_of, grp = L.layout(D, order)
    o = ['<!DOCTYPE html><html><head><meta charset="utf-8"><style>', CSS % dict(W=W, NAVY=NAVY, BLUE=BLUE),
         '</style></head><body><div id="page">']
    o.append('<header>' + F.t('W_KICKER', 'kicker', 'kicker', 'div') + F.t(VA['title'], 'title', 'title', 'div')
             + F.t(VA['sub'], 'subtitle', 'sub', 'div') + '</header>')
    pair_key = 'W_KEY_PAIR' if variant == 'single' else 'W_KEY_PAIR_SPLIT'
    if variant == 'B':          # the short legend: the PROPOSED badge, the scope marks, the pair mark, what "set apart" means
        o.append('<section class="key">' + F.t('W_KEY_TITLE', 'key title', 'kt', 'div'))
        o.append('<div class="kc"><div class="kb"><span class="badge prop"' + F.mark('key badge', 'proposed', 'W_PROP') + '>'
                 + F.t('W_PROP', 'key badge word') + '</span>' + F.t('W_PROP_DEF', 'key definition') + '</div>'
                 + F.t('W_BADGE_RULE', 'key note', tag='div') + '</div>')
        o.append('<div class="kc">' + scope_key(F, variant) + '</div>')
        o.append('<div class="kc">' + F.t(pair_key, 'key note', tag='div')
                 + (F.t('W_KEY_APART', 'key note', tag='div') if order == 'size' else '') + '</div></section>')
        return list_and_foot(F, R, D, order, o, out, comp_of, VA['groups'], variant)
    # ------------------------------------------------------------ how to read a line
    o.append('<section class="key">' + F.t('W_KEY_TITLE', 'key title', 'kt', 'div'))
    o.append('<div class="kc"><div class="kb"><span class="badge paid"' + F.mark('key badge', 'paid for', 'W_PAID') + '>'
             + F.t('W_PAID', 'key badge word') + '</span>' + F.t('W_PAID_DEF', 'key definition') + '</div>'
             + '<div class="kb"><span class="badge prop"' + F.mark('key badge', 'proposed', 'W_PROP') + '>' + F.t('W_PROP', 'key badge word')
             + '</span>' + F.t('W_PROP_DEF', 'key definition') + '</div>' + F.t('W_BADGE_RULE', 'key note', tag='div') + '</div>')
    o.append('<div class="kc">' + scope_key(F, variant)
             + (F.t('W_KEY_APART', 'key note', tag='div') if order == 'size' else '') + '</div>')
    o.append('<div class="kc">' + F.t(pair_key, 'key note', tag='div') + F.t('W_KEY_PART', 'key note', tag='div')
             + F.t('W_KEY_TESTS', 'key note', tag='div') + '</div></section>')
    return list_and_foot(F, R, D, order, o, out, comp_of, VA['groups'], variant)


def scope_key(F, variant):
    marks = ['W_SC_OWN', 'W_SC_PART'] if variant == 'single' else ['W_SC_OWN', 'W_SC_OWNPART', 'W_SC_PART', 'W_SC_RATE']
    return (F.t('W_KEY_SCOPE_HEAD', 'key note', tag='div') + ''.join(F.t(m, 'key scope', 'sc', 'div') for m in marks)
            + F.t('W_KEY_SCOPE', 'key note', 'gray', 'div'))


def list_and_foot(F, R, D, order, o, out, comp_of, groups, variant='single'):
    # ------------------------------------------------------------ the list
    o.append('<div class="body">')
    secs = sections(D, out, order)
    for g in groups:
        key = 'PAID' if g == 'paid for' else 'PROP'
        o.append(f'<div class="ghead {key.lower()}" data-group="{g}">' + F.t(f'W_{key}', 'group heading', 'gw', 'div')
                 + F.t(f'W_{key}_DEF', 'group definition', 'gd', 'div') + F.t(f'W_G_{key}_NOTE', 'group note', 'gn', 'div') + '</div>')
        for head, es in secs[g]:
            o.append(F.t(head, 'section heading', 'sec', 'div'))
            i = 0
            while i < len(es):
                j = i + 1
                a0 = es[i]['act']
                while j < len(es) and a0 in comp_of and comp_of.get(es[j]['act']) == comp_of[a0] and es[j]['depth'] == es[i]['depth']:
                    j += 1
                run = es[i:j]
                o.append(f'<div class="run{" br" if len(run) > 1 else ""}">')
                for e in run:
                    o.append(activity_html(F, R, D, e, g, order))
                o.append('</div>')
                i = j
    o.append('</div>')
    # ------------------------------------------------------------ foot
    foot = ['W_F_SEL', 'W_F_LIST', 'W_F_ORDER' if order == 'size' else 'W_F_ORDER_PLACE', 'W_F_LINES'] + \
        (['W_F_SAME'] if variant != 'single' else []) + ['W_F_LEFT', 'W_F_PROGS']
    o.append('<footer><div>' + F.t('W_F_HEAD', 'foot heading', 'fh') + ' ' + ' '.join(F.t(r, 'foot') for r in foot) + '</div>'
             + F.t('W_F_SRC', 'sources', 'src2', 'div') + '</footer>')
    o.append('</div></body></html>')
    return '\n'.join(o), F


def activity_html(F, R, D, e, group, order):
    a = e['act']
    o = [f'<div class="act d{e["depth"]}" data-act="{a}" data-group="{group}" data-role="{e["role"]}" data-depth="{e["depth"]}">']
    pn = F.t(f'P_{a}', 'pair number', 'pn') if f'P_{a}' in R else ''
    tag = F.t(f'TAG_{a}', 'tag', 'tg') if f'TAG_{a}' in R else ''
    o.append('<div class="lab">' + pn + F.t(f'L_{a}', 'label') + tag + F.t(f'T_{a}', 'tests', 'tests') + '</div>')
    for x in D['lines'][a]:
        r = x['drawn']
        larger = x['scope'] == 'larger'
        o.append(f'<div class="line{" larger" if larger else ""}" data-row="{r}" data-grade="{x["grade"]}" data-scope="{x["scope"]}"'
                 f' data-ordered="{int(x["ordered"])}">')
        row = [badge(F, r, x['grade'], f'B_{r}'), F.t(f'A_{r}', 'amount', 'amt')]
        if f'X_{r}' in R:
            row.append(F.t(f'X_{r}', 'also printed as', 'also'))
        row.append(F.t(f'K_{r}', 'scope mark', 'sc'))
        if f'G_{r}' in R:
            row.append(F.t(f'G_{r}', 'grade note', 'gnote'))
        if order == 'size' and f'Y_{r}' in R:
            row.append(F.t(f'Y_{r}', 'not-ordered reason', 'why'))
        if f'N_{r}' in R:
            row.append(F.t(f'N_{r}', 'line note', 'lnote'))
        o.append('<div class="amtrow">' + ''.join(row) + '</div>')
        o.append('<div class="q">' + F.t(f'Q_{r}', 'quotation', 'qt') + F.t(f'S_{r}', 'source line', 'src') + '</div></div>')
    o.append('</div>')
    return '\n'.join(o)


MEASURE_JS = r"""
() => {
  const page = document.getElementById('page');
  const out = {page: {scrollH: page.scrollHeight, scrollW: page.scrollWidth, clientW: page.clientWidth}, els: [], marks: []};
  for (const e of document.querySelectorAll('[data-el]')) {
    const rects = Array.from(e.getClientRects()).map(r => [r.left, r.top, r.right, r.bottom]);
    const up = e.parentElement.closest('[data-el]');
    out.els.push({id: e.dataset.el, rec: e.dataset.rec, text: e.innerText, rects: rects, nested: up ? up.dataset.el : null});
  }
  for (const m of document.querySelectorAll('[data-mark]')) {
    const r = m.getBoundingClientRect();
    out.marks.push({id: m.dataset.mark, value: m.dataset.value, box: [r.left, r.top, r.right, r.bottom]});
  }
  const lines = [];
  for (const l of document.querySelectorAll('.line')) {
    const amt = l.querySelector('.amt'), cs = getComputedStyle(amt), b = l.querySelector('.badge'), bs = getComputedStyle(b);
    lines.push({row: l.dataset.row, grade: l.dataset.grade, scope: l.dataset.scope, ordered: l.dataset.ordered,
                act: l.closest('.act').dataset.act, group: l.closest('.act').dataset.group,
                amtSize: cs.fontSize, amtWeight: cs.fontWeight, badgeSize: bs.fontSize, badgeClass: b.className,
                amtColor: cs.color, top: l.getBoundingClientRect().top, left: l.getBoundingClientRect().left});
  }
  out.lines = lines;
  out.acts = Array.from(document.querySelectorAll('.act')).map(a => ({act: a.dataset.act, group: a.dataset.group, role: a.dataset.role,
    depth: a.dataset.depth, left: a.getBoundingClientRect().left, top: a.getBoundingClientRect().top,
    bottom: a.getBoundingClientRect().bottom}));
  const f = document.querySelector('footer').getBoundingClientRect();
  const b = document.querySelector('.body').getBoundingClientRect();
  out.foot = [f.left, f.top, f.right, f.bottom]; out.body = [b.left, b.top, b.right, b.bottom];
  return out;
}
"""


def layout_faults(dom, H):
    faults = []
    p = dom['page']
    if p['scrollW'] > p['clientW'] + 1:
        faults.append(f'the page overflows sideways ({p["scrollW"]})')
    boxes = []
    for e in dom['els']:
        if not e['rects']:
            faults.append(f'{e["id"]} ({e["rec"]}) is not drawn')
        for r in e['rects']:
            if r[0] < -0.5 or r[1] < -0.5 or r[2] > W + 0.5 or r[3] > H + 0.5:
                faults.append(f'{e["id"]} ({e["rec"]}) leaves the page')
            if r[2] - r[0] > 0.5:
                boxes.append((e['id'], e['rec'], e['nested'], r))
    for i in range(len(boxes)):
        a = boxes[i]
        for b in boxes[i + 1:]:
            if a[0] == b[0] or a[2] == b[0] or b[2] == a[0]:
                continue
            ra, rb = a[3], b[3]
            if min(ra[2], rb[2]) - max(ra[0], rb[0]) > 1.5 and min(ra[3], rb[3]) - max(ra[1], rb[1]) > 1.5:
                faults.append(f'{a[0]} ({a[1]}) overlaps {b[0]} ({b[1]})')
    for e in dom['els']:
        for r in e['rects']:
            if r[3] > dom['foot'][1] + 0.5 and r[1] < dom['foot'][1] - 0.5 and not e['rec'].startswith('W_F'):
                faults.append(f'{e["id"]} ({e["rec"]}) runs into the foot')
    return faults


MAX_H = 4096          # X does not scale an image down that is at most 4096 high (supervisor, 2026-12-07)
TIGHT = """
#page { padding-top: 52px; padding-bottom: 36px; }
.act { margin-bottom: 9px; } .line { margin-top: 3px; } .ghead { margin-bottom: 10px; padding-top: 8px; padding-bottom: 9px; }
.sec { margin: 2px 0 8px; padding-top: 6px; } .lab { line-height: 1.17; } .q { line-height: 1.24; margin-top: 3px; }
.amtrow { row-gap: 2px; } .sub { margin-top: 12px; line-height: 1.32; } .title { margin-top: 8px; }
.key { margin-top: 18px; padding: 12px 20px 8px; } .key .kt { margin-bottom: 6px; } .key .kc > div { margin-bottom: 6px; line-height: 1.32; }
.body { margin-top: 20px; } footer { margin-top: 16px; padding-top: 12px; line-height: 1.38; }
"""


def render(pw, html_text):
    br = pw.chromium.launch(env=dict(os.environ, HOME=TMP, TMPDIR=TMP))   # new: a temporary HOME for the browser
    pg = br.new_page(viewport={'width': W, 'height': 2000}, device_scale_factor=1)
    pg.set_content(html_text, wait_until='load')
    pg.evaluate('document.fonts.ready')
    H = int(pg.evaluate("document.getElementById('page').scrollHeight"))
    H += H % 2
    pg.set_viewport_size({'width': W, 'height': H})
    pg.evaluate('document.fonts.ready')
    dom = pg.evaluate(MEASURE_JS)
    return br, pg, H, dom


# ---------------------------------------------------------------- new: paths, fonts, the two images, the comparison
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
    global TMP
    ap = argparse.ArgumentParser(description='Draw the two images of the amounts from build/inputs/record.tsv and version 2026-12-07c.')
    ap.add_argument('--analysis', default=str(PACK.parent.parent), help='root of the analysis repository (default: found from this file)')
    ap.add_argument('--data', default=None, help='root of the data repository (default: usaid-files-data beside the analysis repository)')
    ap.add_argument('--out', default=None, help='a new folder for the outputs (default: build/rebuilt beside this script)')
    ap.add_argument('--system-fonts', action='store_true', help="use the machine's fonts instead of build/fonts/")
    ap.add_argument('--order', choices=['size', 'place'], default='size')
    ap.add_argument('--plant-overlap', action='store_true', help='control: pull the subtitle onto the title; the build must refuse')
    ap.add_argument('--look', help='a PNG path: save the pictures (path _A.png and _B.png) even with layout faults, to look at them')
    a = ap.parse_args()
    root = Path(a.analysis).resolve()
    data = Path(a.data).resolve() if a.data else root.parent / 'usaid-files-data'
    if not (data / 'text').is_dir():
        sys.exit(f'build: no text/ folder in {data}: give --data <root of the data repository>')
    pack = root / 'figures' / NAME
    inputs = pack / 'build' / 'inputs'
    out = Path(a.out) if a.out else pack / 'build' / 'rebuilt'
    if out.exists():
        sys.exit(f'build: {out} exists; nothing is written over it (give --out a folder that does not exist)')
    if out.resolve() == pack.resolve():
        sys.exit('build: --out is the published figure folder; refused')
    L.set_paths(str(root), str(data), str(inputs))
    pins = L.check_pins()
    R = {r['id']: r for r in L.read_tsv(inputs / 'record.tsv')}
    D = L.build_lines()
    TMP = tempfile.mkdtemp(prefix='figure_build_')
    os.environ['TMPDIR'] = TMP
    tempfile.tempdir = TMP
    res = {}
    try:
        fonts = "the machine's fontconfig" if a.system_fonts else 'build/fonts/ only: ' + ', '.join(use_pack_fonts(pack / 'build' / 'fonts', TMP))
        from playwright.sync_api import sync_playwright
        from PIL import Image
        with sync_playwright() as pw:
            for v in ('A', 'B'):
                h, F = build_html(R, D, a.order, v)
                h = h.replace('</style>', TIGHT + '</style>', 1)          # the lane's tightened spacing of the two images
                if a.plant_overlap:
                    h = h.replace('<div class="sub"', '<div class="sub" style="margin-top:-80px"', 1)
                br, pg, H, dom = render(pw, h)
                version = br.version
                faults = layout_faults(dom, H)
                if H > MAX_H:
                    faults.append(f'image {v} is {H} high, more than {MAX_H}')
                name = OUTNAMES[v]
                print(f'build: image {v} ({name}); page {W} x {H}; {len(dom["lines"])} lines, {len(dom["acts"])} activities; '
                      f'{len(faults)} layout faults')
                if a.look:
                    print('  faults: ' + '; '.join(faults[:6]))
                    pg.screenshot(path=a.look.replace('.png', f'_{v}.png'), full_page=True)
                    br.close()
                    continue
                if faults:
                    br.close()
                    sys.exit(f'build: image {v} not saved: ' + '; '.join(faults[:12]))
                out.mkdir(parents=True, exist_ok=True)
                png = out / (name + '.png')
                pg.screenshot(path=str(png), full_page=False, clip={'x': 0, 'y': 0, 'width': W, 'height': H})
                br.close()
                (out / (name + '.html')).write_text(h, encoding='utf-8')
                json.dump(dom, open(out / (name + '_dom.json'), 'w', encoding='utf-8'), indent=0)
                with Image.open(png) as im:
                    if im.size != (W, H):
                        sys.exit(f'build: image {v} is {im.size}, not {W} x {H}')
                res[v] = dict(name=name, png=png, H=H, F=F)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    if a.look:
        print('build: LOOK ONLY, saved ' + ', '.join(a.look.replace('.png', f'_{v}.png') for v in ('A', 'B')))
        return
    with open(out / 'elements.tsv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['element', 'kind', 'text', 'record_id', 'source', 'image', 'record_on_images'])
        on = {}
        for v in ('A', 'B'):
            for eid, kind, text, rid in res[v]['F'].els:
                on.setdefault(rid, set()).add(v)
        for v in ('A', 'B'):
            F = res[v]['F']
            for eid, kind, text, rid in F.els:
                w.writerow([eid, kind, text, rid, R[rid]['source'], v, ' '.join(sorted(on[rid]))])
            for mid, kind, value, rid in F.marks:
                w.writerow([mid, 'mark: ' + kind, value, rid, R[rid]['source'] if rid in R else '', v, ''])
    print('browser:', version)
    print('fonts:', fonts)
    for p_, h_ in pins.items():
        print(f'table: {os.path.relpath(p_, root)} sha256 {h_}')
    print(f'record: {inputs / "record.tsv"} sha256 {sha256(inputs / "record.tsv")}')
    for v in ('A', 'B'):
        print(f'image {v}: {W} x {res[v]["H"]}; {len(res[v]["F"].els)} text elements, {len(res[v]["F"].marks)} marks')
    for f, pub in [(res[v]['png'], pack / (OUTNAMES[v] + '.png')) for v in ('A', 'B')] + [(out / 'elements.tsv', pack / 'elements.tsv')]:
        h = sha256(f)
        same = pub.exists() and h == sha256(pub)
        print(f'wrote {f} sha256 {h}: ' + ('EQUAL to the published ' if same else 'NOT equal to the published ') + pub.name)


if __name__ == '__main__':
    main()
