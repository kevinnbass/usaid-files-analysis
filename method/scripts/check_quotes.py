#!/usr/bin/env python3
"""Check that every quotation in polls.tsv stands in the saved page it names.  Run in the lane folder: python3 -I given/check_quotes.py
polls.tsv is tab-separated with at least: row_id, page_file, quote_exact. page_file is a path inside this folder (pages/...).
HTML is reduced to its text (tags dropped, entities decoded); a PDF is read with pdftotext; white space is collapsed on both sides.
Prints each failure and a last line CHECK PASS or CHECK FAIL <n>; exit 0 or 1. Changes nothing."""
import csv, html, os, re, subprocess, sys, unicodedata
def norm(s):
    s = unicodedata.normalize('NFKC', s).replace('­', '')
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-')
    return re.sub(r'\s+', ' ', s).strip()
def text_of(path):
    raw = open(path, 'rb').read()
    if raw[:4] == b'%PDF':
        return subprocess.run(['/usr/bin/pdftotext', '-layout', path, '-'], capture_output=True).stdout.decode('utf-8', 'replace')
    t = raw.decode('utf-8', 'replace')
    t = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', t)
    return html.unescape(re.sub(r'(?s)<[^>]+>', ' ', t))
lane = sys.argv[1] if len(sys.argv) > 1 else '.'
fails, n, cache = [], 0, {}
p = os.path.join(lane, 'polls.tsv')
if not os.path.exists(p):
    print('FAIL polls.tsv is missing'); print('CHECK FAIL 1'); sys.exit(1)
for r in csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'):
    n += 1
    f = os.path.normpath(os.path.join(lane, r.get('page_file') or ''))
    if not f.startswith(os.path.normpath(lane) + os.sep) and os.path.normpath(lane) != '.':
        fails.append(f"{r.get('row_id')}: page_file is outside the lane folder"); continue
    if not os.path.isfile(f):
        fails.append(f"{r.get('row_id')}: page_file {r.get('page_file')!r} does not exist"); continue
    if f not in cache:
        cache[f] = norm(text_of(f))
    q = norm(r.get('quote_exact') or '')
    if len(q) < 15:
        fails.append(f"{r.get('row_id')}: quote_exact is shorter than 15 characters"); continue
    if q not in cache[f]:
        fails.append(f"{r.get('row_id')}: quote_exact is not in {r.get('page_file')}")
for x in fails[:60]: print('FAIL', x)
print(f'rows {n}'); print('CHECK PASS' if not fails and n else f'CHECK FAIL {len(fails) or 1}'); sys.exit(0 if not fails and n else 1)
