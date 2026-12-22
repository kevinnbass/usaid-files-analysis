"""python3 -IB build/count.py --check [--data FOLDER] [--order PDF] [--ruling PDF]   checks this page against its tables, and with a copy of
https://github.com/kevinnbass/usaid-files-data also every quotation on its page and every PDF by its hash."""
import csv, hashlib, re, subprocess, sys
from datetime import date
from pathlib import Path
from urllib.parse import unquote
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
Q, S = rd('tables/quotations.tsv'), rd('sources.tsv')
R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8')
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
def flat(t):
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"'), ('\u200b', '')): t = t.replace(a, b)
    return re.sub(r'\s+', ' ', re.sub('[\u25cf\u25cb\u25a0]', ' ', t))
papers = {s['what'].split(', ')[1]: s for s in S}
ok(len(S) == 8 and len(papers) == 8, 'six papers, the order and the ruling')
ok(len({q['id'] for q in Q}) == len(Q) and {q['paper'] for q in Q} == set(papers), 'the quotations name the eight sources')
for s in S:
    ok(re.fullmatch('[0-9a-f]{64}', s['sha256']) and s['address'].startswith({'S6': 'https://storage.courtlistener.com/', 'S7': 'https://www.ca5.uscourts.gov/'}.get(s['source_id'], 'https://www.usaid.gov/files/')), 'source ' + s['source_id'])
    ok('](' + s['address'] + ')' in R, 'the page links ' + s['source_id'])
short = {'issues', 'in concert'}
have = [q['words'].rstrip('.') for q in Q]
for name, text in (('README', R), ('LIMITS', L)):
    for line in text.splitlines():
        if line.startswith('!['): continue
        for w in re.findall(r'"([^"]+)"', line):
            ok(w in short or any(w.rstrip('.') in h for h in have), name + ' has a quotation that the table has not: ' + w[:60])
used = [w.rstrip('.') for line in (R + L).splitlines() if not line.startswith('![') for w in re.findall(r'"([^"]+)"', line) if len(w) >= 12]
for q in Q: ok(any(w in q['words'] for w in used), 'not on the page: ' + q['id'])
for page, words in re.findall(r'^\| (\d+) \| (?:[^"|]*)"([^"]+)"', R, re.M):
    ok(any(q['page'] == page and q['words'].rstrip('.') == words.rstrip('.') for q in Q), 'the page of: ' + words[:50])
for page, words in (('12', 'Our implementing partner'), ('72', 'Internews, the implementing partner for the MPU'), ('6', 'Connecting USAID partners to social media company contacts'), ('17', 'Carve out for doxing regarding local partners and staff'), ('69', 'this provision cannot stand at this juncture'), ('4', 'On June 26, 2024, the Supreme Court ruled 6-3 in Murthy v. Missouri, reversing a lower court order that had limited the contact the White House and other administration officials could have with social media')):
    ok(any(q['page'] == page and q['words'] == words for q in Q), 'the page of: ' + words)
    ok(any('"' + words + '"' in l and re.search(r'page ' + page + r'\)', l) for l in (R + L).splitlines()), 'the page has not: ' + words)
ok('A year earlier, on August 17, 2022' in R, 'the date of the email')
ok((date(2023, 9, 7) - date(2023, 7, 4)).days == 65 and '65 days after the order' in R, '65 days')
D8 = re.findall(r'^\| (\w+ \d+, \d{4}) \|', R, re.M)
ok(D8 == ['August 17, 2022', 'July 4, 2023', 'July 14, 2023', 'September 7, 2023', 'September 8, 2023', 'May 9, 2024', 'June 26, 2024'], 'the dates')
if '--data' in sys.argv:
    D = Path(sys.argv[sys.argv.index('--data') + 1])
    for k, s in papers.items():
        if k in ('order', 'ruling'): continue
        name = unquote(s['address'].rsplit('/', 1)[1])
        f = next((p for p in (D / 'originals/batch1' / name, D / 'originals/batch2' / name) if p.is_file()), None)
        ok(f and hashlib.sha256(f.read_bytes()).hexdigest() == s['sha256'], 'the PDF of ' + k)
        t = (D / 'text' / (k + '.txt')).read_text(encoding='utf-8')
        parts = re.split(r'(?m)^===== page (\d+) \[[^\n]*\] =====$', t)
        pages = {}
        for n, body in zip(parts[1::2], parts[2::2]): pages[n] = pages.get(n, '') + ' ' + flat(body)
        for q in Q:
            if q['paper'] == k: ok(flat(q['words']) in pages.get(q['page'], ''), q['id'] + ' is not on ' + k + ' page ' + q['page'])
    print(sum(q['paper'] not in ('order', 'ruling') for q in Q), 'quotations found on their pages,', len(papers) - 2, 'PDFs with the right hash')
for kind in ('order', 'ruling'):
    if '--' + kind not in sys.argv: continue
    f = Path(sys.argv[sys.argv.index('--' + kind) + 1])
    ok(hashlib.sha256(f.read_bytes()).hexdigest() == papers[kind]['sha256'], 'the PDF of the ' + kind)
    pages = [flat(t) for t in subprocess.run(['pdftotext', '-layout', str(f), '-'], capture_output=True, text=True).stdout.split('\f')]
    for q in Q:
        if q['paper'] == kind: ok(flat(q['words']) in pages[int(q['page']) - 1], q['id'] + ' is not in the ' + kind + ' on page ' + q['page'])
    print('the lines of the ' + kind + ' found on their pages')
print(len(Q), 'quotations,', len(S), 'papers')
print('count: PASS')
