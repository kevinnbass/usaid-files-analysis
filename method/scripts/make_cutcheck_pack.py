#!/usr/bin/env python3
"""Make the recount pack of one frozen version's cuts, for an independent reader (the pattern of data/postchecks/cuts_2026-12-07a).

Run:  python3 -I scripts/make_cutcheck_pack.py --version 2026-12-07b

Copies into data/postchecks/cuts_<version>/given/: the version's CUTS.md, catalogue_activities.tsv, catalogue_rows.tsv, the pinned
rows (data/rows/rows_v2.version-<version>.jsonl as rows.jsonl), data/cuts/place_mapping.tsv, the field-check tables the new tables
rest on (fieldcheck_attribution.tsv, fieldcheck_amounts.tsv) and tables/ (every .tsv of out/versions/<version>/cuts). Then changes
on purpose one cell in each table (places, overlaps, kinds, audience, amounts, and from 2026-12-07c platforms) and one mapping line
in the copy (old script make_cutcheck_pack.v1-20261207.py.txt), each checked to
differ from the true value. The key (file, where, column, true, given) goes to data/keys/cutcheck_<version>.tsv (mode 600), never into
the pack. Refuses if the pack folder or the key exists. The recount itself is the supervisor's (an independent reader).
"""
import argparse, csv, hashlib, json, os, random, shutil, sys

P = '.'


def tsv(p):
    with open(p, newline='', encoding='utf-8') as f:
        rd = csv.DictReader(f, delimiter='\t')
        return rd.fieldnames, list(rd)


def write(p, cols, rows):
    with open(p, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n')
        w.writeheader(); w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--version', required=True)
    a = ap.parse_args()
    V = f'{P}/out/versions/{a.version}'
    G = f'{P}/data/postchecks/cuts_{a.version}/given'
    K = f'{P}/data/keys/cutcheck_{a.version}.tsv'
    if os.path.exists(os.path.dirname(G)) or os.path.exists(K):
        sys.exit('the pack or its key exists: not overwritten')
    if not os.path.isdir(V + '/cuts'):
        sys.exit(f'{V}/cuts does not exist: build the cuts first')
    os.makedirs(G + '/tables')
    for src, dst in ((V + '/cuts/CUTS.md', 'CUTS.md'), (V + '/catalogue_activities.tsv', 'catalogue_activities.tsv'), (V + '/catalogue_rows.tsv', 'catalogue_rows.tsv'),
                     (f'{P}/data/rows/rows_v2.version-{a.version}.jsonl', 'rows.jsonl'), (P + '/data/cuts/place_mapping.tsv', 'place_mapping.tsv'),
                     (P + '/data/rows/fieldcheck_attribution.tsv', 'fieldcheck_attribution.tsv'), (P + '/data/rows/fieldcheck_amounts.tsv', 'fieldcheck_amounts.tsv')):
        shutil.copyfile(src, f'{G}/{dst}')
    for f in sorted(os.listdir(V + '/cuts')):
        if f.endswith('.tsv'):
            shutil.copyfile(f'{V}/cuts/{f}', f'{G}/tables/{f}')
    rng = random.Random(hashlib.sha256(f'cutcheck:{a.version}'.encode()).hexdigest())
    key = []

    def bump(fname, keycols, col, pick, delta):
        cols, rows = tsv(f'{G}/tables/{fname}')
        cand = [r for r in rows if pick(r)]
        r = rng.choice(cand)
        true = r[col]
        r[col] = str(int(true) + delta)
        write(f'{G}/tables/{fname}', cols, rows)
        key.append([fname, json.dumps({k: r[k] for k in keycols}, ensure_ascii=False), col, true, r[col]])
    bump('places.tsv', ['place'], 'activities', lambda r: r['kind'] == 'country' and int(r['activities']) >= 5, 2)
    bump('overlaps.tsv', ['test_a', 'test_b'], 'activities', lambda r: r['test_a'] and int(r['activities']) >= 5, -2)
    bump('kinds.tsv', ['code'], 'rows', lambda r: r['code'] != 'ALL' and int(r['rows']) >= 100, 37)
    bump('audience.tsv', ['line'], 'activities', lambda r: r['line'] == 'told', 3)
    if a.version != '2026-12-07b':          # from 2026-12-07c on, one change in every table (the b pack, made before, has none in platforms)
        bump('platforms.tsv', ['platform_named'], 'activities_under_the_platforms_test', lambda r: not r['platform_named'].startswith('no company'), 2)
    cols, rows = tsv(f'{G}/tables/amounts.tsv')            # a scope changed: "this activity" -> "larger program or award"
    r = rng.choice([x for x in rows if x['scope'] == 'this activity'])
    r['scope'] = 'larger program or award'
    write(f'{G}/tables/amounts.tsv', cols, rows)
    key.append(['amounts.tsv', json.dumps({'row': r['row']}), 'scope', 'this activity', 'larger program or award'])
    cols, rows = tsv(f'{G}/place_mapping.tsv')               # one mapping line sends a country to its neighbour
    src_s, new_p = ('Moldova', 'Romania') if a.version == '2026-12-07b' else ('Kenya', 'Uganda')
    m = next(x for x in rows if x['string_as_recorded'] == src_s)
    true_p, m['place'] = m['place'], new_p
    write(f'{G}/place_mapping.tsv', cols, rows)
    key.append(['place_mapping.tsv', src_s, 'place', true_p, new_p])
    for k in key:
        if k[3] == k[4]:
            sys.exit(f'a planted change changes nothing: {k}')
    with open(K, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['file', 'where', 'column', 'true', 'given']); w.writerows(key)
    os.chmod(K, 0o600)
    print(f'pack {G}: {len(os.listdir(G))} files and tables/ ({len(os.listdir(G + "/tables"))} tables); changed on purpose {len(key)} (key {K})')


if __name__ == '__main__':
    main()
