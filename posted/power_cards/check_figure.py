#!/usr/bin/env python3
"""check_figure.py: checks every element of the ten Samantha Power cards (posted/power_cards/ of the analysis repository) against the
rows of this pack and the page texts of the data repository. Changes nothing.

Run (from anywhere):
  python3 -I -B posted/power_cards/check_figure.py --data <data repository>
  python3 -I -B posted/power_cards/check_figure.py --data <data repository> --control

It reads elements.tsv (every string on the cards) and claims.tsv (one line per claim, with the row, file and page, or the rule of a
count) of this pack, the pack's data/ (rows_checked.jsonl, story.tsv, person.json, OFFICE_DATES.md) and build/inputs/INVENTORY_pages.tsv,
and from the data repository documents.tsv and text/<doc_id>.txt. Its rules are the card builder's own checks (build/build_person_cards.py),
re-written here so that they run on the two tables alone:
  Q1  a quotation is the row's quotation or one continuous piece of it, cut at word boundaries, at least 15 characters;
  Q2  a quotation, and words in quotation marks inside a sentence, stand on the page the claim names (text/<doc_id>.txt, file and page);
  C1  every number is recounted from data/rows_checked.jsonl by the rule its claim line gives, by two routes (Python, SQLite), or for
      the counts of what was read by the rule named there (files posted, pages and files that carry her name, passages written down by
      both readings, files quoted);
  P1  the unit word beside a number (passages, files, pages, rows, events), or its column head, is what the rule counts;
  D1  a date is the row's date_printed, and it stands in the file;
  A2  a sentence that says "held", "met" or "took place" of a dealing has a row of role held behind it, and a number in that clause is
      counted over role held only;
  A1  a quotation's label and note are the ones the row's kind sets; the speaker is the row's;
  A4  the key under the quotations names exactly the box styles the card draws;
  T3  a title is the file's posted title (documents.tsv), with the row's page;
  S1  the limit sentences are the builder's, exactly those person.json lists; the sources card lists exactly the files quoted;
  H1  the words of headlines, sentences and labels are those of data/story.tsv and data/person.json (numbers filled in);
  E1  every element names its claims and every claim its element; a string with no claim is a word of the layout.
It prints one line per element kind and a last line CHECK PASS <n> elements, or the failures and CHECK FAIL <n>.
--control changes, in copies held in memory, one number (card 1: "39 checked passages" -> "40 checked passages"), one word of a
quotation (card 3: "liability" -> "responsibility") and one label (card 9: "the invitation her side declined" -> "the dinner that took
place"); each must be reported by its own rule (C1; Q1 and Q2; A2), and the unchanged cards must pass first. Last line:
CONTROL PASS: 3 of 3 changes reported.
The planted sentences of the builder's own tests are not here. Needs only Python 3.
"""
import argparse, collections, csv, json, os, re, sqlite3, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
csv.field_size_limit(10 ** 9)

# The builder's fixed words (build/build_person_cards.py), copied: labels and notes by kind (A1), the key (A4), the limits (S1), the note
# of the dealings table.
QLABEL = {'said': 'Her words, as the document gives them', 'prepared_for_her': 'Prepared for her', 'planned_for_her': 'A plan',
          'asked_of_her': 'Asked of her', 'said_of_her': 'Said of her', 'did': 'Reported of her'}
QNOTE = {'prepared_for_her': 'Words drafted for her. This document does not show she used them.',
         'planned_for_her': 'A plan. This document does not show it happened.',
         'asked_of_her': 'A request made of her. This document does not show her answer.',
         'said_of_her': 'Another writer’s words about her.', 'did': 'A document’s account of what she did.',
         'said': 'The document attributes these words to her.'}
QCLASS = {'said': 'her', 'did': 'of', 'said_of_her': 'of', 'prepared_for_her': 'prep', 'planned_for_her': 'prep', 'asked_of_her': 'prep'}
QKEY_CLAUSE = {'her': 'an orange bar marks her own words as a document records them',
               'of': 'a grey bar marks a document’s account of her, or another writer’s words about her',
               'prep': 'a dashed, hatched box marks words drafted for her, a plan or a request'}
QKEY_LEAD = 'Each quotation is word for word from its page.'
LIMITS = {'selection': 'The administration chose which files to post, so nothing here is a share of her work or the agency’s.',
          'prepared': 'A document prepared for her does not show she used it.',
          'request': 'A meeting request does not show a meeting.',
          'plan': 'A plan does not show that it happened.',
          'motive': 'A record shows a date, not a motive.'}
DEAL_DEF = ('A passage is one stretch of quoted words; the same words in two files count once, and a passage that does two things '
            'is counted under both. “Reported as held” covers meetings, calls and other contacts a file reports as made.')
DEAL_LIMITS = [({'asked', 'arranged', 'planned'}, 'A request or a plan does not show a meeting.'),
               ({'prepared'}, 'A text prepared for her does not show she used it.')]
HELD_RE = re.compile(r"\b(?:took|take|takes|taking)\s+place\b|\bheld\b|\bmet\b|\bmeets\b", re.I)
UNIT_OF = {'passage': 'passage', 'passages': 'passage', 'row': 'row_id', 'rows': 'row_id', 'file': 'doc_id', 'files': 'doc_id',
           'document': 'doc_id', 'documents': 'doc_id', 'page': 'page', 'pages': 'page', 'event': 'episode', 'events': 'episode',
           'episode': 'episode', 'episodes': 'episode'}
NUMWORDS = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}
LAYOUT = {'kicker', 'th', 'sec_inline', 'page_no', 'sec'}      # words of the layout; they rest on no claim (a sec with a number has one)
NO_HELD = {'quote', 'quote_label', 'quote_note', 'quote_key', 'quote_doc', 'doc_title', 'deal_note', 'limit'}   # quoted or fixed words
LIST_KEYS = ('kind', 'how_shown', 'topic', 'episode', 'row_id', 'doc_id', 'role', 'passage_kind', 'passage')
MARK = re.compile(r'^===== page (\d+) \[[^\]]+\] =====$', re.M)


def tsv(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def ws(s):
    return re.sub(r'\s+', ' ', str(s)).strip()


def fold(s):
    """The builder's fold_marks: NFKC, zero-width characters dropped, curly marks and long dashes straightened, white space collapsed."""
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub('[​‌‍⁠﻿­]', '', s)
    for x, y in (('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'), ('–', '-'), ('—', '-')):
        s = s.replace(x, y)
    return re.sub(r'\s+', ' ', s).strip()


def mask_quotes(t):
    return re.sub(r'“[^”]*”|"[^"]*"', lambda m: ' ' * len(m.group(0)), t)


class Sources:
    def __init__(self, data):
        self.data = data
        self.rows = {}
        for l in open(os.path.join(HERE, 'data', 'rows_checked.jsonl'), encoding='utf-8'):
            if l.strip():
                r = json.loads(l)
                self.rows[r['row_id']] = r
        self.story = tsv(os.path.join(HERE, 'data', 'story.tsv'))
        for s in self.story:
            s['_spec'] = json.loads(s['spec'] or '{}')
        self.person = json.load(open(os.path.join(HERE, 'data', 'person.json'), encoding='utf-8'))
        self.office_md = open(os.path.join(HERE, 'data', 'OFFICE_DATES.md'), encoding='utf-8').read()
        self.docs = {r['id']: r for r in tsv(os.path.join(data, 'documents.tsv'))}
        self.inventory = tsv(os.path.join(HERE, 'build', 'inputs', 'INVENTORY_pages.tsv'))
        self._pages = {}

    def pages(self, doc):
        if doc not in self._pages:
            t = open(os.path.join(self.data, 'text', f'{doc}.txt'), encoding='utf-8').read()
            ms = list(MARK.finditer(t))
            out = {}
            for i, m in enumerate(ms):
                n = int(m.group(1))
                out[n] = (out.get(n, '') + ' ' + t[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(t)]).strip()
            self._pages[doc] = out
        return self._pages[doc]


# ------------------------------------------------------------------------------------------------ counts (C1), two routes
def match(r, where):
    for k, v in (where or {}).items():
        if k in LIST_KEYS:
            if r.get(k, '') not in v:
                return False
        elif k == 'tests':
            if not set(r.get('tests') or []) & set(v):
                return False
        elif k == 'has_tests':
            if bool(r.get('tests')) != bool(v):
                return False
        else:
            raise ValueError(f'filter key {k!r} is not one this check reads')
    return True


def count_py(rows, expr):
    sel = [r for r in rows if match(r, expr.get('where'))]
    of = expr.get('of', 'row_id')
    key = {'row_id': lambda r: r['row_id'], 'passage': lambda r: r['passage'], 'doc_id': lambda r: r['doc_id'],
           'page': lambda r: (r['doc_id'], r['page']), 'episode': lambda r: r['episode'] or 'row:' + r['row_id']}[of]
    return len({key(r) for r in sel})


def count_sql(rows, expr):
    db = sqlite3.connect(':memory:')
    db.execute('create table r (row_id, doc_id, page, kind, how_shown, topic, episode, role, passage, passage_kind)')
    db.execute('create table ts (row_id, test)')
    for r in rows:
        db.execute('insert into r values (?,?,?,?,?,?,?,?,?,?)', tuple(r.get(k) or '' if k != 'page' else r['page'] for k in
                   ('row_id', 'doc_id', 'page', 'kind', 'how_shown', 'topic', 'episode', 'role', 'passage', 'passage_kind')))
        db.executemany('insert into ts values (?,?)', [(r['row_id'], t) for t in r.get('tests') or []])
    conds, args = [], []
    for k, v in (expr.get('where') or {}).items():
        if k in LIST_KEYS:
            conds.append(f'{k} in ({",".join("?" * len(v))})'); args += list(v)
        elif k == 'tests':
            conds.append(f'exists (select 1 from ts where ts.row_id = r.row_id and ts.test in ({",".join("?" * len(v))}))'); args += list(v)
        elif k == 'has_tests':
            conds.append(('' if v else 'not ') + 'exists (select 1 from ts where ts.row_id = r.row_id)')
        else:
            raise ValueError(f'filter key {k!r} is not one this check reads')
    col = {'row_id': 'row_id', 'passage': 'passage', 'doc_id': 'doc_id', 'page': "doc_id || '#' || page",
           'episode': "case when episode = '' then 'row:' || row_id else episode end"}[expr.get('of', 'row_id')]
    where = (' where ' + ' and '.join(f'({c})' for c in conds)) if conds else ''
    return db.execute(f'select count(distinct {col}) from r{where}', args).fetchone()[0]


def named_rule(name, S, claims, elements):
    """The counts of what was read (card 10 and the foot): (route 1, route 2, what the rule counts)."""
    if name == 'files_posted':
        return len(S.docs), len([f for f in os.listdir(os.path.join(S.data, 'text')) if f.endswith('.txt')]), 'doc_id'
    if name in ('pages_naming_her', 'files_naming_her'):
        r1 = {(r['doc_id'], str(r['page'])) for r in S.inventory if r.get('class') == 'named'}
        pats = [re.compile(f['re'], 0 if f.get('case') else re.I) for f in S.person.get('name_forms') or [] if isinstance(f, dict)]
        r2 = set()
        for fn in sorted(os.listdir(os.path.join(S.data, 'text'))):
            if fn.endswith('.txt'):
                parts = re.split(r'(?m)^===== page (\d+) \[[^\]]*\] =====$', open(os.path.join(S.data, 'text', fn), encoding='utf-8').read())
                for k in range(1, len(parts) - 1, 2):
                    body = unicodedata.normalize('NFC', parts[k + 1]).replace('­', '')
                    if any(p.search(body) for p in pats):
                        r2.add((fn[:-4], parts[k]))
        if name == 'pages_naming_her':
            return len(r1), len(r2), 'page'
        return len({d for d, _ in r1}), len({d for d, _ in r2}), 'doc_id'
    if name == 'passages_both_readers':
        rd = collections.defaultdict(set)
        for r in S.rows.values():
            rd[r['passage']] |= set(str(r.get('readers') or '').split())
        v1 = sum(1 for ids in rd.values() if any(x.startswith('p1_') for x in ids) and any(x.startswith('p1b_') for x in ids))
        db = sqlite3.connect(':memory:')
        db.execute('create table rd (passage, reader)')
        for r in S.rows.values():
            db.executemany('insert into rd values (?,?)', [(r['passage'], x) for x in str(r.get('readers') or '').split()])
        v2 = db.execute("select count(*) from (select passage from rd group by passage having sum(reader like 'p1\\_%' escape '\\') > 0 "
                        "and sum(reader like 'p1b\\_%' escape '\\') > 0)").fetchone()[0]
        return v1, v2, 'passage'
    if name == 'files_quoted':
        by_el = {e['element']: e for e in elements}
        r1 = {c['document'] for c in claims.values() if c['claim'].startswith('quotation:') and by_el.get(c['element'], {}).get('kind') == 'quote'}
        r2 = {S.rows[q['row']]['doc_id'] for s in S.story if s['kind'] == 'quote' for q in s['_spec'].get('quotes') or [] if q.get('row') in S.rows}
        return len(r1), len(r2), 'doc_id'
    raise ValueError(f'no rule named {name!r}')


def parse_rule(source):
    m = re.match(r'rule (\{.*)', source)
    if m:
        expr, _ = json.JSONDecoder().raw_decode(m.group(1))
        return expr, None
    m = re.match(r'rule (\w+)', source)
    return None, (m.group(1) if m else None)


def unit_after(text):
    for tok in re.findall(r"[A-Za-z’'-]+|[.;:!?]", text or '')[:4]:
        if tok in '.;:!?':
            return None
        if tok.lower() in UNIT_OF:
            return UNIT_OF[tok.lower()]
    return None


def held_clauses(text):
    t = mask_quotes(text)
    out, pos = [], 0
    for m in re.finditer(r'[;.!?]|$', t):
        if HELD_RE.search(t[pos:m.start()]):
            out.append((pos, m.start()))
        pos = m.end()
        if m.start() >= len(t):
            break
    return out


def title_ok(printed, full):
    if printed == full:
        return True
    if not printed.endswith('…'):
        return False
    stem = printed[:-1]
    return bool(stem) and full.startswith(stem) and len(stem) < len(full) and \
        (full[len(stem)] in ' ,;:–-' or not full[len(stem) - 1].isalnum() or not full[len(stem)].isalnum())


def expected_words(source, S, element, card_roles):
    """The words a 'words' claim's source gives: (exact text) or (a template whose {x} are numbers)."""
    p, st = S.person, S.story
    if source.startswith('data/person.json field=role_line'):
        return p['role_line'] + ' · ' + p['office']['label'], False
    m = re.match(r'data/person\.json field=([\w.]+)', source)
    if m:
        v = p
        for part in m.group(1).split('.'):
            v = v[part]
        return v, False
    m = re.match(r'data/story\.tsv card=(\d+) field=(\S+)', source)
    if m:
        s = st[int(m.group(1)) - 1]
        path = m.group(2)
        if path == 'headline':
            return s['headline'], False
        parts = path.split('.')[1:]
        v = s['_spec']
        if parts[0] == 'episodes':
            return next(ep['label'] for ep in v['episodes'] if ep['id'] == '.'.join(parts[1:-1])), False
        for part in parts:
            v = v[int(part)] if isinstance(v, list) else v[part]
        return v, True
    if source.startswith("the builder's fixed sentences (build/build_person_cards.py DEAL_DEF"):
        return ' '.join([DEAL_DEF] + [t for need, t in DEAL_LIMITS if need & card_roles]), False
    raise ValueError(f'no words for the source {source!r}')


# ------------------------------------------------------------------------------------------------ the check
def run(elements, claims, S):
    F = collections.defaultdict(list)          # element kind -> failures
    rows = S.rows
    rowlist = list(rows.values())
    by_el = collections.defaultdict(list)
    for c in claims.values():
        by_el[c['element']].append(c)
    el_ids = {e['element'] for e in elements}
    setF = []
    for c in claims.values():
        if c['element'] not in el_ids:
            setF.append(f'E1 claim {c["id"]}: its element {c["element"]} is not in elements.tsv')
    deal_eps = [ep['id'] for s in S.story if s['kind'] == 'who' for ep in s['_spec'].get('episodes', [])]
    deal_roles = {r['role'] for r in rowlist if r['episode'] in deal_eps}
    card_quote_kinds = collections.defaultdict(set)
    for e in elements:
        if e['kind'] == 'quote':
            for c in by_el[e['element']]:
                if c['row'] in rows:
                    card_quote_kinds[e['element'].split('.')[0]].add(QCLASS[rows[c['row']]['kind']])
    hero_rules = {}
    for e in elements:
        if e['kind'] == 'hero_number':
            for c in by_el[e['element']]:
                hero_rules[e['element'].split('.')[0]] = parse_rule(c['source'])[0]
    for e in elements:
        eid, k, text = e['element'], e['kind'], ws(e['text'])
        f = F[k]
        ids = [x for x in (e['record_id'] or '').split(';') if x]
        for x in ids:
            if x not in claims or claims[x]['element'] != eid:
                f.append(f'E1 {eid}: claim {x} is not a claim of this element')
        cl = [claims[x] for x in ids if x in claims]
        if not cl and k not in LAYOUT:
            f.append(f'E1 {eid}: a string with no claim')
        if not cl and k == 'sec' and re.search(r'\d', text):
            f.append(f'E1 {eid}: a number with no claim')
        held_ok = False
        for c in cl:
            typ = c['claim'].split(':', 1)[0]
            val = c['value_or_quotation']
            r = rows.get(c['row']) if c['row'] in rows else None
            try:
                if typ == 'words':
                    want, templ = expected_words(c['source'], S, e, deal_roles)
                    if templ:
                        rx = r'\d[\d,]*'.join(re.escape(part) for part in re.split(r'\{\w+\}', ws(want)))
                        ok = re.fullmatch(rx, text) is not None
                    else:
                        ok = ws(want) == text
                    if not ok:
                        f.append(f'H1 {eid}: reads {text[:70]!r}; {c["source"][:60]} gives {ws(want)[:70]!r}')
                    if ws(val) != text:
                        f.append(f'E1 {eid}: claim {c["id"]} gives {ws(val)[:60]!r}, the card {text[:60]!r}')
                elif typ == 'count':
                    snip = re.search(r'«(.*?)»', c['claim']).group(1)
                    col = re.search(r'in the column «(.*?)»', c['claim'])
                    tok = re.match(r'[\d,]+|[A-Za-z]+', snip).group(0)
                    if snip not in text:
                        m = re.search(r'(?<![\w,])(\d[\d,]*|[A-Za-z]+)' + re.escape(snip[len(tok):]), text)
                        f.append(f'C1 {eid}: the card prints «{m.group(0) if m else text[:60]}»; claim {c["id"]} says «{snip}»')
                        if not m:
                            continue
                        tok = m.group(1)
                    want = int(tok.replace(',', '')) if tok[0].isdigit() else NUMWORDS[tok.lower()]
                    if str(val).lower() != tok.lower():
                        f.append(f'C1 {eid}: claim {c["id"]} gives {val!r}, the card prints {tok!r}')
                    expr, name = parse_rule(c['source'])
                    if expr is not None:
                        v1, v2, of = count_py(rowlist, expr), count_sql(rowlist, expr), expr.get('of', 'row_id')
                    else:
                        v1, v2, of = named_rule(name, S, claims, elements)
                    if not (v1 == v2 == want):
                        f.append(f'C1 {eid}: prints {tok}; recounted {v1} (route 2: {v2}) by {c["source"][:90]}')
                    u = UNIT_OF.get(col.group(1).lower()) if col else unit_after(snip[len(tok):])
                    if u and u != of:
                        f.append(f'P1 {eid}: the number {tok} stands beside a word for {u}, but its rule counts {of}')
                    at = text.find(snip)
                    for a0, b0 in held_clauses(text):
                        if a0 <= at < b0 and expr is not None and not (set((expr.get('where') or {}).get('role') or []) <= {'held'}
                                                                    and (expr.get('where') or {}).get('role')):
                            f.append(f'A2 {eid}: the number {tok} stands in a clause that says held, met or took place, but is not '
                                     f'counted over role held only')
                elif typ == 'quoted words':
                    if f'“{val}”' not in text and f'"{val}"' not in text:
                        f.append(f'Q1 {eid}: the card does not carry «{val[:60]}» in quotation marks')
                    if not r or fold(val).casefold() not in fold(r['quote']).casefold():
                        f.append(f'Q1 {eid}: «{val[:60]}» is not in the quotation of row {c["row"]}')
                    if fold(val).casefold() not in fold(S.pages(c['document']).get(int(c['page']), '')).casefold():
                        f.append(f'Q2 {eid}: «{val[:60]}» is not on {c["document"]} p. {c["page"]}')
                elif typ == 'quotation':
                    if ws(val) != text:
                        f.append(f'E1 {eid}: claim {c["id"]} gives {ws(val)[:60]!r}, the card {text[:60]!r}')
                    full = ws(r['quote']) if r else ''
                    pos = full.find(text)
                    if not r or len(text) < 15 or pos < 0:
                        f.append(f'Q1 {eid}: not the quotation of row {c["row"]} or a continuous piece of it')
                    elif (pos > 0 and full[pos - 1].isalnum() and text[0].isalnum()) or \
                            (pos + len(text) < len(full) and full[pos + len(text)].isalnum() and text[-1].isalnum()):
                        f.append(f'Q1 {eid}: the piece of row {c["row"]} is cut inside a word')
                    if r and (r['doc_id'], str(r['page'])) != (c['document'], str(c['page'])):
                        f.append(f'Q2 {eid}: claim names {c["document"]} p. {c["page"]}; row {c["row"]} is {r["doc_id"]} p. {r["page"]}')
                    if fold(text) not in fold(S.pages(c['document']).get(int(c['page']), '')):
                        f.append(f'Q2 {eid}: the quotation is not on {c["document"]} p. {c["page"]} (text/{c["document"]}.txt)')
                elif typ == 'label':
                    want = (QLABEL if k == 'quote_label' else QNOTE).get(r['kind'] if r else '')
                    if text != ws(want or ''):
                        f.append(f'A1 {eid}: reads {text!r}; row {c["row"]} is {r["kind"] if r else "?"}: {want!r}')
                elif typ == 'speaker':
                    if not r or text != ws(r['speaker']):
                        f.append(f'A1 {eid}: speaker {text!r}; row {c["row"]} records {r["speaker"] if r else None!r}')
                elif typ == 'title':
                    full = ws(S.docs.get(c['document'], {}).get('title_on_usaid_gov', ''))
                    if k == 'quote_doc':
                        m = re.fullmatch(r'(.*), p\. (\d+)', text)
                        if not m or not title_ok(m.group(1), full) or not r or int(m.group(2)) != r['page'] or r['doc_id'] != c['document']:
                            f.append(f'T3 {eid}: reads {text!r}; {c["document"]} is {full!r}, row {c["row"]} p. {r["page"] if r else "?"}')
                    else:
                        if not title_ok(text, full) or any(rows[x]['doc_id'] != c['document'] for x in c['row'].split() if x in rows):
                            f.append(f'T3 {eid}: reads {text!r}; {c["document"]} is {full!r}')
                elif typ == 'date':
                    if not r or text != ws(r['date_printed']) or ws(val) != text:
                        f.append(f'D1 {eid}: prints {text!r}; row {c["row"]} prints {r["date_printed"] if r else None!r}')
                    if fold(text) not in fold(S.pages(c['document']).get(int(c['page']), '')):
                        f.append(f'D1 {eid}: the date {text!r} is not on {c["document"]} p. {c["page"]}')
                elif typ == 'key':
                    drawn = [x for x in ('her', 'of', 'prep') if x in card_quote_kinds[eid.split('.')[0]]]
                    t = '; '.join(QKEY_CLAUSE[x] for x in drawn)
                    want = QKEY_LEAD + (' ' + t[0].upper() + t[1:] + '.' if t else '')
                    if text != want:
                        f.append(f'A4 {eid}: the key reads {text[:80]!r}; the card draws {drawn}')
                elif typ == 'office date':
                    if val != S.person['office']['label'] or val not in text or '2021-04-28' not in S.office_md \
                            or 'Confirmed by the Senate' not in S.office_md:
                        f.append(f'D1 {eid}: the office date {val!r} is not the one OFFICE_DATES.md records (2021-04-28, confirmed by the Senate)')
                elif typ == 'limit':
                    keys = [x for x, sent in LIMITS.items() if sent == text]
                    if not keys or keys[0] not in (S.person.get('limits') or list(LIMITS)):
                        f.append(f'S1 {eid}: {text!r} is not a limit sentence person.json lists')
                elif typ == 'held':
                    held_ok = True
                    rs = [x for x in c['row'].split() if x in rows]
                    if not any(rows[x]['role'] == 'held' for x in rs):
                        f.append(f'A2 {eid}: says {val!r}, but none of its rows {rs[:6]} has role held')
                    if k == 'hero_unit':
                        ex = hero_rules.get(eid.split('.')[0])
                        if not ex or set((ex.get('where') or {}).get('role') or []) != {'held'}:
                            f.append(f'A2 {eid}: the lead number of this clause is not counted over role held only')
                else:
                    f.append(f'E1 {eid}: claim {c["id"]} of an unknown type {typ!r}')
            except Exception as x:          # a claim that cannot be read is a failure, not a crash
                f.append(f'E1 {eid}: claim {c["id"]} could not be checked ({type(x).__name__}: {x})')
        if k not in NO_HELD and held_clauses(text) and not held_ok:
            f.append(f'A2 {eid}: says {HELD_RE.search(mask_quotes(text)).group(0)!r} of a dealing with no claim of rows of role held')
    # the whole set: the limits of person.json all stand on the sources card; it lists exactly the files quoted
    texts = {ws(e['text']) for e in elements if e['kind'] == 'limit'}
    for key in S.person.get('limits') or list(LIMITS):
        if LIMITS[key] not in texts:
            setF.append(f'S1 the limit sentence {LIMITS[key]!r} (person.json limits) is on no card')
    quoted = {c['document'] for c in claims.values() if c['claim'].startswith('quotation:')}
    listed = {c['document'] for e in elements if e['kind'] == 'doc_title' for c in by_el[e['element']]}
    if quoted != listed:
        setF.append(f'S1 the sources card lists {sorted(listed - quoted)[:4]} not quoted, and leaves out {sorted(quoted - listed)[:4]}')
    return F, setF


def load(data):
    S = Sources(data)
    elements = tsv(os.path.join(HERE, 'elements.tsv'))
    claims = {c['id']: c for c in tsv(os.path.join(HERE, 'claims.tsv'))}
    return elements, claims, S


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--data', required=True, help='root of the data repository (documents.tsv, text/)')
    ap.add_argument('--analysis', help='not needed: the pack is read from beside this file')
    ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    elements, claims, S = load(os.path.abspath(a.data))
    if not a.control:
        F, setF = run(elements, claims, S)
        n_fail = sum(len(v) for v in F.values()) + len(setF)
        kinds = collections.Counter(e['kind'] for e in elements)
        for k in sorted(kinds):
            print(f'{k}: {kinds[k]} elements, {len(F[k])} failures')
            for x in F[k][:20]:
                print('  FAIL', x)
        ct = collections.Counter(c['claim'].split(':', 1)[0] for c in claims.values())
        print(f'claims: {len(claims)} checked (' + ', '.join(f'{k} {v}' for k, v in sorted(ct.items(), key=lambda x: (-x[1], x[0]))) + ')')
        print(f'(the whole set): {len(setF)} failures')
        for x in setF:
            print('  FAIL', x)
        print(f'CHECK PASS {len(elements)} elements' if not n_fail else f'CHECK FAIL {n_fail} failures in {len(elements)} elements')
        return 0 if not n_fail else 1
    F, setF = run(elements, claims, S)
    if any(F.values()) or setF:
        print('CONTROL FAIL: the unchanged cards do not pass, so a change cannot be judged')
        return 1
    changes = [('one number changed (card 1: "39 checked passages" -> "40 checked passages")', 'c1.hero_sub01', '39 checked passages',
                '40 checked passages', ('C1',)),
               ('one word of a quotation changed (card 3: "liability" -> "responsibility")', 'c3.quote02', 'liability', 'responsibility',
                ('Q1', 'Q2')),
               ('one label changed to say a dealing took place (card 9: "the invitation her side declined" -> "the dinner that took place")',
                'c9.deal_label10', 'the invitation her side declined', 'the dinner that took place', ('A2',))]
    got = 0
    for desc, eid, old, new, rules in changes:
        els = [dict(e) for e in elements]
        e = next(x for x in els if x['element'] == eid)
        if old not in e['text']:
            print(f'control: {desc}: {old!r} is not in {eid}; NOT APPLIED')
            continue
        e['text'] = e['text'].replace(old, new, 1)
        F, setF = run(els, claims, S)
        hits = [x for v in F.values() for x in v if eid in x] + [x for x in setF if eid in x]
        if all(any(h.startswith(r + ' ') for h in hits) for r in rules):
            got += 1
            print(f"control: {desc}: REPORTED ({len(hits)}): " + " | ".join(h[:150] for h in hits))
        else:
            print(f'control: {desc}: NOT REPORTED by rule {" and ".join(rules)} ({len(hits)} other failures: {hits[:2]})')
    print(f'CONTROL PASS: {got} of {len(changes)} changes reported' if got == len(changes) else f'CONTROL FAIL: {got} of {len(changes)} changes reported')
    return 0 if got == len(changes) else 1


if __name__ == '__main__':
    sys.exit(main())
