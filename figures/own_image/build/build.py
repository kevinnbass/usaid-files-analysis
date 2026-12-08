#!/usr/bin/env python3
"""build.py: draws the figure on USAID's own image (figures/own_image/own_image.png of the analysis repository) from its record,
build/inputs/record.tsv, and the owner's extract of version 2026-12-07a for the test "Promoting USAID's own image",
figures/sources/T5_2026-12-07a.tsv. Every piece of text drawn is the `text` of one record row (by id); the extract gives the roster's
order, its grade groups and the kept-apart groups the brackets join. Renders the page in a headless Chromium through Playwright at
2625 x 3000 CSS pixels, device scale 1, and writes into --out:
  own_image.png    the picture (2625 x 3000)
  figure.html      the page that was rendered
  figure_dom.json  each element's text and boxes as rendered
  elements.tsv     every text element and mark with its record row and that row's source (the columns of the published one)
Run from anywhere (the repository root is found from this file's place unless --analysis is given):
  python3 -I figures/own_image/build/build.py --out <a folder that does not exist yet>
Options: --analysis <root of the analysis repository>; --record <record.tsv> (default build/inputs/record.tsv beside this file);
--out <folder> (default <analysis>/figures/own_image/build/rebuilt; refused when it exists, so nothing is ever written over the
published picture); --system-fonts (use the machine's fontconfig, as the drawing lane did, instead of the pack's fonts);
--label-px N (roster type size, default 21, the published size); --plant-overlap (control: pulls the subtitle onto the title; the
layout check must refuse to save); --look PNG (save a picture even with layout faults, to look at them).
Layout: a top band (left: USAID's own words; right: the count and the two priced proposals), the roster across the full width in
five columns (paid for | done | proposed | proposed | proposed + discussed), the legend band and the foot. Refuses to save when
text overlaps, leaves the page or runs into the foot.
Fonts: by default the browser sees only the font files in build/fonts/ (the files it opened when the picture was drawn), through a
fontconfig file written to a temporary folder with the rendering settings of the machine the picture was drawn on (hintstyle
hintslight, rgba rgb, antialias true, lcdfilter lcddefault). Reads nothing but the record, the extract and the fonts; the page
text and tables the record rests on are checked by ../check_figure.py.
Repackaged for the analysis repository from the drawing lane's build.py and lib_record.py (2026-12-07): the page, its styles, the
two-pass layout, the column cut and the render are the lane's, unchanged; the reading of the record and the extract, the counts and
the roster's order are the lane's functions, copied below with their paths replaced; only the paths, the arguments, the fonts and
the final comparison with the published picture are new. The 1200- and 560-pixel copies the lane also wrote are not made here (they
are not published).
Licence of this script: MIT (LICENSE.md of the repository).
"""
import argparse
import collections
import csv
import hashlib
import html
import itertools
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent         # figures/own_image/build
PACK = HERE.parent                             # figures/own_image
NAME = 'own_image'
EXTRACT_REL = 'figures/sources/T5_2026-12-07a.tsv'
GRADES = ['paid for', 'done', 'proposed', 'discussed']


# ---------------------------------------------------------------- from the lane's lib_record.py (unchanged but for the paths)
def read_record(path):
    return collections.OrderedDict((r['id'], r) for r in csv.DictReader(open(path, encoding='utf-8', newline=''), delimiter='\t'))


def read_extract(path):
    rows = list(csv.DictReader(open(path, encoding='utf-8', newline=''), delimiter='\t'))
    acts = collections.OrderedDict()
    for r in rows:
        a = acts.setdefault(r['activity_id'], dict(id=r['activity_id'], label=r['label'], tgf=r['tests_grade_fit'],
                                                   kaf=r['kept_apart_from'].split(), rows=[]))
        if (a['label'], a['tgf'], a['kaf']) != (r['label'], r['tests_grade_fit'], r['kept_apart_from'].split()):
            raise SystemExit(f'{r["activity_id"]}: label, tests or partners differ between its rows')
        a['rows'].append(r)
    for a in acts.values():
        t5 = [p.strip() for p in a['tgf'].split(';') if p.strip().startswith('T5 ')]
        if not t5:
            raise SystemExit(f'{a["id"]}: no T5 entry in {a["tgf"]!r}')
        m = re.match(r'T5 (paid for|done|proposed|discussed) \((plain|strained|split)\)$', t5[0])   # the FIRST grade for T5
        if not m:
            raise SystemExit(f'{a["id"]}: unreadable T5 entry {t5[0]!r}')
        a['grade'], a['fit'] = m.group(1), m.group(2)
    return rows, acts


def pairs(acts):
    edges = set()
    for k, a in acts.items():
        for p in a['kaf']:
            if p not in acts:
                raise SystemExit(f'{k}: partner {p} is not in the extract')
            if k not in acts[p]['kaf']:
                raise SystemExit(f'{k} names {p} but {p} does not name {k}')
            edges.add(tuple(sorted((k, p))))
    return edges


def components(ids, edges):
    par = {i: i for i in ids}

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for x, y in edges:
        if x in par and y in par:
            par[find(x)] = find(y)
    comp = collections.OrderedDict()
    for i in ids:
        comp.setdefault(find(i), []).append(i)
    return list(comp.values())


def counts(acts):
    """Every count the figure draws from the extract, computed here."""
    edges = pairs(acts)
    plain = [k for k, a in acts.items() if a['fit'] == 'plain']
    pset = set(plain)
    c = {
        'all': len(acts),
        'by_grade': {g: sum(1 for a in acts.values() if a['grade'] == g) for g in GRADES},
        'by_fit': {f: sum(1 for a in acts.values() if a['fit'] == f) for f in ('plain', 'strained', 'split')},
        'plain': len(plain),
        'plain_by_grade': {g: sum(1 for k in plain if acts[k]['grade'] == g) for g in GRADES},
        'not_plain': len(acts) - len(plain),
        'pairs': len(edges),
        'with_partner': len({i for e in edges for i in e}),
        'pairs_in_plain': sum(1 for x, y in edges if x in pset and y in pset),
        'if_one': len(components(list(acts), edges)),
        'docs': len({r['document'] for a in acts.values() for r in a['rows']}),
        'passages': sum(len(a['rows']) for a in acts.values()),
    }
    return c, edges, plain


def roster(acts, plain, edges):
    """The roster's order: grade groups in the legend's order; inside a group, the extract's order, with the members of a kept-apart
    group that share the grade placed together (so a bracket can join them). Returns (order by grade, numbered groups) where the
    numbered groups are the kept-apart groups among the plain fits with two or more members, numbered by first appearance."""
    pset = set(plain)
    comps = [c for c in components(plain, [e for e in edges if e[0] in pset and e[1] in pset]) if len(c) > 1]
    comp_of = {i: n for n, c in enumerate(comps) for i in c}
    order = collections.OrderedDict()
    for g in GRADES:
        items = [k for k in plain if acts[k]['grade'] == g]
        out = []
        for k in items:
            if k in out:
                continue
            if k in comp_of:
                out += [m for m in items if comp_of.get(m) == comp_of[k] and m not in out]
            else:
                out.append(k)
        order[g] = out
    seen = []
    for g in GRADES:
        for k in order[g]:
            if k in comp_of and comp_of[k] not in seen:
                seen.append(comp_of[k])
    numbered = [comps[i] for i in seen]
    return order, numbered


L = type('L', (), {'GRADES': GRADES})          # the lane's page code reads L.GRADES


# ---------------------------------------------------------------- the lane's page, styles, layout check and column cut (unchanged)
W, H = 2625, 3000
RAMP = {'paid for': '#0e3d7e', 'done': '#1b64be', 'proposed': '#338ced', 'discussed': '#84b9f3'}   # the owner's four blues
INK_ON = {'paid for': '#ffffff', 'done': '#ffffff', 'proposed': '#ffffff', 'discussed': '#0b0b0b'}
GKEY = {'paid for': 'PAID', 'done': 'DONE', 'proposed': 'PROP', 'discussed': 'DISC'}
ACCENT = '#b5482b'

CSS = """
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body { width: %(W)dpx; height: %(H)dpx; overflow: hidden; background: #fbfaf6; }
#page { width: %(W)dpx; height: %(H)dpx; padding: 58px 90px 44px; display: flex; flex-direction: column; font-family: 'Inter', sans-serif;
        color: #191919; overflow: hidden; }
.kicker { font-size: 22px; font-weight: 600; letter-spacing: 0.12em; color: #6a6a6a; }
.title { font-size: 64px; font-weight: 700; line-height: 1.06; margin-top: 12px; letter-spacing: -0.012em; }
.sub { font-size: 25px; line-height: 1.38; color: #575757; margin-top: 14px; max-width: 2350px; }
.top { display: grid; grid-template-columns: 800px 1575px; column-gap: 70px; margin-top: 28px; }
.head { font-size: 33px; font-weight: 700; line-height: 1.2; padding-bottom: 10px; border-bottom: 2px solid #191919; }
.quote { font-family: 'Noto Serif', serif; font-size: 30px; line-height: 1.34; margin-top: 20px; color: #141414; }
.quote b { font-weight: 700; }
.cite { font-size: 17.5px; line-height: 1.36; color: #5e5e5e; margin-top: 8px; }
.countrow { display: flex; align-items: flex-end; gap: 22px; margin-top: 18px; }
.big { font-size: 112px; font-weight: 750; line-height: 0.86; letter-spacing: -0.02em; }
.eq { font-size: 36px; font-weight: 650; line-height: 1.15; }
.univ { font-size: 21px; color: #5e5e5e; margin-top: 6px; }
.strip { display: flex; gap: 3px; height: 22px; margin-top: 16px; }
.strip div { height: 22px; }
.strip div:first-child { border-radius: 4px 0 0 4px; }
.strip div:last-child { border-radius: 0 4px 4px 0; }
.callhead { font-size: 21px; font-weight: 700; letter-spacing: 0.08em; color: %(ACCENT)s; margin-top: 24px; }
.calls { display: grid; grid-template-columns: 1fr 1fr; column-gap: 30px; margin-top: 10px; }
.call { background: #ffffff; border-left: 9px solid %(ACCENT)s; padding: 18px 24px 18px 24px; box-shadow: 0 0 0 1px #e3dfd5 inset; }
.callrow { display: flex; align-items: center; gap: 16px; }
.tag { font-size: 30px; font-weight: 750; color: %(ACCENT)s; }
.pill { font-size: 50px; font-weight: 750; line-height: 1.12; color: #ffffff; background: #338ced; padding: 0 14px; border-radius: 6px;
        letter-spacing: 0.02em; }
.amt { font-size: 50px; font-weight: 750; line-height: 1.12; color: #141414; letter-spacing: -0.01em; white-space: nowrap; }
.cq { font-family: 'Noto Serif', serif; font-size: 24px; line-height: 1.36; margin-top: 12px; color: #141414; }
.ccx { font-size: 17.5px; line-height: 1.38; color: #444; margin-top: 8px; }
.csrc { font-size: 17.5px; line-height: 1.36; color: #5e5e5e; margin-top: 8px; }
.rhead { margin-top: 24px; display: flex; align-items: baseline; gap: 18px; padding-bottom: 10px; border-bottom: 2px solid #191919; }
.rhead .named { font-size: 24px; font-weight: 650; color: #191919; }
.rhead .more { font-size: 22px; color: #5e5e5e; }
.roster { display: grid; grid-template-columns: repeat(5, 1fr); column-gap: 22px; margin-top: 12px; align-items: stretch; }
.col { padding: 0 10px 8px 8px; }
.col.light { background: #edf3fb; }
.ghead { display: flex; align-items: baseline; justify-content: space-between; padding: 7px 12px 8px; margin: 0 -10px 12px -8px; }
.ghead .gw { font-size: 32px; font-weight: 750; letter-spacing: 0.01em; }
.ghead .gn { font-size: 32px; font-weight: 750; }
.ghead.cont .gw { font-size: 27px; }
.gsep { height: 16px; }
.run { position: relative; }
.run.br::before { content: ''; position: absolute; left: 0px; top: 5px; bottom: 11px; width: 8px; border: 3px solid #4a4a4a;
                  border-right: none; border-radius: 3px 0 0 3px; }
.item { display: grid; grid-template-columns: 13px 26px 1fr; align-items: start; margin-bottom: 7px; font-size: %(LAB)spx; line-height: 1.24; }
.item .mk { grid-column: 2; width: 16px; height: 16px; margin-top: %(MKTOP)spx; border-radius: 2px; }
.item .mk.hollow { border: 3.5px solid; background: transparent !important; }
.item .lab { grid-column: 3; color: #191919; }
.pn { display: inline-block; min-width: 24px; height: 24px; border-radius: 12px; border: 2px solid #4a4a4a; font-size: 14.5px; font-weight: 700;
      line-height: 20px; text-align: center; color: #222; background: #fff; padding: 0 3px; margin-right: 6px; vertical-align: 1px; }
.item .tg { color: %(ACCENT)s; font-weight: 750; }
.item .dg { color: #191919; font-weight: 700; }
.item .pg { display: block; font-size: 18.5px; font-style: italic; color: #555; margin-top: 1px; line-height: 1.25; }
.bottom { margin-top: auto; padding-top: 14px; border-top: 1px solid #c9c6bd; }
.grow { display: grid; grid-template-columns: repeat(4, 1fr); column-gap: 26px; }
.prow { display: grid; grid-template-columns: 1.25fr 1.1fr 0.9fr; column-gap: 26px; margin-top: 10px; }
.keyp { margin-top: 10px; font-size: 17px; line-height: 1.4; color: #3a3a3a; }
.keyp .kt { font-weight: 700; color: #333; margin-right: 10px; }
.keyp .keyl + .keyl::before { content: '\u00a0\u00a0\u00b7\u00a0\u00a0'; color: #8a8a8a; }
.boxtitle { font-size: 20px; font-weight: 700; color: #333; margin-bottom: 8px; }
.leg { display: grid; grid-template-columns: 30px 1fr; column-gap: 10px; align-items: start; font-size: 17.5px; line-height: 1.34; color: #3a3a3a; }
.leg .w { font-weight: 700; color: #191919; }
.leg .w::after { content: ':'; }
.sw { width: 22px; height: 22px; border-radius: 4px; margin-top: 1px; }
.sw.hollow { background: transparent !important; border: 4px solid; }
.keyl b { color: #191919; }
footer { margin-top: 14px; padding-top: 12px; border-top: 1px solid #c9c6bd; font-size: 18.5px; line-height: 1.42; color: #555; }
footer .fh { font-weight: 700; color: #333; }
footer .src { margin-top: 6px; font-size: 16.5px; color: #6a6a6a; }
"""


class Fig:
    def __init__(self, record):
        self.R = record
        self.els = []        # (id, kind, text, record id)
        self.marks = []      # (id, kind, value, record id)

    def t(self, rid, kind, cls='', tag='span', inner=None):
        """A text element: the text of record row rid, verbatim."""
        if rid not in self.R:
            sys.exit(f'build: no record row {rid}')
        text = self.R[rid]['text']
        eid = f'E{len(self.els) + 1:03d}'
        self.els.append((eid, kind, text, rid))
        body = inner if inner is not None else html.escape(text, quote=False)
        c = f' class="{cls}"' if cls else ''
        return f'<{tag}{c} data-el="{eid}" data-rec="{rid}">{body}</{tag}>'

    def mark(self, kind, value, rid, style, cls=''):
        mid = f'M{len(self.marks) + 1:03d}'
        self.marks.append((mid, kind, str(value), rid))
        return f'<div class="{cls}" data-mark="{mid}" data-value="{value}" data-rec="{rid}" style="{style}"></div>'


def columns(order, cuts):
    k1, k2 = cuts
    p = order['proposed']
    return [[('paid for', order['paid for'], False)], [('done', order['done'], False)],
            [('proposed', p[:k1], False)], [('proposed', p[k1:k2], True)],
            [('proposed', p[k2:], True), ('discussed', order['discussed'], False)]]


def build_html(R, acts, order, numbered, cuts, lab_px):
    F = Fig(R)
    num_of = {i: n + 1 for n, c in enumerate(numbered) for i in c}
    for n, c in enumerate(numbered, 1):
        if R[f'PAIR_{n}']['source'].split('connected members ')[1].split() != c:
            sys.exit(f'build: PAIR_{n} in record.tsv names other members than the roster\'s group {c}')
    dag = set(R['DAGGER']['source'].split(': ')[-1].split())
    tag_of = {'c1_05-a001': 'TAG_1', 'c1_05-a003': 'TAG_2'}
    prog = {rid[5:] for rid in R if rid.startswith('PROG_')}         # programs among the 85 (umbrella_of)
    o = ['<!DOCTYPE html><html><head><meta charset="utf-8"><style>',
         CSS % dict(W=W, H=H, ACCENT=ACCENT, LAB=lab_px, MKTOP=round(lab_px * 0.2, 1)),
         '</style></head><body><div id="page">']
    # ---------------------------------------------------------------- header
    o.append('<header>' + F.t('W_KICKER', 'kicker', 'kicker', 'div') + F.t('W_TITLE', 'title', 'title', 'div')
             + F.t('W_SUB', 'subtitle', 'sub', 'div') + '</header>')
    # ---------------------------------------------------------------- top band, left: USAID's own words
    lead = R['S_WWD_LEAD']['text']
    wwd = R['S_WWD']['text']
    if not wwd.startswith('"' + lead):
        sys.exit('build: S_WWD does not open with S_WWD_LEAD')
    wwd_inner = '"<b>' + html.escape(lead, quote=False) + '</b>' + html.escape(wwd[1 + len(lead):], quote=False)
    o.append('<div class="top"><section id="left">' + F.t('W_LEFT_HEAD', 'side heading', 'head', 'div')
             + F.t('S_MISSION', 'statement', 'quote', 'div') + F.t('S_MISSION_CITE', 'citation', 'cite', 'div')
             + F.t('S_WWD', 'statement', 'quote', 'div', inner=wwd_inner) + F.t('S_WWD_CITE', 'citation', 'cite', 'div') + '</section>')
    # ---------------------------------------------------------------- top band, right: the count and the two priced proposals
    o.append('<section id="right">' + F.t('W_RIGHT_HEAD', 'side heading', 'head', 'div'))
    o.append('<div class="countrow">' + F.t('N109', 'count (total)', 'big', 'div') + '<div>' + F.t('W_COUNT_EQ', 'count line', 'eq', 'div')
             + F.t('W_COUNT_UNIV', 'count universe', 'univ', 'div') + '</div></div>')
    segs = []
    for g in L.GRADES:
        v = int(R[f'N_{GKEY[g]}']['text'])
        segs.append(F.mark('count strip segment', v, f'N_{GKEY[g]}', f'flex:{v} 1 0;background:{RAMP[g]}'))
    o.append('<div class="strip">' + ''.join(segs) + '</div>')
    o.append(F.t('W_CALL_HEAD', 'callout heading', 'callhead', 'div') + '<div class="calls">')
    for n, (q, amt, src, ctx) in ((1, ('Q1', 'Q1_AMT', 'Q1_SRC', None)), (2, ('Q2', 'Q2_AMT', 'Q2_SRC', 'Q2_CTX'))):
        o.append('<div class="call"><div class="callrow">' + F.t(f'TAG_{n}', 'callout tag', 'tag') + F.t('W_PROPOSED', 'callout grade word', 'pill')
                 + F.t(amt, 'callout amount', 'amt') + '</div>' + F.t(q, 'callout quotation', 'cq', 'div')
                 + (F.t(ctx, 'callout context quotation', 'ccx', 'div') if ctx else '') + F.t(src, 'callout source', 'csrc', 'div') + '</div>')
    o.append('</div></section></div>')
    # ---------------------------------------------------------------- the roster, full width
    o.append('<div class="rhead">' + F.t('W_NAMED', 'roster heading', 'named') + F.t('W_24', 'roster note: not named', 'more') + '</div>')
    o.append('<div class="roster">')
    for ci, col in enumerate(columns(order, cuts)):
        light = col[0][0] in ('proposed', 'discussed')
        o.append(f'<div class="col{" light" if light else ""}" data-col="{ci + 1}">')
        for gi, (g, items, cont) in enumerate(col):
            k = GKEY[g]
            if gi:
                o.append('<div class="gsep"></div>')
            head = (F.t('G_PROP2', 'group heading', 'gw') if cont else F.t(f'G_{k}', 'group heading', 'gw') + F.t(f'NP_{k}', 'group count', 'gn'))
            o.append(f'<div class="ghead{" cont" if cont else ""}" style="background:{RAMP[g]};color:{INK_ON[g]}">{head}</div>')
            i = 0
            while i < len(items):        # a run: consecutive members of one kept-apart group within this grade
                j = i + 1
                if items[i] in num_of:
                    while j < len(items) and num_of.get(items[j]) == num_of[items[i]]:
                        j += 1
                run = items[i:j]
                o.append(f'<div class="run{" br" if len(run) > 1 else ""}">')
                for a in run:
                    hollow = g in ('proposed', 'discussed')
                    mk = F.mark('roster marker', g, f'L_{a}', f'background:{RAMP[g]};border-color:{RAMP[g]}', 'mk' + (' hollow' if hollow else ''))
                    pn = F.t(f'PAIR_{num_of[a]}', 'pair number', 'pn') if a in num_of else ''
                    extra = ''
                    if a in tag_of:
                        extra += ' ' + F.t(tag_of[a], 'roster tag', 'tg')
                    if a in dag:
                        extra += ' ' + F.t('DAGGER', 'roster dagger', 'dg')
                    if a in prog:
                        extra += F.t(f'PROG_{a}', 'program tag', 'pg')
                    o.append(f'<div class="item" data-act="{a}" data-grade="{g}">{mk}<span class="lab">{pn}'
                             + F.t(f'L_{a}', 'roster label') + extra + '</span></div>')
                o.append('</div>')
                i = j
        o.append('</div>')
    o.append('</div>')
    # ---------------------------------------------------------------- legend band: grades; pairs, dagger, tags; abbreviations
    o.append('<div class="bottom">' + F.t('W_LEG_TITLE', 'legend title', 'boxtitle', 'div') + '<div class="grow">')
    for g in L.GRADES:
        k = GKEY[g]
        hollow = g in ('proposed', 'discussed')
        sw = F.mark('legend swatch', g, f'G_{k}', f'background:{RAMP[g]};border-color:{RAMP[g]}', 'sw' + (' hollow' if hollow else ''))
        o.append(f'<div class="leg">{sw}<div>' + F.t(f'G_{k}', 'legend grade word', 'w') + ' ' + F.t(f'GD_{k}', 'legend definition')
                 + '</div></div>')
    o.append('</div><div class="prow">')
    o.append('<div class="leg"><div><span class="pn" style="margin:0"></span></div><div>' + F.t('W_LEG_PAIR', 'legend pairs') + '</div></div>')
    o.append('<div class="leg"><div class="dg" style="font-size:21px;font-weight:700;text-align:center">'
             + F.t('DAGGER', 'legend dagger mark') + '</div><div>' + F.t('W_LEG_DAGGER', 'legend dagger') + '</div></div>')
    o.append('<div class="leg" style="grid-template-columns: 62px 1fr"><div style="font-size:18px;font-weight:750;color:' + ACCENT + '">'
             + F.t('TAG_1', 'legend tag') + ' ' + F.t('TAG_2', 'legend tag') + '</div><div>' + F.t('W_LEG_TAG', 'legend tags') + '</div></div>')
    o.append('</div><div class="keyp">' + F.t('W_KEY_TITLE', 'key title', 'kt'))
    for rid in [r for r in R if r.startswith('K_')]:
        ab, ex = R[rid]['text'].split(': ', 1)
        o.append(F.t(rid, 'abbreviation', 'keyl', 'span', inner=f'<b>{html.escape(ab)}</b>: {html.escape(ex)}'))
    o.append('</div></div>')
    # ---------------------------------------------------------------- foot
    o.append('<footer><div>' + F.t('W_FOOT_H', 'foot heading', 'fh') + ' ' + ' '.join(
        F.t(r, 'foot') for r in ('W_SEL', 'W_83', 'W_FOOT_64', 'W_FOOT_PROGS', 'W_FOOT_410', 'W_FOOT_LEN', 'W_FOOT_AMT', 'W_FOOT_LAB',
                                 'W_FOOT_FIT')) + '</div>'
        + F.t('W_SOURCES', 'sources', 'src', 'div') + '</footer>')
    o.append('</div></body></html>')
    return '\n'.join(o), F


MEASURE_JS = r"""
() => {
  const page = document.getElementById('page');
  const out = {page: {scrollH: page.scrollHeight, clientH: page.clientHeight, scrollW: page.scrollWidth, clientW: page.clientWidth},
               els: [], marks: [], cols: []};
  for (const e of document.querySelectorAll('[data-el]')) {
    const rects = Array.from(e.getClientRects()).map(r => [r.left, r.top, r.right, r.bottom]);
    const up = e.parentElement.closest('[data-el]');
    out.els.push({id: e.dataset.el, rec: e.dataset.rec, text: e.innerText, rects: rects, nested: up ? up.dataset.el : null});
  }
  for (const m of document.querySelectorAll('[data-mark]')) {
    const r = m.getBoundingClientRect();
    out.marks.push({id: m.dataset.mark, rec: m.dataset.rec, value: m.dataset.value, box: [r.left, r.top, r.right, r.bottom]});
  }
  const box = s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
  out.top = box('.top'); out.roster = box('.roster'); out.bottom = box('.bottom'); out.foot = box('footer');
  for (const c of document.querySelectorAll('.col')) {
    const its = c.querySelectorAll('.item');
    out.cols.push({col: c.dataset.col, top: c.getBoundingClientRect().top,
                   contentBottom: its.length ? its[its.length - 1].getBoundingClientRect().bottom : 0,
                   items: Array.from(its).map(i => {const r = i.getBoundingClientRect();
                     return {act: i.dataset.act, h: r.height + parseFloat(getComputedStyle(i).marginBottom)};})});
  }
  out.rosterContentBottom = Math.max(...out.cols.map(c => c.contentBottom));
  out.topContentBottom = Math.max(...Array.from(document.querySelectorAll('.top section > *')).map(e => e.getBoundingClientRect().bottom));
  return out;
}
"""


def layout_faults(dom):
    faults = []
    p = dom['page']
    if p['scrollH'] > p['clientH'] + 1 or p['scrollW'] > p['clientW'] + 1:
        faults.append(f'the page overflows ({p["scrollW"]} x {p["scrollH"]})')
    if dom['rosterContentBottom'] > dom['bottom'][1] - 4:
        faults.append(f'the roster runs into the legend band ({dom["rosterContentBottom"]:.0f} > {dom["bottom"][1]:.0f})')
    lines = []
    for e in dom['els']:
        if not e['rects']:
            faults.append(f'{e["id"]} ({e["rec"]}) is not drawn')
        for r in e['rects']:
            if r[0] < -0.5 or r[1] < -0.5 or r[2] > W + 0.5 or r[3] > H + 0.5:
                faults.append(f'{e["id"]} ({e["rec"]}) leaves the page')
            if r[2] - r[0] > 0.5:
                lines.append((e['id'], e['rec'], e['nested'], r))
    for i in range(len(lines)):
        a = lines[i]
        for b in lines[i + 1:]:
            if a[0] == b[0] or a[2] == b[0] or b[2] == a[0]:
                continue
            ra, rb = a[3], b[3]
            if min(ra[2], rb[2]) - max(ra[0], rb[0]) > 1.5 and min(ra[3], rb[3]) - max(ra[1], rb[1]) > 1.5:
                faults.append(f'{a[0]} ({a[1]}) overlaps {b[0]} ({b[1]})')
    return faults


def best_cuts(order, numbered, hs):
    """Cut the proposed group into three columns (never inside a bracketed run) so the tallest of columns 3 to 5 is least."""
    prop = order['proposed']
    num_of = {i: n for n, cc in enumerate(numbered) for i in cc}
    ok = [k for k in range(1, len(prop)) if not (prop[k - 1] in num_of and num_of.get(prop[k]) == num_of[prop[k - 1]])]
    disc = sum(hs[x] for x in order['discussed']) + 70 + 16     # the discussed group, its heading and the gap above it
    cont = 6                                                     # a continued heading is a little shorter
    best = None
    for k1, k2 in itertools.combinations(ok, 2):
        hh = (sum(hs[x] for x in prop[:k1]), sum(hs[x] for x in prop[k1:k2]) - cont, sum(hs[x] for x in prop[k2:]) - cont + disc)
        if best is None or max(hh) < best[0]:
            best = (max(hh), (k1, k2))
    return best[1]


# ---------------------------------------------------------------- new: paths, fonts, the render's temporary folder, the comparison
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
    ap = argparse.ArgumentParser(description="Draw the figure on USAID's own image from build/inputs/record.tsv and the extract.")
    ap.add_argument('--analysis', default=str(PACK.parent.parent), help='root of the analysis repository (default: found from this file)')
    ap.add_argument('--record', default=None, help='the record (default: build/inputs/record.tsv beside this script)')
    ap.add_argument('--out', default=None, help='a new folder for the outputs (default: build/rebuilt beside this script)')
    ap.add_argument('--system-fonts', action='store_true', help="use the machine's fonts instead of build/fonts/")
    ap.add_argument('--label-px', type=float, default=21)
    ap.add_argument('--plant-overlap', action='store_true', help='control: pull the subtitle up onto the title; the build must refuse')
    ap.add_argument('--look', help='a PNG path: save the picture there even with layout faults, to look at them')
    a = ap.parse_args()
    root = Path(a.analysis).resolve()
    pack = root / 'figures' / NAME
    rec_path = Path(a.record) if a.record else pack / 'build' / 'inputs' / 'record.tsv'
    ex_path = root / EXTRACT_REL
    out = Path(a.out) if a.out else pack / 'build' / 'rebuilt'
    if out.exists():
        sys.exit(f'build: {out} exists; nothing is written over it (give --out a folder that does not exist)')
    if out.resolve() == pack.resolve():
        sys.exit('build: --out is the published figure folder; refused')
    R = read_record(rec_path)
    rows, acts = read_extract(ex_path)
    c, edges, plain = counts(acts)
    order, numbered = roster(acts, plain, edges)
    tmp = Path(tempfile.mkdtemp(prefix='figure_build_'))
    os.environ['TMPDIR'] = str(tmp)
    tempfile.tempdir = str(tmp)
    try:
        fonts = "the machine's fontconfig" if a.system_fonts else 'build/fonts/ only: ' + ', '.join(use_pack_fonts(pack / 'build' / 'fonts', tmp))
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(env=dict(os.environ, HOME=str(tmp), TMPDIR=str(tmp)))
            version = br.version
            pg = br.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
            lab = a.label_px
            # pass 1: measure every label at its column width (the proposed group's columns have the same width as the others)
            html1, _ = build_html(R, acts, order, numbered, (len(order['proposed']) // 3, 2 * len(order['proposed']) // 3), lab)
            pg.set_content(html1, wait_until='load')
            pg.evaluate('document.fonts.ready')
            dom = pg.evaluate(MEASURE_JS)
            hs = {it['act']: it['h'] for col in dom['cols'] for it in col['items']}
            cuts = best_cuts(order, numbered, hs)
            html2, F = build_html(R, acts, order, numbered, cuts, lab)
            if a.plant_overlap:
                html2 = html2.replace('<div class="sub"', '<div class="sub" style="margin-top:-70px"', 1)
            pg.set_content(html2, wait_until='load')
            pg.evaluate('document.fonts.ready')
            dom = pg.evaluate(MEASURE_JS)
            faults = layout_faults(dom)
            heights = [round(cc['contentBottom'] - cc['top']) for cc in dom['cols']]
            print(f'build: labels {lab}px; proposed cut after {cuts[0]} and {cuts[1]} of {len(order["proposed"])}; column heights {heights}; '
                  f'top band ends {dom["topContentBottom"]:.0f}; roster {dom["roster"][1]:.0f} to {dom["rosterContentBottom"]:.0f}; '
                  f'legend band starts {dom["bottom"][1]:.0f}; foot {dom["foot"][1]:.0f} to {dom["foot"][3]:.0f}')
            if a.look:
                pg.screenshot(path=a.look, full_page=True)
                print(f'build: LOOK ONLY, saved {a.look}; {len(faults)} layout faults: ' + '; '.join(faults[:6]))
                br.close()
                sys.exit(1 if faults else 0)
            if faults:
                br.close()
                sys.exit(f'build: figure not saved: {len(faults)} layout faults: ' + '; '.join(faults[:15]))
            out.mkdir(parents=True)
            png = out / f'{NAME}.png'
            pg.screenshot(path=str(png), full_page=False, clip={'x': 0, 'y': 0, 'width': W, 'height': H})
            br.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    (out / 'figure.html').write_text(html2, encoding='utf-8')
    json.dump(dom, open(out / 'figure_dom.json', 'w', encoding='utf-8'), indent=0)
    from PIL import Image
    with Image.open(png) as im:
        if im.size != (W, H):
            sys.exit(f'build: figure is {im.size}, not {W} x {H}')
    with open(out / 'elements.tsv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['element', 'kind', 'text', 'record_id', 'source'])
        for eid, kind, text, rid in F.els:
            w.writerow([eid, kind, text, rid, R[rid]['source']])
        for mid, kind, value, rid in F.marks:
            w.writerow([mid, 'mark: ' + kind, value, rid, R[rid]['source']])
    print('browser:', version)
    print('fonts:', fonts)
    print(f'size: ({W}, {H}); {len(F.els)} text elements, {len(F.marks)} marks')
    print(f'record: {rec_path} sha256 {sha256(rec_path)}')
    print(f'extract: {ex_path} sha256 {sha256(ex_path)}')
    for f, pub in ((png, pack / f'{NAME}.png'), (out / 'elements.tsv', pack / 'elements.tsv')):
        h = sha256(f)
        same = pub.exists() and h == sha256(pub)
        print(f'wrote {f} sha256 {h}: ' + ('EQUAL to the published ' if same else 'NOT equal to the published ') + pub.name)


if __name__ == '__main__':
    main()
