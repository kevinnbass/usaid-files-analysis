#!/usr/bin/env python3
"""Machine check of an adjudicating lane's hand-in (contract lanes/COMMON_adjudicate_v1.md).

Run inside a lane folder:  python3 -I given/check_adjudicate.py   (or: python3 -I scripts/check_adjudicate.py <lane folder>)
Checks decisions.jsonl: exactly one decision per item of given/items.jsonl, a decision allowed for the item's kind, `final`
holding only allowed fields and codes and consistent with the decision, evidence standing on its page of the item's document.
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
ATTR = {'shown', 'not_shown', 'not_stated', ''}
STATUS = {'final', 'draft', 'unknown'}
FINAL = {'grade', 'activity', 'tests', 'tests_why', 'attribution', 'what', 'actor', 'usaid_unit', 'counterpart', 'counterpart_type',
         'country', 'amount_printed', 'award_printed', 'period_printed', 'doc_status'}
DEC = {'finding': {'uphold_finding', 'uphold_row', 'amend'}, 'added_row': {'accept', 'amend', 'reject'}}
MARK = re.compile(r'^===== page (\d+) \[[^\]]+\] =====$', re.M)


def norm(s):
    s = unicodedata.normalize('NFC', s).replace(' ', ' ').replace('­', '')
    return re.sub(r'\s+', ' ', s).strip()


def load_pages(path):
    text = open(path, encoding='utf-8').read()
    pages, marks = {}, list(MARK.finditer(text))
    for i, m in enumerate(marks):
        body = text[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
        pages[int(m.group(1))] = (pages.get(int(m.group(1)), '') + ' ' + norm(body)).strip()
    return pages


def main():
    lane = sys.argv[1] if len(sys.argv) > 1 else '.'
    fails = []
    index = list(csv.DictReader(open(os.path.join(lane, 'given/docs_index.tsv'), newline='', encoding='utf-8'), delimiter='\t'))
    pages = {d['doc_id']: load_pages(os.path.join(lane, 'given/docs', d['file'])) for d in index}
    items = {}
    for line in open(os.path.join(lane, 'given/items.jsonl'), encoding='utf-8'):
        if line.strip():
            it = json.loads(line)
            items[it['item_id']] = it
    seen = {}
    dp = os.path.join(lane, 'decisions.jsonl')
    if not os.path.exists(dp):
        fails.append('decisions.jsonl is missing')
    else:
        for ln, line in enumerate(open(dp, encoding='utf-8'), 1):
            if not line.strip():
                continue
            w = f'decisions.jsonl line {ln}'
            try:
                d = json.loads(line)
            except ValueError as e:
                fails.append(f'{w}: not JSON ({e})'); continue
            miss = [k for k in ('item_id', 'decision', 'final', 'evidence', 'evidence_page', 'reason') if k not in d]
            if miss:
                fails.append(f'{w}: missing fields {miss}'); continue
            it = items.get(d['item_id'])
            if it is None:
                fails.append(f'{w}: item_id {d["item_id"]!r} is not one of your items'); continue
            if d['item_id'] in seen:
                fails.append(f'{w}: item {d["item_id"]} has a second decision'); continue
            seen[d['item_id']] = d
            if d['decision'] not in DEC[it['kind']]:
                fails.append(f'{w}: decision {d["decision"]!r} is not allowed for a {it["kind"]}'); continue
            f = d['final']
            if not isinstance(f, dict) or not set(f) <= FINAL:
                fails.append(f'{w}: final may only hold {sorted(FINAL)}'); continue
            if d['decision'] in ('uphold_row', 'accept', 'reject') and f:
                fails.append(f'{w}: final must be empty for {d["decision"]}')
            if d['decision'] in ('uphold_finding', 'amend') and not f:
                fails.append(f'{w}: final is empty though the row changes ({d["decision"]})')
            for k, allowed in (('grade', GRADE), ('activity', ACTIVITY), ('actor', ACTOR), ('counterpart_type', CTYPE),
                               ('attribution', ATTR), ('doc_status', STATUS)):
                if k in f and f[k] not in allowed:
                    fails.append(f'{w}: final.{k} {f[k]!r} is not an allowed code')
            if 'tests' in f:
                if not isinstance(f['tests'], list) or not set(f['tests']) <= TESTS:
                    fails.append(f'{w}: final.tests must be a list of codes from T1..T6')
                else:
                    if f['tests'] and not str(f.get('tests_why', '')).strip():
                        fails.append(f'{w}: final.tests is given without final.tests_why')
                    attr = f.get('attribution', it['row'].get('attribution', ''))
                    if 'T3' in f['tests'] and attr not in ('shown', 'not_shown', 'not_stated'):
                        fails.append(f'{w}: T3 is in final.tests but no attribution is given')
            ev, ep, doc = d['evidence'], d['evidence_page'], it['row']['doc_id']
            if not isinstance(ev, str) or not (20 <= len(ev) <= 300):
                fails.append(f'{w}: evidence must be 20 to 300 characters copied from the document')
            elif not isinstance(ep, int) or ep not in pages.get(doc, {}):
                fails.append(f'{w}: evidence_page {ep!r} is not a page of {doc}')
            elif norm(ev) not in pages[doc][ep]:
                fails.append(f'{w}: evidence is not on page {ep} of {doc}')
        for i in items:
            if i not in seen:
                fails.append(f'decisions.jsonl: no decision for {i}')
    for x in fails[:80]:
        print('FAIL', x)
    if len(fails) > 80:
        print(f'... and {len(fails) - 80} more')
    print(f'items {len(items)}; decisions {len(seen)}')
    print('CHECK PASS' if not fails else f'CHECK FAIL {len(fails)}')
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
