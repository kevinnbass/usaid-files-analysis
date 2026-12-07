#!/usr/bin/env python3
"""For every activity under every test it carries: did the final check judge it a plain fit to the test, or a strained one?

Run:  python3 -I scripts/build_fit.py

Reads data/rows/activities.jsonl, the final-check lanes' verdicts on real items (data/rows/actcheck_results.tsv, written by
scripts/score_actcheck.py) and the supervisor's own entries (data/rows/activity_fit_supervisor.tsv: activity_id, test, fit, why;
used where a lane's verdict was not `stands` and the supervisor settled the pair, or to overrule a lane with a reason).
Writes data/rows/activity_fit.tsv (activity_id, test, fit, why, source) and prints counts per test.
Each pair is judged by two separate final-check lanes (waves f2/f3, then f3b/f4):
  plain     both readers found the test shown and a fair fit to its wording
  strained  both found the test shown only on a stretched reading, or the activity routine (their reasons are kept)
  split     one reader called the fit plain, the other strained
A lane's objection (a verdict other than `stands`) needs a line in data/rows/actcheck_dispositions.tsv; where every reader
objected, or the supervisor overrules, the fit comes from activity_fit_supervisor.tsv.
Stops (exit 1, after writing the table) while a pair has no judgment or a finding has no settlement: the figure and catalogue
do not build from an incomplete table.

Pairs that exist because of the rows added on 2026-12-07 (docs/waves/INTEGRATION_BRIEF.md step 6; old script:
build_fit.v1-20261207.py.txt): a pair all of whose member rows under that test carry it because of
the additions and that was not a pair of the first catalogue (data/rows/activity_fit.before-additions-20261207.tsv), takes its fit
from the readers who judged those rows, even where final-check lanes once judged it before its test was taken away:
  doubt waves (u1, u1b, u2 and their follow-up): data/rows/doubt_fit.tsv, per row and test `plain` when every reader who called
  it shown said plain, `strained` when all said strained, else `split` (scripts/score_doubt.py);
  third reading (r1, audited by r1a and r2): the `fit` of each test in data/rows/third_reading_accepted.jsonl (two auditors), with
  their reasons from third_reading_audit.tsv.
  The pair is `plain` when at least one member row under the test is plain, `strained` when every one is strained, else `split`.
  Its `source` starts with `added rows:` and names each row with its fit and where the fit comes from; `readers` counts the
  readers' judgments behind it. A row-and-test that is new since data/rows/rows_v2.before-additions-20261207.jsonl but has no
  such fit leaves the pair `not judged`.
"""
import collections, csv, json, os, sys

P = '.'
R = P + '/data/rows'


def tsv(path):
    return list(csv.DictReader(open(path, newline='', encoding='utf-8'), delimiter='\t')) if os.path.exists(path) else []


def added_fits():
    """(uid, test) -> (fit, readers, why, source) for the row-and-test pairs added on 2026-12-07; and the set of pairs that are new."""
    before = {}
    bp = R + '/rows_v2.before-additions-20261207.jsonl'
    if not os.path.exists(bp):
        return {}, set()
    for l in open(bp, encoding='utf-8'):
        r = json.loads(l); before[r['uid']] = set(r['tests'])
    now = [json.loads(l) for l in open(R + '/rows_v2.jsonl', encoding='utf-8')]
    new = {(r['uid'], t) for r in now for t in r['tests'] if t not in before.get(r['uid'], set())}
    fits = {}
    for r in tsv(R + '/doubt_fit.tsv'):
        if (r['uid'], r['test']) in new:
            fits[(r['uid'], r['test'])] = (r['fit'], int(r['readers'] or 0), r['why'], f'doubt {r["source"]}')
    why3 = collections.defaultdict(list)
    for r in tsv(R + '/third_reading_audit.tsv'):
        if not r['planted'] and r['verdict'] == 'shown' and r['fit'] == 'strained':
            why3[(r['uid'], r['test'])].append(r['reason'])
    tp = R + '/third_reading_accepted.jsonl'
    if os.path.exists(tp):
        for l in open(tp, encoding='utf-8'):
            x = json.loads(l)
            for t, f in (x.get('fit') or {}).items():
                if (x['uid'], t) in new:
                    fits[(x['uid'], t)] = (f, 2, ' | '.join(why3.get((x['uid'], t), [])), f'third reading {x.get("settled_by", "")}'.strip())
    return fits, new


def main():
    acts = [json.loads(l) for l in open(R + '/activities.jsonl', encoding='utf-8')]
    rows = {}
    for l in open(R + '/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l); rows[r['uid']] = r
    afit, anew = added_fits()
    # the pairs of the first catalogue: they keep their final readers' judgments. A pair not among them that rests only on added
    # rows takes the added rows' fit even where final-check lanes once judged it (c1_05-a024 T3: the final check took T3 from its
    # row, the doubt check gave it back on two rows)
    first = {(r['activity_id'], r['test']) for r in tsv(R + '/activity_fit.before-additions-20261207.tsv')}
    judgments = collections.defaultdict(list)     # every final-check lane's verdict on the pair as a real item
    for r in tsv(R + '/actcheck_results.tsv'):
        if not r['planted']:
            judgments[(r['activity_id'], r['test'])].append(r)
    disposed = {r['item'] for r in tsv(R + '/actcheck_dispositions.tsv')}
    sup = {(r['activity_id'], r['test']): r for r in tsv(R + '/activity_fit_supervisor.tsv')}
    out, open_ = [], []
    for x in acts:
        for t in sorted(x['tests']):
            k = (x['id'], t)
            js = judgments.get(k, [])
            stands = [j for j in js if j['verdict'] == 'stands']
            undisposed = [j for j in js if j['verdict'] != 'stands' and j['item'] not in disposed]
            row = dict(activity_id=x['id'], test=t, readers=len(js), why='', source=' '.join(f"{j['lane']}:{j['item']}" for j in js))
            mem_t = [u for u in x['members'] if t in rows[u]['tests']]
            if k not in first and mem_t and all((u, t) in anew for u in mem_t):
                fs = [afit.get((u, t)) for u in mem_t]
                if any(f is None or f[0] not in ('plain', 'strained', 'split') for f in fs):
                    row.update(fit='not judged', source='added rows without a recorded fit: ' + ' '.join(u for u, f in zip(mem_t, fs) if f is None))
                    open_.append(k)
                else:
                    fit = 'plain' if any(f[0] == 'plain' for f in fs) else 'strained' if all(f[0] == 'strained' for f in fs) else 'split'
                    row.update(fit=fit, readers=sum(f[1] for f in fs), why=' | '.join(f[2] for f in fs if f[0] != 'plain' and f[2]),
                               source='added rows: ' + '; '.join(f'{u} {f[0]} ({f[3]})' for u, f in zip(mem_t, fs)))
            elif not js:
                row.update(fit='not judged'); open_.append(k)
            elif undisposed:
                row.update(fit='unsettled', why='; '.join(f"{j['item']} {j['verdict']}: {j['why']}" for j in undisposed)); open_.append(k)
            elif k in sup:
                row.update(fit=sup[k]['fit'], why=sup[k]['why'], source='supervisor; ' + row['source'])
            elif len(js) < 2:
                row.update(fit='one reader only'); open_.append(k)
            elif not stands:
                row.update(fit='unsettled', why='every reader objected; the supervisor has to record the fit'); open_.append(k)
            else:
                fits = ['strained' if j['fair'] == 'strained' else 'plain' for j in stands]
                row.update(fit=fits[0] if len(set(fits)) == 1 else 'split',
                           why=' | '.join(j['why'] for j in stands if j['fair'] == 'strained'))
            out.append(row)
    with open(R + '/activity_fit.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['activity_id', 'test', 'fit', 'readers', 'why', 'source'], delimiter='\t')
        w.writeheader(); w.writerows(out)
    for t in ('T1', 'T2', 'T3', 'T4', 'T5', 'T6'):
        c = collections.Counter(o['fit'] for o in out if o['test'] == t)
        print(f'{t}: ' + ' · '.join(f'{k} {v}' for k, v in c.most_common()))
    plain = {o['activity_id'] for o in out if o['fit'] == 'plain'}
    allp = {o['activity_id'] for o in out}
    print(f'activities with a test {len(allp)}; with at least one plain fit {len(plain)}; pairs {len(out)}: ' +
          ' · '.join(f'{k} {v}' for k, v in collections.Counter(o['fit'] for o in out).most_common()))
    na = [o for o in out if o['source'].startswith('added rows:')]
    print(f'pairs whose fit comes from the readers of added rows {len(na)}: ' + ' · '.join(f'{k} {v}' for k, v in collections.Counter(o['fit'] for o in na).most_common()))
    if open_:
        sys.exit(f'{len(open_)} pairs are not settled yet (first: {open_[0]})')


if __name__ == '__main__':
    main()
