#!/usr/bin/env python3
"""Choose one quoted line per leading place by the rule written in out/places/STORY.md (before any choice).

Reads only the files of version 2026-12-07c and writes into --out:
  quoted_lines.tsv   the chosen line per place
  selection_log.tsv  every candidate row of the leading places with the filter that dropped it or its rank
Repackaged for the analysis repository from the drawing lane's build_select.py (its fifth and last rule; the four earlier rule
versions and their outputs are in inputs/ as *.rule_v1 to rule_v4). The rule and its outputs are the lane's; what changed is where
files are read: versions/2026-12-07c/ and method/checks/place_mapping.tsv and activities/pairs_kept_apart_or_merged.tsv of the
analysis repository (the same bytes as the lane's files), page text from text/ of the data repository (--data), and dehyph.py's word
list (see there). "The owner" in the comments is the catalogue's compiler.
Run:  python3 -I -B posted/places_68/build/build_select.py --data <data repository> [--analysis <analysis repository>] [--out <folder>]
--analysis defaults to the repository this file stands in; --out to a new folder ./places_68_selection; nothing is overwritten.
"""
import argparse, csv, hashlib, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dehyph import clean_quote  # fourth amendment, rule 7 (owner F4)

HERE = os.path.dirname(os.path.abspath(__file__))


def find_analysis(start):
    d = os.path.abspath(start)
    while True:
        if os.path.isfile(os.path.join(d, 'TESTS.md')) and os.path.isdir(os.path.join(d, 'versions', '2026-12-07c')):
            return d
        if os.path.dirname(d) == d:
            return None
        d = os.path.dirname(d)


def new_folder(base):
    p, n = base, 2
    while os.path.exists(p):
        p, n = f'{base}-{n}', n + 1
    return p


_ap = argparse.ArgumentParser(description='choose the quoted lines of the places figure')
_ap.add_argument('--analysis')
_ap.add_argument('--data', required=True)
_ap.add_argument('--out')
_ap.add_argument('--advised', action='store_true', help="the lane's test only: prefer, among equals, a line that names USAID")
_args = _ap.parse_args() if __name__ == '__main__' else None
A = (_args.analysis if _args else None) or find_analysis(HERE)
if not A and _args:
    sys.exit('STOP: the analysis repository was not found above this file; give --analysis')
DATA = _args.data if _args else None
V = os.path.join(A or '', 'versions', '2026-12-07c')
PINS = {  # first 16 of sha256, from the owner's message owner-message-20261207T1920Z-version-c.txt and CUTS.md
    V + '/catalogue_activities.tsv': 'e1d9857b677701cc',
    V + '/catalogue_rows.tsv': 'e0c249ea1603527b',
    V + '/cuts/places.tsv': 'faa9cd2bc8078d97',
    V + '/cuts/CUTS.md': '89c87b5386e39bd5',
}
MAPPING = os.path.join(A or '', 'method', 'checks', 'place_mapping.tsv')
PAIRS = os.path.join(A or '', 'activities', 'pairs_kept_apart_or_merged.tsv')
OUT = os.path.abspath(_args.out) if _args and _args.out else new_folder(os.path.abspath('places_68_selection'))

GRADES = ['paid for', 'done', 'proposed', 'discussed']
RULED_OUT = {'c1_04-a023': 'owner: video transcript', 'c1_06-a042': 'owner: video transcript',
             'c1_06-a063': 'owner: struck and re-inserted sentence of a tracked-changes draft',
             'c1_03-a067': 'owner: file proven only by its filename hash'}
NAME_FORMS = {
    'Ukraine': ['Ukrainian', 'Ukrainians'], 'Georgia': ['Georgian', 'Georgians'], 'Libya': ['Libyan', 'Libyans'],
    'Kenya': ['Kenyan', 'Kenyans'], 'Moldova': ['Moldovan', 'Moldovans'], 'Serbia': ['Serbian', 'Serbians'],
    'Nepal': ['Nepali', 'Nepalese'], 'Kyrgyz Republic': ['Kyrgyz', 'Kyrgyzstan'], 'Belarus': ['Belarusian', 'Belarusians'],
    'United States': ['U.S.', 'US', 'America', 'American', 'Americans'], 'Guatemala': ['Guatemalan', 'Guatemalans'],
    'Indonesia': ['Indonesian', 'Indonesians'],
}
# Rule 2g: rows skipped because the chosen sentence or the document title names an individual person (filled after reading).
PERSON_SKIPS = {'x1_33-099': 'document title names an individual (an ambassador, by name)',
                'x1_37-017': 'sentence names an individual (a judge, by name)',
                'x1_37-065': 'sentence names an individual (an Administrator, by name)'}  # third amendment E
# Rule 2h (fourth amendment, owner F2): rows whose grade is under the owner's follow-up
FOLLOW_UP = {'x1_01-055', 'x1_01-056', 'x1_01-057', 'x1_04-051', 'x1_04-052', 'x1_04-053', 'x1_05-060', 'x1_05-061', 'x1_05-062',
             'x1_22-023', 'x1_19-049', 'x1_35-031', 'x1_03-217', 'x1_02-026', 'x2_38-a012'}
# Rule 6 (fourth amendment, owner F1): the United States line is the lead figure's element E020 for UkraineNow
US_EXCEPTION = {'place': 'United States', 'activity_id': 'c1_02-a004', 'row': 'x1_03-189', 'element': 'E020',
                'elements_file': V + '/figure_elements_plain_fit.tsv', 'page': '18', 'document': 'batch-2-066'}
ADVISED = bool(_args and _args.advised)   # test only: prefer, among equals, a passage whose printed line names USAID
PAGE_RX = re.compile(r'^===== page (\d+) \[([^\]]*)\] =====$', re.M)
_raw = {}


def raw_page(doc, page):
    if doc not in _raw:
        t = open(os.path.join(DATA, 'text', f'{doc}.txt'), encoding='utf-8').read()
        ms = list(PAGE_RX.finditer(t))
        _raw[doc] = {int(m.group(1)): t[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(t)] for i, m in enumerate(ms)}
    return straight(_raw[doc].get(int(page), ''))


MAX_SENTENCE = 300  # second amendment A: measured three-line capacity of the quote column
MIN_LINE = 60
LEADING_MIN = 10
# rule 4': begins with a capital, a digit or an opening quotation mark; no bullet; ends with . ! ? (a closing mark may follow)
SENTENCE_FORM = re.compile(r'^["\'(]?[A-Z0-9][^•○▪]*[.!?]["\')]?$', re.S)

AMOUNT = re.compile(r'(\$\s?\d|US\$\s?\d|USD\s?\d|\d[\d,.]*\s?USD\b|EUR\s?\d|€\s?\d)')  # second amendment B: money only
PROGRAM = re.compile(r"\b[A-Z][\w'’&/-]*(?:\s+(?:[A-Z][\w'’&/-]*|of|for|and|on|in|the))*\s+(Program|Programme|Project|Activity|Initiative|Campaign|Mechanism|Fund|Hub)\b")
SENT_SPLIT = re.compile(r'(?<=[.!?])["”’)]?\s+(?=[A-Z"“‘(•○])')


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def tsv(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def straight(s):
    return (s.replace('“', '"').replace('”', '"').replace('‘', "'").replace('’', "'")
            .replace('„', '"').replace('‟', '"').replace('′', "'").replace('″', '"'))


def sentences(q):
    """Split a quotation into sentences: contiguous spans, so each is a substring of the quotation."""
    out, start = [], 0
    for m in SENT_SPLIT.finditer(q):
        end = m.start()
        # keep a closing mark that the split pattern consumed with the sentence
        span = q[start:m.end()].rstrip()
        out.append(span)
        start = m.end()
    out.append(q[start:].strip())
    return [s for s in out if s]


def main():
    for p, h in PINS.items():
        got = sha16(p)
        if got != h:
            sys.exit(f'STOP: {p} sha256 {got} differs from the pin {h}')
    for p, h in ((MAPPING, '887a232f5625246b'), (PAIRS, 'e93e0386d76a5de1')):
        if sha16(p) != h:
            sys.exit(f'STOP: {p} sha256 {sha16(p)} differs from the table the lane read ({h})')
    for f in ('selection_log.tsv', 'quoted_lines.tsv', 'advised_test_lines.tsv'):
        if os.path.exists(os.path.join(OUT, f)):
            sys.exit(f'STOP: {OUT}/{f} exists; nothing is overwritten')
    acts = tsv(V + '/catalogue_activities.tsv')
    rows = tsv(V + '/catalogue_rows.tsv')
    places = tsv(V + '/cuts/places.tsv')
    mp = {r['string_as_recorded']: r['place'] for r in tsv(MAPPING)}
    pairs = [(r['id_1'], r['id_2']) for r in tsv(PAIRS) if r['decision'] == 'keep']
    partner = {}
    for a, b in pairs:
        partner.setdefault(a, set()).add(b); partner.setdefault(b, set()).add(a)
    aorder = {a['activity_id']: i for i, a in enumerate(acts)}
    A = {a['activity_id']: a for a in acts}

    def places_of(field):
        return {mp[s.strip()] for s in field.split(';') if s.strip()}

    per = {}
    for a in acts:
        for p in places_of(a['countries']):
            per.setdefault(p, []).append(a['activity_id'])
    leading = [l for l in places if l['kind'] in ('country', 'territory') and int(l['activities']) >= LEADING_MIN]
    for l in leading:  # the place lists must reproduce the table's counts
        if len(per.get(l['place'], [])) != int(l['activities']):
            sys.exit(f"STOP: {l['place']}: {len(per.get(l['place'], []))} activities by the mapping, table says {l['activities']}")

    log, chosen, used = [], [], set()
    for l in leading:
        p = l['place']
        forms = [p] + [s for s, q in mp.items() if q == p and s != p] + NAME_FORMS.get(p, [])
        name_re = re.compile(r'(?<![\w.])(' + '|'.join(re.escape(f) for f in sorted(set(forms), key=len, reverse=True)) + r')(?![\w])')
        cands = []
        for ri, r in enumerate(rows):
            aid = r['activity_id']
            if aid not in per[p] and aid not in []:
                continue
            if aid not in set(per[p]):
                continue
            a = A[aid]
            why = ''
            plain = any(a[f'T{i}_fit'] == 'plain' for i in range(1, 7))
            q = straight(r['quote'])
            sents = [s for s in sentences(q) if name_re.search(s)]
            if aid in RULED_OUT:
                why = '2e ' + RULED_OUT[aid]
            elif r['row'] in FOLLOW_UP:
                why = "2h the row's grade is under the owner's follow-up"
            elif not plain:
                why = '2a not a plain fit under any test'
            elif r['grade'] != a['strongest_grade']:
                why = f"2b row grade {r['grade']} differs from the activity's {a['strongest_grade']}"
            elif p not in places_of(r['country']):
                why = '2c row country field does not name the place'
            elif not sents:
                why = '2d quotation does not name the place'
            elif aid in used:
                why = '2f activity already chosen for a higher place'
            elif partner.get(aid, set()) & used:
                why = '2f kept-apart partner of a chosen activity: ' + ','.join(sorted(partner[aid] & used))
            elif r['row'] in PERSON_SKIPS:
                why = '2g ' + PERSON_SKIPS[r['row']]
            # rule 4': the whole quotation when it is at most MAX_SENTENCE characters and names the place; otherwise the first
            # sentence naming the place that also holds the amount/program, else the first sentence naming it
            sent, has_ap = '', False
            if len(q) <= MAX_SENTENCE and name_re.search(q):
                sent = q
                has_ap = bool(AMOUNT.search(q) or PROGRAM.search(q))
            else:
                for s in sents:
                    if AMOUNT.search(s) or PROGRAM.search(s):
                        sent, has_ap = s, True
                        break
                if not sent and sents:
                    sent = sents[0]
            sent_cat = sent
            sent = clean_quote(sent, raw_page(r['document'], r['page'])) if sent else sent   # rule 7: line-end breaks joined
            if not why and not SENTENCE_FORM.match(sent):
                why = "4' printed line does not read as a sentence (start, end, bullet)"
            if not why and len(sent) < MIN_LINE:
                why = f"4' printed line {len(sent)} characters, under {MIN_LINE}"
            if not why and len(sent) > MAX_SENTENCE:  # tested last, so that the fallback (third amendment D) sees only this failure
                why = f'4 sentence {len(sent)} characters, over {MAX_SENTENCE}'
            rank = (GRADES.index(a['strongest_grade']), 0 if has_ap else 1, aorder[aid]) + \
                ((0 if 'USAID' in sent else 1,) if ADVISED else ()) + (ri,)
            cands.append((why, rank, r, a, sent, has_ap, sent_cat))
        ok = sorted([c for c in cands if not c[0]], key=lambda c: c[1])
        pick = ok[0] if ok else None
        if pick is None:  # third amendment D: the shortest line failing only the length cap
            over = sorted([c for c in cands if c[0].startswith('4 sentence')], key=lambda c: (len(c[4]), c[1]))
            pick = over[0] if over else None
        rule_pick = pick
        if p == US_EXCEPTION['place']:   # rule 6: the owner's exception replaces the rule's pick
            pick = None
        for c in sorted(cands, key=lambda c: c[1]):
            why, rank, r, a, sent, has_ap, sent_cat = c
            if c is rule_pick and pick is None:
                why = "rule's pick, replaced by rule 6 (owner F1): a briefer's example of a threat"
            if r['row'] == US_EXCEPTION['row'] and p == US_EXCEPTION['place']:
                why = 'CHOSEN by rule 6 (owner F1): the lead figure\'s element E020, two spans of p. 18'
            log.append([p, r['row'], r['activity_id'], a['strongest_grade'], r['grade'], 'yes' if has_ap else 'no',
                        'CHOSEN' if c is pick else (why or 'lower rank'), len(sent), sent])
        if p == US_EXCEPTION['place']:
            ex = US_EXCEPTION
            e20 = [e for e in tsv(ex['elements_file']) if e['element'] == ex['element']][0]['text']
            spans = re.findall(r'"([^"]+)"', e20)
            if len(spans) != 2:
                sys.exit('STOP: E020 does not hold two quoted spans')
            norm = lambda x: ' '.join(x.split())
            pg = norm(raw_page(ex['document'], ex['page']))
            for sp in spans:
                if norm(sp) not in pg:
                    sys.exit(f'STOP: span of E020 not on p. 18: {sp}')
            r = [x for x in rows if x['row'] == ex['row']][0]
            a = A[ex['activity_id']]
            assert r['activity_id'] == ex['activity_id'] and r['document'] == ex['document'] and r['page'] == ex['page'] and r['grade'] == a['strongest_grade']
            used.add(a['activity_id'])
            line = f'UkraineNow, a campaign USAID "{spans[0]}", which "{spans[1]}"'
            chosen.append([p, l['activities'], a['activity_id'], a['label'], r['row'], r['document'], straight(r['document_title']),
                           r['page'], r['doc_status'], r['grade'], 'owner exception F1', line, r['address'], 'spans', ' || '.join(spans), ''])
        elif pick:
            why, rank, r, a, sent, has_ap, sent_cat = pick
            used.add(r['activity_id'])
            q = straight(r['quote'])
            assert sent_cat in q
            chosen.append([p, l['activities'], r['activity_id'], a['label'], r['row'], r['document'], straight(r['document_title']),
                           r['page'], r['doc_status'], r['grade'], 'amount or program named' if has_ap else 'neither',
                           sent, r['address'], 'sentence', '', sent_cat])
        else:
            chosen.append([p, l['activities'], '', '', '', '', '', '', '', '', '', 'NO CANDIDATE', '', '', '', ''])
    os.makedirs(OUT, exist_ok=True)
    OUTN = '/advised_test' if ADVISED else ''
    if ADVISED:
        with open(OUT + '/advised_test_lines.tsv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['place', 'row', 'quoted_line']); w.writerows([[c[0], c[4], c[11]] for c in chosen])
        for c in chosen:
            print(' | '.join(str(x) for x in c[:12]))
        return
    with open(OUT + '/selection_log.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['place', 'row', 'activity_id', 'activity_strongest_grade', 'row_grade', 'amount_or_program', 'outcome', 'sentence_chars', 'sentence'])
        w.writerows(log)
    with open(OUT + '/quoted_lines.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['place', 'activities', 'activity_id', 'activity_label', 'row', 'document', 'document_title', 'page', 'doc_status',
                    'grade', 'rule_ii', 'quoted_line', 'address', 'form', 'spans', 'line_as_catalogue_prints_it'])
        w.writerows(chosen)
    for c in chosen:
        print(' | '.join(str(x) for x in c[:12]))
    print(f'leading places {len(leading)}; chosen {sum(1 for c in chosen if c[2])}; candidates logged {len(log)}; written to {OUT}')


if __name__ == '__main__':
    main()
