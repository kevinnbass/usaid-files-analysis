#!/usr/bin/env python3
"""Check an activity-check lane's hand-in. Run in the lane folder: python3 -I given/check_actcheck.py  (or with the folder as argument)."""
import json, os, sys
lane = sys.argv[1] if len(sys.argv) > 1 else '.'
items = [json.loads(l)['item'] for l in open(os.path.join(lane, 'given/items.jsonl'), encoding='utf-8') if l.strip()]
V = ('quote_not_on_page', 'not_usaid', 'test_not_shown', 'grade_too_high', 'grade_too_low', 'stands')
G = ('A_funded', 'B_done', 'C_proposed', 'D_discussed')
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
        if v.get('item') not in items:
            fails.append(f'line {ln}: {v.get("item")!r} is not one of your items'); continue
        if v['item'] in seen:
            fails.append(f'line {ln}: {v["item"]} has a second verdict'); continue
        seen.add(v['item'])
        vd = v.get('verdict')
        if vd not in V:
            fails.append(f'line {ln}: verdict {vd!r}'); continue
        if vd != 'stands' and len(str(v.get('why', '')).strip()) < 15:
            fails.append(f'line {ln}: a verdict other than stands needs why')
        if vd in ('grade_too_high', 'grade_too_low') and v.get('should_be') not in G:
            fails.append(f'line {ln}: {vd} needs should_be = one of the four grades')
        if vd == 'test_not_shown' and v.get('should_be') not in ('none', 'T1', 'T2', 'T3', 'T4', 'T5', 'T6'):
            fails.append(f'line {ln}: test_not_shown needs should_be = a test code or none')
        if vd == 'stands' and v.get('fair') not in ('yes', 'strained'):
            fails.append(f'line {ln}: stands needs fair = yes or strained')
        if vd == 'stands' and v.get('fair') == 'strained' and len(str(v.get('fair_why', '')).strip()) < 10:
            fails.append(f'line {ln}: strained needs fair_why')
    for i in items:
        if i not in seen:
            fails.append(f'no verdict for {i}')
for f in fails[:60]:
    print('FAIL', f)
print(f'items {len(items)}; verdicts {len(seen)}')
print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
sys.exit(0 if not fails else 1)
