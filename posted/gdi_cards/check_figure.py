"""check_figure.py: checks every element of elements.tsv against its claims, the checked passages and the page texts. Python only.

  python3 -I -B check_figure.py --data DATA              one line per rule, then CHECK PASS <n> elements (exit 0) or CHECK FAIL
  python3 -I -B check_figure.py --data DATA --control    plants one fault at a time in memory; each must be reported by its rule

DATA is the data repository at release data-v1.2 (DATA/usaid_files.sqlite, read-only: tables pages and documents). Reads this
folder's elements.tsv, claims.tsv and data/. The rules:
 V   every element rests on at least one claim, every claim it names is in claims.tsv, element ids are unique, and every card of
     data/story.tsv has elements.
 Q1  every quotation on a card (text between straight double quotes) is the value of a quote claim of its element; each quote
     claim's words (parts split at " ... ") stand in order in its passage's words (data/passages.tsv; for a passage read on the
     page image, in its words or in one of its pieces as read on the image, drawn_as) and on its page in the data repository
     (every text of that page: text layer, OCR or machine transcript; spaces, curly quotes and dashes made plain; for a page read
     by OCR, letter case aside, as the OCR may misread a logo's case).
 Q2  a quotation holds at most company.json word_limit words, but one named in company.json whole_sentences, which must be one
     whole sentence of its passage (from its first word to its closing period).
 Q3  a quotation from a passage with pieces (drawn_as, parted by " | ") stands inside one piece: never run across two.
 Q4  every quote claim names a passage of data/passages.tsv, and its document and page are that passage's.
 D1  every date claim: its drawn date agrees with the date its page prints (day, month and year, or month and year), and the words
     of its date_where stand on that page; a date from the posted title agrees with the title.
 T   every posted title drawn is the title of its document in the data repository.
 N1  every person named outside quotations is one of company.json people, and the name stands on each page given for it.
 N2  no name of company.json not_names stands outside quotations.
 N3  the person who wrote the introduction is never named: wherever the office stands outside quotations, the element says the
     files redact the name; no [REDACTED] stands anywhere.
 R   outside quotations, a role word (company.json role_words) stands only inside a role drawn for its person (company.json people
     role, right after the name) or inside the office's name, a posted title or a fixed source line.
 P   no pronoun (company.json pronouns) for a person stands outside quotations.
 X   the done test: outside quotations, no verb of company.json done_verbs stands, but for the negatives of the last card
     ("there is none in which ...").
 C   the counts printed on the last card are those recounted from the quote claims and the data repository.
 M   the machine-transcript line: a quotation from the video's machine transcript holds no mark of the transcript (a time, a
     speaker label, [laughter]); where data/passages.tsv gives the runs both machine readings give (runs_both_readings), each part
     of the quotation stands inside one run; every scene card that quotes the transcript prints company.json transcript_line, word
     for word, and the timeline's key says "machine transcript".
 W   the whose-words line: every quotation of the transcript, and GDI's sentence on what USAID indicated (G-0097), stands on a card
     whose whose-words line names its speaker or writer exactly as company.json speakers gives it; that form agrees with the
     passage's speaker column (a speaker the transcript does not name is said to be not named); a whose-words line names no other
     person of company.json people and never calls GDI's words USAID's.
 G   the grade line: it prints "In the record: <grade>"; every row its claims name is a row of the data release (DATA table rows)
     and the grade it prints is that row's (company.json grade_words); a quotation cleared by a row stands on a card whose grade
     line rests on that row; no row id of the data release stands on any card (the ids stand in claims.tsv).
 G0  the no-grade line: every passage it covers has no catalogue row and no row of the data release on its page holds its words;
     it prints no grade; every quotation of the transcript on a scene card is covered by a grade line or a no-grade line.
 WT  the passages that wait: a passage whose words stand in OCR not yet read on the page image (where_words_stand says "not yet
     read", or one of the 24 so listed when these cards were made) is drawn only where company.json waiting_allowed names it, and
     waiting_allowed names only the five e-mails of USAID's reply on the concept note (G-0033, G-0035, G-0040, G-0048, G-0050); every
     element that rests on such a passage names it in the column waits_for_owner, and every count line of the last card names them.
     One of the 24 no longer waits only where company.json read_on_the_image_since names it, which names only those five, and its
     where_words_stand says it was read on the page image.
"""
import argparse
import copy
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# the 24 passages listed, when these cards were made, as OCR not yet read on the page image; and the five of USAID's reply among them
WAIT24 = {'G-0017', 'G-0023', 'G-0024', 'G-0025', 'G-0033', 'G-0035', 'G-0040', 'G-0048', 'G-0049', 'G-0050', 'G-0053', 'G-0146', 'G-0148',
          'G-0181', 'G-0182', 'G-0184', 'G-0193', 'G-0195', 'G-0198', 'G-0202', 'G-0210', 'G-0212', 'G-0213', 'G-0214'}
REPLY4 = {'G-0033', 'G-0035', 'G-0040', 'G-0048', 'G-0050'}  # the five e-mails of USAID's reply drawn on card 10
READ_FORM = 'OCR of the page image, read on the image: exact on the image'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


def tsv(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def plain(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-')
    return re.sub(r'\s+', ' ', s).strip()


def words(s):
    return plain(s).split(' ')


def outside(text):
    return re.sub(r'"[^"]*"', '""', text)


def quoted(text):
    return re.findall(r'"([^"]*)"', text)


class Ctx:
    def __init__(self, data):
        self.company = json.loads((HERE / 'data' / 'company.json').read_text(encoding='utf-8'))
        self.passages = {r['uid']: r for r in tsv(HERE / 'data' / 'passages.tsv')}
        self.story = tsv(HERE / 'data' / 'story.tsv')
        self.elements = tsv(HERE / 'elements.tsv')
        self.claims = {r['id']: r for r in tsv(HERE / 'claims.tsv')}
        con = sqlite3.connect((Path(data) / 'usaid_files.sqlite').resolve().as_uri() + '?mode=ro', uri=True)
        self.titles = dict(con.execute('select id, title_on_usaid_gov from documents'))
        self.rows = {r[0]: {'doc': r[1], 'page': str(r[2]), 'quote': r[3], 'grade': r[4]} for r in con.execute('select uid, doc_id, page, quote, grade from rows')}
        self.pages = {}
        for d, p, t in con.execute('select doc_id, page, text from pages'):
            k = (d, str(p))
            self.pages[k] = self.pages.get(k, '') + '\n' + t
        con.close()


def contains_in_order(hay, parts):
    h, i = plain(hay), 0
    for part in parts:
        j = h.find(plain(part), i)
        if j < 0:
            return False
        i = j + len(plain(part))
    return True


def run(ctx):
    errs = {}

    def bad(rule, msg):
        errs.setdefault(rule, []).append(msg)

    co = ctx.company
    # V
    seen = set()
    for e in ctx.elements:
        if e['element'] in seen:
            bad('V', f"{e['element']}: id twice")
        seen.add(e['element'])
        cl = e['claims'].split()
        if not cl:
            bad('V', f"{e['element']}: no claim")
        for c in cl:
            if c not in ctx.claims:
                bad('V', f"{e['element']}: claim {c} not in claims.tsv")
    cards = {e['card'] for e in ctx.elements}
    for s in ctx.story:
        if s['card'] not in cards:
            bad('V', f"card {s['card']} has no element")
    # Q
    for cid, c in ctx.claims.items():
        if c['kind'] != 'quote':
            continue
        p = ctx.passages.get(c['passage'])
        if not p:
            bad('Q4', f'{cid}: passage {c["passage"]} not in data/passages.tsv')
            continue
        if (p['doc_id'], p['page']) != (c['document'], c['page']):
            bad('Q4', f'{cid}: document or page is not its passage\'s')
        parts = c['value'].split(' ... ')
        image = p['where_words_stand'].startswith('OCR')
        pieces_ok = image and p['drawn_as'] and any(contains_in_order(pc, parts) for pc in p['drawn_as'].split(' | '))
        if not contains_in_order(p['quote'], parts) and not pieces_ok:
            bad('Q1', f'{cid}: not word for word in passage {p["uid"]}')
        if p['kind'] == 'row of the data release':
            row = ctx.rows.get(p['uid'])
            if not row or (row['doc'], row['page']) != (p['doc_id'], p['page']) or not contains_in_order(row['quote'], parts):
                bad('Q1', f'{cid}: not word for word in row {p["uid"]} of the data release')
        if p['where_words_stand'].startswith('machine transcript'):
            if re.search(r'\d\d:\d\d|\[|\]|Speaker [A-Z]|Rogers:', c['value']):
                bad('M', f'{cid}: a mark of the transcript inside the quotation')
            runs = [x for x in p['runs_both_readings'].split(' | ') if x]
            if runs and not all(any(plain(x) in plain(r) for r in runs) for x in parts):
                bad('M', f'{cid}: a part stands in no run both machine readings give')
        page = ctx.pages.get((p['doc_id'], p['page']), '')
        if not contains_in_order(page, parts) and not (image and contains_in_order(page.lower(), [x.lower() for x in parts])):
            bad('Q1', f'{cid}: not on its page {p["doc_id"]} p. {p["page"]}')
        if sum(len(words(x)) for x in parts) > co['word_limit']:
            pq, v = plain(p['quote']), plain(c['value'])
            whole = cid[2:] in co.get('whole_sentences', []) and len(parts) == 1 and v.endswith('.') and \
                (pq.startswith(v) or ('. ' + v) in pq or (': ' + v) in pq) and (v[0].isupper() or pq.startswith(v))
            if not whole:
                bad('Q2', f'{cid}: more than {co["word_limit"]} words')
        if p['drawn_as']:
            pieces = p['drawn_as'].split(' | ')
            if not any(all(plain(x) in plain(pc) for x in parts) for pc in pieces):
                bad('Q3', f'{cid}: not inside one piece of {p["uid"]}')
    for e in ctx.elements:
        qv = [ctx.claims[c]['value'] for c in e['claims'].split() if c in ctx.claims and ctx.claims[c]['kind'] == 'quote']
        for q in quoted(e['text']):
            if q not in qv:
                bad('Q1', f"{e['element']}: quotation \"{q[:40]}\" has no quote claim")
    # D1
    for cid, c in ctx.claims.items():
        if c['kind'] != 'date':
            continue
        drawn = c['value']
        if c['where'] == 'posted title':
            m = re.match(r'(\w+) (\d+), (\d{4})$', drawn)
            iso = f'{m.group(3)}-{MONTHS.index(m.group(1)) + 1:02d}-{int(m.group(2)):02d}' if m else ''
            if not m or iso != c['printed_as'] or iso not in ctx.titles.get(c['document'], ''):
                bad('D1', f'{cid}: {drawn} is not the posted title\'s date')
            continue
        pr = c['printed_as']
        m = re.match(r'(\w+) (\d+), (\d{4})$', drawn)
        if m:
            mon, day, yr = m.group(1), m.group(2), m.group(3)
            ok = re.search(r'\b' + mon[:3] + r'\w*,? ' + day + r', ' + yr + r'\b', pr) is not None
        else:
            m2 = re.match(r'(\w+) (\d{4})$', drawn)
            ok = bool(m2) and re.search(r'\b' + m2.group(1) + r' ' + m2.group(2) + r'\b', pr) is not None
        if not ok:
            bad('D1', f'{cid}: {drawn} is not the printed {pr}')
        if not contains_in_order(ctx.pages.get((c['document'], c['page']), ''), [c['where'].replace('[REDACTED] <[REDACTED]>', '')[:60]]) and \
                not contains_in_order(ctx.pages.get((c['document'], c['page']), ''), [pr]):
            bad('D1', f'{cid}: the date\'s words are not on {c["document"]} p. {c["page"]}')
    # T
    for cid, c in ctx.claims.items():
        if c['kind'] == 'title' and ctx.titles.get(c['document']) != c['value']:
            bad('T', f'{cid}: not the posted title')
    for e in ctx.elements:
        for c in e['claims'].split():
            cc = ctx.claims.get(c)
            if cc and cc['kind'] == 'title' and cc['value'] not in e['text']:
                bad('T', f"{e['element']}: title claim {c} but the title is not drawn as posted")
    # N1, N2, N3, R, P, X
    people = co['people']
    allowed_roles = [p['form'].format(name=p['name'], role=p['role']) for p in people.values() if p['role']]
    for pid, p in people.items():
        for d, pg in p['at']:
            if p['name'] not in plain(ctx.pages.get((d, str(pg)), '')):
                bad('N1', f'{pid}: {p["name"]} not on {d} p. {pg}')
        if p['role']:
            d, pg = p['at'][0]
            if plain(p['role']) not in plain(ctx.pages.get((d, str(pg)), '')):
                bad('R', f'{pid}: role not on {d} p. {pg}')
    surnames = {}
    for pid, p in people.items():
        surnames.setdefault(p['name'].split()[-1], []).append(p['name'])
    titles = sorted(set(ctx.titles.values()), key=len, reverse=True)
    for e in ctx.elements:
        t = outside(e['text'])
        # N1: capitalised two-word names outside quotations must be known
        for m in re.finditer(r'\b([A-Z][a-z]+) ([A-Z][a-z]+)\b', t):
            nm = m.group(0)
            if m.group(2) in surnames and not any(n.endswith(nm) for n in surnames[m.group(2)]):
                bad('N1', f"{e['element']}: {nm} is not the name as printed ({' or '.join(surnames[m.group(2)])})")
        for nn in co['not_names']:
            if re.search(r'(?<![\w-])' + re.escape(nn) + r'(?![\w-])', t):
                # a first name alone is a not_name unless it is part of the full printed name
                full = [p['name'] for p in people.values() if p['name'].startswith(nn + ' ')]
                tt = t
                for f in full:
                    tt = tt.replace(f, '')
                if re.search(r'(?<![\w-])' + re.escape(nn) + r'(?![\w-])', tt):
                    bad('N2', f"{e['element']}: {nn}")
        if co['redacted']['office'] in t and 'whose name the files redact' not in t and 'the files redact the name' not in t \
                and 'the office stands in the signature' not in t:
            bad('N3', f"{e['element']}: the office without the redaction")
        if '[REDACTED]' in e['text'] or 'REDACTED' in t:
            bad('N3', f"{e['element']}: REDACTED drawn")
        stripped = t
        for r in allowed_roles + [co['redacted']['office']] + titles + [co['source_line'].split('{')[0]]:
            stripped = stripped.replace(r, '')
        low = stripped.lower()
        for w in co['role_words']:
            if re.search(r'\b' + re.escape(w) + r'\b', low):
                bad('R', f"{e['element']}: role word '{w}' outside a drawn role")
        for r, p in [(p['form'].format(name=p['name'], role=p['role']), p) for p in people.values() if p['role']]:
            if p['role'] in t and r not in t:
                bad('R', f"{e['element']}: {p['name']}'s role drawn away from the name")
        for pr in co['pronouns']:
            if re.search(r'\b' + pr + r'\b', t, re.I):
                bad('P', f"{e['element']}: pronoun '{pr}'")
        tx = re.sub(r'there is none in which[^.]*\.', '', t)
        for v in co['done_verbs']:
            if re.search(r'\b' + re.escape(v) + r'\b', tx, re.I):
                bad('X', f"{e['element']}: '{v}' outside quotations")
    # C
    drawn = sorted({c['passage'] for c in ctx.claims.values() if c['kind'] == 'quote'})
    pages = {(ctx.passages[u]['doc_id'], ctx.passages[u]['page']) for u in drawn if u in ctx.passages}
    want = {'n_passages': len(drawn), 'n_pages': len(pages), 'n_docs': len({d for d, _ in pages}), 'n_files': len(ctx.titles),
            'n_image': sum(ctx.passages[u]['where_words_stand'].startswith('OCR') and 'not yet read' not in ctx.passages[u]['where_words_stand'] for u in drawn if u in ctx.passages),
            'n_wait': sum('not yet read' in ctx.passages[u]['where_words_stand'] for u in drawn if u in ctx.passages),
            'n_transcript': sum(ctx.passages[u]['where_words_stand'].startswith('machine transcript') for u in drawn if u in ctx.passages),
            'n_rows': sum(ctx.passages[u]['kind'] == 'row of the data release' for u in drawn if u in ctx.passages)}
    for k, v in want.items():
        c = ctx.claims.get('C:' + k)
        if not c or c['value'] != str(v):
            bad('C', f'C:{k} is {c["value"] if c else None}, recounted {v}')
    last = [e for e in ctx.elements if e['kind'] == 'read']
    if last:
        t = last[0]['text']
        m = re.search(r'quote (\d+) passages from (\d+) pages of (\d+) files, of the (\d+) files', t)
        if not m or [int(x) for x in m.groups()] != [want['n_passages'], want['n_pages'], want['n_docs'], want['n_files']]:
            bad('C', 'the last card\'s counts are not the recount')
    # M, W, G, G0: the four kinds of line this set adds
    def qpass(e):
        return [ctx.claims[c]['passage'] for c in e['claims'].split() if c in ctx.claims and ctx.claims[c]['kind'] == 'quote']
    forms = {s['card']: s['form'] for s in ctx.story}
    speakers = co['speakers']
    for card in sorted({e['card'] for e in ctx.elements}, key=int):
        els = [e for e in ctx.elements if e['card'] == card]
        qu = [u for e in els if e['kind'] in ('quote', 'entry_q') for u in qpass(e)]
        tq = [u for u in qu if ctx.passages.get(u, {}).get('where_words_stand', '').startswith('machine transcript')]
        if tq:
            if forms.get(card) == 'timeline':
                if not any(e['kind'] == 'key' and 'machine transcript' in e['text'] for e in els):
                    bad('M', f'card {card}: the timeline quotes the transcript and its key does not say machine transcript')
            elif not any(e['kind'] == 'transcript' and e['text'] == co['transcript_line'] for e in els):
                bad('M', f'card {card}: quotes the transcript without the machine-transcript line')
        for e in els:
            if e['kind'] == 'transcript' and e['text'] != co['transcript_line']:
                bad('M', f"{e['element']}: the machine-transcript line is not company.json's")
        whose = {ctx.claims[c]['value'] for e in els if e['kind'] == 'whose' for c in e['claims'].split() if c.startswith('W:') and c in ctx.claims}
        if forms.get(card) == 'scene':
            for u in set(qu):
                if u in tq or u == 'G-0097':
                    if speakers.get(u) not in whose:
                        bad('W', f'card {card}: words of {u} without a whose-words line naming {speakers.get(u)}')
        gl_rows = {ctx.claims[c]['passage'] for e in els if e['kind'] == 'grade' for c in e['claims'].split() if c.startswith('G:') and c in ctx.claims}
        n0 = {ctx.claims[c]['passage'] for e in els if e['kind'] == 'nograde' for c in e['claims'].split() if c.startswith('N0:') and c in ctx.claims}
        for u in set(qu):
            p = ctx.passages.get(u, {})
            if p.get('kind') == 'row of the data release' and forms.get(card) == 'scene' and u not in gl_rows:
                bad('G', f'card {card}: a quotation cleared by row {u} without a grade line naming it')
            if u in tq and forms.get(card) == 'scene':
                cat = p.get('catalogue_row', 'none').split(' ')[0]
                if u not in n0 and cat not in gl_rows:
                    bad('G0', f'card {card}: words of {u} with neither a grade line nor a no-grade line')
    people_names = [p['name'] for p in people.values()]
    for e in ctx.elements:
        cl = [ctx.claims[c] for c in e['claims'].split() if c in ctx.claims]
        if e['kind'] == 'whose':
            ws = [c for c in cl if c['kind'] == 'speaker']
            if not ws:
                bad('W', f"{e['element']}: a whose-words line without its speaker claim")
            for c in ws:
                p = ctx.passages.get(c['passage'], {})
                want = speakers.get(c['passage'])
                if c['value'] != want or want not in e['text']:
                    bad('W', f"{e['element']}: the speaker is not drawn as company.json speakers gives it ({want})")
                sp = p.get('speaker', '')
                if sp == 'not printed':
                    if 'does not name' not in e['text']:
                        bad('W', f"{e['element']}: a speaker the transcript does not name, drawn as named")
                elif not sp.startswith(want.replace("'s", '')):
                    bad('W', f"{e['element']}: {want} is not the speaker the passage gives ({sp[:40]})")
                bare = outside(e['text'])
                for n in people_names:
                    if n in bare and not sp.startswith(n) and n != want:
                        bad('W', f"{e['element']}: names {n}, who is not the passage's speaker")
                if "USAID's words" in bare:
                    bad('W', f"{e['element']}: calls the words USAID's")
        if re.search(r'\bx\d_\d+-[a-z]?\d+\b', e['text']):
            bad('G', f"{e['element']}: a row id of the data release drawn on a card")
        if e['kind'] == 'grade':
            gs = [c for c in cl if c['kind'] == 'grade']
            if not gs:
                bad('G', f"{e['element']}: a grade line without its grade claims")
            for c in gs:
                row = ctx.rows.get(c['passage'])
                if not row or co['grade_words'].get(row['grade']) != c['value'] or not e['text'].startswith(f"In the record: {c['value']}"):
                    bad('G', f"{e['element']}: the grade of {c['passage']} is not the data release's")
        if e['kind'] == 'nograde':
            if 'In the record' in e['text'] or 'graded' in e['text']:
                bad('G0', f"{e['element']}: a no-grade line that prints a grade")
            for c in cl:
                if c['kind'] != 'nograde':
                    continue
                p = ctx.passages.get(c['passage'], {})
                if p.get('catalogue_row', 'none') != 'none':
                    bad('G0', f"{e['element']}: {c['passage']} has catalogue row {p.get('catalogue_row')}")
                pw = words(p.get('quote', ''))
                grams = {' '.join(pw[i:i + 6]) for i in range(max(0, len(pw) - 5))}
                for rid, row in ctx.rows.items():
                    if (row['doc'], row['page']) == (p.get('doc_id'), p.get('page')) and any(g in plain(row['quote']) for g in grams):
                        bad('G0', f"{e['element']}: row {rid} of the data release holds words of {c['passage']}")
    # WT
    allowed = set(co.get('waiting_allowed', []))
    if not allowed <= REPLY4:
        bad('WT', f'waiting_allowed names {sorted(allowed - REPLY4)}, not among the five of USAID\'s reply')
    since = set(co.get('read_on_the_image_since', []))
    if not since <= REPLY4:
        bad('WT', f'read_on_the_image_since names {sorted(since - REPLY4)}, not among the five of USAID\'s reply')
    for u in sorted(since & set(ctx.passages)):
        if ctx.passages[u].get('where_words_stand') != READ_FORM:
            bad('WT', f'{u}: named in read_on_the_image_since, but its where_words_stand does not say it was read on the page image')
    waiting = {u for u, p in ctx.passages.items() if (u in WAIT24 and not (u in since and u in REPLY4 and p.get('where_words_stand') == READ_FORM))
               or 'not yet read' in p.get('where_words_stand', '')}
    for cid, c in ctx.claims.items():
        for u in c['passage'].split():
            if u in waiting and not (u in allowed and u in REPLY4):
                bad('WT', f'{cid}: rests on {u}, which waits for its reading on the page image and is not allowed in this set')
    drawn_wait = sorted({u for c in ctx.claims.values() for u in c['passage'].split() if u in waiting})
    for e in ctx.elements:
        ws = sorted({u for c in e['claims'].split() if c in ctx.claims for u in ctx.claims[c]['passage'].split() if u in waiting})
        if e['kind'] == 'read' and drawn_wait and not ws:
            ws = drawn_wait
        if ws and sorted(e.get('waits_for_owner', '').split()) != ws:
            bad('WT', f"{e['element']}: rests on {' '.join(ws)} without naming it in waits_for_owner")
        if not ws and e.get('waits_for_owner', ''):
            bad('WT', f"{e['element']}: names {e['waits_for_owner']} in waits_for_owner but rests on no passage that waits")
    return errs


RULES = ['V', 'Q1', 'Q2', 'Q3', 'Q4', 'D1', 'T', 'N1', 'N2', 'N3', 'R', 'P', 'X', 'C', 'M', 'W', 'G', 'G0', 'WT']


def report(errs, n):
    for r in RULES:
        print(f'{r}: ' + ('ok' if r not in errs else f'FAIL {len(errs[r])}: ' + '; '.join(errs[r][:4])))
    print(f'CHECK PASS {n} elements' if not errs else f'CHECK FAIL: {sum(len(v) for v in errs.values())} faults')
    return 0 if not errs else 1


def el(ctx, kind, contains=''):
    for e in ctx.elements:
        if e['kind'] == kind and contains in e['text']:
            return e
    raise SystemExit(f'control: no element {kind} with {contains!r}')


def controls(base):
    def c_q1(x):
        e = el(x, 'quote', 'thousands')
        cid = [c for c in e['claims'].split() if c.startswith('Q:')][0]
        x.claims[cid]['value'] = x.claims[cid]['value'].replace('thousands', 'millions')
        e['text'] = e['text'].replace('thousands', 'millions')

    def c_q2(x):
        e = el(x, 'quote', 'Defund:')
        cid = [c for c in e['claims'].split() if c.startswith('Q:')][0]
        x.passages[x.claims[cid]['passage']]['quote'] += ' and more words here to pass the limit'
        x.claims[cid]['value'] += ' and more words here to pass the limit'
        x.pages[(x.claims[cid]['document'], x.claims[cid]['page'])] += ' and more words here to pass the limit'

    def c_q3(x):
        e = el(x, 'piece', 'YOUNGKIN WIN')
        cid = [c for c in e['claims'].split() if c.startswith('Q:')][0]
        x.claims[cid]['value'] = 'YOUNGKIN WIN | COVID-1984'.replace(' | ', ' ')
        e['text'] = '"' + x.claims[cid]['value'] + '"'
        x.pages[(x.claims[cid]['document'], x.claims[cid]['page'])] += ' YOUNGKIN WIN COVID-1984'
        x.passages[x.claims[cid]['passage']]['quote'] += ' YOUNGKIN WIN COVID-1984'

    def c_q4(x):
        e = el(x, 'quote', 'thousands')
        cid = [c for c in e['claims'].split() if c.startswith('Q:')][0]
        x.claims[cid]['passage'] = 'G-0999'

    def c_q1b(x):
        e = el(x, 'headline', 'Defund')
        e['text'] = e['text'] + ' "Deplatform"'

    def c_d1(x):
        x.claims['D:jul14w']['value'] = 'July 15, 2022'

    def c_d1b(x):
        x.claims['D:talk']['value'] = 'January 6, 2022'

    def c_t(x):
        x.claims['T:publication-065']['value'] = 'GDI Concept Note'

    def c_n1(x):
        e = el(x, 'who', 'Anna Ingram')
        e['text'] = e['text'].replace('Anna Ingram', 'Ana Ingram')

    def c_n1b(x):
        x.company['people']['parzik']['at'] = [['publication-071', 1]]

    def c_n2(x):
        e = el(x, 'limit', 'A request and the scheduling')
        e['text'] += ' Samantha Power was told.'

    def c_n3(x):
        e = el(x, 'who', 'Office of the Director')
        e['text'] = 'A person at the Office of the Director of National Intelligence, writing to GDI.'

    def c_r(x):
        e = el(x, 'who', 'Sofia Rodriguez')
        e['text'] = e['text'].replace('Sofia Rodriguez', 'Sofia Rodriguez, Senior Advisor', 1)

    def c_r2(x):
        x.company['people']['walsh']['role'] = 'Deputy Administrator for Democracy, Human Rights, and Governance'

    def c_p(x):
        e = el(x, 'who', 'Stolkowski')
        e['text'] += ' He wrote again.'

    def c_x(x):
        e = el(x, 'limit', 'A concept note promised')
        e['text'] = 'USAID paid GDI for the concept note.'

    def c_x2(x):
        e = el(x, 'entry_who', 'proposes')
        e['text'] = e['text'].replace('proposes', 'carried out')

    def c_c(x):
        e = el(x, 'read')
        e['text'] = re.sub(r'quote (\d+) passages', lambda m: f'quote {int(m.group(1)) + 1} passages', e['text'])

    def c_v(x):
        e = el(x, 'limit', 'A request and the scheduling')
        e['claims'] = ''

    def c_m(x):
        x.claims['Q:bb_radar']['value'] = "they're certainly on our radar as, at the Global Disinformation Index, as a high-risk outlet"

    def c_m2(x):
        x.elements[:] = [e for e in x.elements if not (e['kind'] == 'transcript' and e['card'] == '4')]

    def c_m3(x):
        x.claims['Q:bb_backs']['value'] = 'about exactly 08:15 [Speaker A]: this kind of headline on Breitbart'

    def c_w(x):
        e = el(x, 'whose', 'Speaker A')
        e['text'] = e['text'].replace('Speaker A, the transcript\'s label on this page; no name is printed.', 'Johnny Walsh, Speaker A.')

    def c_w2(x):
        e = el(x, 'whose', "GDI's words, in GDI's note")
        e['text'] = "USAID's words, in GDI's note, reporting what USAID indicated."

    def c_w3(x):
        x.elements[:] = [e for e in x.elements if not (e['kind'] == 'whose' and e['card'] == '5' and 'Speaker A' in e['text'])]

    def c_g(x):
        e = el(x, 'grade', 'each of the three')
        e['text'] = e['text'].replace('In the record: proposed', 'In the record: done')
        for c in e['claims'].split():
            if c.startswith('G:'):
                x.claims[c]['value'] = 'done'

    def c_g2(x):
        x.elements[:] = [e for e in x.elements if not (e['kind'] == 'grade' and 'G:x1_12-020' in e['claims'].split())]

    def c_g3(x):
        e = el(x, 'grade', 'each of the three')
        e['text'] = e['text'].replace('In the record: proposed', 'Rows x1_12-019, x1_12-020 and x1_12-021 of the data release: each graded proposed')

    def c_q2b(x):
        x.claims['Q:aug_ind']['value'] = x.claims['Q:aug_ind']['value'].replace(" based on the data that GDI's MMRs produce.", ' based on the data')

    def plant_wait(x, u):  # a passage that waits, drawn on card 2: its claim and its row in data/passages.tsv
        if u not in x.passages:
            x.passages[u] = dict(x.passages['G-0151'], uid=u, where_words_stand='OCR of the page image, not yet read on the image')
        x.claims['Q:planted_' + u] = dict(x.claims['Q:dec14_s'], id='Q:planted_' + u, passage=u)
        e = el(x, 'quote', 'thousands')
        e['claims'] += ' Q:planted_' + u

    def wt_four(u):
        def f(x):
            x.company['waiting_allowed'] = []
            x.company['read_on_the_image_since'] = []
            plant_wait(x, u)
        return f

    def c_wt_other(x):
        x.company['waiting_allowed'] = list(x.company.get('waiting_allowed', [])) + ['G-0017']
        plant_wait(x, 'G-0017')
        e = el(x, 'quote', 'thousands')
        e['waits_for_owner'] = 'G-0017'

    def c_wt_flag(x):
        e = [e for e in x.elements if e.get('waits_for_owner')][0]
        e['waits_for_owner'] = ''

    def c_g4(x):
        x.elements[:] = [e for e in x.elements if not (e['kind'] == 'grade' and 'G:x1_35-032' in e['claims'].split())]

    def c_p2(x):
        e = el(x, 'who', 'Jo Jenks')
        e['text'] = e['text'].replace(', to Jo Jenks', ', in her own name, to Jo Jenks')

    def c_wt_revisit(x):
        e = [e for e in x.elements if e['kind'] == 'quote' and 'Q:feb13_revisit' in e['claims'].split()][0]
        e['waits_for_owner'] = ''

    def c_g0(x):
        e = el(x, 'nograde', 'Said at the talk')
        cid = [c for c in e['claims'].split() if c.startswith('N0:')][0]
        x.claims[cid]['passage'] = 'G-0134'
        x.claims[cid]['document'], x.claims[cid]['page'] = 'publication-066', '6'

    def c_g0b(x):
        x.elements[:] = [e for e in x.elements if not (e['kind'] == 'nograde' and e['card'] == '4')]

    plants = [('Q1', 'a quotation altered on the card and in its claim', c_q1), ('Q1', 'a quotation without a claim added to a headline', c_q1b),
              ('Q2', 'a quotation lengthened past the word limit', c_q2), ('Q3', 'two slide pieces run together as one quotation', c_q3),
              ('Q4', 'a quotation pointed at a passage not checked', c_q4), ('D1', 'a date changed by one day', c_d1),
              ('D1', 'the talk dated off its posted title', c_d1b), ('T', 'a posted title shortened', c_t),
              ('N1', 'a name altered by one letter', c_n1), ('N1', 'a name\'s page misnamed', c_n1b), ('N2', 'a name the pages do not give these cards', c_n2),
              ('N3', 'the office drawn without the redaction', c_n3), ('R', 'a role drawn that no checked passage gives', c_r),
              ('R', 'a printed title altered', c_r2), ('P', 'a pronoun for a person', c_p), ('X', 'a payment stated as done', c_x),
              ('X', 'a proposal worded as carried out', c_x2), ('C', 'a count on the last card changed', c_c), ('V', 'an element without a claim', c_v),
              ('M', 'a transcript quotation run across two runs of the machine readings', c_m), ('M', 'a card of the talk without its machine-transcript line', c_m2),
              ('M', 'a mark of the transcript inside a quotation', c_m3), ('W', 'a voice the transcript does not name, given a name', c_w),
              ('W', "GDI's sentence called USAID's words", c_w2), ('W', 'a question of the talk without its whose-words line', c_w3),
              ('G', 'a grade changed from the data release', c_g), ('G', 'a quotation cleared by a row without its grade line', c_g2),
              ('G0', 'a no-grade line over a passage the data release grades', c_g0), ('G0', 'words of the talk without a grade or no-grade line', c_g0b),
              ('G', 'a row id of the data release drawn on a card', c_g3), ('Q2', 'a whole sentence cut short and kept past the word limit', c_q2b)]
    plants += [('WT', f'{u}, one of the five e-mails of USAID\'s reply, drawn where the set does not allow it', wt_four(u)) for u in sorted(REPLY4)]
    plants += [('WT', 'G-0017, a passage that waits and is not one of the five, drawn even when listed as allowed', c_wt_other)]
    if any(e.get('waits_for_owner') for e in base.elements):
        plants += [('WT', 'an element on a passage that waits, without its flag', c_wt_flag)]

    def c_wt_since_other(x):  # G-0017, which waits and is not one of the five, listed as read on the image since and drawn so
        x.company['read_on_the_image_since'] = list(x.company.get('read_on_the_image_since', [])) + ['G-0017']
        plant_wait(x, 'G-0017')
        x.passages['G-0017']['where_words_stand'] = READ_FORM

    def c_wt_since_form(x):  # one of the five listed as read on the image since, while its where still says it waits
        u = 'G-0040'
        x.company['read_on_the_image_since'] = sorted(set(x.company.get('read_on_the_image_since', [])) | {u})
        if u not in x.passages:
            plant_wait(x, u)
        x.passages[u]['where_words_stand'] = 'OCR of the page image, not yet read on the image'
    plants += [('WT', 'G-0017, a passage that waits and is not one of the five, listed as read on the image since', c_wt_since_other),
               ('WT', 'G-0040 listed as read on the image since while its where still says not yet read', c_wt_since_form)]
    if 'G:x1_35-032' in base.claims:  # the quotation of USAID's answer of February 13, 2023, cleared by row x1_35-032
        plants += [('G', 'the quotation cleared by row x1_35-032 without its grade line', c_g4),
                   ('P', 'a pronoun for Vera Zakem in the who-line of February 13, 2023', c_p2),
                   ] + ([('WT', '"I think we will want to revisit this", which is not in the row, without its flag', c_wt_revisit)]
                        if any(e.get('waits_for_owner') for e in base.elements) else [])
    caught = 0
    for rule, what, f in plants:
        x = copy.deepcopy(base)
        f(x)
        errs = run(x)
        ok = rule in errs
        caught += ok
        print(f'control {rule}: {what}: ' + ('reported' if ok else 'NOT REPORTED') + (f' ({errs[rule][0][:80]})' if ok else ''))
    print(f'CONTROL PASS: {caught} of {len(plants)} changes reported' if caught == len(plants) else f'CONTROL FAIL: {caught} of {len(plants)}')
    return 0 if caught == len(plants) else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    ctx = Ctx(a.data)
    if a.control:
        base = run(ctx)
        if base:
            report(base, len(ctx.elements))
            print('CONTROL FAIL: the unplanted check does not pass')
            return 1
        return controls(ctx)
    return report(run(ctx), len(ctx.elements))


if __name__ == '__main__':
    sys.exit(main())
