#!/usr/bin/env python3
"""Build the adjudicating lanes of wave x3 (contract lanes/COMMON_adjudicate_v1.md) from the scored audit wave x2.

Run:  python3 -I scripts/make_adjudicate_lanes.py [--wave-dir DIR] [--budget 35000] [--max-items 90] [--key FILE]

Items: every audit finding on an unaltered row whose verdict is not `ok` (data/rows/x2_findings.jsonl, with the first
reader's row from data/rows/x1_rows.jsonl), and every row the auditors added (data/rows/x2_added_rows.jsonl). Items are packed
in document order into lanes of about --budget words of document text and at most --max-items items; each lane gets the texts
of the documents its items name (the part given to the audit lane the item came from).
Planted items, so the adjudicators can be scored: (a) made-up findings on rows the auditor passed as ok, proposing a change
the page does not support (right decision: uphold_row); (b) added rows with one field altered (right decision: amend or
reject). The key goes to data/keys/x3_plants.jsonl, which the lanes cannot read. A lane folder that exists is left as it is.
"""
import argparse, collections, csv, hashlib, json, os, random, re, runpy, shutil

P = '.'
X2 = './lanes_work/x2'
X3 = './lanes_work/x3'
KEYS = P + '/data/keys'
TAIL = {'T1': 'a request to a platform company to act on content or accounts',
        'T2': 'tracking of what accounts, pages or outlets say',
        'T3': 'messaging paid for to shape what an audience believes',
        'T4': 'assistance aimed at political actors or a political outcome abroad',
        'T5': "effort spent on USAID's own reputation or visibility",
        'T6': 'the activity reaching audiences in the United States'}


def words(s):
    return len(s.split())


def lane_dir(lane):
    """An audit lane's folder: wave x2, or x2b for the second audit of three lanes."""
    return f'./lanes_work/x2b/{lane}' if lane.startswith('x2b_') else f'{X2}/{lane}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--wave-dir', default=X3)
    ap.add_argument('--budget', type=int, default=35000)
    ap.add_argument('--max-items', type=int, default=90)
    ap.add_argument('--key', default=KEYS + '/x3_plants.jsonl')
    a = ap.parse_args()
    plant = runpy.run_path(P + '/scripts/make_audit_lanes.py', run_name='lib')['plant']
    seed = open(KEYS + '/x2_seed.txt').read().strip()
    rows = {}
    for l in open(P + '/data/rows/x1_rows.jsonl', encoding='utf-8'):
        r = json.loads(l); rows[r['uid']] = r
    findings = [json.loads(l) for l in open(P + '/data/rows/x2_findings.jsonl', encoding='utf-8')]
    added = [json.loads(l) for l in open(P + '/data/rows/x2_added_rows.jsonl', encoding='utf-8')]
    order = {}
    for i, r in enumerate(csv.DictReader(open(P + '/data/record/official_listing.tsv', newline=''), delimiter='\t')):
        order[r['id']] = i
    # group real items by (x2 lane, doc)
    groups = collections.defaultdict(lambda: dict(items=[], ok=[]))
    for f in findings:
        row = rows[f['uid']]
        g = groups[(f['lane'], row['doc_id'])]
        if f['verdict'] == 'ok':
            if not f.get('from_planted'):
                g['ok'].append(row)
        elif f['verdict'] == 'unaudited':   # its auditor passed an altered copy: nobody has really checked this row
            g['items'].append(dict(item_id='U-' + f['uid'], kind='added_row', row={k: v for k, v in row.items() if k not in ('lane', 'release')}))
        else:
            g['items'].append(dict(item_id='F-' + f['uid'], kind='finding', row={k: v for k, v in row.items() if k not in ('lane', 'release')},
                                   finding={k: v for k, v in f.items() if k != 'lane'}))
    for r in added:
        g = groups[(r['lane'], r['doc_id'])]
        g['items'].append(dict(item_id='A-' + r['uid'], kind='added_row', row={k: v for k, v in r.items() if k not in ('lane', 'release')}))
    keys = sorted((k for k in groups if groups[k]['items']), key=lambda k: (order.get(k[1], 1e9), k[0]))
    lanes, cur = [], dict(groups=[], words=0, n=0)
    for k in keys:
        path = f'{lane_dir(k[0])}/given/docs/{k[1]}.txt'
        w = words(open(path, encoding='utf-8').read())
        n = len(groups[k]['items'])
        if cur['groups'] and (cur['words'] + w > a.budget or cur['n'] + n > a.max_items):
            lanes.append(cur); cur = dict(groups=[], words=0, n=0)
        cur['groups'].append(k); cur['words'] += w; cur['n'] += n
    if cur['groups']:
        lanes.append(cur)
    os.makedirs(a.wave_dir, exist_ok=True)
    keylines, made, kept = [], 0, 0
    for i, lane in enumerate(lanes, 1):
        name = f'x3_{i:02d}'
        F = f'{a.wave_dir}/{name}'
        if os.path.exists(F):
            kept += 1
            continue
        rng = random.Random(hashlib.sha256(f'{seed}:x3:{name}'.encode()).hexdigest())
        items, oks, docs = [], [], collections.OrderedDict()
        for k in lane['groups']:
            items += [json.loads(json.dumps(x)) for x in groups[k]['items']]
            oks += groups[k]['ok']
            docs.setdefault(k[1], []).append(f'{lane_dir(k[0])}/given/docs/{k[1]}.txt')
        # (b) altered added rows
        addeds = [x for x in items if x['kind'] == 'added_row']
        if len(addeds) >= 4:
            copies = [dict(x['row']) for x in addeds]
            for kk in plant(copies, rng, name)[:max(1, len(addeds) // 12)]:
                it = next(x for x in addeds if x['row']['uid'] == kk['uid'])
                alt = next(c for c in copies if c['uid'] == kk['uid'])
                it['row'] = alt
                keylines.append(dict(x3_lane=name, item_id=it['item_id'], kind='altered_added', field=kk['field'], true=kk['true'], planted=kk['planted']))
        # (a) made-up findings on rows the auditor passed
        countries = sorted({c.strip() for r in oks for c in r.get('country', '').split(';') if c.strip() and c.strip() != 'global'})
        rng.shuffle(oks)
        want, got = max(2, round(len(items) * 0.05)), 0
        for r in oks:
            if got >= want:
                break
            kind = ['grade', 'test', 'country'][got % 3]
            ev = re.sub(r'\s+', ' ', r['quote']).strip()[:160]
            ws = ev.split(' ')
            a0 = rng.randrange(0, max(1, len(ws) - 9))
            snip = ' '.join(ws[a0:a0 + rng.randrange(5, 10)]).strip(' ,;:.')   # the reason quotes the row, as real findings do
            base = dict(uid=r['uid'], what_ok='yes', grade_should_be='', activity_should_be='', tests_not_shown=[], tests_missing=[],
                        fields_wrong=[], correction={}, evidence=ev, evidence_page=r['page'])
            if kind == 'grade' and r['grade'] in ('B_done', 'C_proposed', 'D_discussed'):
                f = dict(base, verdict='error', grade_should_be='A_funded', correction={'grade': 'A_funded'},
                         reason=f"'{snip}' shows USAID paying for this; the grade should be A_funded.")
                true, planted, field = r['grade'], 'A_funded', 'grade'
            elif kind == 'test' and not r['tests']:
                t = rng.choice(sorted(TAIL))
                f = dict(base, verdict='qualification', tests_missing=[t], correction={'tests': [t]},
                         reason=f"'{snip}' also shows {TAIL[t]}; {t} should be listed.")
                true, planted, field = [], [t], 'tests'
            elif kind == 'country' and r.get('country', '').strip() and len(countries) > 1:
                other = rng.choice([c for c in countries if c != r['country'].strip()])
                f = dict(base, verdict='error', fields_wrong=['country'], correction={'country': other},
                         reason=f"'{snip}' concerns {other}; the page places this activity there, not in {r['country']}.")
                true, planted, field = r['country'], other, 'country'
            else:
                continue
            item_id = 'F-' + r['uid']
            items.append(dict(item_id=item_id, kind='finding', row={k: v for k, v in r.items() if k not in ('lane', 'release')}, finding=f))
            keylines.append(dict(x3_lane=name, item_id=item_id, kind='made_up_finding', field=field, true=true, planted=planted))
            got += 1
        items.sort(key=lambda x: (order.get(x['row']['doc_id'], 1e9), x['row'].get('page', 0), x['item_id']))
        os.makedirs(F + '/given/docs')
        with open(F + '/given/docs_index.tsv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, delimiter='\t')
            w.writerow(['doc_id', 'file', 'words'])
            for d, paths in docs.items():
                text = '\n'.join(dict.fromkeys(open(p, encoding='utf-8').read() for p in dict.fromkeys(paths)))   # same text once
                open(f'{F}/given/docs/{d}.txt', 'w', encoding='utf-8').write(text)
                w.writerow([d, f'{d}.txt', words(text)])
        for src in ('COMMON_extract_v1.md', 'ADDENDUM_extract_v1_1.md', 'COMMON_audit_v1.md', 'ADDENDUM_audit_v1_1.md', 'COMMON_adjudicate_v1.md'):
            shutil.copyfile(f'{P}/lanes/{src}', f'{F}/given/{src}')
        shutil.copyfile(P + '/scripts/check_adjudicate.py', F + '/given/check_adjudicate.py')
        open(F + '/given/RELEASE', 'w').write('adjudicate-v1\n')
        with open(F + '/given/items.jsonl', 'w', encoding='utf-8') as f:
            f.writelines(json.dumps(x, ensure_ascii=False) + '\n' for x in items)
        nf = sum(1 for x in items if x['kind'] == 'finding')
        open(F + '/BRIEF.md', 'w', encoding='utf-8').write(
            f'# Adjudicating lane {name} (wave x3, contract adjudicate-v1; supervisor: the project session)\n\n'
            f'Your folder: `{F}/`. You write only inside it and read nothing outside it.\n\n'
            f'Read `{F}/given/COMMON_adjudicate_v1.md` completely before anything else; it is your contract and binds you. It tells '
            f'you which other files in `given/` to read next.\n\n'
            f'Your work: {len(items)} items in `{F}/given/items.jsonl` ({nf} findings to settle, {len(items) - nf} added rows to check), '
            f'against {len(docs)} documents in `{F}/given/docs/`.\n\n'
            f'Hand in, in your folder: `decisions.jsonl`, `REPORT.md` (last line `adjudication: complete` or '
            f'`adjudication: incomplete <reason>`), `ROUNDS.md`. Before finishing run `python3 -I given/check_adjudicate.py` here '
            f'until it prints `CHECK PASS`.\n')
        made += 1
    if keylines:
        have = set()
        if os.path.exists(a.key):
            have = {(k['x3_lane'], k['item_id']) for k in map(json.loads, open(a.key, encoding='utf-8'))}
        with open(a.key, 'a', encoding='utf-8') as f:
            f.writelines(json.dumps(k, ensure_ascii=False) + '\n' for k in keylines if (k['x3_lane'], k['item_id']) not in have)
        os.chmod(a.key, 0o600)
    real = sum(len(groups[k]['items']) for k in keys)
    print(f'real items {real} (findings {sum(1 for k in keys for x in groups[k]["items"] if x["kind"] == "finding")}, added rows '
          f'{sum(1 for k in keys for x in groups[k]["items"] if x["kind"] == "added_row")}); lanes {len(lanes)} (made {made}, already there {kept}); '
          f'planted items {len(keylines)}')


if __name__ == '__main__':
    main()
