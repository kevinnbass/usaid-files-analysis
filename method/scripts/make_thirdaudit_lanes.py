#!/usr/bin/env python3
"""Build an audit wave for the rows the third reading proposes (contract lanes/COMMON_thirdaudit_v1.md).

Run:  python3 -I scripts/make_thirdaudit_lanes.py --wave r1a        (first audit: items in document order)
      python3 -I scripts/make_thirdaudit_lanes.py --wave r2         (second, separate audit: items shuffled, other plants)
      [--per-lane 36] [--rows FILE] [--wave-dir DIR] [--keys-dir DIR]   (the last three are for tests)

Items: every row of data/rows/third_reading_rows.jsonl (waves r1 and i1). Each item is given with the page it cites and the
pages before and after (data/given_text; for a row read from a page image also the image and the words read in it,
data/image_text) and with every adjudicated row of its document (data/rows/rows_v2.jsonl).
Plants, about one in seven of the items, different in each wave (seed data/keys/x2_seed.txt and the wave's name):
  grade_up  a proposed row whose grade is not A_funded is given as A_funded
  test_add  a proposed row is given with one more test, one whose signal words do not stand in its quotation
  repeat    an adjudicated row with a test is given as if newly proposed, while it stays in the recorded file of its document
Key: data/keys/<wave>_key.tsv (lane, item, uid, kind, true, planted). A lane folder that exists is left as it is.
"""
import argparse, csv, hashlib, json, os, random, re, runpy, shutil

P = '.'
chk = runpy.run_path(P + '/scripts/check_third.py', run_name='lib')
norm = chk['norm']
MARK = re.compile(r'^===== page (\d+) \[([^\]]+)\] =====$', re.M)
KEEP = ['doc_id', 'page', 'quote', 'quote2_page', 'quote2', 'what', 'actor', 'usaid_unit', 'counterpart', 'counterpart_type', 'country', 'activity', 'grade',
        'tests', 'tests_why', 'attribution', 'amount_printed', 'award_printed', 'period_printed', 'doc_status', 'note']
WHY = {'T1': 'show a request to a platform company to act on content or accounts.',
       'T2': 'show tracking of what accounts, pages or outlets say.',
       'T3': 'show paid messaging meant to shape what an audience believes.',
       'T4': 'show assistance aimed at political actors or a political outcome abroad.',
       'T5': "show effort spent on USAID's own reputation or visibility.",
       'T6': 'show the activity reaching or concerning audiences in the United States.'}
SIGNAL = {'T1': r'facebook|meta\b|twitter|youtube|tiktok|google|platform|remov|take ?down|flag|report(ed|ing)? ',
          'T2': r'monitor|track|listen|map(ping)?\b|watch|analy[sz]|scrap|sentiment|identif',
          'T3': r'campaign|messag|influenc|\bads?\b|advertis|narrativ|content|communicat|story|video|radio|tv\b',
          'T4': r'part(y|ies)\b|candidate|opposition|election|parliament|politic|movement|democra',
          'T5': r"usaid(’s|'s)? (image|brand|reputation|visibility|story)|branding|visibility|reputation|awareness of (usaid|the agency)",
          'T6': r'united states|american|u\.s\. (public|audience)|domestic|congress|in the u\.s\.'}


def page_parts(doc_id, cache={}):
    if doc_id not in cache:
        text = open(f'{P}/data/given_text/{doc_id}.txt', encoding='utf-8').read()
        ms = list(MARK.finditer(text))
        out = {}
        for i, m in enumerate(ms):
            out.setdefault(int(m.group(1)), []).append((m.group(2), text[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(text)].strip()))
        cache[doc_id] = out
    return cache[doc_id]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--wave', required=True, choices=['r1a', 'r2'])
    ap.add_argument('--per-lane', type=int, default=36)
    ap.add_argument('--rows', default=P + '/data/rows/third_reading_rows.jsonl')
    ap.add_argument('--wave-dir', default='')
    ap.add_argument('--keys-dir', default=P + '/data/keys')
    a = ap.parse_args()
    wave_dir = a.wave_dir or f'./lanes_work/{a.wave}'
    prefix = {'r1a': 'ta', 'r2': 'tb'}[a.wave]
    proposed = [json.loads(l) for l in open(a.rows, encoding='utf-8') if l.strip()]
    recorded = {}
    for l in open(P + '/data/rows/rows_v2.jsonl', encoding='utf-8'):
        r = json.loads(l)
        recorded.setdefault(r['doc_id'], []).append(r)
    seed = open(P + '/data/keys/x2_seed.txt').read().strip()
    rng = random.Random(hashlib.sha256(f'{seed}:{a.wave}'.encode()).hexdigest())
    real = [dict(uid=r['uid'], kind='', true='', planted='', row={k: r[k] for k in KEEP if k in r and r[k] not in (None, '')},
                 image=r.get('quote_stands_in', '')) for r in proposed]
    for x in real:
        for k in ('usaid_unit', 'counterpart', 'country', 'amount_printed', 'award_printed', 'period_printed', 'note'):
            x['row'].setdefault(k, '')
    n_pl = max(3, round(len(real) / 7)) if real else 0
    per_kind = [n_pl // 3 + (1 if i < n_pl % 3 else 0) for i in range(3)]
    order = list(range(len(real)))
    rng.shuffle(order)
    used = set()
    g = [i for i in order if real[i]['row']['grade'] != 'A_funded'][:per_kind[0]]
    for i in g:
        x = real[i]; used.add(i)
        x.update(kind='grade_up', true=x['row']['grade'], planted='A_funded')
        x['row']['grade'] = 'A_funded'
    n = 0
    for i in order:
        if n >= per_kind[1]:
            break
        if i in used:
            continue
        x = real[i]
        q = (x['row']['quote'] + ' ' + x['row'].get('quote2', '')).lower()
        free = [t for t in sorted(WHY) if t not in x['row']['tests'] and not re.search(SIGNAL[t], q)]
        if not free:
            continue
        t = rng.choice(free)
        ws = norm(x['row']['quote']).split(' ')
        a0 = rng.randrange(0, max(1, len(ws) - 9))
        span = ' '.join(ws[a0:a0 + rng.randrange(6, 11)]).strip(' ,;:.')
        x.update(kind='test_add', true=' '.join(x['row']['tests']), planted=t)
        x['row']['tests'] = sorted(x['row']['tests'] + [t])
        x['row']['tests_why'] = (str(x['row'].get('tests_why', '')).rstrip() + f" {t}: the words '{span}' " + WHY[t]).strip()
        if t == 'T3' and not x['row'].get('attribution'):
            x['row']['attribution'] = 'not_stated'
        used.add(i); n += 1
    docs = sorted({r['doc_id'] for r in proposed})
    pool = [r for d in docs for r in recorded.get(d, []) if r['tests'] and 40 <= len(r['quote']) <= 600]
    if len(pool) < per_kind[2]:
        pool = [r for rs in recorded.values() for r in rs if r['tests'] and 40 <= len(r['quote']) <= 600]
    rng.shuffle(pool)
    plants = []
    for r in pool[:per_kind[2]]:
        row = {k: r[k] for k in KEEP if k in r and r[k] not in (None, '')}
        row['note'] = ''
        for k in ('usaid_unit', 'counterpart', 'country', 'amount_printed', 'award_printed', 'period_printed'):
            row.setdefault(k, '')
        plants.append(dict(uid=r['uid'], kind='repeat', true=r['uid'], planted='presented as newly proposed', row=row, image=''))
    items = real + plants
    if a.wave == 'r1a':
        items.sort(key=lambda x: (x['row']['doc_id'], x['row']['page'], x['uid'], x['kind']))
    else:
        rng.shuffle(items)
    os.makedirs(wave_dir, exist_ok=True)
    os.makedirs(a.keys_dir, exist_ok=True)
    lanes = [items[i:i + a.per_lane] for i in range(0, len(items), a.per_lane)]
    if len(lanes) > 1 and len(lanes[-1]) < 8:
        lanes[-2] += lanes.pop()
    made, keylines, n_item = 0, [], 0
    for li, chunk in enumerate(lanes, 1):
        name = f'{a.wave}_{li:02d}'
        F = f'{wave_dir}/{name}'
        out = []
        for x in chunk:
            n_item += 1
            item = f'{prefix}-{n_item:03d}'
            keylines.append(dict(lane=name, item=item, uid=x['uid'], kind=x['kind'], true=x['true'], planted=x['planted']))
            out.append((item, x))
        if os.path.exists(F):
            continue
        os.makedirs(F + '/given/text'); os.makedirs(F + '/given/recorded')
        with open(F + '/given/items.jsonl', 'w', encoding='utf-8') as f:
            for item, x in out:
                row = x['row']
                d, p = row['doc_id'], row['page']
                parts = page_parts(d)
                with open(f'{F}/given/text/{item}.txt', 'w', encoding='utf-8') as t:
                    for q in (p - 1, p, p + 1):
                        for lab, body in parts.get(q, []):
                            t.write(f'===== page {q} [{lab}] =====\n{body}\n\n')
                        if q == p and x['image']:
                            t.write(f'===== page {q} [words a lane read inside the image on this page] =====\n{open(P + "/" + x["image"], encoding="utf-8").read().strip()}\n\n')
                rf = f'{F}/given/recorded/{d}.tsv'
                if not os.path.exists(rf):
                    with open(rf, 'w', newline='', encoding='utf-8') as g2:
                        w = csv.writer(g2, delimiter='\t', lineterminator='\n')
                        w.writerow(['uid', 'page', 'grade', 'tests', 'quote', 'what'])
                        for r in sorted(recorded.get(d, []), key=lambda r: (r['page'], r['uid'])):
                            w.writerow([r['uid'], r['page'], r['grade'], ' '.join(r['tests']), norm(r['quote']), norm(r['what'])])
                obj = dict(item=item, **row, text_file=f'given/text/{item}.txt', recorded_file=f'given/recorded/{d}.tsv')
                if x['image']:
                    os.makedirs(F + '/given/pages', exist_ok=True)
                    png = f'{d}_p{p:04d}.png'
                    shutil.copyfile(f'{P}/data/page_images_i1/{png}', f'{F}/given/pages/{png}')
                    obj['image'] = f'given/pages/{png}'
                f.write(json.dumps(obj, ensure_ascii=False) + '\n')
        for fn in ('COMMON_extract_v1.md', 'ADDENDUM_extract_v1_1.md', 'COMMON_thirdaudit_v1.md'):
            shutil.copyfile(f'{P}/lanes/{fn}', f'{F}/given/{fn}')
        shutil.copyfile(P + '/scripts/check_thirdaudit.py', F + '/given/check_thirdaudit.py')
        open(F + '/given/RELEASE', 'w').write('thirdaudit-v1\n')
        open(F + '/BRIEF.md', 'w', encoding='utf-8').write(
            f'# Audit lane {name} for the third reading (contract thirdaudit-v1; supervisor: the project session)\n\n'
            f'Your folder: `{F}/`. You write only inside it and read nothing outside it.\n\n'
            f'Read `{F}/given/COMMON_thirdaudit_v1.md` completely before anything else; it is your contract and binds you. It tells you '
            f'which other files in `given/` to read next.\n\n'
            f'Your work: the {len(out)} items of `{F}/given/items.jsonl`, each judged against its page text in `{F}/given/text/` and the '
            f'recorded rows of its document in `{F}/given/recorded/`.\n\n'
            f'Hand in, in your folder: `verdicts.jsonl`, `REPORT.md` (last line `thirdaudit: complete` or `thirdaudit: incomplete '
            f'<reason>`), `ROUNDS.md`. Before finishing run `python3 -I given/check_thirdaudit.py` here until it prints `CHECK PASS`.\n')
        made += 1
    kp = f'{a.keys_dir}/{a.wave}_key.tsv'
    if made or not os.path.exists(kp):
        with open(kp, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=['lane', 'item', 'uid', 'kind', 'true', 'planted'], delimiter='\t', lineterminator='\n')
            w.writeheader(); w.writerows(keylines)
        os.chmod(kp, 0o600)
    kinds = {k: sum(1 for x in keylines if x['kind'] == k) for k in ('grade_up', 'test_add', 'repeat')}
    print(f'{a.wave}: proposed rows {len(real)}; plants {kinds}; items {len(items)}; lanes {len(lanes)} (made {made})')


if __name__ == '__main__':
    main()
