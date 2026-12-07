#!/usr/bin/env python3
"""Build the image-reading lane i1_01: the pages whose embedded image the OCR service declined are read from the page image.

Run:  python3 -I scripts/make_image_lane.py

Pages: the 11 of data/record/ocr_declined.tsv (the page has a text layer; words inside its embedded image were never read),
plus 3 control pages: scanned pages on which an adjudicated row with a test quotes words that stand only in the OCR text and
were found word for word on the page image by wave v1 (data/rows/ocr_quote_checks.tsv). For a control page the lane is given no
OCR text and the control row is left out of its recorded rows, so its reading of the image can be scored against the known
quotation. Each page is rendered from the proven original at 200 dpi (pdftoppm, nice and idle I/O; no OCR on this machine) into
data/page_images_i1/ and copied into the lane. The lane writes the words of each image to image_text/<doc_id>_pNNNN.txt, a line
per page in images.tsv, and rows (reading contract) for passages in an image that meet a test and stand in no recorded row.
Key: data/keys/i1_key.tsv (which pages are controls, the known quotation and its row). A lane folder that exists is left as it is.
"""
import csv, hashlib, json, os, random, re, runpy, shutil, subprocess

P = '.'
I1 = './lanes_work/i1'
IMG = P + '/data/page_images_i1'
MARK = re.compile(r'^===== page (\d+) \[([^\]]+)\] =====$', re.M)
chk = runpy.run_path(P + '/scripts/check_third.py', run_name='lib')
norm = chk['norm']

BRIEF = '''# Image-reading lane {name} (contract image-v1; supervisor: the project session)

Your folder: `{F}/`. You write only inside it and read nothing outside it. You launch no lane, use no web, no Grok, run no OCR
program, contact nobody, delete nothing, and never run from `~/.claude`.

## Why
Two readers went through released USAID documents and wrote rows saying what each shows USAID supported or did. On the {n} pages
given to you, words that are printed inside an image (a chart, a slide, a screenshot, a scanned page) were never read by them: a
machine reading of those images was not available. You read them with your own eyes: open each PNG in `given/pages/` with your
file-reading tool and look at it. Read `given/COMMON_extract_v1.md` and `given/ADDENDUM_extract_v1_1.md` completely first: what a
row is, its fields, the activity codes, the evidence grades and the six tests are defined there and bind you.
**Your reading of the images is scored**: for some pages the supervisor already knows words that the image prints. You are not told
which pages. Copy what the image prints, letter for letter; never tidy, complete or guess a word. Write `[illegible]` for a word
you cannot read.

## What you are given
- `given/pages.tsv`: the pages (`doc_id`, `page`, `image`, `title`, `text_file`).
- `given/pages/<doc_id>_pNNNN.png`: the page as printed, 200 dpi.
- `given/text/<doc_id>_pNNNN.txt`: the page's own text layer, where it has one (words the earlier readers already had), and the
  text of the page before and after it, for context.
- `given/recorded_rows.tsv`: the rows recorded for these pages and their neighbours (`rec`, `doc_id`, `page`, `grade`, `tests`,
  `quote`, `what`). Some recorded rows have been left out on purpose.

## What to hand in
1. `image_text/<doc_id>_pNNNN.txt` for every page: every word printed inside the image or images on that page that is not in the
   page's text layer, in reading order, exactly as printed, one block per image with a blank line between. For a page that is
   wholly an image (a scan, a slide) that is the whole page. If an image has no words, write `[no words in the image]`.
2. `images.tsv`, tab-separated, header `doc_id	page	what_the_image_is	words_in_image`: one line per page; `what_the_image_is` in
   at most 25 words (for example "bar chart of survey answers", "screenshot of a Facebook post", "scan of a typed memo");
   `words_in_image` is `yes` or `no`.
3. `rows.jsonl` (may be empty): one JSON object per line with all the fields of the reading contract, for each passage **inside an
   image** that by its own words shows at least one of the six tests and that no recorded row already holds (no recorded row
   quotes it or records the same activity with that test). `quote` is copied exactly from your own `image_text` file of that page
   (40 to 600 characters, one continuous span); `tests` must not be empty; `tests_unclear` is `[]`. Rulings: a draft, plan or
   recommendation is `C_proposed`; a platform acting on its own is not `T1`; briefing Congress alone is not `T6`; monitoring of
   narratives about USAID is `T2`, not `T5`; "counter disinformation" or media literacy as such shows no test. When in doubt
   whether the words show a test, do not write the row; say so in the report.

## Finishing
1. `python3 -I given/check_image.py` here until it prints `CHECK PASS`.
2. `REPORT.md`: for each page one line (what the image is, how many words you read from it, rows written); words you could not
   read; doubts. Its last line is exactly `image: complete` or `image: incomplete <reason>`.
3. `ROUNDS.md`: an entry of at most 30 lines. If it already has an entry you were restarted: keep your files and continue from the
   first page without an `image_text` file.
Do not create a file named `DONE`. Time limit: two hours.
'''

CHECKER = r'''#!/usr/bin/env python3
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
'''


def page_parts(doc_id):
    text = open(f'{P}/data/given_text/{doc_id}.txt', encoding='utf-8').read()
    ms = list(MARK.finditer(text))
    out = {}
    for i, m in enumerate(ms):
        out.setdefault(int(m.group(1)), []).append((m.group(2), text[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(text)].strip()))
    return out


def main():
    ver = list(csv.DictReader(open(P + '/data/record/verification.tsv', newline=''), delimiter='\t'))
    by_name = {os.path.basename(v['path']): v for v in ver}
    by_id = {v['id']: v for v in ver}
    titles = {r['id']: r['title'] for r in csv.DictReader(open(P + '/data/record/official_listing.tsv', newline='', encoding='utf-8'), delimiter='\t')}
    rows = [json.loads(l) for l in open(P + '/data/rows/rows_v2.jsonl', encoding='utf-8')]
    by_uid = {r['uid']: r for r in rows}
    pages = [(by_name[r['filename']]['id'], int(r['page']), '') for r in csv.DictReader(open(P + '/data/record/ocr_declined.tsv', newline='', encoding='utf-8'), delimiter='\t')]
    seed = open(P + '/data/keys/x2_seed.txt').read().strip()
    rng = random.Random(hashlib.sha256(f'{seed}:i1'.encode()).hexdigest())
    cands = []
    for c in csv.DictReader(open(P + '/data/rows/ocr_quote_checks.tsv', newline='', encoding='utf-8'), delimiter='\t'):
        if c['verdict'] != 'exact' or c['uid'] not in by_uid:
            continue
        r = by_uid[c['uid']]
        parts = page_parts(r['doc_id']).get(r['page'], [])
        layer = ' '.join(norm(t) for lab, t in parts if lab != 'OCR of page image')
        if norm(r['quote']) not in layer and len(layer) < 200 and by_id[r['doc_id']]['path'].lower().endswith('.pdf'):   # the page is a scan: no text layer to speak of
            cands.append(r)
    rng.shuffle(cands)
    controls, used_docs = [], set()
    for r in cands:
        if r['doc_id'] not in used_docs and (r['doc_id'], r['page']) not in {(d, p) for d, p, _ in pages}:
            controls.append(r); used_docs.add(r['doc_id'])
        if len(controls) == 3:
            break
    allpages = sorted(pages + [(r['doc_id'], r['page'], r['uid']) for r in controls])
    name = 'i1_01'
    F = f'{I1}/{name}'
    os.makedirs(IMG, exist_ok=True)
    open(P + '/scripts/check_image.py', 'w', encoding='utf-8').write(CHECKER)
    for d, p, _ in allpages:
        out = f'{IMG}/{d}_p{p:04d}.png'
        if not os.path.exists(out):
            r = subprocess.run(['/usr/bin/nice', '-n', '19', '/usr/bin/ionice', '-c', '3', '/usr/bin/pdftoppm', '-r', '200', '-f', str(p), '-l', str(p), '-png', '-singlefile',
                                by_id[d]['path'], out[:-4]], capture_output=True, timeout=300)
            if r.returncode != 0 or not os.path.exists(out):
                raise SystemExit(f'could not render {d} page {p}: {r.stderr[:200]!r}')
    with open(P + '/data/keys/i1_key.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['doc_id', 'page', 'kind', 'control_uid', 'tests', 'quote'])
        for d, p, u in allpages:
            w.writerow([d, p, 'control' if u else 'declined', u, ' '.join(by_uid[u]['tests']) if u else '', norm(by_uid[u]['quote']) if u else ''])
    os.chmod(P + '/data/keys/i1_key.tsv', 0o600)
    if os.path.exists(F):
        print(f'{name} already there; pages {len(allpages)} (declined {len(pages)}, controls {len(controls)})')
        return
    os.makedirs(F + '/given/pages'); os.makedirs(F + '/given/text')
    hide = {r['uid'] for r in controls}
    control_pages = {(r['doc_id'], r['page']) for r in controls}
    with open(F + '/given/pages.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['doc_id', 'page', 'image', 'title', 'text_file'])
        for d, p, _ in allpages:
            shutil.copyfile(f'{IMG}/{d}_p{p:04d}.png', f'{F}/given/pages/{d}_p{p:04d}.png')
            parts = page_parts(d)
            with open(f'{F}/given/text/{d}_p{p:04d}.txt', 'w', encoding='utf-8') as t:
                for q in (p - 1, p, p + 1):
                    if q not in parts:
                        continue
                    for lab, body in parts[q]:
                        if (d, q) in control_pages and lab == 'OCR of page image':
                            continue          # a control page's machine reading is what the lane's own reading is scored against
                        if q == p and lab == 'OCR of page image':
                            continue
                        t.write(f'===== page {q} [{lab}]{" (THIS IS YOUR PAGE: its text layer)" if q == p else " (neighbouring page, for context)"} =====\n{body}\n\n')
                    if q == p and not any(lab != 'OCR of page image' and body and body != '[no text on this page]' for lab, body in parts[q]):
                        t.write(f'===== page {q} (THIS IS YOUR PAGE: it has no text layer; the whole page is an image) =====\n\n')
            w.writerow([d, p, f'given/pages/{d}_p{p:04d}.png', titles.get(d, ''), f'given/text/{d}_p{p:04d}.txt'])
    near = {(d, q) for d, p, _ in allpages for q in (p - 1, p, p + 1)}
    with open(F + '/given/recorded_rows.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['rec', 'doc_id', 'page', 'grade', 'tests', 'quote', 'what'])
        n = 0
        maplines = []
        for r in sorted(rows, key=lambda r: (r['doc_id'], r['page'], r['uid'])):
            if (r['doc_id'], r['page']) in near and r['uid'] not in hide:
                if (r['doc_id'], r['page']) in control_pages:
                    continue      # other rows of a control page quote its machine reading too: leave them out, the page must be read from the image
                n += 1
                maplines.append((f'k-{n:03d}', r['uid']))
                w.writerow([f'k-{n:03d}', r['doc_id'], r['page'], r['grade'], ' '.join(r['tests']), norm(r['quote']), norm(r['what'])])
    with open(P + '/data/keys/i1_recmap.tsv', 'w', encoding='utf-8') as f:
        f.write('lane\trec\tuid\n'); f.writelines(f'{name}\t{a}\t{b}\n' for a, b in maplines)
    os.chmod(P + '/data/keys/i1_recmap.tsv', 0o600)
    for fn in ('COMMON_extract_v1.md', 'ADDENDUM_extract_v1_1.md'):
        shutil.copyfile(f'{P}/lanes/{fn}', f'{F}/given/{fn}')
    shutil.copyfile(P + '/scripts/check_image.py', F + '/given/check_image.py')
    open(F + '/given/RELEASE', 'w').write('image-v1\n')
    open(F + '/BRIEF.md', 'w', encoding='utf-8').write(BRIEF.format(name=name, F=F, n=len(allpages)))
    print(f'{name} made; pages {len(allpages)} (declined {len(pages)}, controls {len(controls)}: {[(r["doc_id"], r["page"]) for r in controls]}); recorded rows given {n}')


if __name__ == '__main__':
    main()
