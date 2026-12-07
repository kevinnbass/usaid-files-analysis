#!/usr/bin/env python3
"""Record `keep` (kept apart until the supervisor decides) for every pair of activities raised in the additions of 2026-12-07
that has no decision yet.

Run:  python3 -I scripts/keep_addition_pairs.py

Reads data/rows/merge_review.tsv (written by scripts/build_activities.py). For each pair whose raised_by names the additions
(waves c3 and c4: "of additions") and that data/rows/merge_decisions.tsv does not decide, appends one line to
merge_decisions.tsv: id_1, id_2, decision `keep`, why `not proven; additions of 2026-12-07` (docs/waves/INTEGRATION_BRIEF.md
step 4: doubtful pairs are kept apart until the supervisor decides). Lines already there are never changed; a rerun adds nothing
new. Prints the pairs added. Run scripts/build_activities.py again afterwards so merge_review.tsv shows the decisions.
"""
import csv, os

P = '.'
R = P + '/data/rows'
WHY = 'not proven; additions of 2026-12-07'


def main():
    dp = R + '/merge_decisions.tsv'
    with open(dp, newline='', encoding='utf-8') as f:
        rd = csv.DictReader(f, delimiter='\t')
        cols = rd.fieldnames
        decided = {frozenset((r['id_1'], r['id_2'])) for r in rd}
    raw = open(dp, encoding='utf-8', newline='').read()
    new = []
    for r in csv.DictReader(open(R + '/merge_review.tsv', newline='', encoding='utf-8'), delimiter='\t'):
        k = frozenset((r['id_1'], r['id_2']))
        if 'of additions' in r['raised_by'] and k not in decided and r['id_1'] != r['id_2']:
            decided.add(k)
            new.append({c: '' for c in cols} | dict(id_1=r['id_1'], id_2=r['id_2'], decision='keep', why=WHY))
    if new:
        with open(dp, 'a', newline='', encoding='utf-8') as f:
            if raw and not raw.endswith('\n'):
                f.write('\n')
            w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n')
            w.writerows(new)
    for x in new:
        print(f'keep {x["id_1"]} {x["id_2"]}')
    print(f'pairs recorded as keep {len(new)}')


if __name__ == '__main__':
    main()
