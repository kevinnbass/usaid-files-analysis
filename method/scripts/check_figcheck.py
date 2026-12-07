#!/usr/bin/env python3
"""Check a figure-check lane's hand-in. Run in the lane folder: python3 -I given/check_figcheck.py  (or with the folder as argument)."""
import csv, json, os, sys
lane = sys.argv[1] if len(sys.argv) > 1 else '.'
els = [r['element'] for r in csv.DictReader(open(os.path.join(lane, 'given/figure_elements.tsv'), newline='', encoding='utf-8'), delimiter='\t')]
fails, seen = [], set()
p = os.path.join(lane, 'verdicts.jsonl')
if not os.path.exists(p):
    fails.append('verdicts.jsonl is missing')
else:
    for ln, line in enumerate(open(p, encoding='utf-8'), 1):
        if not line.strip():
            continue
        try:
            v = json.loads(line)
        except ValueError as e:
            fails.append(f'line {ln}: not JSON ({e})'); continue
        if v.get('element') not in els:
            fails.append(f'line {ln}: {v.get("element")!r} is not an element'); continue
        if v['element'] in seen:
            fails.append(f'line {ln}: {v["element"]} has a second verdict'); continue
        seen.add(v['element'])
        if v.get('verdict') not in ('ok', 'wrong', 'unsupported', 'cannot_check'):
            fails.append(f'line {ln}: verdict {v.get("verdict")!r}')
        if not str(v.get('checked_against', '')).strip():
            fails.append(f'line {ln}: checked_against is empty')
        if v.get('verdict') != 'ok' and len(str(v.get('why', '')).strip()) < 15:
            fails.append(f'line {ln}: a verdict other than ok needs why')
        if v.get('verdict') == 'wrong' and not str(v.get('should_be', '')).strip():
            fails.append(f'line {ln}: wrong needs should_be')
    for e in els:
        if e not in seen:
            fails.append(f'no verdict for {e}')
p = os.path.join(lane, 'other_findings.jsonl')
if not os.path.exists(p):
    fails.append('other_findings.jsonl is missing (an empty file is a valid answer)')
else:
    for ln, line in enumerate(open(p, encoding='utf-8'), 1):
        if not line.strip():
            continue
        try:
            v = json.loads(line)
        except ValueError as e:
            fails.append(f'other_findings line {ln}: not JSON ({e})'); continue
        if v.get('severity') not in ('error', 'qualification', 'note') or not str(v.get('finding', '')).strip() or not str(v.get('where', '')).strip():
            fails.append(f'other_findings line {ln}: needs where, severity (error, qualification, note) and finding')
p = os.path.join(lane, 'recount.tsv')
if not os.path.exists(p):
    fails.append('recount.tsv is missing')
else:
    rr = list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
    if not rr or set(rr[0]) != {'test', 'grade', 'count'}:
        fails.append('recount.tsv needs the header test, grade, count')
    elif any(not r['count'].strip().isdigit() for r in rr):
        fails.append('recount.tsv: every count is a whole number')
for f in fails[:60]:
    print('FAIL', f)
print(f'elements {len(els)}; verdicts {len(seen)}')
print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
sys.exit(0 if not fails else 1)
