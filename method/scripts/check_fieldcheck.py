#!/usr/bin/env python3
"""Check a field-check lane's hand-in (contract fieldcheck-v1, lanes/COMMON_fieldcheck_v1.md).
Run in the lane folder: python3 -I given/check_fieldcheck.py   (or with the lane folder as argument). Changes nothing.
Every item needs one answer of its kind. An `evidence` (attribution `shown` / `not_shown`) and a `for_words` (amount) must stand,
word for word, on the page they name, in given/pages/<item>.txt or given/near/<item>.txt (white space, line-end hyphens,
non-breaking spaces and soft hyphens are ignored, nothing else). It does not judge whether an answer is right: `stands` is the
lane's own reading and is not compared with the page here."""
import json, os, re, sys, unicodedata

lane = sys.argv[1] if len(sys.argv) > 1 else '.'
MARK = re.compile(r'^===== page (\d+) \[[^\]]*\] =====$', re.M)
TOLD = ('shown', 'not_shown', 'not_stated')
SCOPE = ('this_activity', 'part', 'larger', 'not_a_cost', 'unclear')


def flat(t):
    t = unicodedata.normalize('NFC', t).replace(' ', ' ').replace('­', '')
    return re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', t)).strip()


def pages(path):
    if not os.path.exists(path):
        return {}
    text = open(path, encoding='utf-8').read()
    out, ms = {}, list(MARK.finditer(text))
    for i, m in enumerate(ms):
        out.setdefault(int(m.group(1)), []).append(text[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(text)])
    return {k: '\n'.join(v) for k, v in out.items()}


def on_page(body, words):
    return flat(words) in flat(body) or re.sub(r'\s+', ' ', words).strip() in re.sub(r'\s+', ' ', body)


def span_ok(it, words, page, what, fails, ln):
    """words must be 15 to 400 characters and stand on `page`, one of the pages given for the item."""
    words = str(words or '')
    if not 15 <= len(words.strip()) <= 400:
        fails.append(f'line {ln}: {it}: {what} must be 15 to 400 characters (has {len(words.strip())})'); return
    try:
        pg = int(page)
    except (TypeError, ValueError):
        fails.append(f'line {ln}: {it}: {what} needs its page number'); return
    bodies = pages(os.path.join(lane, 'given/pages', it + '.txt'))
    near = pages(os.path.join(lane, 'given/near', it + '.txt'))
    body = bodies.get(pg, near.get(pg))
    if body is None:
        fails.append(f'line {ln}: {it}: page {pg} is not among the pages given for {it} ({", ".join(map(str, sorted(set(bodies) | set(near))))})'); return
    if not on_page(body, words):
        fails.append(f'line {ln}: {it}: {what} is not on page {pg} word for word')


items = {}
for l in open(os.path.join(lane, 'given/items.jsonl'), encoding='utf-8'):
    if l.strip():
        d = json.loads(l)
        items[d['item']] = d
fails, seen = [], set()
counts = {}
p = os.path.join(lane, 'answers.jsonl')
if not os.path.exists(p):
    fails.append('answers.jsonl is missing')
else:
    for ln, line in enumerate(open(p, encoding='utf-8'), 1):
        if not line.strip():
            continue
        try:
            v = json.loads(line)
        except ValueError as e:
            fails.append(f'line {ln}: not JSON ({e})'); continue
        if not isinstance(v, dict):
            fails.append(f'line {ln}: not a JSON object'); continue
        it = v.get('item')
        if it not in items:
            fails.append(f'line {ln}: {it!r} is not one of your items'); continue
        if it in seen:
            fails.append(f'line {ln}: {it} has a second answer'); continue
        seen.add(it)
        kind = items[it]['kind']
        if v.get('kind') != kind:
            fails.append(f'line {ln}: {it}: kind must be {kind!r}, as in given/items.jsonl')
        if not 15 <= len(str(v.get('reason') or '').strip()) <= 400:
            fails.append(f'line {ln}: {it}: reason is missing, too short or longer than 400 characters')
        if kind == 'attribution':
            for k in ('stands', 'scope', 'for_words', 'for_page'):
                if str(v.get(k) or '').strip():
                    fails.append(f'line {ln}: {it}: an attribution item has no {k}')
            t = v.get('told')
            if t not in TOLD:
                fails.append(f'line {ln}: {it}: told must be shown, not_shown or not_stated, not {t!r}'); continue
            counts['told ' + t] = counts.get('told ' + t, 0) + 1
            if t == 'not_stated':
                if str(v.get('evidence') or '').strip() or str(v.get('evidence_page') or '').strip():
                    fails.append(f'line {ln}: {it}: not_stated takes no evidence and no evidence_page')
                continue
            span_ok(it, v.get('evidence'), v.get('evidence_page'), 'evidence', fails, ln)
        else:
            for k in ('told', 'evidence', 'evidence_page'):
                if str(v.get(k) or '').strip():
                    fails.append(f'line {ln}: {it}: an amount item has no {k}')
            s, sc = v.get('stands'), v.get('scope')
            if s not in ('yes', 'no'):
                fails.append(f'line {ln}: {it}: stands must be yes or no, not {s!r}'); continue
            if sc not in SCOPE:
                fails.append(f'line {ln}: {it}: scope must be one of {", ".join(SCOPE)}, not {sc!r}'); continue
            counts['stands ' + s] = counts.get('stands ' + s, 0) + 1
            counts['scope ' + sc] = counts.get('scope ' + sc, 0) + 1
            fw, fp = str(v.get('for_words') or ''), str(v.get('for_page') or '')
            if s == 'no':
                if sc != 'unclear':
                    fails.append(f'line {ln}: {it}: when stands is no, scope must be unclear')
                if fw.strip() or fp.strip():
                    fails.append(f'line {ln}: {it}: when stands is no, for_words and for_page are empty')
                continue
            if fw.strip():
                span_ok(it, fw, fp, 'for_words', fails, ln)
            elif fp.strip():
                fails.append(f'line {ln}: {it}: for_page without for_words')
    for i in items:
        if i not in seen:
            fails.append(f'no answer for {i}')
for f in fails[:60]:
    print('FAIL', f)
print(f'items {len(items)}; answers {len(seen)}; ' + '; '.join(f'{k} {v}' for k, v in sorted(counts.items())))
print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
sys.exit(0 if not fails else 1)
