#!/usr/bin/env python3
"""Machine check of a third-reading lane's hand-in (contract lanes/COMMON_third_v1.md).

Run inside a lane folder:  python3 -I given/check_third.py        (or: python3 -I scripts/check_third.py <lane folder>)

Checks every row of rows.jsonl (all fields of the reading contract, allowed codes, at least one test, each quotation standing,
after collapsing white space, on the page it names in given/docs/<doc_id>.txt, and that the quotation does not repeat the
passage of a recorded row of the same document unless `note` names that row as the same activity), that unsure.tsv, if present,
has its header, and that docs.tsv has one line per given document with the number of pages given and the right row count.
Prints each failure and a last line `CHECK PASS` or `CHECK FAIL <n>`; exit 0 or 1. Changes nothing.
"""
import csv, json, os, re, sys, unicodedata

ACTIVITY = {'media_development', 'fact_checking', 'media_literacy', 'counter_messaging', 'paid_promotion', 'platform_request',
            'platform_policy_engagement', 'speech_monitoring', 'research_analysis', 'political_actor_support', 'election_support',
            'civil_society_support', 'law_or_regulation_support', 'internal_coordination', 'interagency_coordination',
            'usaid_image_campaign', 'congress_or_us_public', 'other'}
GRADE = {'A_funded', 'B_done', 'C_proposed', 'D_discussed'}
TESTS = {'T1', 'T2', 'T3', 'T4', 'T5', 'T6'}
ACTOR = {'usaid', 'usaid_funded', 'usaid_with_usg'}
CTYPE = {'implementer_or_grantee', 'platform_company', 'us_agency', 'foreign_government', 'multilateral_or_donor',
         'research_or_university', 'media_outlet', 'other', ''}
ATTR = {'shown', 'not_shown', 'not_stated'}
STATUS = {'final', 'draft', 'unknown'}
CONF = {'high', 'medium', 'low'}
FIELDS = ['doc_id', 'page', 'quote', 'what', 'actor', 'usaid_unit', 'counterpart', 'counterpart_type', 'country', 'activity', 'grade',
          'tests', 'tests_why', 'tests_unclear', 'amount_printed', 'award_printed', 'period_printed', 'doc_status', 'confidence', 'note']
MARK = re.compile(r'^===== page (\d+) \[[^\]]+\] =====$', re.M)
UNSURE = ['kind', 'doc_id', 'page', 'test', 'rec', 'words', 'why']


def norm(s):
    s = unicodedata.normalize('NFC', s).replace(' ', ' ').replace('­', '')
    return re.sub(r'\s+', ' ', s).strip()


def toks(s):
    return re.findall(r"[a-z0-9]+", norm(s).lower())


def load_pages(path):
    text = open(path, encoding='utf-8').read()
    pages, marks = {}, list(MARK.finditer(text))
    for i, m in enumerate(marks):
        body = text[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
        n = int(m.group(1))
        pages[n] = (pages.get(n, '') + ' ' + norm(body)).strip()
    return pages


def overlap(a, b):
    """share of the shorter quotation's words that also stand in the other (as a bag of words)."""
    ta, tb = toks(a), toks(b)
    if not ta or not tb:
        return 0.0
    short, long_ = (ta, tb) if len(ta) <= len(tb) else (tb, ta)
    bag = {}
    for w in long_:
        bag[w] = bag.get(w, 0) + 1
    hit = 0
    for w in short:
        if bag.get(w, 0) > 0:
            bag[w] -= 1; hit += 1
    return hit / len(short)


def main():
    lane = sys.argv[1] if len(sys.argv) > 1 else '.'
    fails = []
    index = list(csv.DictReader(open(os.path.join(lane, 'given/docs_index.tsv'), newline='', encoding='utf-8'), delimiter='\t'))
    pages = {d['doc_id']: load_pages(os.path.join(lane, 'given/docs', d['file'])) for d in index}
    recorded = {}
    for r in csv.DictReader(open(os.path.join(lane, 'given/recorded_rows.tsv'), newline='', encoding='utf-8'), delimiter='\t'):
        recorded.setdefault(r['doc_id'], []).append(r)
    counts = {d['doc_id']: 0 for d in index}
    rows_path = os.path.join(lane, 'rows.jsonl')
    n_rows = 0
    if not os.path.exists(rows_path):
        fails.append('rows.jsonl is missing (an empty file is right when nothing new was found)')
    else:
        for ln, line in enumerate(open(rows_path, encoding='utf-8'), 1):
            if not line.strip():
                continue
            n_rows += 1
            where = f'rows.jsonl line {ln}'
            try:
                r = json.loads(line)
            except ValueError as e:
                fails.append(f'{where}: not JSON ({e})')
                continue
            miss = [f for f in FIELDS if f not in r]
            if miss:
                fails.append(f'{where}: missing fields {miss}')
                continue
            d = r['doc_id']
            if d not in pages:
                fails.append(f'{where}: doc_id {d!r} is not one of your documents')
                continue
            counts[d] += 1
            for pf, qf in (('page', 'quote'), ('quote2_page', 'quote2')):
                q = r.get(qf)
                if qf == 'quote2' and not q:
                    continue
                p = r.get(pf)
                if not isinstance(p, int) or p not in pages[d]:
                    fails.append(f'{where}: {pf} {p!r} is not a page of {d} given to you')
                    continue
                if not isinstance(q, str) or not (40 <= len(q) <= 600):
                    fails.append(f'{where}: {qf} must be 40 to 600 characters (is {len(q) if isinstance(q, str) else "not text"})')
                    continue
                if norm(q) not in pages[d][p]:
                    hit = [n for n, t in pages[d].items() if norm(q) in t]
                    fails.append(f'{where}: {qf} is not on page {p} of {d}' + (f' (it is on page {hit[0]})' if hit else
                                 ' or any page: copy one continuous span exactly'))
            for f, allowed in (('activity', ACTIVITY), ('grade', GRADE), ('actor', ACTOR), ('counterpart_type', CTYPE),
                               ('doc_status', STATUS), ('confidence', CONF)):
                if r[f] not in allowed:
                    fails.append(f'{where}: {f} {r[f]!r} is not an allowed code')
            if not isinstance(r['tests'], list) or not r['tests'] or not set(r['tests']) <= TESTS:
                fails.append(f'{where}: tests must be a non-empty list of codes from T1..T6 (a passage that meets no test is not your job)')
            else:
                if not str(r['tests_why']).strip():
                    fails.append(f'{where}: tests_why is empty')
                if 'T3' in r['tests'] and r.get('attribution') not in ATTR:
                    fails.append(f'{where}: attribution must be shown, not_shown or not_stated when T3 is listed')
            if r['tests_unclear'] not in ([], None, ''):
                fails.append(f'{where}: tests_unclear must be [] (doubts go to unsure.tsv)')
            if not str(r['what']).strip():
                fails.append(f'{where}: what is empty')
            if r['activity'] == 'other' and not str(r['note']).strip():
                fails.append(f'{where}: activity other needs a note')
            if isinstance(r.get('quote'), str) and isinstance(r.get('page'), int):
                named = set(re.findall(r'\bk-\d+\b', str(r.get('note', ''))))
                for rec in recorded.get(d, []):
                    try:
                        near = abs(int(rec['page']) - r['page']) <= 1
                    except ValueError:
                        near = False
                    if near and rec['rec'] not in named and (norm(rec['quote']) in norm(r['quote']) or norm(r['quote']) in norm(rec['quote'])
                                                              or overlap(rec['quote'], r['quote']) >= 0.8):
                        fails.append(f'{where}: this passage is already recorded as {rec["rec"]} (page {rec["page"]}). Drop the row; if that row '
                                     f'misses a test, list it in unsure.tsv; if yours is the same activity with new words that show a test, '
                                     f'begin note with "same activity as {rec["rec"]}:"')
                        break
    up = os.path.join(lane, 'unsure.tsv')
    if os.path.exists(up):
        head = open(up, encoding='utf-8').readline().rstrip('\n').split('\t')
        if head != UNSURE:
            fails.append(f'unsure.tsv: header must be {UNSURE}')
    docs_path = os.path.join(lane, 'docs.tsv')
    seen = {}
    if os.path.exists(docs_path):
        for r in csv.DictReader(open(docs_path, newline='', encoding='utf-8'), delimiter='\t'):
            if r.get('doc_id') in seen:
                fails.append(f'docs.tsv: {r["doc_id"]} listed twice')
            seen[r.get('doc_id')] = r
    else:
        fails.append('docs.tsv is missing')
    for d, n in counts.items():
        r = seen.get(d)
        if r is None:
            fails.append(f'docs.tsv: no line for {d}')
            continue
        try:
            stated = int(r.get('rows') or '')
        except ValueError:
            stated = None
        if stated != n:
            fails.append(f'docs.tsv: {d} says rows={r.get("rows")!r} but rows.jsonl has {n}')
        try:
            pr = int(r.get('pages_read') or '')
        except ValueError:
            pr = None
        if pr != len(pages[d]):
            fails.append(f'docs.tsv: {d} says pages_read={r.get("pages_read")!r}; {len(pages[d])} pages were given: read them all')
    for d in seen:
        if d not in counts:
            fails.append(f'docs.tsv: {d!r} is not one of your documents')
    for f in fails[:80]:
        print('FAIL', f)
    if len(fails) > 80:
        print(f'... and {len(fails) - 80} more')
    print(f'documents {len(index)}; pages {sum(len(p) for p in pages.values())}; rows {n_rows}')
    print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
