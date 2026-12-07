#!/usr/bin/env python3
"""Check a doubt-check lane's hand-in (contract doubt-v1).
Run in the lane folder: python3 -I given/check_doubt.py   (or with the lane folder as argument). Changes nothing.
Every item needs one verdict; a `shown` verdict needs evidence that stands, word for word, on the page it names in
given/pages/<item>.txt (white space, line-end hyphens, non-breaking spaces and soft hyphens are ignored, nothing else)."""
import json, os, re, sys, unicodedata

lane = sys.argv[1] if len(sys.argv) > 1 else '.'
G = ('A_funded', 'B_done', 'C_proposed', 'D_discussed')
MARK = re.compile(r'^===== page (\d+) \[[^\]]*\] =====$', re.M)


def flat(t):
    t = unicodedata.normalize('NFC', t).replace(' ', ' ').replace('­', '')
    return re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', t)).strip()


def pages(path):
    text = open(path, encoding='utf-8').read()
    out, ms = {}, list(MARK.finditer(text))
    for i, m in enumerate(ms):
        out.setdefault(int(m.group(1)), []).append(text[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(text)])
    return {k: '\n'.join(v) for k, v in out.items()}


def on_page(body, words):
    return flat(words) in flat(body) or re.sub(r'\s+', ' ', words).strip() in re.sub(r'\s+', ' ', body)


items = {}
for l in open(os.path.join(lane, 'given/items.jsonl'), encoding='utf-8'):
    if l.strip():
        d = json.loads(l)
        items[d['item']] = d
fails, seen, counts = [], set(), {'shown': 0, 'not_shown': 0}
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
        it = v.get('item')
        if it not in items:
            fails.append(f'line {ln}: {it!r} is not one of your items'); continue
        if it in seen:
            fails.append(f'line {ln}: {it} has a second verdict'); continue
        seen.add(it)
        vd = v.get('verdict')
        if items[it].get('kind') == 'grade':              # a grade item (wave u3): is the row's grade the one its page supports
            if vd not in ('grade_right', 'grade_wrong'):
                fails.append(f'line {ln}: {it}: a grade item needs verdict grade_right or grade_wrong, not {vd!r}'); continue
            counts[vd] = counts.get(vd, 0) + 1
            if len(str(v.get('reason', '')).strip()) < 15:
                fails.append(f'line {ln}: {it}: reason is missing or too short')
            if vd == 'grade_right':
                continue
            if v.get('right_grade') not in G or v.get('right_grade') == items[it].get('grade'):
                fails.append(f'line {ln}: {it}: grade_wrong needs right_grade = one of the four grades, other than the grade the row has'); continue
            ev = str(v.get('evidence', ''))
            if not 20 <= len(ev.strip()) <= 400:
                fails.append(f'line {ln}: {it}: grade_wrong needs evidence of 20 to 400 characters (has {len(ev.strip())})'); continue
            try:
                pg = int(v.get('evidence_page'))
            except (TypeError, ValueError):
                fails.append(f'line {ln}: {it}: grade_wrong needs evidence_page, a page number'); continue
            bodies = pages(os.path.join(lane, 'given/pages', it + '.txt'))
            if pg not in bodies:
                fails.append(f'line {ln}: {it}: page {pg} is not in given/pages/{it}.txt (it holds page {", ".join(map(str, sorted(bodies)))})'); continue
            if not on_page(bodies[pg], ev):
                fails.append(f'line {ln}: {it}: evidence is not on page {pg} word for word')
            continue
        if vd not in ('shown', 'not_shown'):
            fails.append(f'line {ln}: {it}: verdict {vd!r} is not shown or not_shown'); continue
        counts[vd] += 1
        if len(str(v.get('reason', '')).strip()) < 15:
            fails.append(f'line {ln}: {it}: reason is missing or too short')
        if vd == 'not_shown':
            continue
        ev = str(v.get('evidence', ''))
        if not 20 <= len(ev.strip()) <= 400:
            fails.append(f'line {ln}: {it}: shown needs evidence of 20 to 400 characters (has {len(ev.strip())})'); continue
        try:
            pg = int(v.get('evidence_page'))
        except (TypeError, ValueError):
            fails.append(f'line {ln}: {it}: shown needs evidence_page, a page number'); continue
        bodies = pages(os.path.join(lane, 'given/pages', it + '.txt'))
        if pg not in bodies:
            fails.append(f'line {ln}: {it}: page {pg} is not in given/pages/{it}.txt (it holds page {", ".join(map(str, sorted(bodies)))})'); continue
        if not on_page(bodies[pg], ev):
            fails.append(f'line {ln}: {it}: evidence is not on page {pg} word for word')
        if v.get('fit') not in ('plain', 'strained'):
            fails.append(f'line {ln}: {it}: shown needs fit = plain or strained')
        if v.get('fit') == 'strained' and len(str(v.get('fit_why', '')).strip()) < 10:
            fails.append(f'line {ln}: {it}: strained needs fit_why')
        if v.get('grade_right') not in ('yes', 'no'):
            fails.append(f'line {ln}: {it}: shown needs grade_right = yes or no')
        if v.get('grade_right') == 'no' and v.get('right_grade') not in G:
            fails.append(f'line {ln}: {it}: grade_right no needs right_grade = one of the four grades')
        if v.get('grade_right') == 'no' and v.get('right_grade') == items[it].get('grade'):
            fails.append(f'line {ln}: {it}: grade_right is no but right_grade is the grade the row already has')
        if items[it]['test'] == 'T3' and v.get('attribution') not in ('shown', 'not_shown', 'not_stated'):
            fails.append(f'line {ln}: {it}: a shown T3 needs attribution = shown, not_shown or not_stated')
    for i in items:
        if i not in seen:
            fails.append(f'no verdict for {i}')
for f in fails[:60]:
    print('FAIL', f)
print(f'items {len(items)}; verdicts {len(seen)}; ' + '; '.join(f'{k} {v}' for k, v in counts.items()))
print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
sys.exit(0 if not fails else 1)
