"""build_cards.py: draws the card on a USAID notes file on content moderation (the file usaid.gov posted as "Injunction and Content
Moderation Talking points for the committee folks", 19 pages): pieces of the notes, one row each, in the pages' own words. Each row
says at its left what kind of paper the piece is, then whose words they are where the page prints it, the words, and the file and
pages. From ../data/ and the data repository. The claim machinery (what every drawn string rests on) is that of the earlier USAID packs.

  python3 -I -B build_cards.py --data DATA --out OUT [--png] [--browser auto|chromium|chrome]

DATA is the data repository (DATA/usaid_files.sqlite is opened read-only: table documents, for the posted titles). OUT must not exist
yet. Writes OUT/card-1.html, OUT/elements.tsv (every string drawn, with the claims it rests on), OUT/claims.tsv, OUT/BUILD.txt and,
with --png, OUT/card-1.png: a square of 1000 CSS pixels at scale 3, 3000 by 3000 pixels. A card whose content is taller than its
square stops the run. The fonts are those of power_style.py. Reads only its inputs; writes only into OUT.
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
body{padding:22px 30px 16px;display:flex;flex-direction:column}
.mast{font-size:13px;letter-spacing:2.2px;font-weight:700;color:#77736A;text-transform:uppercase;padding-bottom:8px;border-bottom:1.5px solid #E1DCD0}
.k{font-size:14px;letter-spacing:1.1px;text-transform:uppercase;font-weight:700;color:#4A4843;margin-top:9px;line-height:1.3}
h1{font-family:'Noto Serif',Georgia,serif;font-weight:700;letter-spacing:-0.5px;line-height:1.12;margin-top:4px;font-size:31px}
.rl{margin-top:10px;display:flex;flex-direction:column;flex:1 1 auto;justify-content:space-between;gap:7px}
.er{display:grid;grid-template-columns:150px 1fr;gap:0 14px;background:#fff;border:1.5px solid #E1DCD0;border-radius:8px;overflow:hidden}
.ed{color:#fff;font-weight:700;line-height:1.18;padding:8px 8px 8px 12px;display:flex;align-items:center}
.er.list .ed{background:#141413}
.er.pres .ed{background:#4A4843}
.er.notes .ed{background:#6B675F}
.er.limit .ed{background:#2C5A8A}
.eb{padding:6px 14px 7px 0}
.wh{color:#4A4843;line-height:1.25}
.wh .nm{font-weight:700;color:#141413}
.qt{font-family:'Noto Serif',Georgia,serif;line-height:1.22;margin-top:3px;color:#141413}
.qt.big{font-weight:700;line-height:1.14;margin-top:4px}
.qt.small{color:#2E2D2A}
.qt.redq{color:#B3261E}
.qs{color:#6B675F;margin-top:3px;line-height:1.25}
.key{font-size:13px;line-height:1.32;color:#2E2D2A;font-weight:600;margin-top:7px}
.foot{margin-top:5px;padding-top:5px;border-top:1.5px solid #E1DCD0;font-size:12.5px;line-height:1.35;color:#77736A}
'''
TYPE = {'quote': '.qt', 'big': '.qt.big', 'small': '.qt.small', 'who': '.wh', 'cardwords': '.cw', 'source': '.qs', 'box': '.ed',
        'headline': 'h1', 'kicker': '.k'}


def tsv(name):
    with open(PACK / 'data' / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


class Build:
    def __init__(self, data):
        self.S = json.loads((PACK / 'data' / 'cards.json').read_text(encoding='utf-8'))
        self.R = {r['uid']: r for r in tsv('rows.tsv')}
        self.L = {r['lid']: r for r in tsv('lines.tsv')}
        self.q = {r['qid']: r for r in tsv('quotes.tsv')}
        self.p = {r['pid']: r for r in tsv('people.tsv')}
        self.w = {r['wid']: r for r in tsv('page_words.tsv')}
        self.k = {r['kid']: r for r in tsv('card_words.tsv')}
        con = sqlite3.connect((Path(data) / 'usaid_files.sqlite').resolve().as_uri() + '?mode=ro', uri=True)
        self.titles = dict(con.execute('select id, title_on_usaid_gov from documents'))
        con.close()
        self.elements, self.claims = [], {}
        self.card, self.n = 1, 0

    def claim(self, cid, **kw):
        if cid not in self.claims:
            b = dict.fromkeys(['id', 'kind', 'value', 'passage', 'document', 'page', 'where', 'printed_as', 'basis'], '')
            b.update({k: str(v) for k, v in kw.items()}, id=cid)
            self.claims[cid] = b
        return cid

    def cq(self, qid):
        q = self.q[qid]
        if q['kind'] == 'row':
            r = self.R[q['source']]
            return self.claim('Q:' + qid, kind='quote', value=q['text'], passage=q['source'], document=r['doc_id'], page=r['page'], where=r['where_words_stand'],
                              basis="word for word inside this checked passage's quotation (data/rows.tsv) and on its page (DATA table pages)")
        ln = self.L[q['source']]
        return self.claim('Q:' + qid, kind='quote', value=q['text'], document=q['document'], page=q['page'], where='text layer',
                          basis=f"word for word from the page (DATA table pages); in no checked passage; the line {q['source']} of data/lines.tsv ({ln['stands_in']})")

    def ct(self, doc):
        return self.claim('T:' + doc, kind='title', value=self.titles[doc], document=doc, basis='documents.title_on_usaid_gov')

    def cw(self, wid):
        w = self.w[wid]
        return self.claim('W:' + wid, kind='page', value=w['text'], document=w['document'], page=w['page'], where=w['where'],
                          basis='word for word from the page (DATA table pages); in no checked passage')

    def ck(self, kid, text):
        k = self.k[kid]
        return self.claim('K:' + kid, kind='card', value=text, document=k['document'], page=k['page'], where=k['what_the_page_says'],
                          basis="the card's own words: what the page says where no line drawn carries it")

    def cn(self, pid):
        p = self.p[pid]
        return [self.claim('N:' + pid, kind='name', value=p['name'], document=p['document'], page=p['page'], where=p['where'], printed_as=p['name_as_printed'],
                           basis='the name as the page prints it'),
                self.claim('R:' + pid, kind='role', value=p['role'], document=p['document'], page=p['role_page'], where=p['role_where'],
                           printed_as=p['role_as_printed'], basis='the title as the page prints it')]

    def cf(self, text):
        return self.claim('F:' + re.sub(r'\W+', '_', text)[:40].strip('_'), kind='fixed', value=text, basis='cards.json')

    def el(self, kind, text, claims, tag='span', cls='', whose=''):
        self.n += 1
        eid = f'c{self.card}.{kind}{self.n:02d}'
        claims = list(dict.fromkeys(claims))
        self.elements.append({'element': eid, 'card': self.card, 'kind': kind, 'text': text, 'claims': ' '.join(claims), 'waiting': '',
                              'whose_words': whose})
        return f'<{tag}{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} data-el="{eid}">{html.escape(text)}</{tag}>'

    def kfull(self, parts):
        out = []
        for x in parts:
            out.append(self.p[x[1]]['name'] + ', ' + self.p[x[1]]['role'] if x[0] == 'p' else x[1])
        return ''.join(out)

    def line(self, kid, parts, tag, cls, extra=()):
        """a line of the card's own words with names in it: each name and role its own element; the words between cite the line"""
        full = self.kfull(parts)
        h = []
        for x in parts:
            if x[0] == 'p':
                p = self.p[x[1]]
                cl = self.cn(x[1])
                h.append(self.el('name', p['name'] + ',', cl[:1], cls='nm'))
                h.append(' ' + self.el('role', p['role'], cl[1:]))
            else:
                h.append(self.el('cardwords', x[1], [self.ck(kid, full)] + [self.cw(w) for w in extra]))
        return f'<{tag} class="{cls}">' + ''.join(h) + f'</{tag}>'

    def item(self, it):
        red = self.S.get('red')
        if it[0] == 'q':
            q = self.q[it[1]]
            size = it[2] if len(it) > 2 else ''
            cls = 'qt' + (' ' + size if size else '') + (' redq' if red == it[1] else '')
            return self.el('quote', '"' + q['text'] + '"', [self.cq(it[1])], 'div', cls, whose=q['whose'])
        if it[0] == 'il':          # quotations of one line, run together in page order
            parts = [self.el('quote', '"' + self.q[x]['text'] + '"', [self.cq(x)], whose=self.q[x]['whose'], cls='redq' if red == x else '') for x in it[1]]
            size = it[2] if len(it) > 2 else ''
            return f'<div class="qt{" " + size if size else ""}">' + ' '.join(parts) + '</div>'
        raise ValueError(it)

    def source(self, srcs):
        t = ' · '.join(f'{self.titles[d]}, ' + (f'pp. {p}' if '-' in str(p) else f'p. {p}') for d, p in srcs)
        return self.el('source', t, [self.ct(d) for d, _ in srcs], 'div', 'qs')

    def body(self, s):
        out = ['<div class="mast">' + self.el('mast', s['mast'], [self.cf(s['mast'])]) + '</div>']
        out.append(self.el('kicker', s['kicker'][1], [self.ck(s['kicker'][0], s['kicker'][1])], 'div', 'k'))
        hq = [self.cq(x) for x in s['headline'][2]]
        out.append(self.el('headline', s['headline'][1], [self.ck(s['headline'][0], s['headline'][1])] + hq, 'h1'))
        out.append('<div class="rl">')
        for r in s['rows']:
            b = r['box']
            out.append(f'<div class="er {r["tone"]}"><div class="ed">' + self.el('box', b[1], [self.ck(b[0], b[1])] + [self.cw(w) for w in b[2]]) + '</div><div class="eb">')
            who = r['who']
            out.append(self.line(who[0], who[1], 'div', 'wh', who[2] if len(who) > 2 else ()))
            for it in r['items']:
                out.append(self.item(it))
            out.append(self.source(r['src']) + '</div></div>')
        out.append('</div>')
        for kl in s['key']:
            out.append('<div class="key">' + self.el('key', kl[1], [self.ck(kl[0], kl[1])]) + '</div>')
        out.append('<div class="foot">' + self.el('foot', s['foot'], [self.cf(s['foot'])]) + '</div>')
        return ''.join(out)

    def type_css(self, s):
        return ''.join(f'{TYPE[k]}{{font-size:{v}px}}' for k, v in s.get('type_px', {}).items())

    def run(self):
        s = self.S
        body = self.body(s)
        return [f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{self.type_css(s)}</style></head><body>{body}</body></html>\n']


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
