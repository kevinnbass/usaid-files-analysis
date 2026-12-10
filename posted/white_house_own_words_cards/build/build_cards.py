"""build_cards.py: draws the cards of the National Security Council staff's own words from ../data/ and the data repository.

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


def counts(rows):
    """The roster's counts, from data/rows.tsv: e-mails of the NSC staff (one per document and sent line), their writers, their runs of
    words (each run counted once, however many rows or files print it), the first and last date, the e-mails a posted card shows."""
    em = [r for r in rows if r['form'] == 'e-mail, NSC']
    mails = {(r['doc_id'], r['date_printed']) for r in em}
    posted = {(r['doc_id'], r['date_printed']) for r in em if r['posted_pack_same_page'] != 'none'}
    ds = sorted(day(r['date_printed']) for r in em)
    return {'n_emails': len(mails), 'n_writers': len({r['writer'] for r in em}), 'n_runs': len({r['run'] for r in em}),
            'first': drawn_day(ds[0]), 'last': drawn_day(ds[-1]), 'n_posted': len(posted)}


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

    WHOSE = {'nsc': 'nsc_staff_own_email', 'notes': 'notes_of_a_meeting', 'usaid': 'usaid', 'invite': 'invitation'}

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

    def person(self, pid, short=False):
        p = self.p[pid]
        wt = 'waiting: ' + p['waiting'] if p['waiting'] else ''
        cl = self.cn(pid)
        s = self.el('name', p['name'] + (',' if p['role'] and not short else ''), cl, cls='nm', waiting=wt)
        if p['role'] and not short:
            s += ' ' + self.el('role', p['role'], cl[1:], waiting=wt)
        return s

    def mast(self, N):
        return '<div class="mast">' + self.el('mast', self.S['mast'], [self.cf(self.S['mast'])]) + self.el('pagenum', f'{self.card} / {N}', [self.cc('cards', N, 'cards.json: the number of cards')]) + '</div>'

    def foot(self, extra=''):
        n = len(self.titles)
        return f'<div class="foot"{extra}>' + self.el('foot', self.S['foot'].format(n_files=n), [self.cc('n_files', n, 'DATA table documents'), self.cf(self.S['foot'])]) + '</div>'

    def source(self, doc, page, dids=()):
        t = f'{self.titles[doc]}, p. {page}'
        return self.el('source', t, [self.ct(doc)], 'div', 'qs')

    def roster(self, s, N):
        c = counts(self.rows)
        c['n_shown'] = len(s['rows'])
        c['n_other'] = c['n_emails'] - c['n_shown'] - c['n_posted']
        basis = {'n_emails': 'e-mails of the NSC staff in data/rows.tsv (form "e-mail, NSC"): one per document and sent line',
                 'n_writers': 'their writers (column writer)', 'n_runs': 'their runs of words (column run), each counted once',
                 'first': 'the earliest sent line', 'last': 'the latest sent line', 'n_shown': 'the rows of this card',
                 'n_posted': 'e-mails whose page a posted card draws (column posted_pack_same_page)', 'n_other': 'e-mails not shown and not posted before'}
        cc = {k: self.cc(k, v, basis[k]) for k, v in c.items()}
        out = [self.mast(N)]
        kt = s['kicker'].format(**c)
        out.append(self.el('kicker', kt, [cc[k] for k in re.findall(r'\{(\w+)\}', s['kicker'])], 'div', 'k'))
        out.append(self.el('headline', s['headline'], [self.cq(x) if not x.startswith('W:') else self.cw(x[2:]) for x in s['headline_claims']], 'h1'))
        out.append('<div class="rl">')
        for r in s['rows']:
            q = self.q[r['q']]
            doc, page = self.R[q['uid']]['doc_id'], self.R[q['uid']]['page']
            out.append('<div class="er">' + self.el('date', self.d[r['date']]['drawn'], [self.cd(r['date'])], 'div', 'ed') + '<div class="eb">')
            out.append('<div class="ew">' + self.person(r['who']) + '</div>')
            tags = ''.join(self.el('tag', t, [self.cq(r['q'])], cls='tg') for t in r['tags'])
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
                    to.append(self.el('to', text, [self.cw(next(x for _, x in r['to'] if x.startswith('W:'))[2:])] if any(x.startswith('W:') for _, x in r['to']) else [self.cf(text)]))
            sub = self.w[r['subject']]['text']
            sub = sub if sub.startswith('Subject:') else 'Subject: ' + sub
            meta = ''.join(to) + ' · ' + self.el('subject', sub, [self.cw(r['subject'])]) + ' · ' + self.el('source', f'{self.titles[doc]}, p. {page}', [self.ct(doc)])
            out.append(f'<div class="em">{meta}</div></div></div>')
        out.append('</div>')
        out.append('<div class="key">' + self.el('legend', s['legend'], [self.cf(s['legend'])]) + '</div>')
        ft = s['foot2'].format(**c)
        out.append('<div class="key">' + self.el('count_foot', ft, [cc[k] for k in re.findall(r'\{(\w+)\}', s['foot2'])] + [self.cf(s['foot2'])]) + '</div>')
        out.append(self.foot(' style="margin-top:6px;padding-top:6px"'))
        return ''.join(out)

    def scene(self, s, N):
        out = [self.mast(N), '<div class="mid">']
        kt, kc = self.fill(s['kicker'])
        out.append(self.el('kicker', kt, kc, 'div', 'k'))
        ht, hc = self.fill(s['headline'])
        out.append(self.el('headline', ht, hc, 'h1'))
        for b in s['boxes']:
            qc = [self.cq(x[1]) for x in b['items'] if x[0] == 'q']
            kc_ = [self.ck(x[1], ''.join(t for t, _ in x[2])) for x in b['items'] if x[0] == 'k']
            out.append(f'<div class="box {b["voice"]}">' + self.el('label', b['label'], (qc or kc_), 'div', 'sec'))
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
                elif it[0] == 'tags':
                    out.append('<div class="tl">' + ''.join(self.el('tag', t, [self.cq(it[1])], cls='tg') for t in it[2]) + '</div>')
                else:
                    kid = it[1]
                    full = ''.join(t for t, _ in it[2])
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
                        else:
                            parts.append(self.el('cardwords', t, [self.ck(kid, full)]))
                    out.append('<div class="cw">' + ''.join(parts) + '</div>')
            doc, page = b['src']
            out.append(self.source(doc, page) + '</div>')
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
            body = self.roster(s, N) if s['form'] == 'roster' else self.scene(s, N)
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
