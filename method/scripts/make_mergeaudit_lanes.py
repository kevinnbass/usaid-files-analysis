#!/usr/bin/env python3
"""Build the merge-auditing lanes of wave c2 (contract lanes/COMMON_mergeaudit_v1.md) from the finished lanes of wave c1.

Run:  python3 -I scripts/make_mergeaudit_lanes.py [--wave-dir DIR] [--key FILE]

For each c1 lane with DONE writes ./lanes_work/c2/c2_NN/ with BRIEF.md and given/ (both contracts, the checker,
the same rows, and activities_to_check.jsonl: the consolidator's activities). In each lane a few rows are moved on purpose
into an activity they do not belong to (taken from an activity with three or more members and put into one whose rows name
a different country, or, where rows name no country, a different kind of activity and different documents). The key (uid,
true activity, planted activity) goes to data/keys/c2_plants.jsonl, which the lanes cannot read. A lane folder that exists
is left as it is.
"""
import argparse, collections, glob, hashlib, json, os, random, shutil

P = '.'
C1 = './lanes_work/c1'
C2 = './lanes_work/c2'
KEYS = P + '/data/keys'


def first_country(r):
    c = [x.strip() for x in (r.get('country') or '').split(';') if x.strip()]
    return c[0] if c else ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--wave-dir', default=C2)
    ap.add_argument('--key', default=KEYS + '/c2_plants.jsonl')
    a = ap.parse_args()
    seed = open(KEYS + '/x2_seed.txt').read().strip()
    os.makedirs(a.wave_dir, exist_ok=True)
    made = kept = skipped = 0
    keylines = []
    for F1 in sorted(glob.glob(C1 + '/c1_[0-9][0-9]')):
        l1 = os.path.basename(F1)
        if not os.path.exists(F1 + '/DONE'):
            skipped += 1
            continue
        l2 = 'c2_' + l1[3:]
        F2 = f'{a.wave_dir}/{l2}'
        if os.path.exists(F2):
            kept += 1
            continue
        rows = {}
        for l in open(F1 + '/given/rows.jsonl', encoding='utf-8'):
            if l.strip():
                r = json.loads(l); rows[r['uid']] = r
        acts = [json.loads(l) for l in open(F1 + '/activities.jsonl', encoding='utf-8') if l.strip()]
        rng = random.Random(hashlib.sha256(f'{seed}:c2:{l1}'.encode()).hexdigest())
        multi = [x for x in acts if len(x['members']) >= 2]
        donors = [x for x in acts if len(x['members']) >= 3]
        want = max(2, round(len(multi) * 0.08)) if len(multi) >= 4 and donors else 0
        touched, tries = set(), 0
        while len([k for k in keylines if k['c2_lane'] == l2]) < want and tries < want * 30:
            tries += 1
            src = rng.choice(donors)
            if src['aid'] in touched or len(src['members']) < 3:
                continue
            uid = rng.choice(src['members'])
            r = rows[uid]

            def far(t):
                if t['aid'] == src['aid'] or t['aid'] in touched:
                    return False
                trs = [rows[u] for u in t['members']]
                if first_country(r):
                    return all(first_country(x) and first_country(x) != first_country(r) for x in trs)
                return all(x['activity'] != r['activity'] and x['doc_id'] != r['doc_id'] and
                           (not r['counterpart'] or x['counterpart'] != r['counterpart']) for x in trs)
            targets = [t for t in multi if far(t)]
            if not targets:
                continue
            dst = rng.choice(targets)
            src['members'].remove(uid)
            dst['members'].insert(rng.randrange(0, len(dst['members']) + 1), uid)
            touched |= {src['aid'], dst['aid']}
            keylines.append(dict(c2_lane=l2, uid=uid, true_aid=src['aid'], planted_aid=dst['aid']))
        os.makedirs(F2 + '/given')
        shutil.copyfile(P + '/lanes/COMMON_consolidate_v1.md', F2 + '/given/COMMON_consolidate_v1.md')
        shutil.copyfile(P + '/lanes/COMMON_mergeaudit_v1.md', F2 + '/given/COMMON_mergeaudit_v1.md')
        shutil.copyfile(P + '/scripts/check_mergeaudit.py', F2 + '/given/check_mergeaudit.py')
        shutil.copyfile(F1 + '/given/rows.jsonl', F2 + '/given/rows.jsonl')
        open(F2 + '/given/RELEASE', 'w').write('mergeaudit-v1\n')
        with open(F2 + '/given/activities_to_check.jsonl', 'w', encoding='utf-8') as f:
            f.writelines(json.dumps({k: x[k] for k in ('aid', 'label', 'members', 'basis', 'umbrella_of')}, ensure_ascii=False) + '\n' for x in acts)
        open(F2 + '/BRIEF.md', 'w', encoding='utf-8').write(
            f'# Merge-auditing lane {l2} (wave c2, contract mergeaudit-v1; supervisor: the project session)\n\n'
            f'Your folder: `{F2}/`. You write only inside it and read nothing outside it.\n\n'
            f'Read `{F2}/given/COMMON_mergeaudit_v1.md` completely before anything else; it is your contract and binds you. It tells '
            f'you which other file in `given/` to read next.\n\n'
            f'Your work: {len(acts)} activities in `{F2}/given/activities_to_check.jsonl` ({len(multi)} with two or more members) over '
            f'{len(rows)} rows in `{F2}/given/rows.jsonl`.\n\n'
            f'Hand in, in your folder: `findings.jsonl`, `should_merge.tsv`, `REPORT.md` (last line `mergeaudit: complete` or '
            f'`mergeaudit: incomplete <reason>`), `ROUNDS.md`. Before finishing run `python3 -I given/check_mergeaudit.py` here until it '
            f'prints `CHECK PASS`.\n')
        made += 1
    if keylines:
        have = set()
        if os.path.exists(a.key):
            have = {(k['c2_lane'], k['uid']) for k in map(json.loads, open(a.key, encoding='utf-8'))}
        with open(a.key, 'a', encoding='utf-8') as f:
            f.writelines(json.dumps(k, ensure_ascii=False) + '\n' for k in keylines if (k['c2_lane'], k['uid']) not in have)
        os.chmod(a.key, 0o600)
    print(f'c2 lanes made {made}; already there {kept}; c1 lanes not done yet {skipped}; rows moved on purpose {len(keylines)}')


if __name__ == '__main__':
    main()
