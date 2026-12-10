"""build_card.py: draws the card on the passages of USAID's files on the State Department's Global Engagement Center (GEC), 2020 to
2024, by what each is about, from ../data/ and the data repository.

  python3 -I -B build_card.py --data DATA --out OUT [--png] [--browser auto|chromium|chrome]

DATA is the data repository (DATA/usaid_files.sqlite is opened read-only: table documents, for the posted titles and the number of
files). OUT must not exist yet. Writes OUT/card-1.html, OUT/elements.tsv (every string drawn, with the claims it rests on),
OUT/claims.tsv, OUT/BUILD.txt and, with --png, OUT/card-1.png: a square of 1000 CSS pixels at scale 3, 3000 by 3000 pixels. A card
whose content is taller than its square stops the run. The fonts are those of power_style.py. Reads only its inputs; writes only
into OUT.

Every count is counted here from data/kinds.tsv (one line per distinct passage: the same words in several files once): a class is
the line's merged_class where it has one, else its kind. The years of the kicker come from data/rows.tsv (the years the passages'
rows print).
"""
import argparse
import collections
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
BAR_W = 560          # CSS px of the longest bar
CSS = FONTS + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1000px;height:1000px;background:#FAF9F5;color:#141413;font-family:'Inter',system-ui,sans-serif;-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}
body{padding:20px 32px 14px;display:flex;flex-direction:column}
.mast{display:flex;justify-content:space-between;font-size:14px;letter-spacing:2.4px;font-weight:700;color:#77736A;text-transform:uppercase;padding-bottom:8px;border-bottom:1.5px solid #E1DCD0}
.k{font-size:15.5px;letter-spacing:1.2px;text-transform:uppercase;font-weight:700;color:#9A3E20;margin-top:10px;line-height:1.3}
h1{font-family:'Noto Serif',Georgia,serif;font-weight:700;letter-spacing:-0.5px;line-height:1.13;margin-top:5px;font-size:30px}
.kl{margin-top:8px;display:flex;flex-direction:column;flex:1 1 auto;justify-content:space-between;gap:3px}
.kr{background:#fff;border:1.5px solid #E1DCD0;border-left:8px solid #CFCBC1;border-radius:10px;padding:3px 14px 4px 10px;display:grid;grid-template-columns:84px 1fr;gap:0 14px}
.kr.acc{border-left-color:#C96442}
.kr.plain{background:#F3F1EC;border-style:dashed;border-left-style:solid;border-left-color:#E1DCD0}
.kn{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:46px;line-height:1;color:#4A4843;text-align:right;padding-top:1px}
.kr.acc .kn{color:#9A3E20}
.kr.plain .kn{color:#9C978C}
.klab{font-size:18.5px;font-weight:700;line-height:1.18;color:#141413}
.kr.plain .klab{color:#4A4843}
.tg{display:inline-block;font-size:13px;letter-spacing:0.5px;font-weight:700;text-transform:uppercase;padding:1px 7px;border-radius:4px;background:#E8E6DC;color:#3D3D3A;border:1px solid #B8B5A9;margin-left:8px;vertical-align:2px}
.kbar{height:16px;border-radius:3px;margin-top:4px;background:#77736A}
.kr.acc .kbar{background:#C96442}
.kr.plain .kbar{background:repeating-linear-gradient(135deg,#B8B5A9 0 5px,#E8E6DC 5px 10px)}
.kq{font-family:'Noto Serif',Georgia,serif;font-size:18.5px;line-height:1.22;margin-top:4px;color:#141413}
.kw{font-size:13.5px;line-height:1.28;color:#4A4843;margin-top:2px}
.kw .nm{font-weight:700;color:#141413}
.key{font-size:14px;line-height:1.3;color:#4A4843;margin-top:5px}
.foot{margin-top:5px;padding-top:5px;border-top:1.5px solid #E1DCD0;font-size:13px;line-height:1.38;color:#77736A}
.nb{white-space:nowrap}
'''
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def tsv(name):
    with open(PACK / 'data' / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def year_of(dates):
    ys = set()
    for d in dates:
        ys |= set(re.findall(r'\b(20[12]\d)\b', d))
        ys |= {'20' + y for y in re.findall(r'\b\d{1,2}/\d{1,2}/(\d{2})\b', d)}
    if len(ys) > 1:
        raise SystemExit(f'two years printed in one passage: {sorted(ys)}')
    return ys.pop() if ys else 'none'


def counts(kinds, rows):
    """the counts: distinct passages (lines of data/kinds.tsv) by class, and how many of each rest on the page's words
    (from_the_words no); the first and last year the passages' rows print (data/rows.tsv)"""
    n = collections.Counter(k['merged_class'] or k['kind'] for k in kinds)
    nw = collections.Counter((k['merged_class'] or k['kind']) for k in kinds if k['from_the_words'] == 'no')
    per = {}
    for r in rows:
        per.setdefault(r['passage'], []).append(r['date_printed'])
    ys = sorted(y for y in (year_of(v) for v in per.values()) if y != 'none')
    return n, nw, {'n_runs': len(kinds), 'y0': ys[0], 'y1': ys[-1]}


class Build:
    def __init__(self, data):
        self.S = json.loads((PACK / 'data' / 'card.json').read_text(encoding='utf-8'))
        self.rows = tsv('rows.tsv')
        self.R = {r['uid']: r for r in self.rows}
        self.kinds = tsv('kinds.tsv')
        self.q = {r['qid']: r for r in tsv('quotes.tsv')}
        self.d = {r['did']: r for r in tsv('dates.tsv')}
        self.p = {r['pid']: r for r in tsv('people.tsv')}
        self.k = {r['kid']: r for r in tsv('card_words.tsv')}
        con = sqlite3.connect((Path(data) / 'usaid_files.sqlite').resolve().as_uri() + '?mode=ro', uri=True)
        self.titles = dict(con.execute('select id, title_on_usaid_gov from documents'))
        con.close()
        self.elements, self.claims, self.n = [], {}, 0

    def claim(self, cid, **kw):
        if cid not in self.claims:
            b = dict.fromkeys(['id', 'kind', 'value', 'passage', 'document', 'page', 'where', 'printed_as', 'basis'], '')
            b.update({k: str(v) for k, v in kw.items()}, id=cid)
            self.claims[cid] = b
        return cid

    def el(self, kind, text, claims, tag='span', cls='', whose=''):
        self.n += 1
        eid = f'c1.{kind}{self.n:02d}'
        self.elements.append({'element': eid, 'card': 1, 'kind': kind, 'text': text, 'claims': ' '.join(dict.fromkeys(claims)), 'waiting': '',
                              'whose_words': whose})
        return f'<{tag}{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} data-el="{eid}">{html.escape(text)}</{tag}>'

    def cf(self, text):
        return self.claim('F:' + re.sub(r'\W+', '_', text)[:40].strip('_'), kind='fixed', value=text, basis='card.json')

    def cc(self, key, v, basis):
        return self.claim('C:' + key, kind='count', value=v, basis=basis)

    def ck(self, cls, v):
        """a count by kind: the class's name and the unit, as the ruled table's check reads it"""
        return self.claim('CK:' + cls.replace(' ', '_'), kind='count_kind', value=v, basis=f'{cls}; distinct passages')

    def cq(self, qid):
        q = self.q[qid]
        r = self.R[q['uid']]
        return self.claim('Q:' + qid, kind='quote', value=q['text'], passage=q['uid'], document=r['doc_id'], page=r['page'], where=r['kind'],
                          basis=f"word for word inside this checked passage's quotation (data/rows.tsv) and on its page (DATA table pages); "
                                f"passage {q['passage']} of data/kinds_passages.tsv, class {q['class']}")

    def cd(self, did, of_what=''):
        d = self.d[did]
        basis = (f"the date line of {of_what} as p. {d['page']} prints it: the date of {of_what}, drawn inside the card's words, "
                 "not a date of the briefer, which prints none of its own") if of_what else 'the date line as the page prints it'
        return self.claim('D:' + did, kind='date', value=d['drawn'], document=d['document'], page=d['page'], where=d['date_line'],
                          printed_as=d['printed_on_the_page'], basis=basis)

    def ct(self, doc):
        return self.claim('T:' + doc, kind='title', value=self.titles[doc], document=doc, basis='documents.title_on_usaid_gov')

    def cn(self, pid):
        p = self.p[pid]
        return [self.claim('N:' + pid, kind='name', value=p['name'], document=p['document'], page=p['page'], where=p['where'],
                           printed_as=p['name_as_printed'], basis=p['table_line']),
                self.claim('R:' + pid, kind='role', value=p['role'], document=p['document'], page=p['page'], where=p['where'],
                           printed_as=p['role_as_printed'], basis=p['table_line'])]

    def ckw(self, kid):
        k = self.k[kid]
        return self.claim('K:' + kid, kind='card', value=k['text'], document=k['document'], page=k['page'], where=k['what_the_page_says'],
                          basis="the card's own words: what the page says where no checked passage carries the line")

    def attribution(self, qid):
        a = self.S['attrib'][qid]
        q = self.q[qid]
        r = self.R[q['uid']]
        parts = []
        if 'p' in a:
            p = self.p[a['p']]
            nc, rc = self.cn(a['p'])
            parts.append(self.el('name', p['name'] + ',', [nc], cls='nm') + ' ' + self.el('role', p['role'], [rc]))
        elif a.get('date_in_words'):
            # the card's words carry the date, as the date of what they name (the meeting the briefer is for), so no date
            # element follows; the date element's number is left unused, so every later element keeps its id
            parts.append(self.el('cardwords', self.k[a['cardwords']]['text'], [self.ckw(a['cardwords']), self.cd(a['d'], a['date_in_words'])]))
            self.n += 1
        else:
            parts.append(self.el('cardwords', self.k[a['cardwords']]['text'], [self.ckw(a['cardwords'])]))
        if not a.get('date_in_words'):
            parts.append(self.el('date', self.d[a['d']]['drawn'], [self.cd(a['d'])], cls='nb'))
        parts.append(self.el('source', f'{self.titles[r["doc_id"]]}, p. {r["page"]}', [self.ct(r['doc_id'])]))
        return '<div class="kw">' + ' · '.join(parts) + '</div>'

    def run(self):
        S = self.S
        n, nw, t = counts(self.kinds, self.rows)
        cc = {'n_runs': self.cc('n_runs', t['n_runs'], 'distinct passages: the lines of data/kinds.tsv (the same words in several files once)'),
              'y0': self.cc('y0', t['y0'], "the first year a passage's rows print (data/rows.tsv, column date_printed)"),
              'y1': self.cc('y1', t['y1'], 'the last year a passage prints')}
        ck = {c['key']: self.ck(c['key'], n[c['key']]) for c in S['classes']}
        und = S['undecided']
        cu = self.cc('n_undecided', n[und['key']], f'lines of data/kinds.tsv whose kind is "{und["key"]}": no kind, never a count by kind')
        out = ['<div class="mast">' + self.el('mast', S['mast'], [self.cf(S['mast'])]) + '</div>']
        kt = S['kicker'].format(**t)
        out.append(self.el('kicker', kt, [cc['y0'], cc['y1'], cc['n_runs'], self.cf(S['kicker'])], 'div', 'k'))
        ht = S['headline'].format(n_together=n['together'], n_guarding=n['guarding'], **t)
        out.append(self.el('headline', ht, [cc['y0'], cc['y1'], ck['together'], ck['guarding'], self.cf(S['headline'])], 'h1'))
        top = max(n[c['key']] for c in S['classes'] + [und])
        out.append('<div class="kl">')
        for c in S['classes'] + [und]:
            plain = c is und
            m = n[c['key']]
            cid = cu if plain else ck[c['key']]
            row = [f'<div class="kr{" acc" if c.get("accent") else ""}{" plain" if plain else ""}">', self.el('count', str(m), [cid], 'div', 'kn'), '<div>']
            lab = self.el('class', c['words'], [cid, self.cf(c['words'])])
            if plain:
                lab += self.el('tag', c['tag'], [self.cf(c['tag'])], cls='tg')
            row.append(f'<div class="klab">{lab}</div>')
            row.append(f'<div class="kbar" style="width:{m / top * BAR_W:.3f}px"></div>')
            if c.get('q'):
                row.append(self.el('quote', '"' + self.q[c['q']]['text'] + '"', [self.cq(c['q'])], 'div', 'kq', whose=self.q[c['q']]['whose']))
                row.append(self.attribution(c['q']))
            row.append('</div></div>')
            out.append(''.join(row))
        out.append('</div>')
        nwl = ', '.join(str(nw[c['key']]) for c in S['classes'])
        nwc = [self.cc('nw_' + c['key'].replace(' ', '_'), nw[c['key']], f'lines of data/kinds.tsv of the class {c["key"]} with from_the_words no') for c in S['classes']]
        ft = S['foot2'].format(nw_list=nwl, **t)
        out.append('<div class="key">' + self.el('count_foot', ft, [cc['n_runs']] + nwc + [self.cf(S['foot2'])]) + '</div>')
        nf = len(self.titles)
        out.append('<div class="foot">' + self.el('foot', S['foot'].format(n_files=nf), [self.cc('n_files', nf, 'DATA table documents'), self.cf(S['foot'])]) + '</div>')
        return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="kinds">{"".join(out)}</body></html>\n'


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
    page = b.run()
    out.mkdir(parents=True)
    (out / 'card-1.html').write_text(page, encoding='utf-8')
    for name, cols, rows in (('elements.tsv', ['element', 'card', 'kind', 'text', 'claims', 'waiting', 'whose_words'], b.elements),
                             ('claims.tsv', ['id', 'kind', 'value', 'passage', 'document', 'page', 'where', 'printed_as', 'basis'], list(b.claims.values()))):
        with open(out / name, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, cols, delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    lines = [f'cards 1; elements {len(b.elements)}; claims {len(b.claims)}']
    if a.png:
        jobs = [{'html': str((out / 'card-1.html').resolve()), 'png': str(out / 'card-1.png'), 'width': 1000, 'height': 1000, 'scale': 3}]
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
