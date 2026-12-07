#!/usr/bin/env python3
"""Check a label-check lane's hand-in. Run in the lane folder: python3 -I given/check_labelcheck.py  (or with the folder as argument)."""
import json, os, sys
lane = sys.argv[1] if len(sys.argv) > 1 else '.'
items = [json.loads(l)['item'] for l in open(os.path.join(lane, 'given/items.jsonl'), encoding='utf-8') if l.strip()]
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
        if vd not in ('wrong_detail', 'overstates', 'unclear', 'faithful'):
            fails.append(f'line {ln}: verdict {vd!r}'); continue
        if vd != 'faithful':
            if len(str(v.get('why', '')).strip()) < 15:
                fails.append(f'line {ln}: a verdict other than faithful needs why')
            b = str(v.get('better_label', '')).strip()
            if not (10 <= len(b) <= 110):
                fails.append(f'line {ln}: better_label must be 10 to 110 characters (it is {len(b)})')
    for i in items:
        if i not in seen:
            fails.append(f'no verdict for {i}')
for f in fails[:60]:
    print('FAIL', f)
print(f'items {len(items)}; verdicts {len(seen)}')
print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
sys.exit(0 if not fails else 1)
