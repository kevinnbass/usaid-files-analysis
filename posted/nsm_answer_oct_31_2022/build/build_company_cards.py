"""build_company_cards.py: draws the scene card of this folder from the specification in ../data/ and the data repository.

  python3 -I -B build_company_cards.py --data DATA --out OUT [--png] [--browser auto|chromium|chrome] [--names NAMES_TSV]

DATA is the data repository at release data-v1.2 (it reads DATA/usaid_files.sqlite, opened read-only: tables pages, rows,
documents). OUT must not exist yet. --names replaces ../data/NAMES_HELD.tsv (used by the names test). Writes OUT/card-N.html,
OUT/elements.tsv (every string drawn, with the claims it rests on), OUT/claims.tsv (one line a claim), OUT/BUILD.txt, and with
--png OUT/card-N.png (430 CSS pixels wide at scale 3: 1290 pixels) and OUT/set-long.png (the cards one under the other).
Adapted from posted/power_cards/build/build_person_cards.py: the fonts and CSS are that builder's (power_style.py), the capture
is its capture_person_cards.py unchanged (here capture_company_cards.py). Reads only its inputs; writes only into OUT.
This copy is the builder of the Meta cards (posted/meta_cards/build/build_company_cards.py) with five changes: the HTML title is
company.json html_title; a set of one card draws no page number and writes no set-long.png; a quotation may name its own bar
(speaker other: grey); a block whose scene has no row draws company.json no_grade_line in place of a grade; and a block's grade
line is drawn only where the block gives one. The capture's job list stays in OUT (capture_jobs.json): the builder removes nothing.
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
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from power_style import CSS as POWER_CSS  # noqa: E402

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
GRADE_WORDS = {'A_funded': 'paid for', 'B_done': 'done', 'C_proposed': 'proposed', 'D_discussed': 'discussed'}
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

EXTRA_CSS = '''
.ph h2{font-size:21px}
.blk{padding:12px 13px 11px}
.blk + .blk{margin-top:12px}
.sec{color:#9A3E20}
.wh{font-size:11.2px;line-height:1.42;color:#141413;font-weight:500}
.qblk{margin-top:9px}
.qblk.of{border-left:4px solid #C96442}
.qblk.oth{background:#FFFFFF;border:1px solid #E1DCD0;border-left:4px solid #77736A}
.qt{font-size:14.6px;line-height:1.42;margin-top:0}
.qt.cont{font-size:13.2px;margin-top:3px}
.qn{font-size:10px;margin-top:5px}
.qs{font-size:9.8px}
.gr{font-size:10.8px;line-height:1.45;color:#4A4843;margin-top:10px;padding-top:8px;border-top:1px solid #EEEBE2}
.gr b{color:#141413;font-weight:700}
.feed{margin-top:12px}
.feed li{grid-template-columns:82px 1fr;padding-bottom:9px;margin-bottom:9px}
.feed .d{font-size:10.4px;color:#9A3E20}
.feed .x{font-size:11.6px;line-height:1.4;font-weight:500}
.feed .q{display:block;font-family:'Noto Serif',Georgia,serif;font-size:13.4px;line-height:1.36;margin-top:3px;font-weight:400;color:#141413}
.rl{font-size:11.6px;line-height:1.5;color:#141413;margin-top:7px}
.rl:first-of-type{margin-top:0}
.ns{font-size:11.2px;line-height:1.48;color:#141413;margin-top:7px;padding-left:11px;position:relative}
.ns:before{content:"";position:absolute;left:0;top:7px;width:4.5px;height:4.5px;background:#C96442;border-radius:1px}
.doc{font-size:10.6px;padding:4px 0}
'''
CSS = POWER_CSS + EXTRA_CSS


# ------------------------------------------------------------------------------------------------------------------ inputs
def tsv(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


class Inputs:
    def __init__(self, data, names_path=None):
        d = PACK / 'data'
        self.company = json.loads((d / 'company.json').read_text(encoding='utf-8'))
        self.names_path = Path(names_path) if names_path else d / 'NAMES_HELD.tsv'
        self.people = {r['person_id']: r for r in tsv(self.names_path)}
        self.scenes = {r['scene']: r for r in tsv(d / 'scenes.tsv')}
        self.quotes = {r['qid']: r for r in tsv(d / 'quotes.tsv')}
        self.story = tsv(d / 'story.tsv')
        for s in self.story:
            s['spec'] = json.loads(s['spec'])
        db = Path(data) / 'usaid_files.sqlite'
        if not db.is_file():
            raise SystemExit(f'no {db}')
        con = sqlite3.connect(db.resolve().as_uri() + '?mode=ro', uri=True)
        self.titles = dict(con.execute('select id, title_on_usaid_gov from documents'))
        self.n_files = len(self.titles)
        self.grades = {}
        for sc in self.scenes.values():
            if sc['row']:
                g = con.execute('select grade from rows where uid=?', (sc['row'],)).fetchone()
                if not g:
                    raise SystemExit(f"row {sc['row']} not in the data repository")
                self.grades[sc['row']] = GRADE_WORDS[g[0]]
        con.close()

    def held_forms(self):
        out = []
        for p in self.people.values():
            if p['print_name'] != 'yes':
                out += [f for f in p['held_forms'].split('|') if f]
        return out


# ------------------------------------------------------------------------------------------------------------------ the build
class Card:
    def __init__(self, build, n, form):
        self.b, self.n, self.form, self.k = build, n, form, 0

    def el(self, kind, text, claims=(), tag='span', cls='', inner=None):
        self.k += 1
        eid = f'c{self.n}.{kind}{self.k:02d}'
        self.b.elements.append({'element': eid, 'card': str(self.n), 'kind': kind, 'text': text, 'claims': ' '.join(dict.fromkeys(claims))})
        body = inner if inner is not None else re.sub(r'(\S*\w-\w\S*)', r'<span style="white-space:nowrap">\1</span>', html.escape(text))
        if inner is None and kind == 'entry_who':
            # no word alone on the last line of a timeline entry: the last two words (three where the third from last is a short word) are kept together, in the HTML only
            body = re.sub(r'(?: (\S{1,2}))? (\S+) (\S+)$', lambda m: ' ' + ((m.group(1) + '&nbsp;') if m.group(1) else '') + m.group(2) + '&nbsp;' + m.group(3), body)
        c = f' class="{cls}"' if cls else ''
        return f'<{tag}{c} data-el="{eid}">{body}</{tag}>'


class Build:
    def __init__(self, inp):
        self.inp = inp
        self.elements, self.claims = [], {}
        self.drawn_q = []

    # -- claims
    def claim(self, cid, **kw):
        if cid not in self.claims:
            base = {'id': cid, 'kind': '', 'value': '', 'row': '', 'document': '', 'page': '', 'page_source': '', 'header_line': '',
                    'nature': '', 'split': '', 'basis': ''}
            base.update({k: str(v) for k, v in kw.items()})
            self.claims[cid] = base
        return cid

    def q_claim(self, qid):
        q = self.inp.quotes[qid]
        sc = self.inp.scenes[q['scene']]
        self.drawn_q.append(qid)
        return self.claim(f'Q:{qid}', kind='quote', value=q['quote'], row=q['row'], document=q['document'], page=q['page'],
                          page_source=q['page_source'], nature=sc['nature'], split=sc['split'],
                          basis='word for word from the page (data repository, table pages)')

    def d_claim(self, scene):
        sc = self.inp.scenes[scene]
        return self.claim(f'D:{scene}', kind='date', value=sc['date_iso'], row=sc['row'], document=sc['document'], page=sc['header_page'],
                          header_line=sc['header_line'],
                          basis=('the date printed in the header line of the e-mail the quoted reply answers; the reply prints no date of its own'
                                 if sc.get('date_of') == 'replied_to' else 'the date printed in the header line of the message quoted'))

    def s_claim(self, scene):
        sc = self.inp.scenes[scene]
        return self.claim(f'S:{scene}', kind='scene', value=sc['message'], row=sc['row'], document=sc['document'], page=sc['page'],
                          nature=sc['nature'], split=sc['split'], basis='scenes.tsv: what the scene\'s words are (nature) and whether the row\'s platforms fit is split')

    def g_claim(self, scene):
        sc = self.inp.scenes[scene]
        return self.claim(f'G:{scene}', kind='grade', value=self.inp.grades[sc['row']], row=sc['row'], document=sc['document'], page=sc['page'],
                          basis='the row\'s grade in the data repository (rows.grade), in plain words')

    def t_claim(self, doc):
        return self.claim(f'T:{doc}', kind='title', value=self.inp.titles[doc], document=doc, basis='documents.title_on_usaid_gov')

    def r_claim(self, pid, which):
        p = self.inp.people[pid]
        return self.claim(f'R:{pid}:{which}', kind='role', value=p[f'role_{which}_drawn'], document=p[f'role_{which}_at'],
                          header_line=p[f'role_{which}_printed_as'], basis='NAMES_HELD.tsv: ' + p[f'role_{which}_where'])

    def n_claims(self, text):
        out = []
        for name, basis in self.inp.company['allowed_names'].items():
            if re.search(r'\b' + re.escape(name) + r'\b', text):
                out.append(self.claim('N:' + name.replace(' ', '_'), kind='name', value=name, basis='company.json allowed_names: ' + basis))
        for p in self.inp.people.values():
            if p['print_name'] == 'yes' and p['name_on_page'] in text:
                out.append(self.claim('N:' + p['name_on_page'].replace(' ', '_'), kind='name', value=p['name_on_page'], basis='NAMES_HELD.tsv print_name yes'))
        return out

    # -- text with {person} and {q:qid}
    def fill(self, template):
        claims = []

        def rep(m):
            key = m.group(1)
            if key.startswith('q:'):
                claims.append(self.q_claim(key[2:]))
                return '"' + self.inp.quotes[key[2:]]['quote'] + '"'
            if key.startswith('t:'):
                tt, tc = self.title_text(key[2:])
                claims.extend(tc)
                return tt
            pid, _, which = key.partition(':')
            which = which or 'a'
            p = self.inp.people[pid]
            if which == 'name':  # {p_x:name}: the name alone, as the page prints it (no role claim)
                claims.append(self.claim('N:' + p['name_on_page'].replace(' ', '_'), kind='name', value=p['name_on_page'], basis='NAMES_HELD.tsv print_name yes'))
                return p['name_on_page']
            claims.append(self.r_claim(pid, which))
            role = p[f'role_{which}_drawn']
            if p['print_name'] == 'yes':
                claims.append(self.claim('N:' + p['name_on_page'].replace(' ', '_'), kind='name', value=p['name_on_page'], basis='NAMES_HELD.tsv print_name yes'))
                return (p.get('name_role_form') or '{name}, {role}').format(name=p['name_on_page'], role=role)
            return role
        text = re.sub(r'\{([a-z_0-9]+(?::[a-z0-9.\-]+)?)\}', rep, template)
        if text[:1].islower() and template.startswith('{p_'):
            text = text[0].upper() + text[1:]
        return text, claims + self.n_claims(text)

    def title_text(self, doc):
        t = self.inp.titles[doc]
        for f in self.inp.held_forms():
            if re.search(r'\b' + re.escape(f) + r'\b', t, re.I):
                return f'file {doc} (its posted title prints staff e-mail names)', [self.claim(f'T:{doc}', kind='title', value=t, document=doc,
                                                  basis='documents.title_on_usaid_gov; the title prints a held name form, so the card gives the file id')]
        return t, [self.t_claim(doc)]

    # -- common parts
    def masthead(self, card, N):
        pg = card.el('page_no', f'{card.n} / {N}', [self.claim('F:page_no', kind='fixed', basis='builder')], cls='pg') if N > 1 else ''
        return ('<div class="mast">' + card.el('mast', self.inp.company['masthead'], [self.claim('F:masthead', kind='fixed', value=self.inp.company['masthead'], basis='company.json')])
                + pg + '</div>')

    def foot(self, card):
        # the timeline card draws a date for each quotation and leaves file and page to the cards that follow: its own foot says so
        key = 'foot_timeline' if card.form == 'timeline' and 'foot_timeline' in self.inp.company else 'foot'
        t = self.inp.company[key].replace('{all}', str(self.inp.n_files))
        return '<div class="sp"></div><div class="foot">' + card.el('foot', t, [self.count_claim('all_files'), self.claim(f'F:{key}', kind='fixed', value=self.inp.company[key], basis='company.json')]) + '</div>'

    def count_claim(self, key):
        rules = {'all_files': ('documents', 'the number of lines of the data repository\'s table documents'),
                 'pages': ('pages', 'distinct (document, page) of every quotation drawn on the cards (claims of kind quote that an element cites)'),
                 'files': ('files', 'distinct document of every quotation drawn on the cards'),
                 'scans': ('scans', 'distinct (document, page) of the quotations drawn whose page_source begins "OCR"'),
                 'scenes': ('scenes', 'distinct scene of the quotations drawn, the push-back sentence (scene pb) not counted')}
        return self.claim(f'C:{key}', kind='count', value='', basis=rules[key][1])

    def head(self, card, s, kicker_claims):
        kt, kc = self.fill(s['kicker'])
        ht, hc = self.fill(s['headline'])
        return ('<div class="ph">' + card.el('kicker', kt, kicker_claims + kc, cls='k')
                + card.el('headline', ht, hc + kicker_claims, tag='h2') + '</div>')

    def page(self, card, body, N):
        title = html.escape(self.inp.company['html_title'].replace('{n}', str(card.n)))
        return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head>'
                f'<body class="card" data-card="{card.n}" data-form="{card.form}">' + self.masthead(card, N) + body + '</body></html>\n')

    def date_text(self, scene, style='long'):
        y, m, d = self.inp.scenes[scene]['date_iso'].split('-')
        t = f'{MONTHS[int(m) - 1]} {int(d)}, {y}'
        return f'Reply to e-mail of {t}' if self.inp.scenes[scene].get('date_of') == 'replied_to' else t

    # -- forms
    def f_timeline(self, card, s, N):
        sp = s['spec']
        scs = [e['scene'] for e in sp['entries']]
        lis = []
        for e in sp['entries']:
            sc = e['scene']
            base = [self.s_claim(sc), self.d_claim(sc)]
            d = card.el('entry_date', self.date_text(sc), [self.d_claim(sc)], cls='d')
            wt, wc = self.fill(e['who'])
            qtext = self.inp.quotes[e['q']]['quote']
            qc = self.q_claim(e['q'])
            x = (card.el('entry_who', wt, base + wc) + card.el('entry_quote', f'"{qtext}"', [qc, self.s_claim(sc)], cls='q'))
            lis.append(f'<li>{d}<span class="x">{x}</span></li>')
        key = card.el('key', sp['key'], [self.claim('F:key1', kind='fixed', value=sp['key'], basis='story.tsv card 1')], tag='div', cls='note')
        body = self.head(card, s, [self.s_claim(x) for x in scs]) + '<ul class="feed">' + ''.join(lis) + '</ul>' + key + self.foot(card)
        return self.page(card, body, N)

    def quote_box(self, card, qd, scene, cls='of'):
        # a quotation may belong to another row of the same page than the block's scene (qd['scene']); it then carries that
        # row's date claim and, where qd['grade'] is given, that row's grade under its source line
        scene = qd.get('scene', scene)
        q = self.inp.quotes[qd['q']]
        qc = self.q_claim(qd['q'])
        parts = ['<div class="qt">' + card.el('quote', f'"{q["quote"]}"', [qc, self.s_claim(scene)]) + '</div>']
        if qd.get('note'):
            nt, nc = self.fill(qd['note'])
            parts.append(card.el('qnote', nt, nc + [self.s_claim(scene)], tag='div', cls='qn'))
        if qd.get('cont'):
            c = self.inp.quotes[qd['cont']]
            parts.append('<div class="qt cont">' + card.el('quote', f'"{c["quote"]}"', [self.q_claim(qd['cont']), self.s_claim(scene)]) + '</div>')
        if qd.get('cont_note'):
            nt, nc = self.fill(qd['cont_note'])
            parts.append(card.el('qnote', nt, nc + [self.s_claim(scene)], tag='div', cls='qn'))
        tt, tc = self.title_text(q['document'])
        pgs = list(dict.fromkeys([q['page']] + ([self.inp.quotes[qd['cont']]['page']] if qd.get('cont') else [])))
        pl = 'pp.' if len(pgs) > 1 else 'p.'
        src = ('<div class="qs">' + card.el('qsource', f'{tt}, {pl} {", ".join(pgs)}', tc + [qc]) + ' · '
               + card.el('date', self.inp.scenes[scene]['date_words'], [self.d_claim(scene)]) + '</div>')
        if qd.get('grade'):
            src += '<div class="qs">' + card.el('grade', qd['grade'], [self.g_claim(scene)], tag='b') + '</div>'
        if qd.get('src_note'):
            st, stc = self.fill(qd['src_note'])
            src += card.el('qnote', st, stc + [self.s_claim(scene)], tag='div', cls='qn')
        return f'<div class="qblk {cls}">' + ''.join(parts) + src + '</div>'

    def role_sources(self, card, template, scene):
        # a title printed on a page other than the scene's own pages is drawn only with that page named
        sc = self.inp.scenes[scene]
        own = {f"{sc['document']}:{x}" for x in (sc['page'], sc['also_page'], sc['header_page']) if x}
        out = ''
        for m in re.finditer(r'\{(p_[a-z_0-9]+)(?::([ab]))?\}', template):
            pid, which = m.group(1), m.group(2) or 'a'
            at = self.inp.people[pid][f'role_{which}_at'].split()
            if not at or own & set(at):
                continue
            doc, _, pg = at[0].partition(':')
            tt, tc = self.title_text(doc)
            p = self.inp.people[pid]
            role = p[f'role_{which}_drawn']
            role = role[0].upper() + role[1:]
            form = p.get(f'role_{which}_src_form') or 'the title as printed in {title}, p. {page}'
            extra = [self.d_claim(p[f'role_{which}_src_scene'])] if p.get(f'role_{which}_src_scene') else []
            lead = p.get(f'role_{which}_src_lead') or ''  # a lead given word for word (name and role) in place of the role alone
            lead = lead.format(name=p['name_on_page'], role=p[f'role_{which}_drawn']) if lead else role
            out += card.el('role_src', f'{lead}: ' + form.format(title=tt, page=pg), tc + [self.r_claim(pid, which), self.s_claim(scene)] + extra, tag='div', cls='qs')
        return out

    def f_scene(self, card, s, N):
        sp = s['spec']
        blocks = []
        scs = [b['scene'] for b in sp['blocks']]
        for b in sp['blocks']:
            sc = b['scene']
            lab = card.el('label', b['label'], [self.s_claim(sc), self.claim(f'F:label.{card.n}.{sc}', kind='fixed', value=b['label'], basis='story.tsv')], tag='div', cls='sec')
            wt, wc = self.fill(b['who'])
            who = card.el('who', wt, wc + [self.s_claim(sc), self.d_claim(sc)], tag='div', cls='wh')
            who += self.role_sources(card, b['who'], sc)
            qs = ''.join(self.quote_box(card, qd, sc, cls='oth' if qd.get('speaker', b.get('speaker')) == 'other' else 'of') for qd in b['quotes'])
            if self.inp.scenes[sc]['row']:
                gr = '<div class="gr">' + card.el('grade', b['grade'], [self.g_claim(sc)], tag='b')
            else:  # a scene without a row: no grade, and the card says so
                ng = self.inp.company['no_grade_line']
                gr = '<div class="gr">' + card.el('no_grade', ng, [self.s_claim(sc), self.claim('F:no_grade', kind='fixed', value=ng, basis='company.json no_grade_line')], tag='b')
            if b.get('limit'):
                lt, lc = self.fill(b['limit'])
                gr += ' ' + card.el('limit', lt, lc + [self.s_claim(sc), self.claim(f'F:limit.{card.n}.{sc}', kind='fixed', value=b['limit'], basis='story.tsv')])
            gr += '</div>'
            blocks.append('<div class="box blk">' + lab + who + qs + gr + '</div>')
        kick = [self.d_claim(x) for x in scs] + [self.s_claim(x) for x in scs]
        key_t = self.inp.company['quote_key']
        key = '<div class="note">' + card.el('key', key_t, [self.claim('F:quote_key', kind='fixed', value=key_t, basis='company.json')]) + '</div>'
        body = self.head(card, s, kick) + ''.join(blocks) + key + self.foot(card)
        return self.page(card, body, N)

    def f_read(self, card, s, N, counts):
        sp = s['spec']
        c = self.inp.company
        lines = []
        for key, tmpl in c['read_lines']:
            t = tmpl.format(**counts)
            lines.append(card.el('read_line', t, [self.count_claim(k) for k in counts if '{' + k + '}' in tmpl]
                                 + [self.claim(f'F:read.{key}', kind='fixed', value=tmpl, basis='company.json read_lines')], tag='div', cls='rl'))
        read = '<div class="box">' + card.el('sec', 'What was read', [self.claim('F:sec.read', kind='fixed', basis='builder')], tag='div', cls='sec') + ''.join(lines) + '</div>'
        ns = []
        # every scene of a row (pb, the push-back, and rb, the date of the page that prints a title, have none)
        all_d = [self.d_claim(x) for x in self.inp.scenes if self.inp.scenes[x]['row']]
        all_s = [self.s_claim(x) for x in self.inp.scenes if self.inp.scenes[x]['row']]
        for i, tmpl in enumerate(sp['not_show']):
            t, tc = self.fill(tmpl)
            ns.append(card.el('not_show', t, tc + all_d + all_s + [self.claim(f'F:not_show.{i}', kind='fixed', value=tmpl, basis='story.tsv, the last card')], tag='div', cls='ns'))
        nsb = '<div class="box">' + card.el('sec', 'What this does not show', [self.claim('F:sec.not', kind='fixed', basis='builder')], tag='div', cls='sec') + ''.join(ns) + '</div>'
        pb = sp['pushback']
        wt, wc = self.fill(pb['who'])
        pbb = ('<div class="box blk">' + card.el('label', pb['label'], [self.s_claim('pb'), self.claim('F:label.pb', kind='fixed', value=pb['label'], basis='story.tsv')], tag='div', cls='sec')
               + card.el('who', wt, wc + [self.s_claim('pb')], tag='div', cls='wh')
               + self.role_sources(card, pb['who'], 'pb')
               + self.quote_box(card, {'q': pb['q']}, 'pb', cls='oth') + '</div>')
        docs = sorted({self.inp.quotes[q]['document'] for q in self.drawn_q}, key=lambda d: self.title_text(d)[0].lower())
        fl = []
        for d in docs:
            tt, tc = self.title_text(d)
            fl.append(card.el('file_title', tt, tc, tag='div', cls='doc'))
        fh = card.el('sec', f'The files quoted on these cards, by posted title · {counts["files"]}', [self.count_claim('files')], tag='div', cls='sec')
        files = '<div class="box">' + fh + ''.join(fl) + '</div>'
        body = self.head(card, s, []) + read + nsb + pbb + files + self.foot(card)
        return self.page(card, body, N)

    def build(self):
        N = len(self.inp.story)
        pages = {}
        read_spec = None
        for s in self.inp.story:
            n = int(s['card'])
            card = Card(self, n, s['form'])
            if s['form'] == 'timeline':
                pages[n] = self.f_timeline(card, s, N)
            elif s['form'] == 'scene':
                pages[n] = self.f_scene(card, s, N)
            elif s['form'] == 'read':
                read_spec = (card, s)
            else:
                raise SystemExit(f'card {n}: form {s["form"]!r}')
        if read_spec:
            card, s = read_spec
            self.drawn_q.append(s['spec']['pushback']['q'])
            for i in range(len(s['spec']['not_show'])):
                for m in re.finditer(r'\{q:([a-z0-9.]+)\}', s['spec']['not_show'][i]):
                    self.drawn_q.append(m.group(1))
            counts = self.counts()
            pages[card.n] = self.f_read(card, s, N, counts)
        counts = self.counts()
        for k, v in counts.items():
            if f'C:{k}' in self.claims:
                self.claims[f'C:{k}']['value'] = str(v)
        return [pages[i] for i in sorted(pages)], counts

    def counts(self):
        qs = [self.inp.quotes[q] for q in dict.fromkeys(self.drawn_q)]
        return {'all_files': self.inp.n_files,
                'pages': len({(q['document'], q['page']) for q in qs}),
                'files': len({q['document'] for q in qs}),
                'scans': len({(q['document'], q['page']) for q in qs if q['page_source'].startswith('OCR')}),
                'scenes': len({q['scene'] for q in qs if q['scene'] != 'pb'})}


# ------------------------------------------------------------------------------------------------------------------ output
def write_tsv(path, cols, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, '') for c in cols])


def capture(out, n, browser):
    jobs = [{'html': str(out / f'card-{i}.html'), 'png': str(out / f'card-{i}.png'), 'width': 430, 'height': None, 'scale': 3}
            for i in range(1, n + 1)]
    jf = out / 'capture_jobs.json'
    jf.write_text(json.dumps(jobs), encoding='utf-8')
    env = dict(os.environ)
    if not env.get('TMPDIR'):
        env['TMPDIR'] = tempfile.mkdtemp(prefix='mc')
    r = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'capture_company_cards.py'), str(jf), browser], capture_output=True, text=True, env=env)
    if r.returncode:
        raise SystemExit('capture failed:\n' + r.stdout + r.stderr)
    res = json.loads(r.stdout.strip().splitlines()[-1])
    from PIL import Image
    if n == 1:
        return res
    ims = [Image.open(out / f'card-{i}.png').convert('RGB') for i in range(1, n + 1)]
    gap = 36
    W = max(i.width for i in ims)
    H = sum(i.height for i in ims) + gap * (len(ims) - 1)
    long = Image.new('RGB', (W, H), (225, 220, 208))
    y = 0
    for im in ims:
        long.paste(im, (0, y))
        y += im.height + gap
    long.save(out / 'set-long.png', optimize=False)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--png', action='store_true')
    ap.add_argument('--browser', default='auto', choices=['auto', 'chromium', 'chrome'])
    ap.add_argument('--names', default=None)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f'{out} exists: give a new folder')
    inp = Inputs(a.data, a.names)
    b = Build(inp)
    pages, counts = b.build()
    out.mkdir(parents=True)
    for i, p in enumerate(pages, 1):
        (out / f'card-{i}.html').write_text(p, encoding='utf-8')
    write_tsv(out / 'elements.tsv', ['element', 'card', 'kind', 'text', 'claims'], b.elements)
    write_tsv(out / 'claims.tsv', ['id', 'kind', 'value', 'row', 'document', 'page', 'page_source', 'header_line', 'nature', 'split', 'basis'],
              list(b.claims.values()))
    lines = [f'cards {len(pages)}; elements {len(b.elements)}; claims {len(b.claims)}',
             'counts ' + ' '.join(f'{k}={v}' for k, v in counts.items())]
    if a.png:
        res = capture(out, len(pages), a.browser)
        lines.append(f'captured {len(res)} cards with {res[0]["browser"]} {res[0]["browser_version"]}: '
                     + ', '.join(f'{Path(r["png"]).name} {r["px_w"]}x{r["px_h"]}' for r in res))
    (out / 'BUILD.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
