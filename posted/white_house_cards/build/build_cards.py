"""build_cards.py: draws the White House and National Security Council cards from ../data/ and the data repository.

  python3 -I -B build_cards.py --data DATA --out OUT [--png] [--browser auto|chromium|chrome]

DATA is the data repository at release data-v1.2 (DATA/usaid_files.sqlite is opened read-only: tables documents and rows). OUT must
not exist yet. Writes OUT/card-N.html, OUT/elements.tsv (every string drawn, with the claims it rests on), OUT/claims.tsv, OUT/BUILD.txt and, with --png, OUT/card-N.png: each card a square of
1000 CSS pixels at scale 3, 3000 by 3000 pixels. A card whose content is taller than its square stops the run. The fonts are those of
power_style.py. Reads only its inputs; writes only into OUT.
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
.k{font-size:15.5px;letter-spacing:1.6px;text-transform:uppercase;font-weight:700;color:#9A3E20;margin-top:13px}
h1{font-family:'Noto Serif',Georgia,serif;font-weight:700;letter-spacing:-0.6px;line-height:1.15;margin-top:5px;font-size:38px}
.foot{margin-top:10px;padding-top:9px;border-top:1.5px solid #E1DCD0;font-size:13px;line-height:1.4;color:#77736A}
.sp{flex:1 1 auto}
.tag{display:inline-block;width:82px;text-align:center;font-size:11px;letter-spacing:0.5px;font-weight:700;text-transform:uppercase;padding:3px 0;border-radius:4px;line-height:1.25}
.tag.done{background:#C96442;color:#fff;border:1.5px solid #C96442}
.tag.proposed{background:#fff;color:#3B4A5E;border:1.5px dashed #3B4A5E}
.tag.discussed{background:#E4E0D5;color:#4A4843;border:1.5px solid #E4E0D5}
.lad{margin-top:11px;display:flex;flex-direction:column;flex:1 1 auto;justify-content:space-between;gap:5px}
.rung{display:grid;grid-template-columns:136px 1fr;gap:0 10px;border-radius:8px;background:#fff;border:1.5px solid #E1DCD0;overflow:hidden}
.rung > div:last-child{padding:6px 10px 5px 0}
.rn{font-size:18px;font-weight:700;line-height:1.14;padding:6px 6px 6px 11px;color:#fff;background:#141413;display:flex;align-items:center}
.pp{display:grid;grid-template-columns:82px 1fr;gap:0 10px;align-items:start}
.pp + .pp{margin-top:5px}
.ps{line-height:1.22;font-size:15px;font-weight:500;color:#141413}
.ps .q{font-family:'Noto Serif',Georgia,serif;font-size:16.2px;font-weight:700;color:#141413}
.ps .q.nb{font-weight:400}
.src{grid-column:2;font-size:12px;line-height:1.25;color:#6B675F;margin-top:1px}
.ps + .tag,.row2{margin-top:4px}
.box{background:#fff;border:1.5px solid #E1DCD0;border-radius:14px;padding:17px 22px 15px;margin-top:15px}
.sec{font-size:15px;letter-spacing:1.5px;text-transform:uppercase;font-weight:700;color:#9A3E20}
.wh{font-size:18.5px;line-height:1.36;font-weight:500;margin-top:5px}
.qb{border-left:7px solid #C96442;padding:1px 0 1px 16px;margin-top:13px}
.qn{font-size:16px;color:#4A4843;margin-bottom:3px}
.qt{font-family:'Noto Serif',Georgia,serif;line-height:1.36;font-size:26px}
.two .qt{font-size:22.5px;line-height:1.32}
.two .qb{margin-top:8px}
.two .box{padding:11px 20px 9px;margin-top:11px}
.two .gr{margin-top:10px;padding-top:8px}
.two.scene h1{font-size:41px;margin-top:5px}
.three .qt{font-size:19.4px;line-height:1.3}
.three .qb{margin-top:7px;padding-left:12px}
.three .box{padding:10px 20px 8px;margin-top:10px}
.three .gr{margin-top:8px;padding-top:6px}
.three .wh{margin-top:3px;line-height:1.3}
.three.scene .k{margin-top:8px}
.small.scene h1{font-size:38px}
.qs{font-size:14.5px;color:#6B675F;margin-top:4px;line-height:1.35}
.gr{display:flex;gap:12px;align-items:baseline;font-size:16.5px;line-height:1.4;color:#4A4843;margin-top:14px;padding-top:11px;border-top:1.5px solid #EEEBE2}
.gr b{white-space:nowrap;color:#141413}
.scene h1{font-size:47px;margin-top:8px}
.mid{flex:1 1 auto;display:flex;flex-direction:column;justify-content:center}
'''


def tsv(name):
    with open(PACK / 'data' / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


class Build:
    def __init__(self, data):
        self.S = json.loads((PACK / 'data' / 'cards.json').read_text(encoding='utf-8'))
        self.pas = {r['uid']: r for r in tsv('passages.tsv')}
        self.q = {r['qid']: r for r in tsv('quotes.tsv')}
        self.d = {r['did']: r for r in tsv('dates.tsv')}
        self.p = {r['pid']: r for r in tsv('people.tsv')}
        self.w = {r['wid']: r for r in tsv('page_words.tsv')}
        self.nq = None
        con = sqlite3.connect((Path(data) / 'usaid_files.sqlite').resolve().as_uri() + '?mode=ro', uri=True)
        self.titles = dict(con.execute('select id, title_on_usaid_gov from documents'))
        self.grades = dict(con.execute('select uid, grade from rows'))
        con.close()
        self.elements, self.claims = [], {}
        self.card, self.k = 0, 0

    # claims
    def claim(self, cid, **kw):
        if cid not in self.claims:
            b = dict.fromkeys(['id', 'kind', 'value', 'passage', 'document', 'page', 'where', 'printed_as', 'basis'], '')
            b.update({k: str(v) for k, v in kw.items()}, id=cid)
            self.claims[cid] = b
        return cid

    def cq(self, qid):
        q = self.q[qid]
        p = self.pas[q['uid']]
        page = p['quote2_page'] if q['part'] == 'quote2' else p['page']
        return self.claim('Q:' + qid, kind='quote', value=q['text'], passage=q['uid'], document=p['doc_id'], page=page, where=q['part'],
                          basis="word for word inside this row's quotation (DATA table rows) and on its page (DATA table pages)")

    def cd(self, did):
        d = self.d[did]
        return self.claim('D:' + did, kind='date', value=d['drawn'], document=d['document'], page=d['page'], printed_as=d['printed_on_the_page'], basis=d['basis'])

    def dated(self, did):
        return self.d[did]['words_before_it_in_a_source_line'] + self.d[did]['drawn']

    def ct(self, doc):
        return self.claim('T:' + doc, kind='title', value=self.titles[doc], document=doc, basis='documents.title_on_usaid_gov')

    def cg(self, uid):
        return self.claim('G:' + uid, kind='grade', value=self.S['grade_words'][self.grades[uid]], passage=uid, document=self.pas[uid]['doc_id'],
                          page=self.pas[uid]['page'], printed_as=self.grades[uid], basis='DATA table rows, column grade')

    def cn(self, pid):
        p = self.p[pid]
        self.claim('R:' + pid, kind='role', value=p['role'], document=p['document'], page=p['page'], where=p['where'], printed_as=p['role_as_printed'], basis='people.tsv')
        return [self.claim('N:' + pid, kind='name', value=p['name'], document=p['document'], page=p['page'], where=p['where'], printed_as=p['name_as_printed'],
                           basis='people.tsv'), 'R:' + pid]

    def cw(self, wid):
        w = self.w[wid]
        if w['drawn_as'] == 'quote':
            return self.claim('Q:' + wid, kind='quote', value=w['text'], document=w['document'], page=w['page'], where='page', basis='word for word from the page (DATA table pages)')
        return self.claim('W:' + wid, kind='page', value=w['text'], document=w['document'], page=w['page'], where=w['where'],
                          basis='word for word from the page (DATA table pages); in no row of the release')

    def any(self, c):
        k, v = c.split(':')
        return {'Q': self.cq, 'T': self.ct, 'W': self.cw, 'D': self.cd}[k](v)

    def cf(self, text):
        return self.claim('F:' + re.sub(r'\W+', '_', text)[:40], kind='fixed', value=text, basis='cards.json')

    # elements
    def el(self, kind, text, claims, tag='span', cls='', nb=False):
        self.k += 1
        eid = f'c{self.card}.{kind}{self.k:02d}'
        claims = list(dict.fromkeys(claims))
        self.elements.append({'element': eid, 'card': self.card, 'kind': kind, 'text': text, 'claims': ' '.join(claims)})
        t = html.escape(text)
        t = re.sub(r'(\S*\w-\w\S*)', r'<span style="white-space:nowrap">\1</span>', t)
        if nb:
            t = re.sub(r' (\S+) (\S+)$', r' \1&nbsp;\2', t)
        return f'<{tag}{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} data-el="{eid}">{t}</{tag}>'

    def fill(self, t, extra=()):
        cl = []

        def rep(m):
            k, v = m.groups()
            cl.append(self.cq(v) if k == 'q' else self.cw(v))
            return '"' + (self.q if k == 'q' else self.w)[v]['text'] + '"'
        return re.sub(r'\{([qw]):(\w+)\}', rep, t), cl

    def tagel(self, uids):
        g = {self.S['grade_words'][self.grades[u]] for u in uids}
        assert len(g) == 1
        w = g.pop()
        return self.el('mark', w, [self.cg(u) for u in uids], cls='tag ' + w)

    def mast(self, N):
        return '<div class="mast">' + self.el('mast', self.S['mast'], [self.cf(self.S['mast'])]) + self.el('pagenum', f'{self.card} / {N}',
               [self.claim('C:cards', kind='count', value=N, basis='cards.json: the number of cards')]) + '</div>'

    def foot(self):
        n = len(self.titles)
        return '<div class="foot">' + self.el('foot', self.S['foot'].format(n_files=n), [self.claim('C:n_files', kind='count', value=n, basis='DATA table documents'),
               self.cf(self.S['foot'])]) + '</div>'

    def roster(self, s, N):
        uids = [u for p in s['rows'] for x in p.get('passages') or p['other'] for u in (x.get('uids') or [x['uid']])]
        docs = {self.pas[u]['doc_id'] for u in uids}
        shown = {x['q'] for p in s['rows'] for x in p.get('passages', []) if x['q']}
        n = {'n_docs': len(docs), 'n_quotes': len(shown)}
        cc = [self.claim('C:n_docs', kind='count', value=n['n_docs'], basis='the papers this card shows'),
              self.claim('C:n_quotes', kind='count', value=n['n_quotes'], basis='the quotations this card draws in bold serif')]
        out = [self.mast(N), self.el('kicker', s['kicker'].format(**n), cc, 'div', 'k')]
        ht, hc = self.fill(s['headline'])
        out.append(self.el('headline', ht, hc + [self.cq(q) for q in s['headline_claims']], 'h1', '', True))
        out.append('<div class="lad">')
        for r in s['rows']:
            out.append('<div class="rung">' + self.el('body', r['body'], [self.any(c) for c in r['tie']], 'div', 'rn') + '<div>')
            for x in r.get('other', []):
                out.append('<div class="pp"><div>' + self.tagel([x['uid']]) + '</div><div class="ps">' + self.el('lead', x['lead'], [self.any(x['tie'])]) + ' <span class="src">'
                           + self.el('source', f"{self.titles[x['doc']]}, p. {x['page']} · {self.d[x['date']]['drawn']}", [self.ct(x['doc']), self.cd(x['date'])]) + '</span></div></div>')
            for p in [r] if 'passages' in r else []:
                dl = p.get('docs') or [p['doc']]
                pl = p.get('pages') or [p['page']]
                out.append('<div class="pp">')
                for i, x in enumerate(p['passages']):
                    us = x.get('uids') or [x['uid']]
                    out.append(f'<div{" class=row2" if i else ""}>' + self.tagel(us) + '</div>')
                    ps = ''
                    if x['lead']:
                        lt, lc = self.fill(x['lead'])
                        base = [self.cq(q) for q in (x.get('qs') or ([x['q']] if x['q'] else []))] or [self.any(c) for c in r['tie']]
                        ps += self.el('lead', lt, lc + base) + ' '
                    if x['q']:
                        ps += self.el('quote', '"' + self.q[x['q']]['text'] + '"', [self.cq(q) for q in (x.get('qs') or [x['q']])], cls='q')
                    out.append(f'<div class="ps{" row2" if i else ""}">{ps}</div>')
                # the source line
                if len(dl) > 1:
                    t = '; '.join(f'{self.titles[d]}, p. {g}' for d, g in zip(dl, pl))
                else:
                    t = f'{self.titles[dl[0]]}, ' + ('p. ' + str(pl[0]) if len(pl) == 1 else 'pp. ' + ', '.join(map(str, pl)))
                dd = p.get('dates') or ([p['date']] if p.get('date') else [])
                t += ' · ' + self.dated(dd[0]) if dd else ''
                src = self.el('source', t, [self.ct(d) for d in dl] + [self.cd(x) for x in dd])
                if p.get('name'):
                    pp = self.p[p['name']]
                    src += ' ' + self.el('name', f"· {pp['name']}, {pp['role']}", self.cn(p['name']))
                out.append(f'<div class="src">{src}</div></div>')
            out.append('</div></div>')
        out.append('</div>')
        out.append('<div class="foot" style="border-top:0;padding-top:0;margin-top:7px">' + self.el('key', self.S['legend'], [self.cf(self.S['legend'])]) + '</div>')
        out.append(self.foot().replace('class="foot"', 'class="foot" style="margin-top:5px;padding-top:6px"'))
        return ''.join(out)

    def scene(self, s, N):
        out = [self.mast(N)]
        out.append('<div class="mid">')
        out.append(self.el('kicker', s['kicker'], [self.cd(s['kdate']) if s.get('kdate') else self.any(s['kclaim'])] + [self.cd(self.q[q]['date']) for b in s['blocks'] for q in b['quotes'] if self.q[q]['date']], 'div', 'k'))
        ht, hc = self.fill(s['headline'])
        out.append(self.el('headline', ht, hc + [self.cq(q) for b in s['blocks'] for q in b['quotes']], 'h1', '', True))
        for b in s['blocks']:
            qc = [self.cq(q) for q in b['quotes']]
            out.append('<div class="box">' + self.el('label', b['label'], qc, 'div', 'sec') + '<div class="wh">')
            for t, kind in b['who']:
                if kind == 'p':
                    pp = self.p[t]
                    out.append(self.el('name', f"{pp['name']}, {pp['role']}", self.cn(t)))
                else:
                    wt, wc = self.fill(t)
                    out.append(self.el('who', wt, wc + qc))
            out.append('</div>')
            for k, (q, n) in enumerate(zip(b['quotes'], b['notes'])):
                qq = self.q[q]
                pa = self.pas[qq['uid']]
                page = pa['quote2_page'] if qq['part'] == 'quote2' else pa['page']
                out.append('<div class="qb">')
                if n:
                    nt, nc = self.fill(n)
                    out.append(self.el('note', nt, nc + [self.cq(q)], 'div', 'qn'))
                out.append(self.el('quote', '"' + qq['text'] + '"', [self.cq(q)], 'div', 'qt'))
                def place(z):
                    y = self.q[z]
                    v = self.pas[y['uid']]
                    return v['doc_id'], v['quote2_page'] if y['part'] == 'quote2' else v['page'], y['date']
                same = k + 1 < len(b['quotes']) and place(b['quotes'][k + 1]) == place(q)
                out.append('</div>' if same else self.el('source', f"{self.titles[pa['doc_id']]}, p. {page}" + (f" · {self.dated(qq['date'])}" if qq['date'] else ''),
                                   [self.ct(pa['doc_id'])] + ([self.cd(qq['date'])] if qq['date'] else []), 'div', 'qs') + '</div>')
            us = b['grade'] or list(dict.fromkeys(self.q[q]['uid'] for q in b['quotes']))
            w = {self.S['grade_words'][self.grades[u]] for u in us}
            assert len(w) == 1
            w = w.pop()
            out.append('<div class="gr"><b>' + self.el('grade', f'In the record: {w}.', [self.cg(u) for u in us]) + '</b>')
            if b.get('limit'):
                lt, lc = self.fill(b['limit'])
                out.append(self.el('limit', lt, lc + [self.any(c) for c in b.get('limit_claims', [])] + qc))
            out.append('</div></div>')
        out.append('</div>')
        out.append(self.foot())
        return ''.join(out)

    def run(self):
        N = len(self.S['cards'])
        pages = []
        for s in self.S['cards']:
            self.card, self.k = s['card'], 0
            body = self.roster(s, N) if s['form'] == 'roster' else self.scene(s, N)
            pages.append(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{s["form"]}{["", "", " two", " two three"][len(s.get("blocks", []))]}{" small" if s.get("small_headline") else ""}">{body}</body></html>\n')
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
    for name, cols, rows in (('elements.tsv', ['element', 'card', 'kind', 'text', 'claims'], b.elements),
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
