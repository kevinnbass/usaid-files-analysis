#!/usr/bin/env python3
"""Machine check of a merge-auditing lane's hand-in (contract lanes/COMMON_mergeaudit_v1.md).

Run inside a lane folder:  python3 -I given/check_mergeaudit.py   (or: python3 -I scripts/check_mergeaudit.py <lane folder>)
Checks findings.jsonl (exactly one finding per activity of given/activities_to_check.jsonl that has two or more members;
wrong members are members of that activity, each with a reason) and should_merge.tsv (header, two different real ids, shared
words given). Prints each failure and a last line `CHECK PASS` or `CHECK FAIL <n>`; exit 0 or 1. Changes nothing.
"""
import csv, json, os, sys


def main():
    lane = sys.argv[1] if len(sys.argv) > 1 else '.'
    fails = []
    acts = {}
    for l in open(os.path.join(lane, 'given/activities_to_check.jsonl'), encoding='utf-8'):
        if l.strip():
            a = json.loads(l); acts[a['aid']] = a
    multi = {k for k, a in acts.items() if len(a['members']) >= 2}
    seen = set()
    fp = os.path.join(lane, 'findings.jsonl')
    if not os.path.exists(fp):
        fails.append('findings.jsonl is missing')
    else:
        for ln, line in enumerate(open(fp, encoding='utf-8'), 1):
            if not line.strip():
                continue
            w = f'findings.jsonl line {ln}'
            try:
                f = json.loads(line)
            except ValueError as e:
                fails.append(f'{w}: not JSON ({e})'); continue
            miss = [k for k in ('aid', 'verdict', 'wrong_members', 'label_ok') if k not in f]
            if miss:
                fails.append(f'{w}: missing fields {miss}'); continue
            if f['aid'] not in multi:
                fails.append(f'{w}: {f["aid"]!r} is not an activity with two or more members'); continue
            if f['aid'] in seen:
                fails.append(f'{w}: {f["aid"]} has a second finding'); continue
            seen.add(f['aid'])
            if f['verdict'] not in ('ok', 'wrong_members'):
                fails.append(f'{w}: verdict {f["verdict"]!r}')
            if f['label_ok'] not in ('yes', 'no'):
                fails.append(f'{w}: label_ok must be yes or no')
            wm = f['wrong_members']
            if not isinstance(wm, list):
                fails.append(f'{w}: wrong_members must be a list'); continue
            if (f['verdict'] == 'ok') != (len(wm) == 0):
                fails.append(f'{w}: verdict and wrong_members disagree')
            mem = set(acts[f['aid']]['members'])
            for x in wm:
                if not isinstance(x, dict) or x.get('uid') not in mem:
                    fails.append(f'{w}: a wrong member must be {{"uid", "why"}} with a uid of this activity')
                elif not str(x.get('why', '')).strip():
                    fails.append(f'{w}: {x["uid"]} has no why')
            if isinstance(wm, list) and len(wm) >= len(mem) and mem:
                fails.append(f'{w}: every member is listed as wrong; list the smaller part only')
        for a in sorted(multi - seen):
            fails.append(f'findings.jsonl: no finding for {a}')
    sp = os.path.join(lane, 'should_merge.tsv')
    pairs = 0
    if not os.path.exists(sp):
        fails.append('should_merge.tsv is missing (it may hold only its header)')
    else:
        rd = csv.DictReader(open(sp, newline='', encoding='utf-8'), delimiter='\t')
        if rd.fieldnames != ['aid_1', 'aid_2', 'shared_words']:
            fails.append(f'should_merge.tsv: header must be aid_1, aid_2, shared_words (is {rd.fieldnames})')
        else:
            for r in rd:
                pairs += 1
                if r['aid_1'] not in acts or r['aid_2'] not in acts or r['aid_1'] == r['aid_2']:
                    fails.append(f'should_merge.tsv: {r["aid_1"]!r}, {r["aid_2"]!r} are not two of the activities')
                elif not (r['shared_words'] or '').strip():
                    fails.append(f'should_merge.tsv: {r["aid_1"]}, {r["aid_2"]} give no shared words')
    for x in fails[:80]:
        print('FAIL', x)
    if len(fails) > 80:
        print(f'... and {len(fails) - 80} more')
    print(f'activities with several members {len(multi)}; findings {len(seen)}; should-merge pairs {pairs}')
    print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
