"""python3 -IB build/count.py --check [--data FOLDER]   checks this page against its tables, and with a copy of
https://github.com/kevinnbass/usaid-files-data also every quotation on its page and every PDF by its hash."""
import csv, hashlib, re, sys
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
ok(len(S) == 7 and len(papers) == 7, 'seven papers')
ok(len({q['id'] for q in Q}) == len(Q) and {q['paper'] for q in Q} == set(papers), 'the quotations name the seven papers')
for s in S:
    ok(re.fullmatch('[0-9a-f]{64}', s['sha256']) and s['address'].startswith('https://www.usaid.gov/files/'), 'source ' + s['source_id'])
    ok('](' + s['address'] + ')' in R, 'the page links ' + s['source_id'])
short = {'AS PREPARED', 'under the microscope', 'more enduring', 'No'}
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
ok((date(2024, 7, 23) - date(2024, 6, 26)).days == 27 and '27 days after the ruling' in R, '27 days')
ok(date(2024, 5, 9) < date(2024, 6, 26) and 'signed on May 9, 2024, before the Supreme Court ruled' in L, 'the guide before the ruling')
if '--data' in sys.argv:
    D = Path(sys.argv[sys.argv.index('--data') + 1])
    for k, s in papers.items():
        name = unquote(s['address'].rsplit('/', 1)[1])
        f = next((p for p in (D / 'originals/batch1' / name, D / 'originals/batch2' / name) if p.is_file()), None)
        ok(f and hashlib.sha256(f.read_bytes()).hexdigest() == s['sha256'], 'the PDF of ' + k)
        t = (D / 'text' / (k + '.txt')).read_text(encoding='utf-8')
        parts = re.split(r'(?m)^===== page (\d+) \[[^\n]*\] =====$', t)
        pages = {}
        for n, body in zip(parts[1::2], parts[2::2]): pages[n] = pages.get(n, '') + ' ' + flat(body)
        for q in Q:
            if q['paper'] == k: ok(flat(q['words']) in pages.get(q['page'], ''), q['id'] + ' is not on ' + k + ' page ' + q['page'])
    print(len(Q), 'quotations found on their pages,', len(papers), 'PDFs with the right hash')
print(len(Q), 'quotations,', len(S), 'papers')
print('count: PASS')
