"""python3 -IB build/count.py --check [--data FOLDER]   checks this page against its tables, and with a copy of
https://github.com/kevinnbass/usaid-files-data also every quotation from the USAID Files on its page and every PDF by its hash."""
import csv, hashlib, re, sys
from pathlib import Path
from urllib.parse import unquote
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
Q, S = rd('tables/quotations.tsv'), rd('sources.tsv')
R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8')
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
def flat(t):
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"'), ('\u200b', ''), ('\ufb01', 'fi')): t = t.replace(a, b)
    return re.sub(r'\s+', ' ', re.sub('[\u25cf\u25cb\u25a0]', ' ', t))
files = {s['what'].split(', ')[1]: s for s in S if s['what'].startswith('USAID Files, ')}
other = {s['source_id']: s for s in S if not s['what'].startswith('USAID Files, ')}
ok(len(files) == 8 and len(other) == 10, 'eight papers and ten other sources')
G = rd('tables/gates_grants.tsv'); total = sum(int(g['usd_committed']) for g in G); big = max(G, key=lambda g: int(g['usd_committed']))
ok(all(g['grantee'] == 'BBC Media Action' and not re.search('libya|el kul', g['purpose'], re.I) for g in G) and len({g['grant_id'] for g in G}) == len(G) and (G[0]['month'], G[-1]['month']) == ('2006-08', '2026-10'), 'the Gates grants')
ok(f'has {len(G)} grants to BBC Media Action, ${total:,} committed' in R and f"The largest, ${int(big['usd_committed']):,} in December 2010" in R and big['month'] == '2010-12' and f'All {len(G)} are in' in R, 'the Gates sums')
ok(any(q['paper'] == 'S18' and q['words'] in big['purpose'] for q in Q), 'the words of the largest Gates grant')
ok(len({q['id'] for q in Q}) == len(Q) and {q['paper'] for q in Q} == set(files) | set(other), 'the quotations name every source')
for s in S:
    ok(re.fullmatch('[0-9a-f]{64}', s['sha256']) and s['address'].startswith('https://'), 'source ' + s['source_id'])
    ok('](' + s['address'] + ')' in R, 'the page links ' + s['source_id'])
words = [q['words'] for q in Q]
for q in Q: ok('"' + q['words'].rstrip('.') in R + L, 'not on the page: ' + q['id'] + ' ' + q['words'][:50])
for name, text in (('README', R), ('LIMITS', L)):
    for line in text.splitlines():
        if line.startswith('!['): continue
        for w in words: line = line.replace('"' + w + '"', ' ').replace('"' + w.rstrip('.') + '"', ' ')
        for w in re.findall(r'"([^"]+)"', line):
            ok(w in ('Some programmatic successes', 'El Kul') or any(w.rstrip('.') in x for x in words), name + ' has a quotation that the table has not: ' + w[:60])
ok(R.count('only independent news outlet') == 3, 'the slide in the title, the picture line and the table')
ok('| 2024 | \u00a32,613,000 |' in R and '| 2025 | \u00a32,100,000 |' in R and all('\u00a3' + x in R for x in ('452,000', '566,000', '168,000')), 'the sums of the accounts')
if '--data' in sys.argv:
    D = Path(sys.argv[sys.argv.index('--data') + 1]); n = 0
    for k, s in files.items():
        name = unquote(s['address'].rsplit('/', 1)[1])
        f = next((p for p in (D / 'originals/batch1' / name, D / 'originals/batch2' / name) if p.is_file()), None)
        ok(f and hashlib.sha256(f.read_bytes()).hexdigest() == s['sha256'], 'the PDF of ' + k)
        parts = re.split(r'(?m)^===== page (\d+) \[[^\n]*\] =====$', (D / 'text' / (k + '.txt')).read_text(encoding='utf-8'))
        pages = {}
        for p, body in zip(parts[1::2], parts[2::2]): pages[p] = pages.get(p, '') + ' ' + flat(body)
        for q in Q:
            if q['paper'] == k:
                n += 1; ok(flat(q['words']) in pages.get(q['page'], ''), q['id'] + ' is not on ' + k + ' page ' + q['page'])
    print(n, 'quotations found on their pages,', len(files), 'PDFs with the right hash')
print(len(Q), 'quotations,', len(S), 'sources')
print('count: PASS')
