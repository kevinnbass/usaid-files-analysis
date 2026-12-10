"""build_cards.py: draws the cards on USAID and the Defense Department, 2021 to 2024, in USAID's own files, from ../data/ and
the data repository.

  python3 -I -B build_cards.py --data DATA --out OUT [--png] [--browser auto|chromium|chrome]

DATA is the data repository (DATA/usaid_files.sqlite is opened read-only: table documents, for the posted titles and the number of
files). OUT must not exist yet. Writes OUT/card-N.html, OUT/elements.tsv (every string drawn, with the claims it rests on),
OUT/claims.tsv, OUT/BUILD.txt and, with --png, OUT/card-N.png: each card a square of 1000 CSS pixels at scale 3, 3000 by 3000 pixels.
A card whose content is taller than its square stops the run. The fonts are those of power_style.py. Reads only its inputs; writes
only into OUT.
"""
import argparse
import csv
import html
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from power_style import FONTS  # noqa: E402

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
CSS = FONTS + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1000px;height:1000px;background:#FAF9F5;color:#141413;font-family:'Inter',system-ui,sans-serif;-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}
body{padding:24px 32px 18px;display:flex;flex-direction:column}
.mast{display:flex;justify-content:space-between;font-size:14px;letter-spacing:2.4px;font-weight:700;color:#77736A;text-transform:uppercase;padding-bottom:10px;border-bottom:1.5px solid #E1DCD0}
.k{font-size:15.5px;letter-spacing:1.2px;text-transform:uppercase;font-weight:700;color:#9A3E20;margin-top:12px;line-height:1.3}
h1{font-family:'Noto Serif',Georgia,serif;font-weight:700;letter-spacing:-0.6px;line-height:1.13;margin-top:6px;font-size:35px}
.foot{margin-top:8px;padding-top:7px;border-top:1.5px solid #E1DCD0;font-size:13px;line-height:1.38;color:#77736A}
.rl{margin-top:9px;display:flex;flex-direction:column;flex:1 1 auto;justify-content:space-between;gap:3px}
.er{display:grid;grid-template-columns:112px 1fr;gap:0 12px;background:#fff;border:1.5px solid #E1DCD0;border-radius:8px;overflow:hidden}
.ed{background:#141413;color:#fff;font-size:18px;font-weight:700;line-height:1.15;padding:7px 8px 7px 11px;display:flex;align-items:center}
.eb{padding:4px 10px 4px 0}
.ew{font-size:15px;line-height:1.22;color:#4A4843}
.ew .nm,.wh .nm{font-weight:700;color:#141413}
.eq{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:20px;line-height:1.17;margin-top:1px}
.em{font-size:11.5px;line-height:1.28;color:#6B675F;margin-top:2px}
.tg{display:inline-block;font-size:14px;letter-spacing:0.5px;font-weight:700;text-transform:uppercase;padding:1px 6px;border-radius:4px;background:#C96442;color:#fff;margin-left:6px;vertical-align:1px}
.key{font-size:12.5px;line-height:1.32;color:#6B675F;margin-top:5px}
.mid{flex:1 1 auto;display:flex;flex-direction:column;justify-content:center}
.box{background:#fff;border:1.5px solid #E1DCD0;border-radius:12px;padding:8px 18px 7px;margin-top:8px}
.box.nsc{border-left:8px solid #C96442}
.box.notes{border-left:8px solid #C96442;background:repeating-linear-gradient(135deg,#FFFFFF 0 9px,#FBF6F3 9px 18px)}
.box.usaid{border-left:8px solid #77736A}
.box.invite{border-left:8px solid #3B4A5E}
.box.card{border:1.5px dashed #77736A;background:#F3F1EC}
.sec{font-size:13.5px;letter-spacing:1.3px;text-transform:uppercase;font-weight:700;color:#9A3E20}
.box.usaid .sec,.box.card .sec{color:#4A4843}
.box.invite .sec{color:#3B4A5E}
.wh{font-size:15.5px;line-height:1.3;color:#4A4843;margin-top:3px}
.qt{font-family:'Noto Serif',Georgia,serif;font-size:20.5px;line-height:1.26;margin-top:4px;font-weight:700}
.box.usaid .qt,.box.invite .qt{font-weight:400}
.cw{font-size:16px;line-height:1.36;margin-top:4px;color:#2E2D2A}
.qs{font-size:12.5px;color:#6B675F;margin-top:4px;line-height:1.3}
.tl{margin-top:5px;line-height:1.75}
.tl .tg{margin:0 6px 0 0;font-size:13px}
.scene h1{font-size:37px}
.big h1{font-size:42px}
.roster h1{font-size:34px}
.big .qt{font-size:24px}
.big .wh{font-size:17px}
.big .cw{font-size:17.5px}
.rk{margin-top:6px;display:flex;flex-direction:column;flex:1 1 auto;justify-content:space-between;gap:3px}
.pr{display:grid;grid-template-columns:40px 1fr;gap:0 10px;background:#fff;border:1.5px solid #E1DCD0;border-radius:8px;padding:1px 12px 2px 6px}
.pn{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:24px;color:#9A3E20;text-align:center;line-height:1.1}
.pw{font-size:16.5px;line-height:1.16;color:#4A4843}
.pw .nm{font-weight:700;color:#141413;font-size:19px}
.pb{display:flex;align-items:center;gap:4px 9px;margin-top:2px;flex-wrap:wrap}
.bar{display:flex;height:20px;border-radius:3px;overflow:hidden;flex:none}
.sg{height:20px}
.sg.e{background:#C96442}
.sg.n{background:repeating-linear-gradient(135deg,#C96442 0 5px,#F1D9CF 5px 10px)}
.sg.p{background:#9C978C}
.tg.b{background:#E8E6DC;color:#3D3D3A;border:1px solid #B8B5A9}
.key .tg.lt{margin:0 3px 0 0;padding:1px 9px;font-size:12px;vertical-align:0}
.bn{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:24px;color:#141413;line-height:1}
.bf{font-size:16px;color:#4A4843}
.sp{font-size:16px;color:#4A4843}
.pb .tg{margin:0 0 0 0;font-size:15px}
.lg{display:inline-block;width:26px;height:14px;vertical-align:-1px;margin:0 4px 0 2px;border-radius:2px}
.lg.e{background:#C96442}.lg.n{background:repeating-linear-gradient(135deg,#C96442 0 4px,#F1D9CF 4px 8px)}.lg.p{background:#9C978C}
.ranking h1{font-size:29px}
.ranking .key{font-size:15px;line-height:1.27;color:#4A4843;margin-top:4px}
.ranking .foot{font-size:13px}
.roster .em{font-size:15.5px}
.roster .er{grid-template-columns:104px 1fr}
.roster .eb{padding:2px 10px 2px 0}
.roster .ew{font-size:16.5px}
.roster .eq{font-size:21px}
.roster h1{font-size:30px}
.roster .ed{font-size:19px}
.roster .key{font-size:15.5px;color:#4A4843}
.top{font-size:16.5px;line-height:1.27;color:#4A4843;margin-top:5px}
.top .nm{font-weight:700;color:#141413}
.qt.pw2{}
.eq .lead{font-family:'Inter',system-ui,sans-serif;font-size:14.5px;color:#4A4843;font-weight:400}
.qt .lead{font-family:'Inter',system-ui,sans-serif;font-size:15.5px;color:#2E2D2A;font-weight:400}
.qt .lead .nm{font-weight:700;color:#141413}
.big .qt .lead{font-size:17px}
.box.gec{border-left:8px solid #C96442}
.box.summary{border-left:8px solid #77736A;background:repeating-linear-gradient(135deg,#FFFFFF 0 9px,#F5F3EE 9px 18px)}
.box.prepared{border-left:8px solid #3B4A5E}
.box.prepared .sec{color:#3B4A5E}
.box.summary .sec{color:#4A4843}
.box.usaid .qt,.box.summary .qt,.box.prepared .qt,.box.card .qt{font-weight:400}
.wh2{margin-top:7px}
.kinds h1{font-size:32px}
.kl{margin-top:8px;display:flex;flex-direction:column;flex:1 1 auto;justify-content:space-between;gap:4px}
.kr{background:#fff;border:1.5px solid #E1DCD0;border-radius:10px;padding:6px 14px 6px;display:grid;grid-template-columns:96px 1fr;gap:0 14px}
.kr.other{background:#F3F1EC}
.kn{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:52px;line-height:1;color:#9A3E20;text-align:right;padding-top:2px}
.kr.other .kn{color:#77736A}
.klab{font-size:20px;font-weight:700;line-height:1.18;color:#141413}
.kb{display:flex;align-items:center;gap:10px;margin-top:5px}
.kbar{display:flex;height:22px;border-radius:3px;overflow:hidden;flex:none}
.ks{height:22px}
.ky{font-size:15px;color:#4A4843;white-space:nowrap}
.kq{font-family:'Noto Serif',Georgia,serif;font-size:19px;line-height:1.22;margin-top:4px;color:#141413}
.kw{font-size:14px;line-height:1.3;color:#4A4843;margin-top:2px}
.kw .nm{font-weight:700;color:#141413}
.y2020{background:#F1D9CF}.y2021{background:#E2A68B}.y2022{background:#C96442}.y2023{background:#9A3E20}.y2024{background:#5C2613}
.ynone{background:#CFCBC1}
.kinds .key{font-size:15px;line-height:1.3;color:#4A4843;margin-top:7px}
.overview h1{font-size:37px}
.tot{display:flex;gap:0 34px;margin-top:14px;align-items:flex-end}
.tn{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:64px;line-height:1;color:#9A3E20}
.tl2{font-size:19px;font-weight:700;color:#141413;line-height:1.15;margin-top:3px}
.yb{margin-top:16px}
.yl{font-size:16px;letter-spacing:1.1px;text-transform:uppercase;font-weight:700;color:#4A4843}
.ybar{display:flex;height:46px;border-radius:4px;overflow:hidden;margin-top:6px;width:936px}
.yg{display:flex;justify-content:space-between;margin-top:7px;width:936px}
.yi{font-size:19px;color:#141413;white-space:nowrap}
.yi b{font-family:'Noto Serif',Georgia,serif;font-size:25px}
.oq{margin-top:12px;display:flex;flex-direction:column;flex:1 1 auto;justify-content:space-between;gap:6px}
.or{background:#fff;border:1.5px solid #E1DCD0;border-left:8px solid #77736A;border-radius:10px;padding:7px 16px 7px}
.oh{font-size:18px;font-weight:700;letter-spacing:0.2px;color:#4A4843;line-height:1.2}
.oqt{font-family:'Noto Serif',Georgia,serif;font-size:20.5px;line-height:1.24;margin-top:3px;color:#141413}
.ow{font-size:14.5px;line-height:1.3;color:#4A4843;margin-top:3px}
.ow .nm{font-weight:700;color:#141413}
.overview .key{font-size:15px;line-height:1.3;color:#4A4843;margin-top:8px}
.lg.y2020{background:#F1D9CF}.lg.y2021{background:#E2A68B}.lg.y2022{background:#C96442}.lg.y2023{background:#9A3E20}.lg.y2024{background:#5C2613}.lg.ynone{background:#CFCBC1}

.box.counsel{border-left:8px solid #C96442}
.box.company{border-left:8px solid #3B4A5E}
.box.company .sec{color:#3B4A5E}
.box.partner{border-left:8px solid #9A3E20}
.box.company .qt,.box.usaid .qt{font-weight:400}
.two{display:flex;gap:0 34px;margin-top:16px}
.co{width:400px}.yc{flex:1}
.two .yl{font-size:13.5px;letter-spacing:.7px}
.cr{display:flex;align-items:center;gap:8px;margin-top:9px}
.cn{font-size:20px;font-weight:700;width:98px}
.cb{display:inline-block;height:28px;background:#C96442;border-radius:3px}
.cv{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:23px}
.cols{display:flex;align-items:flex-end;gap:4px;margin-top:8px;height:176px}
.cl{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end}
.cl.nn{flex:1.7;margin-left:8px}
.vn{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:16px}
.vb{display:block;width:100%;background:#9A3E20;border-radius:2px 2px 0 0;margin-top:2px}
.vb.n{background:#CFCBC1}
.vy{font-size:15px;color:#4A4843;margin-top:3px;white-space:nowrap}
.il .lead{margin-right:0}
.timeline h1{font-size:30px}
.timeline .rl{margin-top:7px;gap:4px}
.timeline .er{grid-template-columns:168px 1fr}
.timeline .ed{font-size:19px;white-space:normal;flex-direction:column;align-items:flex-start;justify-content:center;gap:2px}
.timeline .ed .dp{font-size:13px;font-weight:700;letter-spacing:.6px;text-transform:uppercase;color:#E8E6DC}
.timeline .eb{padding:3px 12px 3px 0}
.timeline .ew{font-size:14px}
.timeline .eq{font-size:16px;font-weight:400;line-height:1.2}
.timeline .em{font-size:12px;margin-top:1px}
.timeline .key{font-size:14px;line-height:1.3;color:#4A4843;margin-top:7px}
.box.odni{border-left:8px solid #3B4A5E}
.box.odni .sec{color:#3B4A5E}
.box.odni .qt,.box.notes .qt{font-weight:400}
.box.notes .sec{color:#4A4843}
'''
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
MONTHS = 'January February March April May June July August September October November December'.split()


DATE_NB = r'\b(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)[a-z]*\.? (?:\d{1,2}, )?\d{4}\b'


def tsv(name):
    with open(PACK / 'data' / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def day(t):
    m = re.search(r'\b([A-Za-z]{3})[A-Za-z]*\.? (\d{1,2}),? (\d{4})', t)
    mm = [i for i, n in enumerate(MONTHS, 1) if m and n.lower().startswith(m[1].lower())]
    return (int(m[3]), mm[0], int(m[2])) if mm else None


def drawn_day(d):
    return f'{MON[d[1] - 1]} {d[2]}, {d[0]}'


YEARS = [str(y) for y in range(2013, 2025)]
COMPANIES = ['Meta', 'Google', 'Twitter', 'Microsoft']


def years_in(d):
    """the years a printed date gives: a four-digit 20xx, or the yy of a m/d/yy date"""
    return set(re.findall(r'\b(20[012]\d)\b', d)) | {'20' + y for y in re.findall(r'\b\d{1,2}/\d{1,2}/(\d{2})\b', d)}


def totals(rows):
    """card 1's counts, from data/rows.tsv: passages (column passage, each once), runs of words, files; passages by the company any of
    their rows names; passages by year, a passage counting under a year only where every row of it prints that one year ('none' else)"""
    per = {}
    for r in rows:
        per.setdefault(r['passage'], []).append(r)
    year, co = {}, {}
    for p, rs in per.items():
        sets = [years_in(r['date_printed']) for r in rs]
        year[p] = next(iter(sets[0])) if len(sets[0]) == 1 and all(x == sets[0] for x in sets) else 'none'
        co[p] = {c.strip() for r in rs for c in r['company'].split(';')}
    ys = sorted(v for v in year.values() if v != 'none')
    return {'n_pass': len(per), 'n_runs': len({r['run'] for r in rows}), 'n_docs': len({r['doc_id'] for r in rows}), 'y0': ys[0], 'y1': ys[-1],
            'by_year': {y: sum(v == y for v in year.values()) for y in YEARS + ['none']},
            'by_co': {c: sum(c in x for x in co.values()) for c in COMPANIES}}


class Build:
    def __init__(self, data):
        self.S = json.loads((PACK / 'data' / 'cards.json').read_text(encoding='utf-8'))
        self.rows = tsv('rows.tsv')
        self.R = {r['uid']: r for r in self.rows}
        self.q = {r['qid']: r for r in tsv('quotes.tsv')}
        self.d = {r['did']: r for r in tsv('dates.tsv')}
        self.p = {r['pid']: r for r in tsv('people.tsv')}
        self.w = {r['wid']: r for r in tsv('page_words.tsv')}
        self.REL = {r['uid']: r for r in tsv('released_rows.tsv')}
        self.k = {r['kid']: r for r in tsv('card_words.tsv')}
        con = sqlite3.connect((Path(data) / 'usaid_files.sqlite').resolve().as_uri() + '?mode=ro', uri=True)
        self.titles = dict(con.execute('select id, title_on_usaid_gov from documents'))
        con.close()
        self.elements, self.claims = [], {}
        self.card, self.n = 0, 0
        self.ids = []

    def claim(self, cid, **kw):
        if cid not in self.claims:
            b = dict.fromkeys(['id', 'kind', 'value', 'passage', 'document', 'page', 'where', 'printed_as', 'basis'], '')
            b.update({k: str(v) for k, v in kw.items()}, id=cid)
            self.claims[cid] = b
        return cid

    def cq(self, qid):
        q = self.q[qid]
        if q['uid'] in self.REL:          # a kept row of the published data release (its rows.jsonl)
            r = self.REL[q['uid']]
            return self.claim('Q:' + qid, kind='quote', value=q['text'], passage=q['uid'], document=r['doc_id'], page=r['page'], where='released row, grade ' + r['grade'],
                              basis="word for word inside this row's quotation in the published data release (data/released_rows.tsv) and on its page")
        r = self.R[q['uid']]
        return self.claim('Q:' + qid, kind='quote', value=q['text'], passage=q['uid'], document=r['doc_id'], page=r['page'], where=r['kind'],
                          basis="word for word inside this checked passage's quotation (data/rows.tsv) and on its page (DATA table pages)")

    def cd(self, did):
        d = self.d[did]
        return self.claim('D:' + did, kind='date', value=d['drawn'], document=d['document'], page=d['page'], where=d['date_line'],
                          printed_as=d['printed_on_the_page'], basis='the date line as the page prints it')

    def ct(self, doc):
        return self.claim('T:' + doc, kind='title', value=self.titles[doc], document=doc, basis='documents.title_on_usaid_gov')

    def cw(self, wid):
        w = self.w[wid]
        if w['whose']:          # a quotation in no row of the security table or the data release: a quote claim with an empty passage, found on its page
            return self.claim('W:' + wid, kind='quote', value=w['text'], passage='', document=w['document'], page=w['page'], where=w['where'],
                              basis='word for word from the page (DATA table pages); in no checked passage of the security table and no row of the data release; read by: ' + w['read_by'])
        if w.get('basis'):          # page words whose basis the keepers of the data gave word for word
            return self.claim('W:' + wid, kind='page', value=w['text'], document=w['document'], page=w['page'], where=w['where'], basis=w['basis'])
        return self.claim('W:' + wid, kind='page', value=w['text'], document=w['document'], page=w['page'], where=w['where'],
                          basis='word for word from the page (DATA table pages); in no checked passage' + ('; ' + w['read_by'] if w.get('read_by') else ''))

    def ck(self, kid, text):
        k = self.k[kid]
        return self.claim('K:' + kid, kind='card', value=text, document=k['document'], page=k['page'], where=k['what_the_page_says'],
                          basis="the card's own words: what the page says where no checked passage carries the line")

    def cn(self, pid):
        p = self.p[pid]
        out = [self.claim('N:' + pid, kind='name', value=p['name'], document=p['document'], page=p['page'], where=p['where'],
                          printed_as=p['name_as_printed'], basis=p['table_line'] or 'WAITING: ' + p['waiting'])]
        if p['role']:
            out.append(self.claim('R:' + pid, kind='role', value=p['role'], document=p['document'] if p['role_as_printed'] else '',
                                  page=p['page'] if p['role_as_printed'] else '', where=p['where'], printed_as=p['role_as_printed'],
                                  basis=p['table_line'] or 'WAITING: ' + p['waiting']))
        return out

    def cf(self, text):
        return self.claim('F:' + re.sub(r'\W+', '_', text)[:40].strip('_'), kind='fixed', value=text, basis='cards.json')

    def cc(self, key, v, basis):
        return self.claim('C:' + key, kind='count', value=v, basis=basis)

    def el(self, kind, text, claims, tag='span', cls='', waiting='', whose=''):
        self.n += 1
        eid = f'c{self.card}.{kind}{self.n:02d}'
        if self.ids:          # cards.json "element_ids": a card drawn again keeps the ids of its earlier elements; new ones follow its last
            eid = self.ids[self.n - 1]
            assert eid.startswith(f'c{self.card}.{kind}') and eid[len(f'c{self.card}.{kind}'):].isdigit(), (eid, kind)
        claims = list(dict.fromkeys(claims))
        self.elements.append({'element': eid, 'card': self.card, 'kind': kind, 'text': text, 'claims': ' '.join(claims), 'waiting': waiting,
                              'whose_words': whose})
        t = html.escape(text)
        if kind == 'cardwords':          # in the cards' own lines a date never breaks across lines
            t = re.sub(DATE_NB, lambda m: m.group(0).replace(' ', '&nbsp;'), t)
        return f'<{tag}{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} data-el="{eid}">{t}</{tag}>'

    def fill(self, t):
        cl = []

        def rep(m):
            k, v = m.groups()
            if k == 'q':
                cl.append(self.cq(v))
                return '"' + self.q[v]['text'] + '"'
            if k == 'w':
                cl.append(self.cw(v))
                return '"' + self.w[v]['text'] + '"'
            cl.append(self.cd(v))
            return self.d[v]['drawn']
        return re.sub(r'\{([qwd]):(\w+)\}', rep, t), cl

    def person(self, pid, short=False, role_pid=None):
        """The name as the page with pid prints it; the role from role_pid (another page's fuller title for the same person) when given."""
        p = self.p[pid]
        wt = 'waiting: ' + p['waiting'] if p['waiting'] else ''
        cl = self.cn(pid)
        rp = self.p[role_pid] if role_pid else p
        rcl = self.cn(role_pid)[1:] if role_pid else cl[1:]
        s = self.el('name', p['name'] + (',' if rp['role'] and not short else ''), cl[:1] if role_pid else cl, cls='nm', waiting=wt)
        if rp['role'] and not short:
            s += ' ' + self.el('role', rp['role'], rcl, waiting=wt)
        return s

    def mast(self, N):
        return '<div class="mast">' + self.el('mast', self.S['mast'], [self.cf(self.S['mast'])]) + self.el('pagenum', f'{self.card} / {N}', [self.cc('cards', N, 'cards.json: the number of cards')]) + '</div>'

    def foot(self, extra=''):
        n = len(self.titles)
        return f'<div class="foot"{extra}>' + self.el('foot', self.S['foot'].format(n_files=n), [self.cc('n_files', n, 'DATA table documents'), self.cf(self.S['foot'])]) + '</div>'

    def source(self, doc, page, dids=()):
        srcs = doc if isinstance(doc, list) else [[doc, page]]          # one file, or a list of [file, page] joined by " · "
        t = ' · '.join(f'{self.titles[d]}, ' + (str(p) if str(p).startswith('Tab ') else f'pp. {p}' if ('-' in str(p) or ',' in str(p)) else f'p. {p}') for d, p in srcs)
        return self.el('source', t, [self.ct(d) for d, _ in srcs], 'div', 'qs')

    def cdr(self, r):
        """a date claim made from a row of data/rows.tsv: the date line as the page prints it"""
        dd = day(r['date_printed'])
        return self.claim('D:r_' + r['uid'], kind='date', value=drawn_day(dd), document=r['doc_id'], page=r['date_page'] or r['page'], where=r['date_where'],
                          printed_as=r['date_printed'], basis="the row's date line, as the page prints it")

    def overview(self, s, N):
        """card 1: the checked totals, one bar of all passages by the year their file prints for them (on the passage's page or another), and four quotations under plain headings"""
        t = totals(self.rows)
        basis = {'n_pass': 'passages of data/rows.tsv (column passage), each counted once', 'n_runs': 'distinct runs of words (column run) of those passages',
                 'n_docs': 'the files those rows stand in', 'y0': "the first year a passage's rows print (column date_printed)", 'y1': 'the last year a passage prints'}
        cc = {k: self.cc(k, t[k], v) for k, v in basis.items()}
        out = [self.mast(N)]
        kt = s['kicker'].format(**t)
        out.append(self.el('kicker', kt, [cc[k] for k in re.findall(r'\{(\w+)\}', s['kicker'])] + [self.cf(s['kicker'])], 'div', 'k'))
        ht, hc = self.fill(s['headline'])
        out.append(self.el('headline', ht, hc + [self.cf(s['headline'])], 'h1'))
        out.append('<div class="tot">')
        for k, lab in s['totals']:
            out.append('<div>' + self.el('count', f'{t[k]:,}', [cc[k]], 'div', 'tn') + self.el('total_label', lab, [self.cf(lab)], 'div', 'tl2') + '</div>')
        out.append('</div><div class="two"><div class="co">' + self.el('bar_label', s['co_label'], [self.cf(s['co_label'])], 'div', 'yl'))
        big = max(t['by_co'].values())
        for c in COMPANIES:
            m = t['by_co'][c]
            c_ = self.cc('co_' + c, m, f'passages any row of which names {c} (column company)')
            out.append('<div class="cr">' + self.el('company', c, [self.cf(c)], cls='cn') + f'<span class="cb" style="width:{m / big * 205:.1f}px"></span>' + self.el('co_count', f'{m:,}', [c_], cls='cv') + '</div>')
        out.append('</div><div class="yc">' + self.el('bar_label', s['bar_label'], [self.cf(s['bar_label'])], 'div', 'yl') + '<div class="cols">')
        top = max(t['by_year'].values())
        for y in YEARS + ['none']:
            m = t['by_year'][y]
            c_ = self.cc(f'y_all_{y}', m, f'passages whose rows all print the one year {y}' if y != 'none' else 'passages whose rows print no one year')
            lab = "no one year" if y == 'none' else "'" + y[2:]
            out.append(f'<div class="cl{" nn" if y == "none" else ""}">' + self.el('year_count', f'{m}', [c_], cls='vn') + f'<span class="vb{" n" if y == "none" else ""}" style="height:{m / top * 120:.1f}px"></span>'
                       + self.el('year', lab, [self.cf(lab)], cls='vy') + '</div>')
        out.append('</div></div></div>')
        out.append('<div class="oq">')
        for x in s['quotes']:
            q = self.q[x['q']]
            r = self.R[q['uid']]
            out.append('<div class="or">' + self.el('heading', x['heading'], [self.cf(x['heading'])], 'div', 'oh'))
            out.append(self.el('quote', '"' + q['text'] + '"', [self.cq(x['q'])], 'div', 'oqt', whose=q['whose']))
            out.append('<div class="ow">' + (self.person(x['p'], role_pid=x.get('role')) + ' · ' if 'p' in x else '') + self.el('date', self.d[x['d']]['drawn'], [self.cd(x['d'])])
                       + ' · ' + self.el('source', f'{self.titles[r["doc_id"]]}, p. {r["page"]}', [self.ct(r['doc_id'])]) + '</div></div>')
        out.append('</div>')
        ft = s['foot2'].format(**dict(t, n_pass=f"{t['n_pass']:,}"))
        out.append('<div class="key">' + self.el('count_foot', ft, [cc[k] for k in re.findall(r'\{(\w+)\}', s['foot2'])] + [self.cf(s['foot2'])]) + '</div>')
        out.append(self.foot(' style="margin-top:6px;padding-top:6px"'))
        return ''.join(out)

    def who_line(self, who):
        """a who list drawn as one line (the forms of who_items' who list)"""
        out = []
        for w_ in who:
            t, kind = w_[0], w_[1]
            if kind == 'p':
                out.append(self.person(t))
            elif kind == 'p2':
                out.append(self.person(t, short=True))
            elif kind == 'd':
                out.append(self.el('date', self.d[t]['drawn'], [self.cd(t)]))
            elif kind == 'w':
                out.append(self.wel([t]))
            elif kind.startswith('K:'):
                txt = w_[2] if len(w_) > 2 else t
                out.append(self.el('cardwords', txt, [self.ck(kind[2:], txt.strip())]))
            else:
                raise SystemExit(('who kind', kind))
        return ''.join(out)

    def timeline(self, s, N):
        """card 1: a dated line of rows, one per document, in the order written: the date the page prints, who (with the printed role), the words"""
        out = [self.mast(N)]
        out.append(self.el('kicker', s['kicker'], [self.cf(s['kicker'])], 'div', 'k'))
        ht, hc = self.fill(s['headline'])
        out.append(self.el('headline', ht, hc + [self.cf(s['headline'])], 'h1'))
        out.append('<div class="rl">')
        for r in s['rows']:
            dp = ''
            if r.get('dpre'):
                kid = next(x[1][2:] for x in r['who'] if x[1].startswith('K:'))
                dp = self.el('cardwords', r['dpre'], [self.ck(kid, r['dpre'])], 'span', 'dp')
            out.append('<div class="er"><div class="ed">' + dp + self.el('date', self.d[r['d']]['drawn'], [self.cd(r['d'])]) + '</div><div class="eb">')
            out.append('<div class="ew">' + self.who_line(r['who']) + '</div>')
            pre = ''
            if r.get('pre'):
                pt = self.kfull(r['pre'][2])
                pre = '<span class="lead">' + self.el('cardwords', pt, [self.ck(r['pre'][1], pt)]) + ' </span>'
            out.append('<div class="eq">' + pre + ' '.join(self.inline(x, []) for x in r['line']) + '</div>')
            d, p = r['src']
            out.append(self.el('source', f'{self.titles[d]}, ' + (f'pp. {p}' if ('-' in str(p) or ',' in str(p)) else f'p. {p}'), [self.ct(d)], 'div', 'em') + '</div></div>')
        out.append('</div>')
        out.append('<div class="key">' + self.el('key', s['key'], [self.cf(s['key'])]) + '</div>')
        out.append(self.foot(' style="margin-top:6px;padding-top:6px"'))
        return ''.join(out)

    def kfull(self, parts):
        """the card's words of one line as drawn: a person by name (p2) or name and role (p)"""
        f = lambda t, c_: self.p[t]['name'] if c_ == 'p2' else (self.p[t]['name'] + ', ' + self.p[t]['role'] if c_ == 'p' else (self.d[t]['drawn'] if c_ == 'd' else t))
        return ''.join(f(t, c_) for t, c_ in parts if not c_.startswith('K:'))

    def scene(self, s, N):
        out = [self.mast(N), '<div class="mid">']
        kt, kc = self.fill(s['kicker'])
        out.append(self.el('kicker', kt, kc + [self.cf(s['kicker'])], 'div', 'k'))
        ht, hc = self.fill(s['headline'])
        out.append(self.el('headline', ht, hc + [self.cf(s['headline'])], 'h1'))
        for b in s['boxes']:
            its = [y for x in b['items'] + b.get('items2', []) + b.get('items3', []) + b.get('items4', []) for y in (x[1] if x[0] == 'il' else [x])]
            qc = [self.cq(x[1]) for x in its if x[0] == 'q']
            kc_ = [self.ck(x[1], self.kfull(x[2])) for x in its if x[0] == 'k']
            kc_ += [self.ck(c_[2:], t_.strip()) for x in its if x[0] == 'k' for t_, c_ in x[2] if c_.startswith('K:')]     # a box's label also cites the other card-words claims of its lines
            kc_ = kc_ or [self.cw(w) for x in its if x[0] in ('w', 'wj') for w in ([x[1]] if x[0] == 'w' else x[1])]   # a box of page words only
            lw = [self.cw(w) for w in b.get('label_words', [])]          # page words the label quotes
            lw += [self.ck(k, self.k[k]['what_the_page_says']) for k in b.get('label_cards', [])]    # what the page says that the label states
            out.append(f'<div class="box {b["voice"]}">' + self.el('label', b['label'], (qc or kc_) + lw, 'div', 'sec', whose=b['voice']))
            for wkey, ikey in (('who', 'items'), ('who2', 'items2'), ('who3', 'items3'), ('who4', 'items4')):
                if ikey not in b:
                    continue
                out.append(self.who_items(b, b.get(wkey) or [], b[ikey], qc, kc_, wkey != 'who'))
            src = b['src']
            out.append((self.source(src, None) if isinstance(src[0], list) else self.source(*src)) + '</div>')
        out.append('</div>')
        out.append(self.foot())
        return ''.join(out)

    def who_items(self, b, who, items, qc, kc_, second):
        out = []
        if True:
            if who:
                wh = []
                for w_ in who:
                    t, kind = w_[0], w_[1]
                    if kind == 'p':
                        wh.append(self.person(t))
                    elif kind.startswith('pr:'):
                        wh.append(self.person(t, role_pid=kind[3:]))
                    elif kind == 'p2':
                        wh.append(self.person(t, short=True))
                    elif kind == 'd':
                        wh.append(self.el('date', self.d[t]['drawn'], [self.cd(t)]))
                    elif kind.startswith('W:'):
                        wh.append(self.el('to', t, [self.cw(kind[2:])]))
                    elif kind.startswith('K:'):
                        txt = w_[2] if len(w_) > 2 else t
                        wh.append(self.el('cardwords', txt, [self.ck(kind[2:], txt.strip())]))
                    elif kind == 'w':          # page words in a who line, inside quotation marks
                        wh.append(self.wel([t]))
                    else:
                        wh.append(self.el('who', t, qc or kc_))
                out.append(f'<div class="wh{" wh2" if second else ""}">' + ''.join(wh) + '</div>')
            for it in items:
                if it[0] == 'il':          # one line: the card's words or a date, then the quotation, run together
                    out.append('<div class="qt il">' + ' '.join(self.inline(x, kc_) for x in it[1]) + '</div>')
                    continue
                if it[0] == 'q':
                    out.append(self.el('quote', '"' + self.q[it[1]]['text'] + '"', [self.cq(it[1])], 'div', 'qt', whose=self.q[it[1]]['whose']))
                elif it[0] == 'w':
                    out.append(self.wel([it[1]], 'div', 'qt pw2'))
                elif it[0] == 'wj':          # one sentence that runs across a page break: the page words of each page, joined by a space
                    out.append(self.wel(it[1], 'div', 'qt pw2'))
                elif it[0] == 'tags':
                    out.append('<div class="tl">' + ''.join(self.el('tag', t, [self.cq(it[1])], cls='tg') for t in it[2]) + '</div>')
                else:
                    kid = it[1]
                    full = self.kfull(it[2])
                    parts = []
                    for t, c_ in it[2]:
                        if c_ == 'p':
                            parts.append(self.person(t))
                        elif c_ == 'p2':
                            parts.append(self.person(t, short=True))
                        elif c_ == 'd':
                            parts.append(self.el('date', self.d[t]['drawn'], [self.cd(t)]))
                        elif c_.startswith('W:'):
                            parts.append(self.el('to', t, [self.cw(c_[2:])]))
                        elif c_.startswith('K:'):          # a sentence of another card-words claim on the same line
                            parts.append(self.el('cardwords', t, [self.ck(c_[2:], t.strip())]))
                        else:
                            parts.append(self.el('cardwords', t, [self.ck(kid, full)]))
                    out.append('<div class="cw">' + ''.join(parts) + '</div>')
        return ''.join(out)

    def wel(self, wids, *a):
        """page words drawn as one quotation (a sentence across a page break joins its pages' words by a space)"""
        wh = {self.w[w]['whose'] for w in wids}
        assert len(wh) == 1, wids
        wh = wh.pop()
        txt = '"' + ' '.join(self.w[w]['text'] for w in wids) + '"'
        if wh:
            return self.el('quote', txt, [self.cw(w) for w in wids], *a, whose=wh)
        return self.el('quote_page', txt, [self.cw(w) for w in wids], *a)

    def inline(self, it, kc_):
        if it[0] == 'q':
            return self.el('quote', '"' + self.q[it[1]]['text'] + '"', [self.cq(it[1])], whose=self.q[it[1]]['whose'])
        if it[0] == 'w':
            return self.wel([it[1]])
        if it[0] == 'wj':
            return self.wel(it[1])
        if it[0] == 'd':
            return self.el('date', self.d[it[1]]['drawn'], [self.cd(it[1])], cls='lead') + '<span class="lead">: </span>'
        full = self.kfull(it[2])
        parts = []
        for t, c_ in it[2]:
            if c_ == 'p':
                parts.append(self.person(t))
            elif c_ == 'p2':
                parts.append(self.person(t, short=True))
            elif c_ == 'd':
                parts.append(self.el('date', self.d[t]['drawn'], [self.cd(t)]))
            else:
                parts.append(self.el('cardwords', t, [self.ck(it[1], full)]))
        return '<span class="lead">' + ''.join(parts) + '</span> '

    TYPE = {'quote': '.box .qt', 'who': '.box .wh', 'cardwords': '.box .cw', 'label': '.box .sec', 'source': '.box .qs', 'kicker': '.k', 'headline': 'h1'}

    def type_css(self, s):
        """A card's own type sizes (cards.json "type_px", CSS pixels), for a card whose boxes would leave blank bands in its square:
        only the size of the type changes, never a string."""
        t = s.get('type_px', {})
        tight = 'body.scene .box{padding:6px 18px 5px;margin-top:6px}' if s.get('tight') else ''       # less space around the boxes, the type unchanged
        room = s.get('room_px', {})       # cards.json "room_px" (cards 1 and 2, since the second check): spaces in CSS px, never the type: card 2 the space above a box,
        # its lines and its source; card 1 the space above the bar and between the quotation boxes
        room = ''.join(f'body.{s["form"]} {sel}{{{prop}:{room[k]}px}}' for k, sel, prop in (
            ('box', '.box', 'margin-top'), ('line', '.box .qt', 'margin-top'), ('source', '.box .qs', 'margin-top'),
            ('bar', '.yb', 'margin-top'), ('gap', '.oq', 'gap')) if k in room)
        return ''.join(f'body.{s["form"]} {self.TYPE[k]}{{font-size:{v}px}}' for k, v in t.items()) + tight + room

    def run(self):
        N = len(self.S['cards'])
        pages = []
        for s in self.S['cards']:
            self.card, self.n = s['card'], 0
            self.ids = list(s.get('element_ids', []))
            body = {'overview': self.overview, 'timeline': self.timeline}.get(s['form'], self.scene)(s, N)
            assert not self.ids or (len(self.ids) == self.n and len(set(self.ids)) == self.n), ('element_ids', s['card'], len(self.ids), self.n)
            pages.append(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{self.type_css(s)}</style></head><body class="{s["form"]}{" big" if s.get("big") else ""}">{body}</body></html>\n')
        return pages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--png', action='store_true')
    ap.add_argument('--browser', default='auto', choices=['auto', 'chromium', 'chrome'])
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f'{out} exists: give a new folder')
    b = Build(a.data)
    pages = b.run()
    out.mkdir(parents=True)
    for i, p in enumerate(pages, 1):
        (out / f'card-{i}.html').write_text(p, encoding='utf-8')
    for name, cols, rows in (('elements.tsv', ['element', 'card', 'kind', 'text', 'claims', 'waiting', 'whose_words'], b.elements),
                             ('claims.tsv', ['id', 'kind', 'value', 'passage', 'document', 'page', 'where', 'printed_as', 'basis'], list(b.claims.values()))):
        with open(out / name, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, cols, delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    lines = [f'cards {len(pages)}; elements {len(b.elements)}; claims {len(b.claims)}']
    if a.png:
        jobs = [{'html': str((out / f'card-{i}.html').resolve()), 'png': str(out / f'card-{i}.png'), 'width': 1000, 'height': 1000, 'scale': 3}
                for i in range(1, len(pages) + 1)]
        env = dict(os.environ)
        env.setdefault('TMPDIR', tempfile.mkdtemp(prefix='wc'))
        jf = Path(env['TMPDIR']) / f'jobs_{os.getpid()}.json'
        jf.write_text(json.dumps(jobs), encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'capture_cards.py'), str(jf), a.browser], capture_output=True, text=True, env=env)
        if r.returncode:
            raise SystemExit('capture failed:\n' + r.stdout + r.stderr)
        res = json.loads(r.stdout.strip().splitlines()[-1])
        lines.append(f'captured with {res[0]["browser"]} {res[0]["browser_version"]}: ' + ', '.join(f'{Path(x["png"]).name} {x["px_w"]}x{x["px_h"]}' for x in res))
    (out / 'BUILD.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
