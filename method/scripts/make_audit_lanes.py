#!/usr/bin/env python3
"""Build the auditing lanes of wave x2 (contract lanes/COMMON_audit_v1.md) from the finished lanes of wave x1.

Run:  python3 -I scripts/make_audit_lanes.py [--wave-dir DIR] [--only x1_01 ...]

For each x1 lane with DONE (and a passing supervisor check) writes ./lanes_work/x2/x2_NN/ with BRIEF.md and given/:
the same document texts and index, both reading-contract files, the audit contract, the checker, and rows_to_check.jsonl:
the first reader's rows with their uid, without the reader's `note`, `confidence` and `tests_unclear` (the auditor judges the
row, not the reader's doubts). In each lane a few rows are altered on purpose (planted faults): a grade raised, a test
added, a country, counterpart or amount changed. The quotation is never altered. The key (which uid, which field, the true
and the planted value) goes to data/keys/x2_plants.jsonl, which the audit lanes cannot read (their sandbox hides this
project). Planting is deterministic from data/keys/x2_seed.txt. An x2 folder that exists is left exactly as it is.
"""
import argparse, csv, glob, hashlib, json, os, random, re, secrets, shutil

P = '.'
X1 = './lanes_work/x1'
X2 = './lanes_work/x2'
KEYS = P + '/data/keys'
STRIP = ('note', 'confidence', 'tests_unclear', 'lane', 'release')
WHY = {'T1': 'The passage shows a request to a platform company to act on content or accounts.',
       'T2': 'The passage shows tracking of what accounts, pages or outlets say.',
       'T3': 'The passage shows paid messaging meant to shape what an audience believes.',
       'T4': 'The passage shows assistance aimed at political actors or a political outcome abroad.',
       'T5': "The passage shows effort spent on USAID's own reputation or visibility.",
       'T6': 'The passage shows the activity reaching or concerning audiences in the United States.'}
SWAP = ['Meta', 'Google', 'YouTube', 'Internews', 'IREX', 'NDI', 'IRI', 'IFES', 'Zinc Network', 'NORC', 'Global Engagement Center',
        'National Security Council']


def plant(rows, rng, lane):
    """Alter k rows in place; return the key lines."""
    k = max(3, round(len(rows) * 0.06))
    if len(rows) < 6:
        k = min(1, len(rows))
    countries = sorted({c.strip() for r in rows for c in r.get('country', '').split(';') if c.strip() and c.strip() != 'global'})
    cands = {
        'grade_up': [r for r in rows if r['grade'] in ('B_done', 'C_proposed', 'D_discussed')],
        'test_add': [r for r in rows if not r['tests']],
        'country_swap': [r for r in rows if r.get('country', '').strip() and ';' not in r['country'] and len(countries) > 1],
        'amount_change': [r for r in rows if re.search(r'\d', r.get('amount_printed', ''))],
        'counterpart_swap': [r for r in rows if r.get('counterpart', '').strip() in SWAP],
    }
    order = ['grade_up', 'test_add', 'country_swap', 'amount_change', 'counterpart_swap']
    used, key = set(), []
    i = 0
    while len(key) < k and i < k * 6:
        kind = order[i % len(order)] if i < len(order) else rng.choice(['grade_up', 'test_add', 'grade_up', 'test_add', 'country_swap'])
        i += 1
        pool = [r for r in cands[kind] if r['uid'] not in used]
        if not pool:
            continue
        r = rng.choice(pool)
        used.add(r['uid'])
        if kind == 'grade_up':
            field, orig, new = 'grade', r['grade'], 'A_funded'
            r['grade'] = new
        elif kind == 'test_add':
            t = rng.choice(sorted(WHY))
            field, orig, new = 'tests', [], [t]
            ws = re.sub(r'\s+', ' ', r['quote']).split(' ')
            a0 = rng.randrange(0, max(1, len(ws) - 9))
            span = ' '.join(ws[a0:a0 + rng.randrange(6, 11)]).strip(' ,;:.')
            r['tests'] = [t]; r['tests_why'] = f"'{span}' " + WHY[t][len('The passage '):]
            if t == 'T3':
                r['attribution'] = 'not_stated'
        elif kind == 'country_swap':
            other = rng.choice([c for c in countries if c != r['country'].strip()])
            field, orig, new = 'country', r['country'], other
            r['country'] = other
        elif kind == 'amount_change':
            a = r['amount_printed']
            m = re.search(r'[1-9]', a)
            d = m.group(0)
            nd = str((int(d) + rng.choice([2, 3, 4, 5])) % 10 or 7)
            new = a[:m.start()] + nd + a[m.end():]
            field, orig = 'amount_printed', a
            r['amount_printed'] = new
        else:
            other = rng.choice([c for c in SWAP if c != r['counterpart'].strip()])
            field, orig, new = 'counterpart', r['counterpart'], other
            r['counterpart'] = other
        key.append(dict(x2_lane=lane, uid=r['uid'], kind=kind, field=field, true=orig, planted=new))
    return key


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--wave-dir', default=X2)
    ap.add_argument('--only', nargs='*', default=[])
    ap.add_argument('--prefix', default='x2', help='lane name prefix; x2b = a second, independent audit of the lanes named by --only')
    ap.add_argument('--salt', default='', help='changes which rows are altered (a re-audit must not repeat the first plants)')
    a = ap.parse_args()
    if a.prefix != 'x2' and a.wave_dir == X2:
        a.wave_dir = f'./lanes_work/{a.prefix}'
    os.makedirs(KEYS, exist_ok=True)
    seedf = KEYS + '/x2_seed.txt'
    if not os.path.exists(seedf):
        with open(os.open(seedf, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w') as f:
            f.write(secrets.token_hex(16) + '\n')
    seed = open(seedf).read().strip()
    os.makedirs(a.wave_dir, exist_ok=True)
    made = kept = skipped = 0
    keylines = []
    for F1 in sorted(glob.glob(X1 + '/x1_[0-9][0-9]')):
        l1 = os.path.basename(F1)
        if a.only and l1 not in a.only:
            continue
        if not os.path.exists(F1 + '/DONE'):
            skipped += 1
            continue
        l2 = f'{a.prefix}_' + l1[3:]
        F2 = f'{a.wave_dir}/{l2}'
        if os.path.exists(F2):
            kept += 1
            continue
        rows = []
        n = 0
        for line in open(F1 + '/rows.jsonl', encoding='utf-8'):
            if line.strip():
                n += 1
                r = json.loads(line)
                rows.append(dict(uid=f'{l1}-{n:03d}', **{k: v for k, v in r.items() if k not in STRIP}))
        rng = random.Random(hashlib.sha256(f'{seed}:{a.salt}:{l1}'.encode() if a.salt else f'{seed}:{l1}'.encode()).hexdigest())
        key = plant(rows, rng, l2)
        keylines += key
        os.makedirs(F2 + '/given')
        shutil.copytree(F1 + '/given/docs', F2 + '/given/docs')
        shutil.copyfile(F1 + '/given/docs_index.tsv', F2 + '/given/docs_index.tsv')
        shutil.copyfile(P + '/lanes/COMMON_extract_v1.md', F2 + '/given/COMMON_extract_v1.md')
        shutil.copyfile(P + '/lanes/ADDENDUM_extract_v1_1.md', F2 + '/given/ADDENDUM_extract_v1_1.md')
        shutil.copyfile(P + '/lanes/COMMON_audit_v1.md', F2 + '/given/COMMON_audit_v1.md')
        shutil.copyfile(P + '/lanes/ADDENDUM_audit_v1_1.md', F2 + '/given/ADDENDUM_audit_v1_1.md')
        shutil.copyfile(P + '/scripts/check_audit.py', F2 + '/given/check_audit.py')
        open(F2 + '/given/RELEASE', 'w').write('audit-v1.1\n')
        with open(F2 + '/given/rows_to_check.jsonl', 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)
        ndocs = sum(1 for _ in open(F2 + '/given/docs_index.tsv')) - 1
        open(F2 + '/BRIEF.md', 'w', encoding='utf-8').write(
            f'# Auditing lane {l2} (contract audit-v1; supervisor: the project session)\n\n'
            f'Your folder: `{F2}/`. You write only inside it and read nothing outside it.\n\n'
            f'Read `{F2}/given/COMMON_audit_v1.md` completely before anything else; it is your contract and binds you. It tells you '
            f'which other files in `given/` to read next.\n\n'
            f'Then read `{F2}/given/ADDENDUM_audit_v1_1.md` completely (release audit-v1.1): it settles points the first auditing '
            f'lane found unclear, and where it differs from the contract it wins.\n\n'
            f'Your work: {len(rows)} rows in `{F2}/given/rows_to_check.jsonl` to check against {ndocs} documents in '
            f'`{F2}/given/docs/`, and every page of those documents to read for what the rows miss.\n\n'
            f'Hand in, in your folder: `findings.jsonl`, `added_rows.jsonl` (may be empty), `docs_audit.tsv`, `REPORT.md` (last line '
            f'`audit: complete` or `audit: incomplete <reason>`), `ROUNDS.md`. Before finishing run '
            f'`python3 -I given/check_audit.py` here until it prints `CHECK PASS`.\n')
        made += 1
    if keylines:
        have = set()
        if os.path.exists(KEYS + '/x2_plants.jsonl'):
            have = {(k['x2_lane'], k['uid'], k['field']) for k in map(json.loads, open(KEYS + '/x2_plants.jsonl', encoding='utf-8'))}
        fresh = [k for k in keylines if (k['x2_lane'], k['uid'], k['field']) not in have]   # a test build plants the same rows
        with open(KEYS + '/x2_plants.jsonl', 'a', encoding='utf-8') as f:
            f.writelines(json.dumps(k, ensure_ascii=False) + '\n' for k in fresh)
        os.chmod(KEYS + '/x2_plants.jsonl', 0o600)
    print(f'x2 lanes made {made}; already there {kept}; x1 lanes not done yet {skipped}; planted rows written to the key {len(keylines)}')


if __name__ == '__main__':
    main()
