"""python3 -IB build/count.py --check [--data FOLDER] [--order PDF]   checks this page against its tables, and with a copy of
https://github.com/kevinnbass/usaid-files-data also every quotation on its page and every PDF by its hash."""
import csv, hashlib, re, subprocess, sys
from datetime import date
from pathlib import Path
from urllib.parse import unquote
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
Q, S, W = rd('tables/quotations.tsv'), rd('sources.tsv'), rd('tables/words.tsv')
RX = {'content moderation': r'content[\s-]+moderation', 'platform accountability': r'platform\s+accountability', 'trust and safety': r'trust\s+(?:and|&)\s+safety'}
REP = {'July 2023': 'publication-041', 'August 2023': 'publication-018'}
R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8')
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
def flat(t):
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"'), ('\u200b', '')): t = t.replace(a, b)
    return re.sub(r'\s+', ' ', re.sub('[\u25cf\u25cb\u25a0]', ' ', t))
papers = {s['what'].split(', ')[1]: s for s in S}
ok(len(S) == 8 and len(papers) == 8, 'seven papers and the order')
ok(len({q['id'] for q in Q}) == len(Q) and {q['paper'] for q in Q} == set(papers) - {'batch-2-206'}, 'the quotations name the sources, the transcript made by a computer is not quoted')
for s in S:
    ok(re.fullmatch('[0-9a-f]{64}', s['sha256']) and s['address'].startswith('https://storage.courtlistener.com/' if s['source_id'] == 'S8' else 'https://www.usaid.gov/files/'), 'source ' + s['source_id'])
    ok('](' + s['address'] + ')' in R, 'the page links ' + s['source_id'])
short = {'&', 'and', 'to compel', 'supporting', 'Content Moderation', 'content moderation', 'Love the reframing', 'Platform Accountability', 'a bit less polarizing', 'content moderation', 'edits-on-trust-and-safety-3-redacted', 'final'}
ok('edits-on-trust-and-safety-3-redacted' in S[1]['address'] and 'final-14aug2023' in S[1]['address'], 'the name of the August file')
have = [q['words'].rstrip('.') for q in Q]
for name, text in (('README', R), ('LIMITS', L)):
    for line in text.splitlines():
        if line.startswith('!['): continue
        for w in re.findall(r'"([^"]+)"', line):
            ok(w in short or any(w.rstrip('.') in h for h in have), name + ' has a quotation that the table has not: ' + w[:60])
used = [w.rstrip('.') for line in (R + L).splitlines() if not line.startswith('![') for w in re.findall(r'"([^"]+)"', line) if len(w) >= 12]
for q in Q: ok(q['where_used'] == 'source' or any(w in q['words'] for w in used), 'not on the page: ' + q['id'])
ok('November 2023 | 17 | "Actions to compel social media platforms to take responsibility' in R and '28, 2023' in R, 'the slide of November')
for page, words in re.findall(r'^\| (\d+) \| (?:[^"|]*)"([^"]+)"', R, re.M):
    ok(any(q['page'] == page and q['words'].rstrip('.') == words.rstrip('.') for q in Q), 'the page of: ' + words[:50])
for name in RX:
    n = [sum(w['report'] == v and w['paper'] == REP[v] and w['words'] == name for w in W) for v in REP]
    ok('| ' + name + ' | %d | %d |' % tuple(n) in R, 'the count of ' + name)
ok(len(W) == sum(w['words'] in RX and w['report'] in REP for w in W), 'the rows of words.tsv')
ok(any(w['paper'] == 'publication-018' and w['words'] == 'platform accountability' and w['page'] == '136' for w in W) and '(page 136)' in R, 'the old name on page 136')
for v, pg, a in re.findall(r'^\| (July 2023|August 2023) \| (\d+) \| "([^"]+)"', R, re.M):
    ok(any(q['paper'] == REP[v] and q['page'] == pg and q['words'].rstrip('.') == a.rstrip('.') for q in Q), 'the report and page of: ' + a[:50])
for pg, a in re.findall(r'^\| August \d+ \| [^|]+ \| (\d+) \| "([^"]+)"', R, re.M):
    ok(any(q['paper'] == 'batch-2-097' and q['page'] == pg and q['words'].rstrip('.') == a.rstrip('.') for q in Q), 'the page of the email: ' + a[:50])
ok((date(2023, 7, 14) - date(2023, 7, 4)).days == 10 and (date(2023, 8, 14) - date(2023, 8, 11)).days == 3, 'ten days and three days')
if '--data' in sys.argv:
    D = Path(sys.argv[sys.argv.index('--data') + 1])
    for k, s in papers.items():
        if k == 'order': continue
        name = unquote(s['address'].rsplit('/', 1)[1])
        f = next((p for p in (D / 'originals/batch1' / name, D / 'originals/batch2' / name) if p.is_file()), None)
        ok(f and hashlib.sha256(f.read_bytes()).hexdigest() == s['sha256'], 'the PDF of ' + k)
        t = (D / 'text' / (k + '.txt')).read_text(encoding='utf-8')
        parts = re.split(r'(?m)^===== page (\d+) \[[^\n]*\] =====$', t)
        pages = {}
        for n, body in zip(parts[1::2], parts[2::2]): pages[n] = pages.get(n, '') + ' ' + flat(body)
        if k in REP.values():
            for name, rx in RX.items():
                found = sorted(int(n) for n, body in zip(parts[1::2], parts[2::2]) for m in re.finditer(rx, body, re.I))
                ok(found == sorted(int(w['page']) for w in W if w['paper'] == k and w['words'] == name), 'the words ' + name + ' in ' + k)
        for q in Q:
            if q['paper'] == k: ok(flat(q['words']) in pages.get(q['page'], '') or flat(q['words']) in pages.get(q['page'], '').replace(' Platform Accountability ', ' '), q['id'] + ' is not on ' + k + ' page ' + q['page'])
    # on the slide the label of the row, Platform Accountability, stands in the middle of the sentence, so it is taken out there
    print(sum(q['paper'] != 'order' for q in Q), 'quotations found on their pages,', len(papers) - 1, 'PDFs with the right hash')
if '--order' in sys.argv:
    f = Path(sys.argv[sys.argv.index('--order') + 1])
    ok(hashlib.sha256(f.read_bytes()).hexdigest() == papers['order']['sha256'], 'the PDF of the order')
    pages = [flat(t) for t in subprocess.run(['pdftotext', '-layout', str(f), '-'], capture_output=True, text=True).stdout.split('\f')]
    for q in Q:
        if q['paper'] == 'order': ok(flat(q['words']) in pages[int(q['page']) - 1], q['id'] + ' is not in the order on page ' + q['page'])
    print('the line of the order found on its page')
print(len(Q), 'quotations,', len(W), 'places of the words,', len(S), 'papers')
print('count: PASS')
