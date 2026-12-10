"""build_cards.py: draws the cards of the White House's people of 2021 to 2024, in their own words, from ../data/ and the data repository.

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
.qt.pw2{font-weight:400;font-style:italic}
'''
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
MONTHS = 'January February March April May June July August September October November December'.split()


def tsv(name):
    with open(PACK / 'data' / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def day(t):
    m = re.search(r'\b([A-Za-z]{3})[A-Za-z]*\.? (\d{1,2}),? (\d{4})', t)
    mm = [i for i, n in enumerate(MONTHS, 1) if m and n.lower().startswith(m[1].lower())]
    return (int(m[3]), mm[0], int(m[2])) if mm else None


def drawn_day(d):
    return f'{MON[d[1] - 1]} {d[2]}, {d[0]}'


OWN = ('e-mail', 'notes of a meeting', 'press article')
FORM_KEY = {'e-mail': 'e', 'notes of a meeting': 'n', 'press article': 'p'}


def ranking(rows):
    """The roster's counts, from data/rows.tsv: for each person (column person), their runs of words (column run, each counted once,
    however many rows, passages or files print it) among rows of kind said whose form is their own e-mail, a note-taker's notes or a
    press article's report; the same by form; the rows of the first and last date. Persons ranked by runs, then by name."""
    per = {}
    for r in rows:
        if r['kind'] == 'said' and r['person'] and r['form'] in OWN:
            per.setdefault(r['person'], []).append(r)
    out = []
    for pid, rs in per.items():
        ds = sorted(rs, key=lambda r: (day(r['date_printed']), r['uid']))
        out.append({'pid': pid, 'runs': len({r['run'] for r in rs}), 'passages': len({r['passage'] for r in rs}),
                    'by_form': {f: len({r['run'] for r in rs if r['form'] == f}) for f in OWN},
                    'docs': {r['doc_id'] for r in rs}, 'first': ds[0], 'last': ds[-1]})
    out.sort(key=lambda x: (-x['runs'], x['pid']))
    return out


def totals(rows):
    rk = ranking(rows)
    said = [r for r in rows if r['kind'] == 'said']
    own = [r for r in said if r['person'] and r['form'] in OWN]
    nr = lambda f: len({r['run'] for r in said if r['form'] == f})
    b = [r for r in said if r['person'] == 'berschinski' and r['form'] == 'e-mail']
    return {'n_persons': len(rk), 'n_runs': len({r['run'] for r in own}), 'n_pass': len({r['passage'] for r in own}),
            'n_docs': len({r['doc_id'] for r in own}), 'top_runs': rk[0]['runs'] if rk else 0,
            'n_relayed': nr('relayed, writer not named'), 'n_gloss': nr('glossary definition'), 'n_both': nr('notes, under both guests'),
            'n_b_emails': len({(r['doc_id'], r['date_printed']) for r in b})}


class Build:
    def __init__(self, data):
        self.S = json.loads((PACK / 'data' / 'cards.json').read_text(encoding='utf-8'))
        self.rows = tsv('rows.tsv')
        self.R = {r['uid']: r for r in self.rows}
        self.q = {r['qid']: r for r in tsv('quotes.tsv')}
        self.d = {r['did']: r for r in tsv('dates.tsv')}
        self.p = {r['pid']: r for r in tsv('people.tsv')}
        self.w = {r['wid']: r for r in tsv('page_words.tsv')}
        self.k = {r['kid']: r for r in tsv('card_words.tsv')}
        con = sqlite3.connect((Path(data) / 'usaid_files.sqlite').resolve().as_uri() + '?mode=ro', uri=True)
        self.titles = dict(con.execute('select id, title_on_usaid_gov from documents'))
        con.close()
        self.elements, self.claims = [], {}
        self.card, self.n = 0, 0

    def claim(self, cid, **kw):
        if cid not in self.claims:
            b = dict.fromkeys(['id', 'kind', 'value', 'passage', 'document', 'page', 'where', 'printed_as', 'basis'], '')
            b.update({k: str(v) for k, v in kw.items()}, id=cid)
            self.claims[cid] = b
        return cid

    def cq(self, qid):
        q = self.q[qid]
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
        return self.claim('W:' + wid, kind='page', value=w['text'], document=w['document'], page=w['page'], where=w['where'],
                          basis='word for word from the page (DATA table pages); in no checked passage')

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

    WHOSE = {'nsc': 'own_email', 'notes': 'notes_of_a_meeting', 'usaid': 'usaid', 'invite': 'invitation'}

    def el(self, kind, text, claims, tag='span', cls='', waiting='', voice=''):
        self.n += 1
        eid = f'c{self.card}.{kind}{"_" + voice if voice else ""}{self.n:02d}'
        claims = list(dict.fromkeys(claims))
        self.elements.append({'element': eid, 'card': self.card, 'kind': kind, 'text': text, 'claims': ' '.join(claims), 'waiting': waiting,
                              'whose_words': self.WHOSE[voice] if voice else ''})
        t = html.escape(text)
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
        t = ' · '.join(f'{self.titles[d]}, ' + (f'pp. {p}' if '-' in str(p) else f'p. {p}') for d, p in srcs)
        return self.el('source', t, [self.ct(d) for d, _ in srcs], 'div', 'qs')

    def cdr(self, r):
        """a date claim made from a row of data/rows.tsv: the date line as the page prints it"""
        dd = day(r['date_printed'])
        return self.claim('D:r_' + r['uid'], kind='date', value=drawn_day(dd), document=r['doc_id'], page=r['date_page'] or r['page'], where=r['date_where'],
                          printed_as=r['date_printed'], basis="the row's date line, as the page prints it")

    def ranking(self, s, N):
        t = totals(self.rows)
        rk = ranking(self.rows)
        basis = {'n_persons': 'persons with passages of their own words in data/rows.tsv (kind said; form e-mail, notes of a meeting or press article)',
                 'n_runs': 'their runs of words (column run), each counted once', 'n_pass': 'their passages (column passage)',
                 'n_docs': 'the files those rows stand in', 'top_runs': 'the runs of words of the top row',
                 'n_relayed': 'runs of words of form "relayed, writer not named"', 'n_gloss': 'runs of words of form "glossary definition"',
                 'n_both': 'runs of words of form "notes, under both guests"', 'n_b_emails': 'e-mails of the top row (one per file and sent line)'}
        cc = {k: self.cc(k, v, basis[k]) for k, v in t.items()}
        out = [self.mast(N)]
        out.append(self.el('kicker', s['kicker'], [self.cf(s['kicker'])], 'div', 'k'))
        ht = s['headline'].format(**t)
        out.append(self.el('headline', ht, [cc[k] for k in re.findall(r'\{(\w+)\}', s['headline'])] + [self.cf(s['headline'])], 'h1'))
        out.append('<div class="rk">')
        W = 300 / max(1, rk[0]["runs"])
        for i, x in enumerate(rk, 1):
            pid = x['pid']
            cr = self.cc(f'runs_{pid}', x['runs'], f'runs of words of {pid} (column run), each counted once')
            ck = self.cc(f'rank_{pid}', i, 'the place in the ranking by runs of words, then by the column person')
            out.append('<div class="pr">' + self.el('rank', str(i), [ck], 'div', 'pn') + '<div>')
            out.append('<div class="pw">' + self.person(pid, role_pid=s.get('role_of', {}).get(pid)) + '</div>')
            segs = ''.join(f'<div class="sg {FORM_KEY[f]}" style="width:{max(6, round(n * W))}px"></div>' for f, n in x['by_form'].items() if n)
            fc = [(f, n) for f, n in x['by_form'].items() if n]
            fcl = [self.cc(f'form_{pid}_{FORM_KEY[f]}', n, f'runs of words of {pid} of form {f}') for f, n in fc]
            ftxt = ' · '.join({'e-mail': 'e-mail', 'notes of a meeting': 'notes', 'press article': 'press article'}[f] + f' {n}' for f, n in fc)
            span = drawn_day(day(x['first']['date_printed']))
            if day(x['last']['date_printed']) != day(x['first']['date_printed']):
                span += ' to ' + drawn_day(day(x['last']['date_printed']))
            dcl = [self.cdr(x['first']), self.cdr(x['last'])]
            tags = ''.join(self.el('tag' if k_ == 'co' else 'tag_body', tg, [self.cq(q)], cls='tg' if k_ == 'co' else 'tg b') for tg, q, k_ in s['tags'].get(pid, []))
            out.append('<div class="pb"><div class="bar">' + segs + '</div>' + self.el('count', str(x['runs']), [cr], cls='bn')
                       + self.el('form_count', ftxt, fcl, cls='bf') + self.el('span', span, dcl, cls='sp') + tags + '</div>')
            out.append('</div></div>')
        out.append('</div>')
        sw = '<span class="lg e"></span>' + '<span class="lg n"></span>' + '<span class="lg p"></span>'
        out.append('<div class="key">' + sw + ' ' + self.el('legend', s['legend'], [self.cf(s['legend'])]) + '</div>')
        if s.get('legend_tags'):
            out.append('<div class="key"><span class="tg lt">&nbsp;</span><span class="tg b lt">&nbsp;</span> ' + self.el('legend', s['legend_tags'], [self.cf(s['legend_tags'])]) + '</div>')
        ft = s['foot2'].format(**t)
        out.append('<div class="key">' + self.el('count_foot', ft, [cc[k] for k in re.findall(r'\{(\w+)\}', s['foot2'])] + [self.cf(s['foot2'])]
                                                 + [self.cw(w) for w in s.get('foot2_words', [])]) + '</div>')
        out.append(self.foot(' style="margin-top:6px;padding-top:6px"'))
        return ''.join(out)

    def roster(self, s, N):
        t = totals(self.rows)
        cc = {'n_b_emails': self.cc('n_b_emails', t['n_b_emails'], 'e-mails of the top row of card 1 (one per file and sent line)')}
        out = [self.mast(N)]
        out.append(self.el('kicker', s['kicker'].format(**t), [cc[k] for k in re.findall(r'\{(\w+)\}', s['kicker'])] + [self.cf(s['kicker'])], 'div', 'k'))
        out.append(self.el('headline', s['headline'], [self.cq(x) for x in s['headline_claims']] + [self.cf(s['headline'])]
                           + [c for p_ in s.get('headline_names', []) for c in self.cn(p_)], 'h1'))
        out.append('<div class="top">' + self.el('who', 'Signature: ', [self.cf('Signature: ')])
                   + self.person(s['top'][0]) + '</div>')
        out.append('<div class="rl">')
        for r in s['rows']:
            q = self.q[r['q']]
            doc, page = self.R[q['uid']]['doc_id'], self.R[q['uid']]['page']
            out.append('<div class="er">' + self.el('date', self.d[r['date']]['drawn'], [self.cd(r['date'])], 'div', 'ed') + '<div class="eb">')
            tags = ''.join(self.el('tag', t_, [self.cq(r['q'])], cls='tg') for t_ in r['tags'])
            out.append('<div class="eq">' + self.el('quote', '"' + q['text'] + '"', [self.cq(r['q'])], voice='nsc') + tags + '</div>')
            to = []
            for text, c_ in r['to']:
                if c_.startswith('N:'):
                    to.append(self.el('to_name', text, self.cn(c_[2:])[:1]))
                elif c_.startswith('W:'):
                    to.append(self.el('to', text, [self.cw(c_[2:])]))
                elif c_.startswith('K:'):
                    to.append(self.el('cardwords', text, [self.ck(c_[2:], text)]))
                else:
                    ws = [x for _, x in r['to'] if x.startswith(('W:', 'K:'))]
                    to.append(self.el('to', text, [self.cw(ws[0][2:]) if ws[0].startswith('W:') else self.ck(ws[0][2:], text)] if ws else [self.cf(text)]))
            sub = self.w[r['subject']]['text']
            sub = sub if sub.startswith('Subject:') else ('Thread: ' if self.w[r['subject']]['where'].startswith("the thread's subject") else 'Subject: ') + sub
            meta = ''.join(to) + ' · ' + self.el('subject', sub, [self.cw(r['subject'])])
            out.append(f'<div class="em">{meta}</div></div></div>')
        out.append('</div>')
        out.append('<div class="key">' + self.el('legend', s['legend'], [self.cf(s['legend'])]) + '</div>')
        fl = [self.el('cardwords', 'Files: ', [self.cf('Files: ')])]
        for i, (doc, pp, when) in enumerate(s['files']):
            fl.append(self.el('source', self.titles[doc], [self.ct(doc)]) + self.el('source_pages', f', {pp} ({when})' + ('; ' if i < len(s['files']) - 1 else ''), [self.ct(doc), self.cf(when)]))
        out.append('<div class="key">' + ''.join(fl) + '</div>')
        out.append(self.foot(' style="margin-top:6px;padding-top:6px"'))
        return ''.join(out)

    def kfull(self, parts):
        """the card's words of one line as drawn: a name part (p2) by its name"""
        return ''.join(self.p[t]['name'] if c_ == 'p2' else t for t, c_ in parts if not c_.startswith('K:'))

    def scene(self, s, N):
        out = [self.mast(N), '<div class="mid">']
        kt, kc = self.fill(s['kicker'])
        out.append(self.el('kicker', kt, kc, 'div', 'k'))
        ht, hc = self.fill(s['headline'])
        out.append(self.el('headline', ht, hc, 'h1'))
        for b in s['boxes']:
            qc = [self.cq(x[1]) for x in b['items'] if x[0] == 'q']
            kc_ = [self.ck(x[1], self.kfull(x[2])) for x in b['items'] if x[0] == 'k']
            lw = [self.cw(w) for w in b.get('label_words', [])]          # page words the label quotes
            out.append(f'<div class="box {b["voice"]}">' + self.el('label', b['label'], (qc or kc_) + lw, 'div', 'sec'))
            if b['who']:
                wh = []
                for t, kind in b['who']:
                    if kind == 'p':
                        wh.append(self.person(t))
                    elif kind == 'p2':
                        wh.append(self.person(t, short=True))
                    elif kind == 'd':
                        wh.append(self.el('date', self.d[t]['drawn'], [self.cd(t)]))
                    elif kind.startswith('W:'):
                        wh.append(self.el('to', t, [self.cw(kind[2:])]))
                    elif kind == 'w':
                        wt_ = self.w[t]['text']
                        wh.append(self.el('subject', wt_, [self.cw(t)]))
                    else:
                        wh.append(self.el('who', t, qc or kc_))
                out.append('<div class="wh">' + ''.join(wh) + '</div>')
            for it in b['items']:
                if it[0] == 'q':
                    out.append(self.el('quote', '"' + self.q[it[1]]['text'] + '"', [self.cq(it[1])], 'div', 'qt', voice=b['voice']))
                elif it[0] == 'w':
                    out.append(self.el('quote_page', '"' + self.w[it[1]]['text'] + '"', [self.cw(it[1])], 'div', 'qt pw2'))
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
            src = b['src']
            out.append((self.source(src, None) if isinstance(src[0], list) else self.source(*src)) + '</div>')
        out.append('</div>')
        out.append(self.foot())
        return ''.join(out)

    TYPE = {'quote': '.box .qt', 'who': '.box .wh', 'cardwords': '.box .cw', 'label': '.box .sec', 'source': '.box .qs', 'kicker': '.k', 'headline': 'h1'}

    def type_css(self, s):
        """A card's own type sizes (cards.json "type_px", CSS pixels), for a card whose boxes would leave blank bands in its square:
        only the size of the type changes, never a string."""
        t = s.get('type_px', {})
        return ''.join(f'body.{s["form"]} {self.TYPE[k]}{{font-size:{v}px}}' for k, v in t.items())

    def run(self):
        N = len(self.S['cards'])
        pages = []
        for s in self.S['cards']:
            self.card, self.n = s['card'], 0
            body = {'ranking': self.ranking, 'roster': self.roster}.get(s['form'], self.scene)(s, N)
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
