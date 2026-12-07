#!/usr/bin/env python3
"""Check an image-reading lane's hand-in. Run in the lane folder: python3 -I given/check_image.py  (or with the folder as argument)."""
import csv, json, os, re, sys, unicodedata
ACTIVITY = {'media_development', 'fact_checking', 'media_literacy', 'counter_messaging', 'paid_promotion', 'platform_request',
            'platform_policy_engagement', 'speech_monitoring', 'research_analysis', 'political_actor_support', 'election_support',
            'civil_society_support', 'law_or_regulation_support', 'internal_coordination', 'interagency_coordination',
            'usaid_image_campaign', 'congress_or_us_public', 'other'}
GRADE = {'A_funded', 'B_done', 'C_proposed', 'D_discussed'}
TESTS = {'T1', 'T2', 'T3', 'T4', 'T5', 'T6'}
FIELDS = ['doc_id', 'page', 'quote', 'what', 'actor', 'usaid_unit', 'counterpart', 'counterpart_type', 'country', 'activity', 'grade',
          'tests', 'tests_why', 'tests_unclear', 'amount_printed', 'award_printed', 'period_printed', 'doc_status', 'confidence', 'note']
def norm(s):
    s = unicodedata.normalize('NFC', s).replace(' ', ' ').replace('­', '')
    return re.sub(r'\s+', ' ', s).strip()
lane = sys.argv[1] if len(sys.argv) > 1 else '.'
pages = list(csv.DictReader(open(os.path.join(lane, 'given/pages.tsv'), newline='', encoding='utf-8'), delimiter='\t'))
fails, text = [], {}
for p in pages:
    f = os.path.join(lane, 'image_text', os.path.basename(p['image'])[:-4] + '.txt')
    if not os.path.exists(f) or not open(f, encoding='utf-8').read().strip():
        fails.append(f'no image_text file for {p["doc_id"]} page {p["page"]}')
    else:
        text[(p['doc_id'], int(p['page']))] = norm(open(f, encoding='utf-8').read())
seen = set()
ip = os.path.join(lane, 'images.tsv')
if not os.path.exists(ip):
    fails.append('images.tsv is missing')
else:
    for r in csv.DictReader(open(ip, newline='', encoding='utf-8'), delimiter='\t'):
        try:
            k = (r['doc_id'], int(r['page']))
        except (KeyError, ValueError, TypeError):
            fails.append(f'images.tsv: bad line {r}'); continue
        seen.add(k)
        if not (r.get('what_the_image_is') or '').strip() or r.get('words_in_image') not in ('yes', 'no'):
            fails.append(f'images.tsv: {k} needs what_the_image_is and words_in_image yes or no')
    for p in pages:
        if (p['doc_id'], int(p['page'])) not in seen:
            fails.append(f'images.tsv: no line for {p["doc_id"]} page {p["page"]}')
n = 0
rp = os.path.join(lane, 'rows.jsonl')
if not os.path.exists(rp):
    fails.append('rows.jsonl is missing (an empty file is right when no image holds a passage that meets a test)')
else:
    for ln, line in enumerate(open(rp, encoding='utf-8'), 1):
        if not line.strip():
            continue
        n += 1
        try:
            r = json.loads(line)
        except ValueError as e:
            fails.append(f'rows.jsonl line {ln}: not JSON ({e})'); continue
        miss = [f for f in FIELDS if f not in r]
        if miss:
            fails.append(f'rows.jsonl line {ln}: missing fields {miss}'); continue
        k = (r['doc_id'], r['page'])
        if k not in text:
            fails.append(f'rows.jsonl line {ln}: {k} is not one of your pages'); continue
        q = r['quote']
        if not isinstance(q, str) or not (40 <= len(q) <= 600) or norm(q) not in text[k]:
            fails.append(f'rows.jsonl line {ln}: quote must be 40 to 600 characters copied exactly from your image_text file of that page')
        if r['grade'] not in GRADE or r['activity'] not in ACTIVITY:
            fails.append(f'rows.jsonl line {ln}: grade or activity is not an allowed code')
        if not isinstance(r['tests'], list) or not r['tests'] or not set(r['tests']) <= TESTS or not str(r['tests_why']).strip():
            fails.append(f'rows.jsonl line {ln}: tests must be a non-empty list of T1..T6 with tests_why')
        elif 'T3' in r['tests'] and r.get('attribution') not in ('shown', 'not_shown', 'not_stated'):
            fails.append(f'rows.jsonl line {ln}: attribution needed when T3 is listed')
for f in fails[:60]:
    print('FAIL', f)
print(f'pages {len(pages)}; image_text files {len(text)}; rows {n}')
print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
sys.exit(0 if not fails else 1)
