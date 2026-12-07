#!/usr/bin/env python3
"""Build the third-reading lanes of wave r1 (contract lanes/COMMON_third_v1.md) on the document split of wave x1.

Run:  python3 -I scripts/make_third_lanes.py [--only x1_05 ...] [--again x1_05 ...] [--wave-dir DIR]

For each finished x1 lane writes ./lanes_work/r1/r1_NN/ with BRIEF.md and given/: the same document texts and index
the first reader had, both reading-contract files, the third-reading contract (and lanes/ADDENDUM_third_v1_1.md once it exists),
the checker, and recorded_rows.tsv: every adjudicated row (data/rows/rows_v2.jsonl) of the lane's documents, under ids `k-NNN`
that carry no gap, except the hidden rows.
Hidden rows: about one in six of the rows with a test that stand on the lane's pages, drawn (by a seeded draw, spread over the
tests) from rows that (a) both final readers found a plain fit under at least one of their tests (data/rows/activity_fit.tsv),
(b) are their activity's only row in that document and (c) share no passage with another recorded row of the document. The lane
is told that rows were taken out, not which. Key: data/keys/r1_key.tsv (lane, uid, doc_id, page, tests, plain_tests, quote) and
data/keys/r1_recmap.tsv (lane, rec, uid); the lanes' sandbox hides this project.
--again LANE builds r1_NNb: one more reader for a lane that found too few hidden rows again. It is given, as recorded, also the
rows the first third reader proposed (data/rows/third_reading_proposed_all.jsonl), and a fresh draw of hidden rows.
A lane folder that exists is left exactly as it is.
"""
import argparse, csv, glob, hashlib, json, os, random, re, runpy, shutil, time

P = '.'
X1 = './lanes_work/x1'
R1 = './lanes_work/r1'
KEYS = P + '/data/keys'
chk = runpy.run_path(P + '/scripts/check_third.py', run_name='lib')
norm, overlap, load_pages = chk['norm'], chk['overlap'], chk['load_pages']


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest() if os.path.exists(path) else ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--wave-dir', default=R1)
    ap.add_argument('--only', nargs='*', default=[])
    ap.add_argument('--again', nargs='*', default=[], help='x1 lane names whose documents get one more third reader (r1_NNb)')
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(P + '/data/rows/rows_v2.jsonl', encoding='utf-8')]
    by_doc = {}
    for r in rows:
        by_doc.setdefault(r['doc_id'], []).append(r)
    acts = [json.loads(l) for l in open(P + '/data/rows/activities.jsonl', encoding='utf-8')]
    act_of = {u: x for x in acts for u in x['members']}
    doc_of = {r['uid']: r['doc_id'] for r in rows}
    fit = {(r['activity_id'], r['test']): r['fit'] for r in csv.DictReader(open(P + '/data/rows/activity_fit.tsv', encoding='utf-8'), delimiter='\t')}
    seed = open(KEYS + '/x2_seed.txt').read().strip()
    addendum = P + '/lanes/ADDENDUM_third_v1_1.md'
    release = 'third-v1.1' if os.path.exists(addendum) else 'third-v1'
    proposed = {}
    if a.again and os.path.exists(P + '/data/rows/third_reading_proposed_all.jsonl'):
        for l in open(P + '/data/rows/third_reading_proposed_all.jsonl', encoding='utf-8'):
            x = json.loads(l)
            if not x.get('refound_of'):               # a hidden row found again is an adjudicated row already
                proposed.setdefault(x['doc_id'], []).append(x)
    os.makedirs(a.wave_dir, exist_ok=True)
    made, kept, skipped, keylines, maplines, lanelines = 0, 0, 0, [], [], []
    todo = [(os.path.basename(f), '') for f in sorted(glob.glob(X1 + '/x1_[0-9][0-9]')) if not a.again] + [(l, 'b') for l in a.again]
    for l1, suffix in todo:
        if a.only and l1 not in a.only:
            continue
        F1 = f'{X1}/{l1}'
        if not os.path.exists(F1 + '/DONE'):
            skipped += 1
            continue
        name = 'r1_' + l1[3:] + suffix
        F = f'{a.wave_dir}/{name}'
        index = list(csv.DictReader(open(F1 + '/given/docs_index.tsv', newline='', encoding='utf-8'), delimiter='\t'))
        pages = {d['doc_id']: load_pages(f'{F1}/given/docs/{d["file"]}') for d in index}
        order = {d['doc_id']: i for i, d in enumerate(index)}
        mine = [r for d in index for r in by_doc.get(d['doc_id'], [])]
        extra = []
        if suffix:
            for d in index:
                for x in proposed.get(d['doc_id'], []):
                    extra.append(dict(uid=x['uid'], doc_id=x['doc_id'], page=x['page'], grade=x['grade'], tests=x['tests'], quote=x['quote'], what=x['what']))
        on_pages = [r for r in mine if r['tests'] and r['page'] in pages[r['doc_id']]]
        elig = []
        for r in on_pages:
            x = act_of.get(r['uid'])
            if not x or any(u != r['uid'] and doc_of.get(u) == r['doc_id'] for u in x['members']):
                continue
            plain = [t for t in r['tests'] if fit.get((x['id'], t)) == 'plain']
            if not plain:
                continue
            if any(o['uid'] != r['uid'] and abs(o['page'] - r['page']) <= 1 and
                   (norm(o['quote']) in norm(r['quote']) or norm(r['quote']) in norm(o['quote']) or overlap(o['quote'], r['quote']) >= 0.5)
                   for o in mine + extra):
                continue
            if norm(r['quote']) not in pages[r['doc_id']][r['page']]:
                continue
            elig.append((r, plain))
        k = round(len(on_pages) / 6)
        if k == 0 and len(on_pages) >= 3:
            k = 1
        k = min(k, len(elig))
        rng = random.Random(hashlib.sha256(f'{seed}:r1{suffix}:{l1}'.encode()).hexdigest())
        hidden, pool = [], list(elig)
        rng.shuffle(pool)
        tests_cycle = ['T1', 'T6', 'T4', 'T5', 'T2', 'T3']          # rarer tests first, so every test gets hidden rows
        i = 0
        while len(hidden) < k and pool:
            t = tests_cycle[i % 6]; i += 1
            pick = next((e for e in pool if t in e[1]), None)
            if pick is None:
                if i > 60:
                    pick = pool[0]
                else:
                    continue
            pool.remove(pick); hidden.append(pick)
        hid = {r['uid'] for r, _ in hidden}
        visible = sorted([r for r in mine if r['uid'] not in hid] + extra, key=lambda r: (order[r['doc_id']], r['page'], r['uid']))
        for r, plain in hidden:
            keylines.append(dict(lane=name, uid=r['uid'], doc_id=r['doc_id'], page=r['page'], tests=' '.join(r['tests']), plain_tests=' '.join(plain), quote=norm(r['quote'])))
        lanelines.append((name, len(index), sum(len(p) for p in pages.values()), len(visible)))
        if os.path.exists(F):
            kept += 1
            keylines = [x for x in keylines if x['lane'] != name]     # the key of a lane already made stands as written
            continue
        os.makedirs(F + '/given')
        shutil.copytree(F1 + '/given/docs', F + '/given/docs')
        shutil.copyfile(F1 + '/given/docs_index.tsv', F + '/given/docs_index.tsv')
        for f in ('COMMON_extract_v1.md', 'ADDENDUM_extract_v1_1.md', 'COMMON_third_v1.md'):
            shutil.copyfile(f'{P}/lanes/{f}', f'{F}/given/{f}')
        if release != 'third-v1':
            shutil.copyfile(addendum, F + '/given/ADDENDUM_third_v1_1.md')
        shutil.copyfile(P + '/scripts/check_third.py', F + '/given/check_third.py')
        open(F + '/given/RELEASE', 'w').write(release + '\n')
        with open(F + '/given/recorded_rows.tsv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n')
            w.writerow(['rec', 'doc_id', 'page', 'grade', 'tests', 'quote', 'what'])
            for n, r in enumerate(visible, 1):
                rec = f'k-{n:03d}'
                maplines.append(dict(lane=name, rec=rec, uid=r['uid']))
                w.writerow([rec, r['doc_id'], r['page'], r['grade'], ' '.join(r['tests']), norm(r['quote']), norm(r['what'])])
        add = (f'Then read `{F}/given/ADDENDUM_third_v1_1.md` completely (release third-v1.1): it settles points the first lane found '
               f'unclear, and where it differs from the contract it wins.\n\n') if release != 'third-v1' else ''
        open(F + '/BRIEF.md', 'w', encoding='utf-8').write(
            f'# Third-reading lane {name} (wave r1, contract {release}; supervisor: the project session)\n\n'
            f'Your folder: `{F}/`. You write only inside it and read nothing outside it.\n\n'
            f'Read `{F}/given/COMMON_third_v1.md` completely before anything else; it is your contract and binds you. It tells you which '
            f'other files in `given/` to read next.\n\n{add}'
            f'Your documents: the {len(index)} files listed in `{F}/given/docs_index.tsv` ({sum(len(p) for p in pages.values())} pages), texts in '
            f'`{F}/given/docs/`. The rows already recorded for them: {len(visible)} lines in `{F}/given/recorded_rows.tsv`.\n\n'
            f'Hand in, in your folder: `rows.jsonl` (may be empty), `unsure.tsv`, `docs.tsv`, `REPORT.md` (last line `third: complete` or '
            f'`third: incomplete <reason>`), `ROUNDS.md`. Before finishing run `python3 -I given/check_third.py` here until it prints '
            f'`CHECK PASS`.\n')
        made += 1
    if made:
        for path, lines, cols in ((KEYS + '/r1_key.tsv', keylines, ['lane', 'uid', 'doc_id', 'page', 'tests', 'plain_tests', 'quote']),
                                  (KEYS + '/r1_recmap.tsv', maplines, ['lane', 'rec', 'uid'])):
            new = not os.path.exists(path)
            have = set()
            if not new:
                have = {(r['lane'], r[cols[1]]) for r in csv.DictReader(open(path, newline='', encoding='utf-8'), delimiter='\t')}
            with open(path, 'a', newline='', encoding='utf-8') as f:
                w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n')
                if new:
                    w.writeheader()
                w.writerows(x for x in lines if (x['lane'], x[cols[1]]) not in have)
            os.chmod(path, 0o600)
        rel = a.wave_dir + '/RELEASES.tsv'
        new = not os.path.exists(rel)
        with open(rel, 'a', encoding='utf-8') as f:
            if new:
                f.write('release\tlanes_made\tcontract_sha256\taddendum_sha256\tutc\n')
            f.write(f'{release}\t{made}\t{sha(P + "/lanes/COMMON_third_v1.md")}\t{sha(addendum)}\t{time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())}\n')
    lt = a.wave_dir + '/LANES.tsv'
    if not a.again and not a.only:
        with open(lt, 'w', encoding='utf-8') as f:
            f.write('lane\tdocuments\tpages\trecorded_rows\n')
            f.writelines(f'{n}\t{d}\t{p}\t{v}\n' for n, d, p, v in lanelines)
    elif a.again and made:
        with open(lt, 'a', encoding='utf-8') as f:
            f.writelines(f'{n}\t{d}\t{p}\t{v}\n' for n, d, p, v in lanelines)
    print(f'r1 lanes made {made}; already there {kept}; x1 lanes not done {skipped}; release {release}; '
          f'hidden rows written to the key now {sum(1 for x in keylines)}; pages {sum(p for _, _, p, _ in lanelines)}; recorded rows shown {sum(v for _, _, _, v in lanelines)}')


if __name__ == '__main__':
    main()
