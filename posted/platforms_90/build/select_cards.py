#!/usr/bin/env python3
"""select_cards.py: choose the cards of the platforms figure (90 activities) by the rule written in inputs/card_rule.md, from the
frozen tables of version 2026-12-07c in the analysis repository. Writes into --out:
  cards_selected.tsv  one line per card drawn (activity, company group, grade, the passage row)
  not_drawn.tsv       every other activity under the platforms test, with the reason it is not drawn
Repackaged from the drawing lane's scripts/select_cards.py: the same rule and the same output bytes; only the paths changed (the
catalogue files are read from versions/2026-12-07c/, the kept-apart pairs from activities/pairs_kept_apart_or_merged.tsv, which has
the same sha256 as the table the lane read). Reads nothing outside the analysis repository.

Run (from anywhere):  python3 -I -B posted/platforms_90/build/select_cards.py [--analysis <analysis repository>] [--out <folder>]
--analysis defaults to the repository this file stands in (found by walking up from this file); --out defaults to a new folder
./platforms_90_selection (with -2, -3 ... added if it exists); nothing is ever overwritten.
"""
import argparse, collections, csv, hashlib, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PINS = {'versions/2026-12-07c/catalogue_activities.tsv': 'e1d9857b677701cc', 'versions/2026-12-07c/catalogue_rows.tsv': 'e0c249ea1603527b',
        'versions/2026-12-07c/cuts/platforms.tsv': '6394ff2b4898bda5', 'activities/pairs_kept_apart_or_merged.tsv': 'e93e0386d76a5de1'}
# the catalogue's matching rule for platforms.tsv (cuts/CUTS.md, platforms.tsv), names as in platforms.tsv
PLAT = [('Facebook, Instagram, WhatsApp (Meta)', r'(?i:\b(facebook|instagram|whatsapp)\b)|\b(Meta|FB)\b'), ('Google, YouTube', r'(?i:\b(google|youtube)\b)|\bAlphabet\b'),
        ('Twitter', r'(?i:\btwitter\b)'), ('TikTok', r'(?i:\btik ?tok\b)'), ('Telegram', r'(?i:\btelegram\b)'), ('Viber', r'(?i:\bviber\b)'), ('Microsoft', r'(?i:\bmicrosoft\b)')]
NONE = 'no company named in the quoted words'
GORDER = {'paid for': 0, 'done': 1, 'proposed': 2, 'discussed': 3}
STATUS = {'final': 0, 'unknown': 1, 'draft': 2}
GROUPS = [p[0] for p in PLAT] + [NONE]


def find_analysis(start):
    d = os.path.abspath(start)
    while True:
        if os.path.isfile(os.path.join(d, 'TESTS.md')) and os.path.isdir(os.path.join(d, 'versions', '2026-12-07c')):
            return d
        if os.path.dirname(d) == d:
            return None
        d = os.path.dirname(d)


def new_folder(base):
    p, n = base, 2
    while os.path.exists(p):
        p, n = f'{base}-{n}', n + 1
    return p


def tsv(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def named(text):
    return [n for n, rx in PLAT if re.search(rx, text)]


class Selection:
    """The selection, computed from the analysis repository A (a path)."""

    def __init__(self, A):
        for p, h in PINS.items():
            got = hashlib.sha256(open(os.path.join(A, p), 'rb').read()).hexdigest()[:16]
            if got != h:
                sys.exit(f'STOP: {p} has sha256 {got}, not the pinned {h}')
        V = os.path.join(A, 'versions', '2026-12-07c') + '/'
        self.acts = {a['activity_id']: a for a in tsv(V + 'catalogue_activities.tsv')}
        rows = tsv(V + 'catalogue_rows.tsv')
        self.t1rows = collections.defaultdict(list)
        for r in rows:
            if 'T1' in r['tests'].split():
                self.t1rows[r['activity_id']].append(r)
        self.keep = collections.defaultdict(set)
        for m in tsv(os.path.join(A, 'activities', 'pairs_kept_apart_or_merged.tsv')):
            if m['decision'] == 'keep':
                self.keep[m['id_1']].add(m['id_2']); self.keep[m['id_2']].add(m['id_1'])

    def act_named(self, aid):
        return named(' ' + ' '.join(' ' + r['quote'] for r in self.t1rows[aid])) or [NONE]

    def run(self):
        acts, t1rows, keep = self.acts, self.t1rows, self.keep
        t1 = [a for a in acts.values() if a['T1_grade']]
        plain = [a for a in t1 if a['T1_fit'] == 'plain']
        cand = [a for a in plain if a['T1_grade'] in ('paid for', 'done', 'proposed')]
        ndocs = lambda a: len({r['document'] for r in t1rows[a['activity_id']]})
        cand.sort(key=lambda a: (GORDER[a['T1_grade']], -ndocs(a), a['activity_id']))
        drawn, notdrawn = [], []
        for a in cand:
            clash = sorted(d['activity_id'] for d in drawn if d['activity_id'] in keep[a['activity_id']])
            if clash:
                notdrawn.append((a, 'kept apart from drawn ' + ' '.join(clash))); continue
            drawn.append(a)
        for a in plain:
            if a['T1_grade'] == 'discussed': notdrawn.append((a, 'graded discussed'))
        for a in t1:
            if a['T1_fit'] != 'plain': notdrawn.append((a, 'fit ' + a['T1_fit']))
        out = []
        for a in drawn:
            names = self.act_named(a['activity_id'])
            group = names[0]
            rs = t1rows[a['activity_id']]
            if group != NONE:
                rs = [r for r in rs if group in named(r['quote'])]
            same = [r for r in rs if r['grade'] == a['T1_grade']] or rs
            same.sort(key=lambda r: (STATUS.get(r['doc_status'], 3), r['row']))
            r = same[0]
            out.append([a['activity_id'], group, '; '.join(names), a['T1_grade'], a['T1_fit'], r['row'], r['document'], r['page'], r['doc_status'],
                        str(ndocs(a)), a['countries'], a['part_of'], a['umbrella_of'], a['label']])
        self.t1, self.plain, self.drawn, self.out, self.notdrawn = t1, plain, drawn, out, notdrawn
        return self

    def write(self, outdir):
        os.makedirs(outdir, exist_ok=True)
        for name in ('cards_selected.tsv', 'not_drawn.tsv'):
            if os.path.exists(os.path.join(outdir, name)):
                sys.exit(f'STOP: {outdir}/{name} exists; nothing is overwritten')
        with open(os.path.join(outdir, 'cards_selected.tsv'), 'w', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(['activity_id', 'group', 'companies_named', 'T1_grade', 'T1_fit', 'row', 'document', 'page', 'doc_status', 'documents_under_T1', 'countries', 'part_of', 'umbrella_of', 'label'])
            for o in sorted(self.out, key=lambda o: (GROUPS.index(o[1]), GORDER[o[3]] > 1, o[0])): w.writerow(o)
        with open(os.path.join(outdir, 'not_drawn.tsv'), 'w', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(['activity_id', 'T1_grade', 'T1_fit', 'companies_named', 'reason', 'label'])
            for a, why in sorted(self.notdrawn, key=lambda x: x[0]['activity_id']): w.writerow([a['activity_id'], a['T1_grade'], a['T1_fit'], '; '.join(self.act_named(a['activity_id'])), why, a['label']])

    def summary(self):
        c = collections.Counter((o[1], 'solid' if GORDER[o[3]] < 2 else 'proposed') for o in self.out)
        lines = [f'under the test {len(self.t1)} plain {len(self.plain)} drawn {len(self.drawn)} not drawn {len(self.notdrawn)}']
        for g in GROUPS:
            if c[(g, 'solid')] or c[(g, 'proposed')]: lines.append(f'  {g}: paid for or done {c[(g, "solid")]}, proposed {c[(g, "proposed")]}')
        return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--analysis', help='root of the analysis repository (default: found from this file)')
    ap.add_argument('--out', help='folder to write into (default: a new folder ./platforms_90_selection)')
    a = ap.parse_args()
    A = a.analysis or find_analysis(HERE)
    if not A:
        sys.exit('STOP: the analysis repository was not found above this file; give --analysis')
    out = a.out or new_folder(os.path.abspath('platforms_90_selection'))
    S = Selection(A).run()
    S.write(out)
    print(S.summary())
    print(f'written: {out}/cards_selected.tsv, {out}/not_drawn.tsv')


if __name__ == '__main__':
    main()
