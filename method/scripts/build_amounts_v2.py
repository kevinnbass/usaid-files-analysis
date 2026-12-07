#!/usr/bin/env python3
"""amounts.v2.tsv of a frozen version: the amounts table with the scope of each amount relative to its CATALOGUE ACTIVITY.

Run:  python3 -I scripts/build_amounts_v2.py --dir out/versions/2026-12-07c

Why: the column `scope` of cuts/amounts.tsv was judged by readers who saw one passage, so it is relative to what that passage
records; the table prints it beside a catalogue activity, which is often the whole program. Two independent readers judged every
row again relative to the catalogue activity (data/rows/fieldcheck_amount_scope_reader_a.tsv, _b.tsv; brief
docs/waves/AMOUNT_SCOPE_BRIEF.md); where they differ the supervisor decided (data/rows/fieldcheck_amount_scope_supervisor.tsv).
Writes <dir>/cuts/amounts.v2.tsv and <dir>/cuts/ERRATA.md; amounts.tsv is left as built. Refuses to overwrite. Reads only.
"""
import argparse, collections, csv, hashlib, os, re, sys
P = '.'
def tsv(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--dir', required=True); a = ap.parse_args()
    C = f'{P}/{a.dir}/cuts'; ver = os.path.basename(a.dir.rstrip('/'))
    out, err = C + '/amounts.v2.tsv', C + '/ERRATA.md'
    for p in (out, err):
        if os.path.exists(p): sys.exit(p + ' exists: not overwritten')
    T = tsv(C + '/amounts.tsv'); key = lambda r: (r['activity_id'], r['row'], r['amount_as_printed'])
    A = {key(r): r for r in tsv(P + '/data/rows/fieldcheck_amount_scope_reader_a.tsv')}
    B = {key(r): r for r in tsv(P + '/data/rows/fieldcheck_amount_scope_reader_b.tsv')}
    S = {key(r): r for r in tsv(P + '/data/rows/fieldcheck_amount_scope_supervisor.tsv')}
    if len(A) != len(T) or len(B) != len(T) or set(A) != {key(t) for t in T} or set(B) != set(A):
        sys.exit('the readers\' tables do not cover exactly the rows of amounts.tsv')
    cols = list(T[0].keys())
    F = {r['uid']: r for r in tsv(P + '/data/rows/fieldcheck_amounts.tsv')}      # the field check: where the for-words stand
    new = ['page_of_the_for_words', 'scope_for_the_catalogue_activity', 'scope_decided_by', 'scope_evidence', 'scope_evidence_document', 'scope_evidence_page', 'scope_note']
    FIX = tsv(P + '/data/rows/fieldcheck_amount_scope_note_corrections.tsv'); fixed = []
    KEEP = {frozenset((m['id_1'], m['id_2'])) for m in tsv(f'{P}/data/rows/merge_decisions.version-{ver}.tsv') if m['decision'] == 'keep'}
    def other(note, me):
        ids = [i for i in re.findall(r'c\d_\d\d-a\d{3}', note) if i != me]
        return ids[0] if ids else ''
    lines = []; how = collections.Counter(); cnt = collections.Counter(); moved = collections.Counter()
    for t in T:
        k = key(t); ra, rb = A[k], B[k]
        if ra['scope_for_the_activity'] == rb['scope_for_the_activity']:
            dec, by, note = ra['scope_for_the_activity'], 'both readers', ra['reason']
        elif k in S:
            dec, by, note = S[k]['decided'], 'the supervisor (the readers differed)', S[k]['reason']
        else:
            sys.exit(f'readers differ and no decision: {k}')
        if dec not in ('own total', 'own, one of several figures', 'part', 'larger', 'rate', 'not a cost of USAID\'s', 'unclear'):
            sys.exit(f'unknown scope {dec!r}')
        src = ra if ra['scope_for_the_activity'] == dec else rb
        how[by] += 1; cnt[dec] += 1; moved[(t['scope'], dec)] += 1
        for fx in FIX:      # a reader's note that states a relation the catalogue does not record
            if fx['find'] in note and frozenset((t['activity_id'], other(note, t['activity_id']))) not in KEEP:
                note = note.replace(fx['find'], fx['replace']); fixed.append(t['row'])
        lines.append([t[c] for c in cols] + [F[t['row']]['for_page'] or t['page'], dec, by, ' '.join(src['evidence'].split()), src['evidence_document'], src['evidence_page'], ' '.join(note.split())])
    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(cols + new); w.writerows(lines)
    order = ['own total', 'own, one of several figures', 'part', 'larger', 'rate', 'not a cost of USAID\'s', 'unclear']
    tab = ''.join(f'| {o} | {n} | {d} |\n' for (o, d), n in sorted(moved.items(), key=lambda x: (x[0][0], -x[1])))
    with open(err, 'w', encoding='utf-8') as f:
        f.write(f'''# Erratum to amounts.tsv of version {ver} (written 2026-12-07)

The column `scope` of `amounts.tsv` says whether a printed amount is the cost of "this activity", of a "part" of it, or the budget of a
"larger program or award". It was judged by two readers who saw one passage at a time, so it is relative to what that PASSAGE records.
The table prints it beside a catalogue activity, which is often the whole program: there a program's own budget can carry "larger
program or award" (for example the Media Program in Ukraine's $75 million) and a sub-budget can carry "this activity". Found when a
figure was being drawn from the table.

`amounts.tsv` is left as built. `amounts.v2.tsv` has the same {len(T)} lines and columns, plus `scope_for_the_catalogue_activity`: the scope
relative to the catalogue activity named on the line, judged again for every line by two more independent readers from all rows of the
activity and the pages ({how['both readers']} lines the same from both; {how['the supervisor (the readers differed)']} decided by the supervisor), with the words of the page that decide it
(`scope_evidence`, its document and page) and a note. Values: `own total` (the budget, award or cost of the activity as a whole),
`own, one of several figures` (of the whole activity but not its total: one funding source, one year's allocation, a figure to date),
`part`, `larger` (the budget of something the activity sits in), `rate` (a recurring cost: per year, per month, per country), `unclear`.

Counts in `amounts.v2.tsv`: {"; ".join(f"{o} {cnt[o]}" for o in order if cnt[o])}.

| `scope` in amounts.tsv (relative to the passage) | lines | `scope_for_the_catalogue_activity` |
|---|---|---|
{tab}
`amounts.v2.tsv` also has `page_of_the_for_words`: `page` is the page of the row's main quotation, and on {sum(1 for t in T if (F[t['row']]['for_page'] or t['page']) != t['page'])} lines the amount and
the words saying what it is for stand on another page of the same document (the row's second quotation); the new column gives that page.

Still a list, not a total: the same money can stand under two activities (a program and its part; a pair kept apart), and some activities
print two different totals; the notes say where. No sum and no ranking is given.
''')
    h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
    print(f'{out}: {len(lines)} lines; decided by both readers {how["both readers"]}, by the supervisor {how["the supervisor (the readers differed)"]}')
    print(f'notes corrected for a pair the catalogue does not record: {len(fixed)} ({" ".join(fixed)})')
    print('scope for the catalogue activity: ' + ' · '.join(f'{o} {cnt[o]}' for o in order if cnt[o]))
    print('changed in kind from the passage scope: ' + ' · '.join(f'{o} -> {d} {n}' for (o, d), n in sorted(moved.items()) if not (o == 'this activity' and d == 'own total') and not (o == 'part' and d == 'part') and not (o == 'larger program or award' and d == 'larger') and not (o == d)))
    print(f'sha256: amounts.v2.tsv {h(out)}; ERRATA.md {h(err)}; amounts.tsv {h(C + "/amounts.tsv")} (unchanged)')
if __name__ == '__main__':
    main()
