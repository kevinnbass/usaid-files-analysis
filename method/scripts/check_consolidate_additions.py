#!/usr/bin/env python3
"""Machine check of a lane's hand-in in wave c3 (contract consolidate-v1 + lanes/ADDENDUM_consolidate_additions_v1.md).

Run inside a lane folder:  python3 -I given/check_consolidate_additions.py
            or:            python3 -I scripts/check_consolidate_additions.py <lane folder>
Checks assignments.jsonl (every item of given/items.jsonl answered exactly once; `existing` names an activity of
given/activities.jsonl and carries proof, words_item and words_activity; `new` names a group), new_activities.jsonl (every group
used, every `new` item in exactly one group, label of one to fifteen words, basis and shared_words where a group has two or more
members) and doubtful_pairs.tsv (header; each side a real item, group or activity id, one side an item or group). Every passage
in words_item, words_activity and shared_words must be found again (white space, curly quotes, dashes, soft hyphens and case
ignored; at least 3 words) in the given fields of that item, of a member row of that activity, or of two items of the group.
Prints each failure and a last line `CHECK PASS` or `CHECK FAIL <n>`; exit 0 or 1. Changes nothing.
"""
import csv, json, os, re, sys, unicodedata

ITEM_FIELDS = ('quote', 'quote2', 'what', 'usaid_unit', 'counterpart', 'country', 'period_printed', 'amount_printed', 'award_printed', 'doc_title')
MEMBER_FIELDS = ITEM_FIELDS


def norm(s):
    s = unicodedata.normalize('NFKC', str(s or '')).replace('­', '')
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-')
    s = re.sub(r'-\s*\n\s*', '', s)
    return re.sub(r'\s+', ' ', s).strip().lower()


def text_of(r, fields):
    return ' | '.join(norm(r.get(k, '')) for k in fields if r.get(k))


def main():
    lane = sys.argv[1] if len(sys.argv) > 1 else '.'
    fails = []
    items = {}
    for l in open(os.path.join(lane, 'given/items.jsonl'), encoding='utf-8'):
        if l.strip():
            x = json.loads(l); items[x['item']] = x
    acts = {}
    for l in open(os.path.join(lane, 'given/activities.jsonl'), encoding='utf-8'):
        if l.strip():
            x = json.loads(l); acts[x['activity_id']] = x
    item_text = {k: text_of(v, ITEM_FIELDS) for k, v in items.items()}
    act_text = {k: [text_of(m, MEMBER_FIELDS) for m in v['members']] for k, v in acts.items()}

    def passages(v, where):
        if not isinstance(v, list) or not v:
            fails.append(f'{where}: needs a list of one or more passages'); return []
        out = []
        for p in v:
            if not isinstance(p, str) or len(norm(p).split()) < 3:
                fails.append(f'{where}: passage {p!r} must be a string of at least 3 words')
            else:
                out.append(norm(p))
        return out
    answered, groups_used = {}, {}
    ap = os.path.join(lane, 'assignments.jsonl')
    if not os.path.exists(ap):
        fails.append('assignments.jsonl is missing')
    else:
        for ln, line in enumerate(open(ap, encoding='utf-8'), 1):
            if not line.strip():
                continue
            w = f'assignments.jsonl line {ln}'
            try:
                a = json.loads(line)
            except ValueError as e:
                fails.append(f'{w}: not JSON ({e})'); continue
            miss = [k for k in ('item', 'answer', 'activity_id', 'group', 'proof', 'words_item', 'words_activity') if k not in a]
            if miss:
                fails.append(f'{w}: missing fields {miss}'); continue
            it = a['item']
            if it not in items:
                fails.append(f'{w}: {it!r} is not one of your items'); continue
            if it in answered:
                fails.append(f'{w}: {it} is answered twice'); continue
            answered[it] = a
            if a['answer'] == 'existing':
                if a['activity_id'] not in acts:
                    fails.append(f'{w}: activity_id {a["activity_id"]!r} is not in given/activities.jsonl'); continue
                if a['group']:
                    fails.append(f'{w}: an existing answer has no group')
                if not str(a['proof']).strip():
                    fails.append(f'{w}: an existing answer needs proof')
                if len(str(a['proof']).split()) > 70:
                    fails.append(f'{w}: proof is longer than sixty words')
                for p in passages(a['words_item'], f'{w} words_item'):
                    if p not in item_text[it]:
                        fails.append(f'{w}: words_item passage not found in item {it}: {p[:80]!r}')
                for p in passages(a['words_activity'], f'{w} words_activity'):
                    if not any(p in t for t in act_text[a['activity_id']]):
                        fails.append(f'{w}: words_activity passage not found in any member row of {a["activity_id"]}: {p[:80]!r}')
            elif a['answer'] == 'new':
                if a['activity_id']:
                    fails.append(f'{w}: a new answer has no activity_id')
                if not re.fullmatch(r'g\d{2,3}', str(a['group'])):
                    fails.append(f'{w}: group {a["group"]!r} must look like g01'); continue
                groups_used.setdefault(a['group'], []).append(it)
            else:
                fails.append(f'{w}: answer {a["answer"]!r} must be existing or new')
        for it in items:
            if it not in answered:
                fails.append(f'assignments.jsonl: no answer for {it}')
    groups = {}
    np_ = os.path.join(lane, 'new_activities.jsonl')
    if not os.path.exists(np_):
        fails.append('new_activities.jsonl is missing (it may be empty when no item is new)')
    else:
        for ln, line in enumerate(open(np_, encoding='utf-8'), 1):
            if not line.strip():
                continue
            w = f'new_activities.jsonl line {ln}'
            try:
                g = json.loads(line)
            except ValueError as e:
                fails.append(f'{w}: not JSON ({e})'); continue
            miss = [k for k in ('group', 'label', 'members', 'basis', 'shared_words') if k not in g]
            if miss:
                fails.append(f'{w}: missing fields {miss}'); continue
            if g['group'] in groups:
                fails.append(f'{w}: group {g["group"]} is listed twice'); continue
            groups[g['group']] = g
            if not isinstance(g['label'], str) or not g['label'].strip() or len(g['label'].split()) > 15:
                fails.append(f'{w}: label must be one to fifteen words')
            ms = g['members'] if isinstance(g['members'], list) else []
            if not ms:
                fails.append(f'{w}: members must be a non-empty list of item ids'); continue
            if sorted(ms) != sorted(groups_used.get(g['group'], [])):
                fails.append(f'{w}: members {sorted(ms)} differ from the items answered new with group {g["group"]} ({sorted(groups_used.get(g["group"], []))})')
            if len(ms) >= 2:
                if not str(g['basis']).strip():
                    fails.append(f'{w}: a group of two or more needs a basis')
                if len(str(g['basis']).split()) > 70:
                    fails.append(f'{w}: basis is longer than sixty words')
                for p in passages(g['shared_words'], f'{w} shared_words'):
                    if sum(1 for m in ms if m in item_text and p in item_text[m]) < 2:
                        fails.append(f'{w}: shared_words passage is not in two items of the group: {p[:80]!r}')
        for gname in groups_used:
            if gname not in groups:
                fails.append(f'new_activities.jsonl: group {gname} is used in assignments.jsonl but not listed')
    dp = os.path.join(lane, 'doubtful_pairs.tsv')
    pairs = 0
    if not os.path.exists(dp):
        fails.append('doubtful_pairs.tsv is missing (it may hold only its header)')
    else:
        rd = csv.DictReader(open(dp, newline='', encoding='utf-8'), delimiter='\t')
        if rd.fieldnames != ['a', 'b', 'why_unsure']:
            fails.append(f'doubtful_pairs.tsv: header must be a, b, why_unsure (is {rd.fieldnames})')
        else:
            for r in rd:
                pairs += 1
                ok = lambda x: x in items or x in groups or x in acts
                mine = lambda x: x in items or x in groups
                if not (ok(r['a']) and ok(r['b'])) or r['a'] == r['b'] or not (mine(r['a']) or mine(r['b'])):
                    fails.append(f'doubtful_pairs.tsv: {r["a"]!r}, {r["b"]!r} must be two different ids, one of them an item or group')
                elif not (r.get('why_unsure') or '').strip():
                    fails.append(f'doubtful_pairs.tsv: {r["a"]}, {r["b"]} give no reason')
    for x in fails[:80]:
        print('FAIL', x)
    if len(fails) > 80:
        print(f'... and {len(fails) - 80} more')
    ne = sum(1 for a in answered.values() if a['answer'] == 'existing')
    print(f'items {len(items)}; answered {len(answered)} (existing {ne}, new {len(answered) - ne}); new groups {len(groups)}; doubtful pairs {pairs}')
    print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
