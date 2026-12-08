#!/usr/bin/env python3
"""Every objection of the checks after the rows has a written disposition (README check of 2026-12-08, ruling 4). Reads only.

Run:  python3 -I scripts/check_objection_dispositions.py [--rows-dir data/rows]

Counts, from the check tables and their disposition tables (planted items left out everywhere):
  final check   every result of actcheck_results.tsv whose verdict is not `stands` has a line in actcheck_dispositions.tsv (item);
  label check   every result of labelcheck_results.tsv whose verdict is not `faithful` has a line in labelcheck_dispositions.tsv (item);
  doubt check   every row on which a reader called the grade wrong (grade_right `no`, or verdict `grade_wrong` on a grade item) has a
                grade line in doubt_dispositions.tsv (uid, disposition `grade ...`), and every row-and-test pair that any reader
                called `shown` has a line `added` or `not added` (uid, test);
  figure check  every lane of figcheck_findings.tsv with a finding not planted has at least one line in figcheck_dispositions.tsv
                (one line may answer several findings of one lane, so these are not keyed one to one).
Prints one line per check and a last line `objections: every one has a disposition` or `objections: N WITHOUT a disposition`;
exit 0 only when none is missing. Also used by scripts/build_release.py (counts(), loaded by path), which refuses to build the
analysis part when one is missing. Control: --drop-one removes one disposition line in memory; the check must then fail.
"""
import argparse, collections, csv, sys

P = '.'


def tsv(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def counts(R, drop_one=False):
    """{check: (objections, with a line, missing list)}."""
    out = {}
    ac = [r for r in tsv(R + '/actcheck_results.tsv') if not r['planted'] and r['verdict'] != 'stands']
    acd = [r['item'] for r in tsv(R + '/actcheck_dispositions.tsv')]
    if drop_one:
        acd = acd[1:]
    acd = set(acd)
    out['final check'] = (len(ac), sum(1 for r in ac if r['item'] in acd), sorted(r['item'] for r in ac if r['item'] not in acd))
    lc = [r for r in tsv(R + '/labelcheck_results.tsv') if not r['planted'] and r['verdict'] != 'faithful']
    lcd = {r['item'] for r in tsv(R + '/labelcheck_dispositions.tsv')}
    out['label check'] = (len(lc), sum(1 for r in lc if r['item'] in lcd), sorted(r['item'] for r in lc if r['item'] not in lcd))
    res = [r for r in tsv(R + '/doubt_results.tsv') if not r['planted']]
    dd = tsv(R + '/doubt_dispositions.tsv')
    gobj = sorted({r['uid'] for r in res if r['grade_right'] == 'no' or r['verdict'] == 'grade_wrong'})
    gl = {d['uid'] for d in dd if d['disposition'].startswith('grade')}
    out['doubt check, grades'] = (len(gobj), sum(1 for u in gobj if u in gl), [u for u in gobj if u not in gl])
    shown = sorted({(r['uid'], r['test']) for r in res if r['verdict'] == 'shown' and r['test'] != 'grade'})
    tl = {(d['uid'], d['test']) for d in dd if d['disposition'] in ('added', 'not added')}
    out['doubt check, tests called shown'] = (len(shown), sum(1 for k in shown if k in tl), [f'{u} {t}' for u, t in shown if (u, t) not in tl])
    ff = [r for r in tsv(R + '/figcheck_findings.tsv') if r['planted'] != 'yes']
    lanes = collections.Counter(r['lane'] for r in ff)
    fdl = collections.Counter(r['lane'] for r in tsv(R + '/figcheck_dispositions.tsv'))
    out['figure check, lanes with findings'] = (len(lanes), sum(1 for l in lanes if fdl[l]), sorted(l for l in lanes if not fdl[l]))
    out['figure check, findings / lines'] = (len(ff), sum(fdl.values()), [])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rows-dir', default=P + '/data/rows'); ap.add_argument('--drop-one', action='store_true')
    a = ap.parse_args()
    c = counts(a.rows_dir, a.drop_one)
    miss = 0
    for k, (n, w, m) in c.items():
        if k == 'figure check, findings / lines':
            print(f'{k}: {n} findings not planted, answered in {w} disposition lines (a line may answer several findings of one lane)')
            continue
        print(f'{k}: {n}; with a disposition line {w}; without {len(m)}' + (f' (first: {", ".join(map(str, m[:5]))})' if m else ''))
        miss += len(m)
    print('objections: every one has a disposition' if not miss else f'objections: {miss} WITHOUT a disposition')
    sys.exit(0 if not miss else 1)


if __name__ == '__main__':
    main()
