#!/usr/bin/env python3
"""Machine check of a lane's hand-in in wave c4 (contract mergeaudit-v1 + lanes/ADDENDUM_mergeaudit_additions_v1.md).

Run inside a lane folder:  python3 -I given/check_mergeaudit_additions.py
            or:            python3 -I scripts/check_mergeaudit_additions.py <lane folder>
Checks findings.jsonl (exactly one finding per activity of given/activities_to_check.jsonl that has two or more members; verdict
and wrong_members agree; every wrong member is one of that activity's added_members, with a why that quotes inside double
quotation marks at least one passage of three words or more, each found again in that member's row) and should_merge.tsv
(header; two different real activities; shared_words quoting passages found in a member row of each side). White space, curly
quotes, dashes, soft hyphens and case are ignored when passages are found again. Prints each failure and a last line
`CHECK PASS` or `CHECK FAIL <n>`; exit 0 or 1. Changes nothing.
"""
import csv, json, os, re, sys, unicodedata

FIELDS = ('quote', 'quote2', 'what', 'usaid_unit', 'counterpart', 'country', 'period_printed', 'amount_printed', 'award_printed', 'doc_title')


def norm(s):
    s = unicodedata.normalize('NFKC', str(s or '')).replace('­', '')
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-')
    s = re.sub(r'-\s*\n\s*', '', s)
    return re.sub(r'\s+', ' ', s).strip().lower()


def quoted(s):
    """Passages inside double quotation marks (straight or curly), as normalised text."""
    s = str(s or '').replace('“', '"').replace('”', '"')
    return [norm(x) for x in re.findall(r'"([^"]+)"', s)]


def main():
    lane = sys.argv[1] if len(sys.argv) > 1 else '.'
    fails = []
    rows = {}
    for l in open(os.path.join(lane, 'given/rows.jsonl'), encoding='utf-8'):
        if l.strip():
            r = json.loads(l); rows[r['uid']] = ' | '.join(norm(r.get(k, '')) for k in FIELDS if r.get(k))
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
            added = set(acts[f['aid']].get('added_members') or [])
            mem = set(acts[f['aid']]['members'])
            for x in wm:
                if not isinstance(x, dict) or x.get('uid') not in mem:
                    fails.append(f'{w}: a wrong member must be {{"uid", "why"}} with a uid of this activity'); continue
                if x['uid'] not in added:
                    fails.append(f'{w}: {x["uid"]} is not an added member; list only added members'); continue
                qs = [q for q in quoted(x.get('why', '')) if len(q.split()) >= 3]
                if not qs:
                    fails.append(f'{w}: the why of {x["uid"]} quotes no passage of three words or more in double quotation marks')
                for q in qs:
                    if q not in rows.get(x['uid'], ''):
                        fails.append(f'{w}: the why of {x["uid"]} quotes words that are not in its row: {q[:80]!r}')
                if len(str(x.get('why', '')).split()) > 40:
                    fails.append(f'{w}: the why of {x["uid"]} is longer than thirty words')
            if wm and len(wm) >= len(mem):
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
                    fails.append(f'should_merge.tsv: {r["aid_1"]!r}, {r["aid_2"]!r} are not two of the activities'); continue
                qs = [q for q in quoted(r['shared_words']) if len(q.split()) >= 2]
                t1 = [rows.get(u, '') for u in acts[r['aid_1']]['members']]
                t2 = [rows.get(u, '') for u in acts[r['aid_2']]['members']]
                if not any(q in t for q in qs for t in t1) or not any(q in t for q in qs for t in t2):
                    fails.append(f'should_merge.tsv: {r["aid_1"]}, {r["aid_2"]}: shared_words must quote, in double quotation marks, words standing in a row of each side')
                for q in qs:
                    if not any(q in t for t in t1 + t2):
                        fails.append(f'should_merge.tsv: {r["aid_1"]}, {r["aid_2"]}: quoted words stand in no row of either side: {q[:80]!r}')
    for x in fails[:80]:
        print('FAIL', x)
    if len(fails) > 80:
        print(f'... and {len(fails) - 80} more')
    print(f'activities with several members {len(multi)}; findings {len(seen)}; should-merge pairs {pairs}')
    print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
