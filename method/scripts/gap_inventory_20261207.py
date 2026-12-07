#!/usr/bin/env python3
"""Gap inventory of 2026-12-07 (canon gap-sweeps, ~/GAP_SWEEP_STANDARD.md section 2): count each candidate gap in one pass.

Run:  python3 -I scripts/gap_inventory_20261207.py [--pages FILE]

Counts only; changes nothing. With --pages it also writes the candidate pages of the recall gap (doc_id, page, tests signalled,
rows on the page, rows with a test on the page) to FILE.
Recall candidate: a page whose given text matches a signal pattern of a test (SIGNALS below) while no adjudicated row with that
test cites that page. The patterns are a net for a third reader, not a finding: most hits will be pages the first two readers
judged rightly.
"""
import collections, csv, glob, json, os, re, sys

P = '.'
PLAT = r'(facebook|meta\b|twitter|youtube|tiktok|google|instagram|telegram|whatsapp|viber|vkontakte|platforms?\b|social media compan|tech compan)'
ACT = r'(take[- ]?downs?|taken down|took down|remov(e|es|ed|al|ing)|de-?platform|demot|de-?promot|de-?monetiz|flagg?(ed|ing)|trusted (flagger|partner)|content moderation|suspend(ed|ing)?|disabl(e|ed|ing)|deactivat|shut(ting)? down|delet(e|ed|ing)|block(ed|ing)?\b|escalat)'
SIGNALS = {
    'T1': [rf'{ACT}[^.\n]{{0,160}}{PLAT}', rf'{PLAT}[^.\n]{{0,160}}{ACT}'],
    'T2': [r'social listening', r'media monitoring', r'monitor(s|ed|ing)?[^.\n]{0,80}(social media|narrativ|disinformation|misinformation|hate speech|online|outlets|accounts|influencers)',
           r'(track|map|mapp)(s|ed|ing)?[^.\n]{0,60}(narrativ|disinformation|influencers|actors|accounts)', r'sentiment analysis', r'network analysis', r'watch ?list'],
    'T3': [r'influencers?', r'paid (content|ads?|advertis|media|promotion|post)', r'sponsored (content|post)', r'unattributed', r'unbranded', r'without (usaid )?(attribution|branding)',
           r'(no|waiv\w+|exception\w*)[^.\n]{0,40}(branding|marking)', r'counter-?(narrativ|messag)', r'messaging campaign', r'(soap opera|drama series|tv series|satir|comed|entertainment)',
           r'pre-?bunk', r'behaviou?r change'],
    'T4': [r'political part(y|ies)', r'candidates?\b', r'opposition (part|leader|figure|group|movement)', r'parliamentar(y|ian)', r'election campaign', r'campaign (staff|manager|training)'],
    'T5': [r"(usaid|agency)('s|’s)? (image|reputation|brand|narrative|story)", r'(narrativ|disinformation|misinformation|attacks?|rumou?rs?)[^.\n]{0,60}(about|against|targeting)[^.\n]{0,20}usaid',
           r'anti-usaid', r'perceptions? of usaid', r'telling (our|the usaid|usaid’s|usaid\'s) story', r'usaid[^.\n]{0,40}(visibility|public awareness)'],
    'T6': [r'american (public|audiences?|people|citizens)', r'u\.?s\.? (public|audiences?|domestic|citizens|voters|media outlets)', r'domestic (audience|disinformation|public)',
           r'in the united states', r'u\.?s\.?-based (audience|influencer|outlet|platform|media)'],
}
RX = {t: [re.compile(p, re.I) for p in ps] for t, ps in SIGNALS.items()}
PAGE = re.compile(r'^===== page (\d+) \[([^\]]*)\] =====$', re.M)


def pages_of(doc_id):
    text = open(f'{P}/data/given_text/{doc_id}.txt', encoding='utf-8').read()
    ms = list(PAGE.finditer(text))
    for i, m in enumerate(ms):
        yield int(m.group(1)), m.group(2), text[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(text)]


def main():
    rows = [json.loads(l) for l in open(P + '/data/rows/rows_v2.jsonl', encoding='utf-8')]
    for r in rows:
        r['tests'] = json.loads(r['tests']) if isinstance(r['tests'], str) else r['tests']
        r['tests_unclear'] = json.loads(r['tests_unclear']) if isinstance(r.get('tests_unclear'), str) and r['tests_unclear'] else (r.get('tests_unclear') or [])
    with_test = [r for r in rows if r['tests']]
    print(f'rows {len(rows)}; with a test {len(with_test)}')
    print('origin, all rows:', dict(collections.Counter(r.get('origin', '') for r in rows)))
    print('origin, rows with a test:', dict(collections.Counter(r.get('origin', '') for r in with_test)))
    print('status, rows with a test:', dict(collections.Counter(r.get('status', '') for r in with_test)))
    unclear = [r for r in rows if r['tests_unclear']]
    print(f'rows with tests_unclear not empty: {len(unclear)}; of them with no test at all: {sum(1 for r in unclear if not r["tests"])};',
          'by test:', dict(collections.Counter(t for r in unclear if not r['tests'] for t in r['tests_unclear'])))
    print('confidence, rows with a test:', dict(collections.Counter(r.get('confidence', '') for r in with_test)))
    # recall candidates
    on_page = collections.defaultdict(list)
    for r in rows:
        on_page[(r['doc_id'], int(r['page']))].append(r)
    docs = [d['id'] for d in csv.DictReader(open(P + '/data/record/official_listing.tsv', newline='', encoding='utf-8'), delimiter='\t')]
    n_pages = n_text = 0
    cand = []
    per_test = collections.Counter(); per_test_norow = collections.Counter(); per_test_hits = collections.Counter()
    for d in docs:
        if not os.path.exists(f'{P}/data/given_text/{d}.txt'):
            continue
        for page, kind, text in pages_of(d):
            n_pages += 1
            if len(text.strip()) < 40:
                continue
            n_text += 1
            rs = on_page.get((d, page), [])
            have = {t for r in rs for t in r['tests']}
            sig = [t for t in RX if any(rx.search(text) for rx in RX[t])]
            for t in sig:
                per_test_hits[t] += 1
            miss = [t for t in sig if t not in have]
            if miss:
                for t in miss:
                    per_test[t] += 1
                    if not rs:
                        per_test_norow[t] += 1
                cand.append(dict(doc_id=d, page=page, kind=kind, signals=' '.join(miss), rows_on_page=len(rs), rows_with_test_on_page=sum(1 for r in rs if r['tests']), chars=len(text)))
    print(f'pages in the given text {n_pages}; with text {n_text}; pages cited by a row {len(on_page)}; pages cited by a row with a test {len({k for k, v in on_page.items() if any(r["tests"] for r in v)})}')
    print('pages with a signal, by test:', dict(per_test_hits))
    print('recall candidates (signal of a test, no row with that test on the page), by test:', dict(per_test))
    print('  of them pages with no row at all, by test:', dict(per_test_norow))
    print(f'recall candidate pages (any test): {len(cand)}; with no row at all: {sum(1 for c in cand if not c["rows_on_page"])}; in {len({c["doc_id"] for c in cand})} documents; characters {sum(c["chars"] for c in cand)}')
    # control: the net must catch pages where a row with the test is known (share of test-bearing pages that the signal of that test hits)
    hit = tot = 0
    by_t = collections.Counter(); by_t_hit = collections.Counter()
    text_cache = {}
    for (d, page), rs in on_page.items():
        ts = {t for r in rs for t in r['tests']}
        if not ts:
            continue
        if d not in text_cache:
            text_cache = {d: {p: tx for p, _, tx in pages_of(d)}}
        tx = text_cache[d].get(page, '')
        for t in ts:
            by_t[t] += 1; tot += 1
            if any(rx.search(tx) for rx in RX[t]):
                by_t_hit[t] += 1; hit += 1
    print('control: of the page-and-test pairs that have an adjudicated row, the share the net catches:', f'{hit}/{tot}', {t: f'{by_t_hit[t]}/{by_t[t]}' for t in sorted(by_t)})
    # other candidates
    dec = list(csv.DictReader(open(P + '/data/record/ocr_declined.tsv', newline='', encoding='utf-8'), delimiter='\t'))
    print(f'pages whose embedded image was never read (ocr_declined.tsv): {len(dec)} in {len({r["filename"] for r in dec})} documents')
    notes = 0; files = 0
    for f in glob.glob('./lanes_work/*/*/REPORT.md') + glob.glob('./lanes_work/*/*/report.md'):
        files += 1
        notes += len(re.findall(r'(?im)^\s*[-*]\s.*\b(gap|could not|unreadable|not in the release|missing|illegible|cut off|truncated)\b', open(f, encoding='utf-8', errors='replace').read()))
    print(f'lane reports found {files}; bullet lines in them naming a gap or something unread: {notes}')
    if '--pages' in sys.argv:
        out = sys.argv[sys.argv.index('--pages') + 1]
        with open(out, 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=list(cand[0]), delimiter='\t'); w.writeheader(); w.writerows(cand)
        print('wrote', out)


if __name__ == '__main__':
    main()
