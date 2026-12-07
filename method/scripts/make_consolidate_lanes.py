#!/usr/bin/env python3
"""Build the consolidating lanes of wave c1 (contract lanes/COMMON_consolidate_v1.md) from the adjudicated rows.

Run:  python3 -I scripts/make_consolidate_lanes.py [--wave-dir DIR] [--max-rows 160]

Rows: data/rows/rows_v2.jsonl with at least one test. A row still `open` or `not audited` stops the build (nothing unchecked
is consolidated), unless --allow-open is given for a test build.
Lanes: rows whose `country` names a place are kept together by country; countries that share a row naming up to three
countries are kept together too; these groups are packed whole into lanes of at most --max-rows. Rows with no country, or
`global`, or the United States, form their own lanes, split by family (messaging and reputation: tests T3 or T5; the rest).
Each lane gets BRIEF.md and given/ (the contract, the checker, rows.jsonl). Writes c1/LANES.tsv (uid, lane). A lane folder
that exists is left as it is.
"""
import argparse, collections, csv, json, os, re, shutil

P = '.'
C1 = './lanes_work/c1'
ALIAS = {'kyrgyzstan': 'Kyrgyz Republic', 'myanmar': 'Burma', 'drc': 'Democratic Republic of the Congo', 'bosnia': 'Bosnia and Herzegovina',
         'u.s.': 'United States', 'us': 'United States', 'usa': 'United States', 'united states of america': 'United States'}
NOPLACE = {'', 'global', 'United States', 'worldwide'}
GIVE = ('uid', 'doc_id', 'page', 'what', 'quote', 'usaid_unit', 'counterpart', 'country', 'activity', 'grade', 'tests', 'amount_printed',
        'award_printed', 'period_printed')


def countries(r):
    out = []
    for c in re.split(r'[;]', r.get('country', '') or ''):
        c = c.strip()
        if c:
            out.append(ALIAS.get(c.lower(), c))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--wave-dir', default=C1)
    ap.add_argument('--max-rows', type=int, default=160)
    ap.add_argument('--allow-open', action='store_true')
    a = ap.parse_args()
    listing = {r['id']: r for r in csv.DictReader(open(P + '/data/record/official_listing.tsv', newline=''), delimiter='\t')}
    order = {d: i for i, d in enumerate(listing)}
    allrows = [json.loads(l) for l in open(P + '/data/rows/rows_v2.jsonl', encoding='utf-8')]
    rows = [r for r in allrows if r['tests']]
    unsettled = [r for r in rows if r['status'] in ('open', 'not audited')]
    print(f'adjudicated rows {len(allrows)}; with a test {len(rows)}; of those not settled {len(unsettled)}')
    if unsettled and not a.allow_open:
        raise SystemExit('rows with a test are still open or unaudited: finish wave x3 and scripts/apply_decisions.py first')
    rows.sort(key=lambda r: (order.get(r['doc_id'], 1e9), r['page'], r['uid']))
    # groups of countries
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    placed = collections.defaultdict(list)
    noplace = {'messaging': [], 'other': []}
    for r in rows:
        cs = [c for c in countries(r) if c not in NOPLACE]
        if not cs:
            noplace['messaging' if set(r['tests']) & {'T3', 'T5'} else 'other'].append(r)
            continue
        for c in cs:
            find(c)
        if len(cs) <= 3:
            for c in cs[1:]:
                parent[find(c)] = find(cs[0])
    for r in rows:
        cs = [c for c in countries(r) if c not in NOPLACE]
        if cs:
            placed[find(cs[0])].append(r)
    groups = []
    for g in placed.values():
        if len(g) <= a.max_rows:
            groups.append(g)
            continue
        by_first = collections.defaultdict(list)   # a chain of shared rows grew too large: fall back to one group per country
        for r in g:
            by_first[[c for c in countries(r) if c not in NOPLACE][0]].append(r)
        groups += list(by_first.values())
    groups.sort(key=lambda g: -len(g))
    lanes = []
    for g in groups:
        for L in lanes:
            if L['kind'] == 'place' and len(L['rows']) + len(g) <= a.max_rows:
                L['rows'] += g
                break
        else:
            lanes.append(dict(kind='place', rows=list(g)))
    for fam in ('messaging', 'other'):
        rs = noplace[fam]
        n = max(1, -(-len(rs) // int(a.max_rows * 1.25)))   # these have no natural cut: split evenly in document order
        size = -(-len(rs) // n) if rs else 0
        for i in range(n):
            part = rs[i * size:(i + 1) * size]
            if part:
                lanes.append(dict(kind=f'no place, {fam}', rows=part))
    os.makedirs(a.wave_dir, exist_ok=True)
    made = kept = 0
    with open(a.wave_dir + '/LANES.tsv.tmp', 'w', newline='', encoding='utf-8') as lf:
        lw = csv.writer(lf, delimiter='\t')
        lw.writerow(['lane', 'uid', 'kind'])
        for i, L in enumerate(lanes, 1):
            name = f'c1_{i:02d}'
            F = f'{a.wave_dir}/{name}'
            L['rows'].sort(key=lambda r: (countries(r)[:1], order.get(r['doc_id'], 1e9), r['page'], r['uid']))
            for r in L['rows']:
                lw.writerow([name, r['uid'], L['kind']])
            if os.path.exists(F):
                kept += 1
                continue
            os.makedirs(F + '/given')
            shutil.copyfile(P + '/lanes/COMMON_consolidate_v1.md', F + '/given/COMMON_consolidate_v1.md')
            shutil.copyfile(P + '/scripts/check_consolidate.py', F + '/given/check_consolidate.py')
            open(F + '/given/RELEASE', 'w').write('consolidate-v1\n')
            with open(F + '/given/rows.jsonl', 'w', encoding='utf-8') as f:
                for r in L['rows']:
                    d = {k: r.get(k, '') for k in GIVE}
                    d['doc_title'] = listing.get(r['doc_id'], {}).get('title', '')
                    d['doc_type'] = listing.get(r['doc_id'], {}).get('type_on_page', '')
                    f.write(json.dumps(d, ensure_ascii=False) + '\n')
            places = collections.Counter(c for r in L['rows'] for c in countries(r)[:1])
            open(F + '/BRIEF.md', 'w', encoding='utf-8').write(
                f'# Consolidating lane {name} (wave c1, contract consolidate-v1; supervisor: the project session)\n\n'
                f'Your folder: `{F}/`. You write only inside it and read nothing outside it.\n\n'
                f'Read `{F}/given/COMMON_consolidate_v1.md` completely before anything else; it is your contract and binds you.\n\n'
                f'Your rows: {len(L["rows"])} in `{F}/given/rows.jsonl` ({L["kind"]}'
                + (': ' + ', '.join(f'{c} {n}' for c, n in places.most_common(12)) if places else '') + ').\n\n'
                f'Hand in, in your folder: `activities.jsonl`, `maybe_same.tsv`, `REPORT.md` (last line `consolidation: complete` or '
                f'`consolidation: incomplete <reason>`), `ROUNDS.md`. Before finishing run `python3 -I given/check_consolidate.py` here '
                f'until it prints `CHECK PASS`.\n')
            made += 1
    os.replace(a.wave_dir + '/LANES.tsv.tmp', a.wave_dir + '/LANES.tsv')
    print(f'lanes {len(lanes)} (made {made}, already there {kept}): ' + ', '.join(f'{len(L["rows"])} ({L["kind"]})' for L in lanes))


if __name__ == '__main__':
    main()
