#!/usr/bin/env python3
"""Machine check of a consolidating lane's hand-in (contract lanes/COMMON_consolidate_v1.md).

Run inside a lane folder:  python3 -I given/check_consolidate.py   (or: python3 -I scripts/check_consolidate.py <lane folder>)
Checks activities.jsonl (every uid of given/rows.jsonl in exactly one activity, ids unique, label and basis as required,
umbrella_of naming real ids) and maybe_same.tsv (header, real ids). Prints each failure and a last line `CHECK PASS` or
`CHECK FAIL <n>`; exit 0 or 1. Changes nothing.
"""
import csv, json, os, re, sys


def main():
    lane = sys.argv[1] if len(sys.argv) > 1 else '.'
    fails = []
    uids = [json.loads(l)['uid'] for l in open(os.path.join(lane, 'given/rows.jsonl'), encoding='utf-8') if l.strip()]
    want = set(uids)
    seen, aids, umb = {}, set(), []
    ap = os.path.join(lane, 'activities.jsonl')
    if not os.path.exists(ap):
        fails.append('activities.jsonl is missing')
    else:
        for ln, line in enumerate(open(ap, encoding='utf-8'), 1):
            if not line.strip():
                continue
            w = f'activities.jsonl line {ln}'
            try:
                a = json.loads(line)
            except ValueError as e:
                fails.append(f'{w}: not JSON ({e})'); continue
            miss = [k for k in ('aid', 'label', 'members', 'basis', 'umbrella_of') if k not in a]
            if miss:
                fails.append(f'{w}: missing fields {miss}'); continue
            if not isinstance(a['aid'], str) or not re.fullmatch(r'a\d{3,4}', a['aid']):
                fails.append(f'{w}: aid {a["aid"]!r} must look like a001'); continue
            if a['aid'] in aids:
                fails.append(f'{w}: aid {a["aid"]} is used twice')
            aids.add(a['aid'])
            if not isinstance(a['label'], str) or not a['label'].strip() or len(a['label'].split()) > 15:
                fails.append(f'{w}: label must be one to fifteen words')
            if not isinstance(a['members'], list) or not a['members']:
                fails.append(f'{w}: members must be a non-empty list'); continue
            for u in a['members']:
                if u not in want:
                    fails.append(f'{w}: {u!r} is not one of your rows')
                elif u in seen:
                    fails.append(f'{w}: {u} is already in {seen[u]}')
                else:
                    seen[u] = a['aid']
            if len(a['members']) >= 2 and not str(a['basis']).strip():
                fails.append(f'{w}: an activity with several members needs a basis')
            if len(str(a['basis']).split()) > 70:
                fails.append(f'{w}: basis is longer than sixty words')
            if not isinstance(a['umbrella_of'], list):
                fails.append(f'{w}: umbrella_of must be a list')
            else:
                umb.append((w, a['aid'], a['umbrella_of']))
        for u in uids:
            if u not in seen:
                fails.append(f'activities.jsonl: {u} is in no activity')
        for w, aid, lst in umb:
            for x in lst:
                if x not in aids or x == aid:
                    fails.append(f'{w}: umbrella_of names {x!r}, which is not another activity of yours')
    mp = os.path.join(lane, 'maybe_same.tsv')
    pairs = 0
    if not os.path.exists(mp):
        fails.append('maybe_same.tsv is missing (it may hold only its header)')
    else:
        rd = csv.DictReader(open(mp, newline='', encoding='utf-8'), delimiter='\t')
        if rd.fieldnames != ['aid_1', 'aid_2', 'why_unsure']:
            fails.append(f'maybe_same.tsv: header must be aid_1, aid_2, why_unsure (is {rd.fieldnames})')
        else:
            for r in rd:
                pairs += 1
                if r['aid_1'] not in aids or r['aid_2'] not in aids or r['aid_1'] == r['aid_2']:
                    fails.append(f'maybe_same.tsv: {r["aid_1"]!r}, {r["aid_2"]!r} are not two activities of yours')
    for x in fails[:80]:
        print('FAIL', x)
    if len(fails) > 80:
        print(f'... and {len(fails) - 80} more')
    print(f'rows {len(uids)}; activities {len(aids)}; maybe-same pairs {pairs}')
    print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
