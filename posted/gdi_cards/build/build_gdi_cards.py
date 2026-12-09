"""build_gdi_cards.py: draws the card set "USAID and GDI, by date" from the specification in ../data/ and the data repository.

  python3 -I -B build_gdi_cards.py --data DATA --out OUT [--png] [--browser auto|chromium|chrome]

DATA is the data repository at release data-v1.2 (it reads DATA/usaid_files.sqlite, opened read-only: tables pages and documents).
OUT must not exist yet. Writes OUT/card-N.html, OUT/elements.tsv (every string drawn, with the claims it rests on; where a card
rests on a passage whose reading on the page image is still to come, a column waits_for_owner names that passage), OUT/claims.tsv
(one line a claim), OUT/BUILD.txt, and with --png OUT/card-N.png (430 CSS pixels wide at scale 3: 1290 pixels) and OUT/set-long.png
(the cards one under the other, 36 pixels apart). The fonts and CSS are those of the Power and Meta cards (power_style.py); the
capture is the Meta cards' capture, unchanged (capture_gdi_cards.py). Reads only its inputs; writes only into OUT.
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
from power_style import CSS as POWER_CSS  # noqa: E402

HERE = Path(__file__).resolve().parent
PACK = HERE.parent

EXTRA_CSS = '''
.ph h2{font-size:21px}
.blk{padding:12px 13px 11px}
.blk + .blk{margin-top:12px}
.sec{color:#9A3E20}
.wh{font-size:11.2px;line-height:1.42;color:#141413;font-weight:500}
.qblk{margin-top:9px}
.qblk.usaid{background:#FFFFFF;border:1px solid #E1DCD0;border-left:4px solid #C96442}
.qblk.other{background:#FFFFFF;border:1px solid #E1DCD0;border-left:4px solid #77736A}
.qt{font-size:14.6px;line-height:1.42;margin-top:0}
.qn{font-size:10px;margin-top:0;margin-bottom:4px}
.qs{font-size:9.8px}
.gr{font-size:10.8px;line-height:1.45;color:#4A4843;margin-top:10px;padding-top:8px;border-top:1px solid #EEEBE2}
.pcs{display:flex;flex-wrap:wrap;gap:5px 6px;margin-top:8px}
.pc{display:inline-block;font-family:'Noto Serif',Georgia,serif;font-size:12.6px;line-height:1.3;padding:3px 7px;border-radius:4px;background:#FFFFFF;border:1px solid #D6D0C2;border-left:3px solid #77736A;color:#141413}
.pcs + .qs{margin-top:6px}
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
.gl{font-size:10.4px;line-height:1.45;color:#4A4843;margin-top:6px}
.gr + .gl,.gl + .gl{margin-top:4px}
.blk > .gl:first-of-type{margin-top:10px;padding-top:8px;border-top:1px solid #EEEBE2}
'''
CSS = POWER_CSS + EXTRA_CSS


def tsv(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def write_tsv(path, cols, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, '') for c in cols])


class Inputs:
    def __init__(self, data):
        d = PACK / 'data'
        self.company = json.loads((d / 'company.json').read_text(encoding='utf-8'))
        self.passages = {r['uid']: r for r in tsv(d / 'passages.tsv')}
        self.quotes = {r['qid']: r for r in tsv(d / 'quotes.tsv')}
        self.dates = {r['did']: r for r in tsv(d / 'dates.tsv')}
        self.scenes = {r['scene']: r for r in tsv(d / 'scenes.tsv')}
        self.story = tsv(d / 'story.tsv')
        for s in self.story:
            s['spec'] = json.loads(s['spec'])
        db = Path(data) / 'usaid_files.sqlite'
        if not db.is_file():
            raise SystemExit(f'no {db}')
        con = sqlite3.connect(db.resolve().as_uri() + '?mode=ro', uri=True)
        self.titles = dict(con.execute('select id, title_on_usaid_gov from documents'))
        self.n_files = len(self.titles)
        self.grades = dict(con.execute('select uid, grade from rows'))
        con.close()


class Card:
    def __init__(self, build, n, form):
        self.b, self.n, self.form, self.k = build, n, form, 0

    def el(self, kind, text, claims=(), tag='span', cls='', keep_last=False):
        self.k += 1
        eid = f'c{self.n}.{kind}{self.k:02d}'
        claims = list(dict.fromkeys(list(claims) + self.b.name_claims(text)))
        self.b.elements.append({'element': eid, 'card': str(self.n), 'kind': kind, 'text': text, 'claims': ' '.join(claims)})
        body = re.sub(r'(\S*\w-\w\S*)', r'<span style="white-space:nowrap">\1</span>', html.escape(text))
        if keep_last:  # no word alone on the last line: the last two words (three where a date ends the line) are kept together, in the HTML only
            body = re.sub(r' (\S+) (\S+)$', lambda m: ' ' + m.group(1) + '&nbsp;' + m.group(2), body)
            body = re.sub(r' (\w+) (\d{1,2},)&nbsp;(\d{4})$', lambda m: ' ' + m.group(1) + '&nbsp;' + m.group(2) + '&nbsp;' + m.group(3), body)
        c = f' class="{cls}"' if cls else ''
        return f'<{tag}{c} data-el="{eid}">{body}</{tag}>'


class Build:
    def __init__(self, inp):
        self.inp = inp
        self.elements, self.claims = [], {}

    def claim(self, cid, **kw):
        if cid not in self.claims:
            base = {'id': cid, 'kind': '', 'value': '', 'passage': '', 'document': '', 'page': '', 'where': '', 'printed_as': '', 'basis': ''}
            base.update({k: str(v) for k, v in kw.items()})
            self.claims[cid] = base
        return cid

    def q_claim(self, qid):
        q = self.inp.quotes[qid]
        p = self.inp.passages[q['uid']]
        return self.claim(f'Q:{qid}', kind='quote', value=q['text'], passage=q['uid'], document=p['doc_id'], page=p['page'],
                          where=p['where_words_stand'], printed_as=p['drawn_as'],
                          basis='word for word in the checked passage (data/passages.tsv) and on its page (data repository, table pages)')

    def d_claim(self, did):
        d = self.inp.dates[did]
        return self.claim(f'D:{did}', kind='date', value=d['drawn'], passage=d['uid'], document=d['document'], page=d['page'],
                          printed_as=d['date_printed'], where=d['date_where'],
                          basis='the date as the page prints it' if d['date_where'] != 'posted title' else 'the date in the posted title of the file')

    def t_claim(self, doc):
        return self.claim(f'T:{doc}', kind='title', value=self.inp.titles[doc], document=doc, basis='documents.title_on_usaid_gov')

    def s_claim(self, scene):
        s = self.inp.scenes[scene]
        return self.claim(f'S:{scene}', kind='scene', value=s['nature'], passage=s['uids'], document=s['document'], page=s['pages'],
                          printed_as=s['whose_act'], basis='scenes.tsv: whose act the scene is and what its words are (nature)')

    def r_claim(self, pid):
        p = self.inp.company['people'][pid]
        at = p['at'][0]
        return self.claim(f'R:{pid}', kind='role', value=p['form'].format(name=p['name'], role=p['role']), document=at[0], page=at[1],
                          printed_as=p['printed_as'], basis='company.json people: the name and the role or address as the page prints them')

    def name_claims(self, text):
        """N claims for every person or body named outside quotations."""
        bare = re.sub(r'"[^"]*"', '""', text)
        out = []
        for pid, p in self.inp.company['people'].items():
            last = p['name'].split()[-1]
            if re.search(r'\b' + re.escape(last) + r'\b', bare):
                at = p['at'][0]
                out.append(self.claim(f'N:{pid}', kind='name', value=p['name'], document=at[0], page=at[1], printed_as=p['printed_as'],
                                      basis='company.json people'))
        for org, at in self.inp.company['organisations'].items():
            if re.search(r'(?<![\w-])' + re.escape(org) + r'(?![\w-])', bare):
                out.append(self.claim('O:' + org.replace(' ', '_'), kind='name', value=org, document=at[0], page=at[1],
                                      basis='company.json organisations'))
        if self.inp.company['redacted']['form'] in bare.lower() or self.inp.company['redacted']['form'] in bare:
            r = self.inp.company['redacted']
            out.append(self.claim('X:redacted', kind='redacted', value=r['form'], document=r['at'][0][0], page=r['at'][0][1],
                                  printed_as=r['office'], basis='company.json redacted: the office the signature prints; the name redacted'))
        return out

    def fill(self, template):
        claims = []

        def rep(m):
            kind, _, key = m.group(1).partition(':')
            if kind.startswith('n_'):
                return m.group(0)
            if kind == 'q':
                claims.append(self.q_claim(key))
                return '"' + self.inp.quotes[key]['text'] + '"'
            if kind == 't':
                claims.append(self.t_claim(key))
                return self.inp.titles[key]
            if kind == 'n':
                return self.inp.company['people'][key]['name']
            if kind == 'r':
                claims.append(self.r_claim(key))
                p = self.inp.company['people'][key]
                return p['form'].format(name=p['name'], role=p['role'])
            if kind == 's':  # a scene the line rests on: a claim, no words
                claims.append(self.s_claim(key))
                return ''
            if kind == 'redacted':
                return self.inp.company['redacted']['form']
            if kind == 'redacted_cap':
                f = self.inp.company['redacted']['form']
                return f[0].upper() + f[1:]
            raise SystemExit(f'unknown template key {m.group(0)}')
        text = re.sub(r'\{([a-z_]+(?::[\w.-]+)?)\}', rep, template)
        return text, claims

    def counts(self):
        drawn = sorted({c['passage'] for c in self.claims.values() if c['kind'] == 'quote'})
        pages = sorted({(self.inp.passages[u]['doc_id'], self.inp.passages[u]['page']) for u in drawn})
        docs = sorted({d for d, _ in pages})
        image = [u for u in drawn if self.inp.passages[u]['where_words_stand'].startswith('OCR') and 'not yet read' not in self.inp.passages[u]['where_words_stand']]
        wait = [u for u in drawn if 'not yet read' in self.inp.passages[u]['where_words_stand']]
        tr = [u for u in drawn if self.inp.passages[u]['where_words_stand'].startswith('machine transcript')]
        rows = [u for u in drawn if self.inp.passages[u]['kind'] == 'row of the data release']
        return {'n_passages': len(drawn), 'n_pages': len(pages), 'n_docs': len(docs), 'n_files': self.inp.n_files,
                'n_image': len(image), 'n_transcript': len(tr), 'n_rows': len(rows), 'n_wait': len(wait)}, docs

    # -- parts of a card
    def masthead(self, card, N):
        s = self.inp.company['series']
        return ('<div class="mast">' + card.el('mast', s, [self.claim('F:series', kind='fixed', value=s, basis='company.json')])
                + card.el('pagenum', f'{card.n} / {N}', [self.claim('C:cards', kind='count', value=str(N), basis='story.tsv: the number of cards')], cls='pg')
                + '</div>')

    def foot(self, card):
        t = self.inp.company['source_line'].format(n_files=self.inp.n_files)
        return ('<div class="sp"></div><div class="foot">' + card.el('foot', t, [self.claim('C:n_files', kind='count', value=str(self.inp.n_files),
                basis='the number of rows of documents'), self.claim('F:source_line', kind='fixed', value=self.inp.company['source_line'], basis='company.json')])
                + '</div>')

    def head(self, card, s, claims):
        kt, kc = self.fill(s['kicker'])
        ht, hc = self.fill(s['headline'])
        return ('<div class="ph">' + card.el('kicker', kt, claims + kc, cls='k') + card.el('headline', ht, claims + hc, tag='h2', keep_last=True) + '</div>')

    def page(self, card, body, N):
        return ('<!doctype html><html><head><meta charset="utf-8"><style>' + CSS + '</style></head>'
                f'<body class="card" data-card="{card.n}" data-form="{card.form}">' + self.masthead(card, N) + body + '</body></html>\n')

    def qsource(self, card, qid):
        q = self.inp.quotes[qid]
        p = self.inp.passages[q['uid']]
        d = self.inp.dates[q['date']]
        w = p['where_words_stand']
        wt = (' · OCR, not yet read on the page image' if 'not yet read' in w else ' · read on the page image') if w.startswith('OCR') else (' · machine transcript' if w.startswith('machine') else '')
        if p['kind'] == 'row of the data release':
            wt = ''  # no row id of the data release is drawn on a card
        t = f"{self.inp.titles[p['doc_id']]}, p. {p['page']} · {d['label']} {d['drawn']}{wt}"
        return card.el('qsource', t, [self.t_claim(p['doc_id']), self.q_claim(qid), self.d_claim(q['date'])], tag='div', cls='qs', keep_last=True)

    def f_timeline(self, card, s, N):
        lis = []
        scs = []
        for e in s['spec']['entries']:
            scs.append(e['scene'])
            sc = self.s_claim(e['scene'])
            dd = self.inp.dates[e['date']]
            dt = dd['drawn'] + (' (posted title)' if dd['date_where'] == 'posted title' else '')
            d = card.el('entry_date', dt, [self.d_claim(e['date']), sc], cls='d')
            wt, wc = self.fill(e['who'])
            x = card.el('entry_who', wt, [sc, self.d_claim(e['date'])] + wc, keep_last=True)
            qt = '"' + self.inp.quotes[e['q']]['text'] + '"'
            x += card.el('entry_q', qt, [self.q_claim(e['q']), sc], cls='q')
            lis.append(f'<li>{d}<span class="x">{x}</span></li>')
        key_t = s['spec']['key']
        key = '<div class="note">' + card.el('key', key_t, [self.claim('F:timeline_key', kind='fixed', value=key_t, basis='story.tsv')]) + '</div>'
        return self.head(card, s, [self.s_claim(x) for x in dict.fromkeys(scs)]) + '<ul class="feed">' + ''.join(lis) + '</ul>' + key + self.foot(card)

    def f_scene(self, card, s, N):
        blocks = []
        scs = []
        for b in s['spec']['blocks']:
            sc = self.s_claim(b['scene'])
            scs.append(b['scene'])
            lt0, lc0 = self.fill(b['label'])
            parts = ['<div class="box blk">', card.el('label', lt0, [sc] + lc0, tag='div', cls='sec')]
            if b.get('who'):
                wt, wc = self.fill(b['who'])
                parts.append(card.el('who', wt, [sc] + wc, tag='div', cls='wh', keep_last=True))
            if b.get('whose'):
                wu = b['whose']['uid']
                wp = self.inp.passages[wu]
                wt, wc = self.fill(b['whose']['text'])
                wcl = self.claim(f'W:{wu}', kind='speaker', value=self.inp.company['speakers'][wu], passage=wu, document=wp['doc_id'], page=wp['page'],
                                 printed_as=wp['speaker'], basis='whose words: the speaker or writer as the checked passage gives it (data/passages.tsv speaker)')
                parts.append(card.el('whose', wt, [sc, wcl] + wc, tag='div', cls='wh', keep_last=True))
            if b.get('pieces'):
                pcs = ''.join(card.el('piece', '"' + self.inp.quotes[q]['text'] + '"', [self.q_claim(q), sc], cls='pc') for q in b['pieces'])
                parts.append(f'<div class="qblk {b["bar"]}"><div class="pcs">{pcs}</div>' + self.qsource(card, b['pieces'][0]) + '</div>')
            for qd in b.get('quotes', []):
                qsc = self.s_claim(qd['scene']) if qd.get('scene') else sc  # a quotation may rest on a scene other than its block's
                inner = ''
                if qd.get('note'):
                    nt, nc = self.fill(qd['note'])
                    inner += card.el('qnote', nt, [qsc] + nc, tag='div', cls='qn')
                inner += '<div class="qt">' + card.el('quote', '"' + self.inp.quotes[qd['q']]['text'] + '"', [self.q_claim(qd['q']), qsc]) + '</div>'
                inner += self.qsource(card, qd['q'])
                parts.append(f'<div class="qblk {b["bar"]}">{inner}</div>')
            for ln in b.get('lines', []):
                parts.append(self.line(card, b, ln, sc))
            if b.get('limit'):
                lt, lc = self.fill(b['limit'])
                parts.append('<div class="gr">' + card.el('limit', lt, [sc] + lc) + '</div>')
            parts.append('</div>')
            blocks.append(''.join(parts))
        key_t = self.inp.company['key_line']
        key = '<div class="note">' + card.el('key', key_t, [self.claim('F:key_line', kind='fixed', value=key_t, basis='company.json')]) + '</div>'
        return self.head(card, s, [self.s_claim(x) for x in dict.fromkeys(scs)]) + ''.join(blocks) + key + self.foot(card)

    def line(self, card, b, ln, sc):
        co = self.inp.company
        k = ln['kind']
        if k == 'transcript':
            t = co['transcript_line']
            qs = [self.q_claim(q['q']) for q in b.get('quotes', []) if self.inp.passages[self.inp.quotes[q['q']]['uid']]['where_words_stand'].startswith('machine transcript')]
            cl = [self.claim('F:transcript_line', kind='fixed', value=t, basis='company.json transcript_line')] + qs
        elif k == 'nograde':
            t = 'Said at the talk: no row of the data release grades these words.'
            cl = [self.claim('F:nograde_line', kind='fixed', value=t, basis='builder')] + [
                self.claim(f'N0:{u}', kind='nograde', value='none', passage=u, document=self.inp.passages[u]['doc_id'], page=self.inp.passages[u]['page'],
                           printed_as=self.inp.passages[u]['catalogue_row'], basis='the checked passage has no catalogue row') for u in ln['uids']]
        elif k == 'grade':
            rows = ln['rows']
            words = [co['grade_words'][self.inp.grades[r]] for r in rows]
            if len(set(words)) != 1:
                raise SystemExit(f'grade line with mixed grades: {rows}')
            q = ln.get('qual', '')
            t = f'In the record: {words[0]}' + (f' ({q})' if q else '') + '.'  # the row ids stand in the claims, never on the card
            cl = [self.claim(f'G:{r}', kind='grade', value=co['grade_words'][self.inp.grades[r]], passage=r, printed_as=self.inp.grades[r],
                             basis='DATA table rows, column grade') for r in rows]
        else:
            raise SystemExit(f'a line of a kind without a test: {k}')
        return card.el(k, t, [sc] + cl, tag='div', cls='gl', keep_last=True)

    def f_last(self, card, s, N, counts, docs):
        sp = s['spec']
        cc = [self.claim('C:' + k, kind='count', value=str(v), basis='counted by the builder from the quotations drawn') for k, v in counts.items()]
        read = ['<div class="box">', card.el('sec', 'What was read', [self.claim('F:sec_read', kind='fixed', value='What was read', basis='builder')], tag='div', cls='sec')]
        for line in sp['read']:
            t, c = self.fill(line)
            t = t.format(**counts)
            read.append(card.el('read', t, cc + c, tag='div', cls='rl'))
        read.append('</div>')
        ns = ['<div class="box">', card.el('sec', 'What these passages do not show', [self.claim('F:sec_not', kind='fixed', value='What these passages do not show', basis='builder')], tag='div', cls='sec')]
        for line in sp['not_show']:
            t, c = self.fill(line)
            ns.append(card.el('not_show', t, [self.claim('F:not_show', kind='fixed', basis='story.tsv: the limits of the checked passages')] + c, tag='div', cls='ns'))
        ns.append('</div>')
        fh = card.el('sec', f'The files quoted on these cards, by posted title · {len(docs)}', [self.claim('C:n_docs', kind='count', value=str(len(docs)), basis='counted by the builder')], tag='div', cls='sec')
        fl = [card.el('file', self.inp.titles[d], [self.t_claim(d)], tag='div', cls='doc') for d in sorted(docs, key=lambda d: self.inp.titles[d].lower())]
        files = '<div class="box">' + fh + ''.join(fl) + '</div>'
        return self.head(card, s, [self.claim('F:last_head', kind='fixed', value=s['headline'], basis='story.tsv')]) + ''.join(read) + ''.join(ns) + files + self.foot(card)

    def build(self):
        N = len(self.inp.story)
        pages = [None] * N
        last = None
        for i, s in enumerate(self.inp.story):
            card = Card(self, int(s['card']), s['form'])
            if s['form'] == 'timeline':
                pages[i] = self.page(card, self.f_timeline(card, s, N), N)
            elif s['form'] == 'scene':
                pages[i] = self.page(card, self.f_scene(card, s, N), N)
            else:
                last = (i, card, s)
        counts, docs = self.counts()
        i, card, s = last
        pages[i] = self.page(card, self.f_last(card, s, N, counts, docs), N)
        # elements in card order
        self.elements.sort(key=lambda e: int(e['card']))
        # a passage whose reading on the page image is still to come: every element that rests on it names it
        wait = {u for u, p in self.inp.passages.items() if 'not yet read' in p['where_words_stand']}
        if wait:
            for e in self.elements:
                ws = sorted({u for c in e['claims'].split() for u in self.claims[c]['passage'].split() if u in wait})
                if e['kind'] == 'read' and not ws:
                    ws = sorted(wait)  # the counts of the last card count them
                e['waits_for_owner'] = ' '.join(ws)
        return pages, counts


def capture(out, n, browser):
    jobs = [{'html': str(out / f'card-{i}.html'), 'png': str(out / f'card-{i}.png'), 'width': 430, 'height': None, 'scale': 3}
            for i in range(1, n + 1)]
    jf = out / 'capture_jobs.json'
    jf.write_text(json.dumps(jobs), encoding='utf-8')
    env = dict(os.environ)
    if not env.get('TMPDIR'):
        env['TMPDIR'] = tempfile.mkdtemp(prefix='gc')
    r = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'capture_gdi_cards.py'), str(jf), browser], capture_output=True, text=True, env=env)
    if r.returncode:
        raise SystemExit('capture failed:\n' + r.stdout + r.stderr)
    jf.unlink()
    res = json.loads(r.stdout.strip().splitlines()[-1])
    from PIL import Image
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
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f'{out} exists: give a new folder')
    inp = Inputs(a.data)
    b = Build(inp)
    pages, counts = b.build()
    out.mkdir(parents=True)
    for i, p in enumerate(pages, 1):
        (out / f'card-{i}.html').write_text(p, encoding='utf-8')
    write_tsv(out / 'elements.tsv', ['element', 'card', 'kind', 'text', 'claims'] + (['waits_for_owner'] if any('waits_for_owner' in e for e in b.elements) else []), b.elements)
    write_tsv(out / 'claims.tsv', ['id', 'kind', 'value', 'passage', 'document', 'page', 'where', 'printed_as', 'basis'], list(b.claims.values()))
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
