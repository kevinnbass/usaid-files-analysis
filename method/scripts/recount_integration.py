#!/usr/bin/env python3
"""Second count of the integration of 2026-12-07, from the tables and the lanes' own hand-ins, sharing no code with the builders.

Run:  python3 -I scripts/recount_integration.py

Reads only: data/rows/rows_v2.jsonl and rows_v2.before-additions-20261207.jsonl; activities.jsonl, activity_fit.tsv and their
before-additions copies; the keys of the planted items (data/keys/c3_items_*, c4_plants.jsonl, labelcheck_items_l3_*,
figcheck_plants_i.jsonl) against the lanes' hand-ins under ./lanes_work (c3, c4, l3, f1ictl); out/ for hashes.
Prints the counts the integration report gives. Writes nothing.
"""
import collections, csv, glob, hashlib, json, os

P = '.'
R = P + '/data/rows'
L = './lanes_work'
ORDER = ['A_funded', 'B_done', 'C_proposed', 'D_discussed']


def jl(p):
    return [json.loads(x) for x in open(p, encoding='utf-8') if x.strip()]


def tsv(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def acts_summary(acts_p, fit_p, rows):
    acts = jl(acts_p)
    fit = {(r['activity_id'], r['test']): r['fit'] for r in tsv(fit_p)}
    n = sum(1 for x in acts if x['members'])
    plain = sum(1 for x in acts if any(fit.get((x['id'], t)) == 'plain' for t in x['tests']))
    per = collections.defaultdict(collections.Counter)
    for x in acts:
        for t in sorted({t for u in x['members'] for t in rows[u]['tests']}):
            g = min((rows[u]['grade'] for u in x['members'] if t in rows[u]['tests']), key=ORDER.index)
            per[t][g] += 1
    return n, plain, per


def main():
    before = {r['uid']: r for r in jl(R + '/rows_v2.before-additions-20261207.jsonl')}
    now = {r['uid']: r for r in jl(R + '/rows_v2.jsonl')}
    gain = [u for u in before if set(now[u]['tests']) - set(before[u]['tests'])]
    pairs = collections.Counter(t for u in gain for t in set(now[u]['tests']) - set(before[u]['tests']))
    print(f'rows that gained a test {len(gain)} ({sum(1 for u in gain if not before[u]["tests"])} had none); pairs gained {sum(pairs.values())} '
          + ' '.join(f'{t} {pairs[t]}' for t in sorted(pairs)) + f'; rows added {len(set(now) - set(before))}; rows with a test '
          f'{sum(1 for r in before.values() if r["tests"])} -> {sum(1 for r in now.values() if r["tests"])}')
    t3 = [r for r in now.values() if 'T3' in r['tests']]
    att = collections.Counter(r.get('attribution') or 'none' for r in t3)
    print(f'rows carrying T3 {len(t3)}: shown {att["shown"]}, not_shown {att["not_shown"]}, not_stated {att["not_stated"]}, none {att["none"]}')
    for name, a, f, rows in (('before', R + '/activities.before-additions-20261207.jsonl', R + '/activity_fit.before-additions-20261207.tsv', before),
                             ('after', R + '/activities.jsonl', R + '/activity_fit.tsv', now)):
        n, plain, per = acts_summary(a, f, rows)
        print(f'activities {name}: {n}; plain under at least one test {plain}; per test: '
              + ' | '.join(f'{t} {sum(per[t].values())} (' + ' '.join(f'{g[0]}{per[t][g]}' for g in ORDER if per[t][g]) + ')' for t in sorted(per)))
    # c3 planted items, from the keys and the lanes' assignments
    c = collections.Counter(); miss = []
    for kp in sorted(glob.glob(P + '/data/keys/c3_items_c3_*.jsonl')):
        lane = kp.rsplit('_items_', 1)[1][:-6]
        p = f'{L}/c3/{lane}/assignments.jsonl'
        if not os.path.exists(p):
            continue
        ans = {a['item']: a for a in jl(p)}
        for k in jl(kp):
            if not k['kind']:
                continue
            a = ans[k['item']]
            ok = (a['answer'] == 'existing' and a['activity_id'] == k['true_activity']) if k['kind'] == 'member_unassigned' else a['answer'] == 'new'
            c[(k['kind'], ok)] += 1
            if not ok:
                miss.append(f'{lane} {k["item"]}')
    print(f'c3 plants: member_unassigned {c[("member_unassigned", True)]}/{c[("member_unassigned", True)] + c[("member_unassigned", False)]}, '
          f'lookalike {c[("lookalike", True)]}/{c[("lookalike", True)] + c[("lookalike", False)]}; missed: {" ".join(miss) or "none"}')
    # c4 rows moved on purpose
    c = collections.Counter(); miss = []
    if os.path.exists(P + '/data/keys/c4_plants.jsonl'):
        for k in jl(P + '/data/keys/c4_plants.jsonl'):
            p = f'{L}/c4/{k["c4_lane"]}/findings.jsonl'
            if not os.path.exists(p):
                continue
            f = {x['aid']: x for x in jl(p)}.get(k['planted_aid'])
            ok = bool(f) and any(w['uid'] == k['uid'] for w in f['wrong_members'])
            c[ok] += 1
            if not ok:
                miss.append(k['c4_lane'])
    print(f'c4 moved rows caught {c[True]}/{c[True] + c[False]}; missed in: {" ".join(miss) or "none"}')
    # l3 altered labels
    c = collections.Counter(); miss = []
    for kp in sorted(glob.glob(P + '/data/keys/labelcheck_items_l3_*.jsonl')):
        lane = kp.rsplit('_items_', 1)[1][:-6]
        p = f'{L}/l3/{lane}/verdicts.jsonl'
        if not os.path.exists(p):
            continue
        v = {x['item']: x for x in jl(p)}
        for k in jl(kp):
            if k['planted']:
                ok = v[k['item']]['verdict'] != 'faithful'
                c[ok] += 1
                if not ok:
                    miss.append(f'{lane} {k["item"]}')
    print(f'l3 altered labels caught {c[True]}/{c[True] + c[False]}; missed: {" ".join(miss) or "none"}')
    # figure round i control
    kp = P + '/data/keys/figcheck_plants_i.jsonl'
    if os.path.exists(kp) and os.path.exists(f'{L}/f1ictl/f1ictl_01/verdicts.jsonl'):
        v = {x['element']: x for x in jl(f'{L}/f1ictl/f1ictl_01/verdicts.jsonl')}
        ks = jl(kp)
        caught = [k['element'] for k in ks if v.get(k['element'], {}).get('verdict', 'ok') != 'ok']
        print(f'figure round i control: altered elements caught {len(caught)}/{len(ks)}; missed: {" ".join(k["element"] for k in ks if k["element"] not in caught) or "none"}')
    # programs described as a whole and their parts, from activities.jsonl, merge_decisions.tsv and activity_fit.tsv (no code shared)
    acts_now = jl(R + '/activities.jsonl')
    ids = {x['id'] for x in acts_now}
    fold = {r['id_2']: r['id_1'] for r in tsv(R + '/merge_decisions.tsv') if r['decision'] == 'merge'}
    fits = collections.defaultdict(set)
    for r in tsv(R + '/activity_fit.tsv'):
        fits[r['activity_id']].add(r['fit'])
    for label, pool in (('main', ids), ('plain', {i for i in ids if 'plain' in fits[i]})):
        progs, parts = 0, set()
        for x in acts_now:
            if x['id'] not in pool:
                continue
            mine = set()
            for u in x.get('umbrella_of') or []:
                while u not in ids and u in fold:
                    u = fold[u]
                if u in pool and u != x['id']:
                    mine.add(u)
            progs += bool(mine); parts |= mine
        print(f'programs described as a whole ({label}): {progs} of {len(pool)}; their named parts also counted {len(parts)}; without the programs {len(pool) - progs}')
    for f in ('CATALOGUE.md', 'catalogue_activities.tsv', 'catalogue_rows.tsv', 'figure_table.tsv', 'figure_table_plain_fit.tsv'):
        print(f'sha256 out/{f} {hashlib.sha256(open(P + "/out/" + f, "rb").read()).hexdigest()[:16]}')


if __name__ == '__main__':
    main()
