"""build_cards.py: draws the card on two e-mail threads of the USAID Files, set in the order of the days their pages print (June 17
and 21, 2021, to Facebook; July 18 and 19, 2022, to Google), one dated line per message, in the pages' own words, under a heading for
each thread, with a box in type on what the two requests are and what no page shows. From ../data/ and the data repository. The claim
machinery (what every drawn string rests on) is that of the earlier USAID packs: one row per dated line ("rows" of data/cards.json), a
date in a box at its left, whose words and who wrote to whom, the page's words, the file and page.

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
h1{font-family:'Noto Serif',Georgia,serif;font-weight:700;letter-spacing:-0.5px;line-height:1.12;margin-top:4px;font-size:29px}
.rl{margin-top:8px;display:flex;flex-direction:column;flex:1 1 auto;justify-content:space-between;gap:5px}
.er{display:grid;grid-template-columns:96px 1fr;gap:0 12px;background:#fff;border:1.5px solid #E1DCD0;border-radius:8px;overflow:hidden}
.ed{color:#fff;font-weight:700;line-height:1.12;padding:6px 6px 6px 10px;display:flex;align-items:center}
.er.company .ed{background:#2C5A8A}
.er.usaid .ed{background:#6B675F}
.er.red{border:3px solid #B3261E}
.er.red .ed{background:#B3261E}
.eb{padding:4px 12px 5px 0}
.wh{color:#4A4843;line-height:1.25}
.wh .nm{font-weight:700;color:#141413}
.qt{font-family:'Noto Serif',Georgia,serif;line-height:1.22;margin-top:2px;color:#141413}
.qt.big{font-weight:700;line-height:1.14;margin-top:3px}
.qt.redq{color:#B3261E}
.cw{color:#2E2D2A;line-height:1.3;margin-top:2px}
.cw.lab{font-weight:700;color:#2C5A8A}
.qs{color:#6B675F;margin-top:2px;line-height:1.25}
.key{font-size:12.5px;line-height:1.32;color:#4A4843;margin-top:6px}
.key .sw{display:inline-block;width:13px;height:13px;border-radius:2px;vertical-align:-2px;margin-right:4px}
.th{font-size:19px;letter-spacing:0.2px;font-weight:800;color:#141413;margin-top:6px;padding-left:2px}
.ag{margin-top:7px;background:#F1EEE6;border-left:5px solid #141413;padding:8px 14px;font-size:19px;line-height:1.3;font-weight:700;color:#141413}
.foot{margin-top:5px;padding-top:5px;border-top:1.5px solid #E1DCD0;font-size:12.5px;line-height:1.35;color:#77736A}
'''
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
DATE_NB = r'\b(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)[a-z]*\.? (?:\d{1,2}, )?\d{4}\b'
TYPE = {'quote': '.qt', 'big': '.qt.big', 'who': '.wh', 'cardwords': '.cw', 'source': '.qs', 'date': '.ed', 'headline': 'h1', 'kicker': '.k'}


def tsv(name):
    with open(PACK / 'data' / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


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
        self.card, self.n = 1, 0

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
                          basis='word for word from the page (DATA table pages); in no checked passage; ' + w['read_by'])

    def ck(self, kid, text):
        k = self.k[kid]
        return self.claim('K:' + kid, kind='card', value=text, document=k['document'], page=k['page'], where=k['what_the_page_says'],
                          basis="the card's own words: what the page says where no checked passage carries the line")

    def cn(self, pid):
        p = self.p[pid]
        out = [self.claim('N:' + pid, kind='name', value=p['name'], document=p['document'], page=p['page'], where=p['where'],
                          printed_as=p['name_as_printed'], basis=p['table_line'])]
        if p['role']:
            out.append(self.claim('R:' + pid, kind='role', value=p['role'], document=p['document'], page=p['role_page'], where=p['role_where'],
                                  printed_as=p['role_as_printed'], basis=p['table_line']))
        return out

    def cf(self, text):
        return self.claim('F:' + re.sub(r'\W+', '_', text)[:40].strip('_'), kind='fixed', value=text, basis='cards.json')

    def el(self, kind, text, claims, tag='span', cls='', whose=''):
        self.n += 1
        eid = f'c{self.card}.{kind}{self.n:02d}'
        claims = list(dict.fromkeys(claims))
        self.elements.append({'element': eid, 'card': self.card, 'kind': kind, 'text': text, 'claims': ' '.join(claims), 'waiting': '',
                              'whose_words': whose})
        t = html.escape(text)
        if kind in ('cardwords', 'kicker', 'headline', 'key', 'thread', 'against'):          # in the card's own lines a date never breaks across lines
            t = re.sub(DATE_NB, lambda m: m.group(0).replace(' ', '&nbsp;'), t)
        return f'<{tag}{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} data-el="{eid}">{t}</{tag}>'

    def kfull(self, parts):
        """the drawn words of one line of the card's own words: names (p2), names and roles (p), and the card's words"""
        out = []
        for x in parts:
            if x[0] == 'p2':
                out.append(self.p[x[1]]['name'])
            elif x[0] == 'p':
                out.append(self.p[x[1]]['name'] + ', ' + self.p[x[1]]['role'])
            else:
                out.append(x[1])
        return ''.join(out)

    def line(self, kid, parts, tag, cls, kind='cardwords'):
        """a line of the card's own words with names in it: each name (and role) its own element; the words between cite the line"""
        full = self.kfull(parts)
        h = []
        for x in parts:
            if x[0] in ('p', 'p2'):
                p = self.p[x[1]]
                cl = self.cn(x[1])
                h.append(self.el('name', p['name'] + (',' if x[0] == 'p' else ''), cl[:1], cls='nm'))
                if x[0] == 'p':
                    h.append(' ' + self.el('role', p['role'], cl[1:]))
            else:
                h.append(self.el(kind, x[1], [self.ck(kid, full)]))
        return f'<{tag} class="{cls}">' + ''.join(h) + f'</{tag}>'

    def item(self, it, big=(), red=None):
        if it[0] == 'q':          # a quotation alone on its line; in large type where the row lists it under "big"
            q = self.q[it[1]]
            cls = 'qt' + (' big' if it[1] in big else '') + (' redq' if red == it[1] else '')
            return self.el('quote', '"' + q['text'] + '"', [self.cq(it[1])], 'div', cls, whose=q['whose'])
        if it[0] == 'il':          # quotations of one line, run together in page order
            parts = []
            for x in it[1]:
                q = self.q[x[1]]
                parts.append(self.el('quote', '"' + q['text'] + '"', [self.cq(x[1])], whose=q['whose']))
            return '<div class="qt">' + ' '.join(parts) + '</div>'
        if it[0] == 'k':
            return self.line(it[1], it[2], 'div', 'cw' + (' lab' if it[1] in self.S.get('label_lines', []) else ''))
        raise ValueError(it)

    def source(self, srcs):
        t = ' · '.join(f'{self.titles[d]}, ' + (f'pp. {p}' if '-' in str(p) else f'p. {p}') for d, p in srcs)
        return self.el('source', t, [self.ct(d) for d, _ in srcs], 'div', 'qs')

    def timeline(self, s):
        out = ['<div class="mast">' + self.el('mast', s['mast'], [self.cf(s['mast'])]) + '</div>']
        out.append(self.el('kicker', s['kicker'][1], [self.ck(s['kicker'][0], s['kicker'][1])], 'div', 'k'))
        out.append(self.el('headline', s['headline'][1], [self.ck(s['headline'][0], s['headline'][1])], 'h1'))
        out.append('<div class="rl">')
        for r in s['rows']:
            if 'thread' in r:          # a heading for a thread, in the card's own words
                out.append(self.line(r['thread'][0], r['thread'][1], 'div', 'th', kind='thread'))
                continue
            cls = 'er ' + r['voice'] + (' red' if r.get('red') else '')
            out.append(f'<div class="{cls}"><div class="ed">' + self.el('date', self.d[r['did']]['drawn'], [self.cd(r['did'])]) + '</div><div class="eb">')
            out.append(self.line(r['who'][0], r['who'][1], 'div', 'wh'))
            for it in r['items']:
                out.append(self.item(it, r.get('big', []), r.get('red')))
            out.append(self.source(r['src']) + '</div></div>')
        out.append('</div>')
        if s.get('against'):          # what the two requests are, and what no page shows, in type
            out.append(self.el('against', s['against'][1], [self.ck(s['against'][0], s['against'][1])], 'div', 'ag'))
        for kl in s['key']:
            sw = f'<span class="sw" style="background:{kl[2]}"></span>' if len(kl) > 2 else ''
            out.append('<div class="key">' + sw + self.el('key', kl[1], [self.ck(kl[0], kl[1])]) + '</div>')
        out.append('<div class="foot">' + self.el('foot', s['foot'], [self.cf(s['foot'])]) + '</div>')
        return ''.join(out)

    def type_css(self, s):
        return ''.join(f'{TYPE[k]}{{font-size:{v}px}}' for k, v in s.get('type_px', {}).items()) + s.get('css', '')

    def run(self):
        s = self.S
        body = self.timeline(s)
        return [f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{self.type_css(s)}</style></head><body class="timeline">{body}</body></html>\n']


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
