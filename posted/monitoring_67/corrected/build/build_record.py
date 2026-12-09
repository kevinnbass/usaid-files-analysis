#!/usr/bin/env python3
"""build_record.py: every value and string of the monitoring figure (posted/monitoring_67/), with its source.

Reads version 2026-12-07c of the catalogue in the analysis repository (versions/2026-12-07c/catalogue_activities.tsv,
catalogue_rows.tsv, CATALOGUE.md, cuts/CUTS.md) and method/checks/place_mapping.tsv, each pinned by sha256, and the three written
inputs in build/inputs/: spec.tsv (for each of the 67 activities: the one row drawn, the stretch of its quotation drawn, the classes
and the words that decided them), texts.tsv (every other string, with placeholders filled from the counts) and owner_lines.tsv (the
line drawn under one quotation at the data owner's check). It checks every choice against the catalogue row (the stretch inside the
row's quotation in order, 25 words or fewer, no dollar sum, the deciding words inside the drawn words), counts everything, and
writes record.tsv into --out. It reads nothing else and removes nothing.
Repackaged for the analysis repository from the drawing lane's scripts/build_record.py: the paths are arguments, the output goes to
--out; the logic and the strings are the lane's.
Run:  python3 -I -B posted/monitoring_67/build/build_record.py [--analysis <analysis repository>] --out <new folder>
  --analysis  default: found by walking up from this file to the folder that holds versions/2026-12-07c/
  --out       a folder that does not exist yet (refused if it holds record.tsv)
"""
import argparse, hashlib, os
import csv, collections, hashlib, re, sys
from pathlib import Path
csv.field_size_limit(10**9)
HERE = Path(__file__).resolve().parent
INP = HERE / 'inputs'


def find_analysis():
    p = HERE
    for _ in range(8):
        if (p / 'versions' / '2026-12-07c' / 'catalogue_activities.tsv').exists():
            return p
        p = p.parent
    sys.exit('STOP: the analysis repository was not found above this file; give --analysis')


_ap = argparse.ArgumentParser(description='write record.tsv of the monitoring figure')
_ap.add_argument('--analysis')
_ap.add_argument('--out', required=__name__ == '__main__')
_ARGS = _ap.parse_args() if __name__ == '__main__' else None
ANALYSIS = Path(os.path.abspath(_ARGS.analysis)) if _ARGS and _ARGS.analysis else find_analysis()
V = ANALYSIS / 'versions' / '2026-12-07c'
MAP = ANALYSIS / 'method' / 'checks' / 'place_mapping.tsv'
CUTS = V / 'cuts/CUTS.md'
PINS = {'versions/2026-12-07c/catalogue_activities.tsv': 'e1d9857b677701cc0b4a3f68ecdd290047c1afb06465be05427ae86fe725b9d0',
        'versions/2026-12-07c/catalogue_rows.tsv': 'e0c249ea1603527b5acb575c6a69f0e63cd6107dc721e26381b1e199c7b164bc',
        'versions/2026-12-07c/CATALOGUE.md': '31579e6b97bcabbadcb1c208cedca67fcbc813dc57ccef946223efa9a4b3b634',
        'versions/2026-12-07c/cuts/CUTS.md': '89c87b5386e39bd5881ea1225118a597515a71b5a210fcd223977aa5f4f39cb0',
        'method/checks/place_mapping.tsv': '887a232f5625246b5f7170c98ea8c83be1e3fe19769dd163ac046feac3ebe151'}

CLASSES = [  # key, label, one-line definition (priority order for the group a row is drawn under)
    ('social', 'Social media', 'the quoted words name social media, a platform, social listening, or online posts, pages, accounts or conversation'),
    ('news', 'News media', 'the quoted words name media monitoring, a media watchdog or observatory, media outlets, news, TV, radio or "the media"'),
    ('hate', 'Hate speech', 'the quoted words name hate speech'),
    ('politicians', 'Politicians and candidates', "the quoted words name politicians' or candidates' statements, plans or debates"),
    ('actors', 'Who spreads it', 'the quoted words name the actors, networks, sources, trolls or producers of disinformation'),
    ('elections', 'Elections', 'the quoted words name election monitoring or an election'),
    ('general', 'Disinformation, no medium named', 'the quoted words name only disinformation, narratives, threats, campaigns or stories'),
    ('notsaid', 'Not said in the quoted words', 'the quoted words do not say what was watched'),
]
CKEYS = [c[0] for c in CLASSES]


def tsv(p):
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def norm(s):
    s = s.replace('​', '')
    for a, b in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


def segments(ex):
    return [x.strip() for x in ex.split('...') if x.strip()]


def found_in_order(ex, src):
    pos = 0
    for seg in segments(ex):
        i = src.find(seg, pos)
        if i < 0:
            return False
        pos = i + len(seg)
    return True


def words(s):
    return len([w for w in s.replace('...', ' ').split() if re.search(r'\w', w)])


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    for rel, h in PINS.items():
        got = sha(ANALYSIS / rel)
        if got != h:
            sys.exit(f'STOP: {rel} has sha256 {got}, not {h}: not the tables this figure was drawn from')
    out = Path(os.path.abspath(_ARGS.out))
    if (out / 'record.tsv').exists():
        sys.exit(f'STOP: {out}/record.tsv exists; nothing is overwritten')
    A = tsv(V / 'catalogue_activities.tsv')
    R = tsv(V / 'catalogue_rows.tsv')
    mp = {r['string_as_recorded']: r for r in tsv(MAP)}
    spec = tsv(INP / 'spec.tsv')
    rows_by_id = {r['row']: r for r in R}
    t2 = [a for a in A if a['T2_grade']]
    U = [a for a in t2 if a['T2_grade'] == 'paid for' and a['T2_fit'] == 'plain']
    uids = {a['activity_id'] for a in U}
    sp = {s['activity_id']: s for s in spec}
    CORR = {(c['uid'], c['field']): c for c in tsv(INP / 'corrected_words.tsv')} if (INP / 'corrected_words.tsv').exists() else {}   # the data owner's corrected words of a row, given as an input
    OWNER_LINES = {}
    for ol in tsv(INP / 'owner_lines.tsv'):
        OWNER_LINES.setdefault(ol['activity_id'], []).append(ol)
    errs = []
    if set(sp) != uids:
        errs.append(f'spec covers {len(sp)} activities, universe {len(uids)}; missing {sorted(uids - set(sp))}, extra {sorted(set(sp) - uids)}')
    rec = []

    def add(i, kind, text, source, support=''):
        rec.append({'id': i, 'kind': kind, 'text': str(text), 'source': source, 'support': support})

    g = collections.Counter(a['T2_grade'] for a in t2)
    f = collections.Counter(a['T2_fit'] for a in t2)
    tests_n = {k: sum(1 for a in A if a[f'{k}_grade']) for k in ('T1', 'T2', 'T3', 'T4', 'T5', 'T6')}
    src_a = 'catalogue_activities.tsv (2026-12-07c)'
    add('n.all', 'count', len(A), src_a, 'rows of the table')
    add('n.t2', 'count', len(t2), src_a, 'T2_grade not empty')
    for k in ('paid for', 'done', 'proposed', 'discussed'):
        add('n.t2.' + k.replace(' ', '_'), 'count', g[k], src_a, f'T2_grade = {k}')
    for k in ('plain', 'strained', 'split'):
        add('n.t2.' + k, 'count', f[k], src_a, f'T2_fit = {k}')
    add('n.t2.largest', 'fact', 'yes' if tests_n['T2'] == max(tests_n.values()) else 'no', src_a, ' '.join(f'{k}={v}' for k, v in tests_n.items()))
    add('n.u', 'count', len(U), src_a, 'T2_grade = paid for and T2_fit = plain')
    add('n.u.programs', 'count', sum(1 for a in U if a['umbrella_of'].split()), src_a, 'universe, umbrella_of not empty')
    add('n.u.parts', 'count', sum(1 for a in U if a['part_of'].split()), src_a, 'universe, part_of not empty')
    add('n.u.parts_with_program_in_u', 'count', sum(1 for a in U if a['part_of'].split() and set(a['part_of'].split()) & uids), src_a, 'universe parts whose program is also in the universe')
    add('n.u.t6', 'count', sum(1 for a in U if a['T6_grade']), src_a, 'universe with a T6 grade')
    add('n.programs_all', 'count', sum(1 for a in A if a['umbrella_of'].split()), src_a, 'umbrella_of not empty')
    add('n.parts_all', 'count', len({p for a in A for p in a['umbrella_of'].split()}), src_a, 'distinct parts named in umbrella_of')
    # places
    countries = collections.Counter()
    place_kind_n = collections.Counter()
    for a in U:
        strings = [s.strip() for s in a['countries'].split(';') if s.strip()]
        for s in strings:
            if s not in mp:
                errs.append(f'{a["activity_id"]}: place {s!r} not in place_mapping')
        ps = {(mp[s]['place'], mp[s]['kind']) for s in strings if s in mp}
        cs = {p for p, k in ps if k in ('country', 'territory', 'part of a country')}
        for c in cs:
            countries[c] += 1
        place_kind_n['with_country' if cs else ('region_or_global' if ps else 'none')] += 1
    for n in sorted({v for v in countries.values() if v < 3}):
        add(f'n.u.each{n}', 'count', n, 'place_mapping.tsv over universe', 'bucket label: countries named by this many activities each')
    add('n.u.countries', 'count', len(countries), 'place_mapping.tsv over universe countries field', 'distinct countries or territories')
    add('n.u.with_country', 'count', place_kind_n['with_country'], 'same', 'activities naming a country')
    add('n.u.no_country', 'count', place_kind_n['region_or_global'] + place_kind_n['none'], 'same', 'activities naming no country (a region, global, or no place)')
    add('n.u.no_place', 'count', place_kind_n['none'], 'same', 'activities with an empty countries field')
    top = sorted(countries.items(), key=lambda x: (-x[1], x[0]))
    for i, (c, n) in enumerate(top, 1):
        add(f'n.u.place{i}', 'count', f'{c}\t{n}', 'same', 'activities naming it')
    # per activity
    tagn = collections.Counter(); prim = collections.Counter(); red = 0
    social_countries = set(); social_ids = []
    for a in U:
        i = a['activity_id']; s = sp.get(i)
        if not s:
            continue
        r = rows_by_id.get(s['row'])
        if not r or r['activity_id'] != i or 'T2' not in r['tests'].split():
            errs.append(f'{i}: row {s["row"]} is not a T2 row of this activity'); continue
        q = norm(r['quote'])
        ex = norm(s['excerpt']); sec = norm(s.get('second') or '')
        cw = CORR.get((r['row'], 'quote'))
        if not found_in_order(ex, q) and not (cw and found_in_order(ex, norm(cw['corrected_words']))):
            errs.append(f'{i}: excerpt not found in row {r["row"]}')
        if sec and not found_in_order(sec, q):
            errs.append(f'{i}: second line not found in row {r["row"]}')
        for t, n in (('excerpt', words(ex)), ('second', words(sec))):
            if n > 25:
                errs.append(f'{i}: {t} has {n} words')
        tags = s['tags'].split()
        if not tags or any(t not in CKEYS for t in tags):
            errs.append(f'{i}: bad tags {tags}')
        dec = [d for d in (s.get('deciding') or '').split('|') if d]
        drawn = (ex + ' ' + sec).lower()
        for d in dec:
            if norm(d).lower() not in drawn:
                errs.append(f'{i}: deciding words {d!r} not in the drawn words')
        if tags != ['notsaid'] and not dec:
            errs.append(f'{i}: no deciding words')
        if re.search(r'\$|\d[\d,.]* ?(million|billion)', ex + sec):
            errs.append(f'{i}: dollar sum in drawn words')
        p = min(tags, key=CKEYS.index)
        prim[p] += 1
        for t in tags:
            tagn[t] += 1
        place = a['countries'].strip() or 'No place named'
        if place == 'global':
            place = 'Global'
        place_src = f'catalogue_activities.tsv countries ({i})'
        _st = [x.strip() for x in a['countries'].split(';') if x.strip()]
        _pl = [mp[x]['place'] for x in _st if x in mp]
        if len(_pl) == len(_st) and len(set(_pl)) < len(_pl):   # two spellings of one place in the catalogue's string: each place once, through the mapping (data owner's check)
            place = '; '.join(dict.fromkeys(_pl))
            place_src = f'catalogue_activities.tsv countries ({i}), each place once through place_mapping.tsv'
        if 'social' in tags:
            social_ids.append(i)
            for st in a['countries'].split(';'):
                st = st.strip()
                if st in mp and mp[st]['kind'] in ('country', 'territory', 'part of a country'):
                    social_countries.add(mp[st]['place'])
        if s.get('second_kind') == 'red':
            red += 1
        src = f'catalogue_rows.tsv row {r["row"]} ({i})'
        add(f'a.{i}.class', 'class', p, 'spec.tsv; deciding words in the drawn words', '|'.join(dec))
        add(f'a.{i}.tags', 'classes', ' '.join(tags), 'spec.tsv', '|'.join(dec))
        add(f'a.{i}.place', 'place', place, place_src, a['countries'])
        if cw and not found_in_order(ex, q):
            add(f'a.{i}.q', 'quotation', ex, src + '; the data owner\'s corrected words (corrected_words.tsv)', cw['corrected_words'])
        else:
            add(f'a.{i}.q', 'quotation', ex, src, r['quote'])
        if sec:
            add(f'a.{i}.q2', 'quotation_' + s['second_kind'], sec, src, r['quote'])
        for ol in OWNER_LINES.get(i, []):   # the data owner's line under the quotation, checked against its own row
            r2 = rows_by_id.get(ol['row'])
            if not r2 or r2['activity_id'] != i or r2['grade'] != 'paid for' or 'T2' not in r2['tests'].split():
                errs.append(f'{i}: owner line row {ol["row"]} is not a paid-for T2 row of the activity')
            elif norm(ol['quoted']) not in norm(r2['quote']) or f'"{ol["quoted"]}"' not in ol['text']:
                errs.append(f'{i}: owner line quoted words not in row {ol["row"]}')
            elif f'({norm(r2["document_title"])}, p. {r2["page"]})' not in ol['text']:
                errs.append(f'{i}: owner line document or page differs from row {ol["row"]}')
            add(f'a.{i}.{ol["id"]}', 'owner_line', ol['text'], f'{ol["item"]}; quoted words: catalogue_rows.tsv row {r2["row"]} ({r2["document"]} p. {r2["page"]}, {r2["grade"]}, {r2["tests"]})', r2['quote'])
        add(f'a.{i}.doc', 'document', f'{norm(r["document_title"])}, p. {r["page"]}', src, f'{r["document"]} | {r["address"]}')
        if (s.get('note') or '').strip():
            add(f'a.{i}.note', 'note', s['note'].strip(), 'lane, from the row\'s words', r['quote'])
        if a['umbrella_of'].split():
            add(f'a.{i}.prog', 'program_mark', 'A program described as a whole; its named parts are also counted', src_a, a['umbrella_of'])
        elif a['part_of'].split():
            inu = bool(set(a['part_of'].split()) & uids)
            add(f'a.{i}.prog', 'program_mark', 'A named part of a program also drawn here' if inu else 'A named part of a program not drawn here', src_a, a['part_of'])
        add(f'a.{i}.meta', 'meta', f'{r["row"]}\t{r["document"]}\t{r["page"]}\t{a["T2_grade"]}\t{a["T2_fit"]}\t{r["grade"]}', src, a['label'])
    for k in CKEYS:
        add(f'n.class.{k}', 'count', prim[k], 'record a.*.class', 'activities drawn under the class')
        add(f'n.tag.{k}', 'count', tagn[k], 'record a.*.tags', 'activities whose drawn words name the class')
    add('n.u.red', 'count', red, 'spec.tsv', 'rows with a red line (the passage says accounts or pages were removed, disabled or deactivated)')
    add('n.social.countries', 'count', len(social_countries), 'place_mapping over social-tagged activities', ', '.join(sorted(social_countries)))
    add('n.img1', 'count', prim['social'] + prim['news'], 'record classes', 'drawn on image 1: social media and news media')
    add('n.img2', 'count', len(U) - prim['social'] - prim['news'], 'record classes', 'drawn on image 2: every other class')
    for k, lab, d in CLASSES:
        add(f'c.{k}.label', 'class_label', lab, 'lane wording', d)
        add(f'c.{k}.def', 'class_def', d, 'lane wording', '')
    # owner's sentences, word for word from CUTS.md
    cuts = CUTS.read_text(encoding='utf-8')
    m = re.search(r'\*\*Programs and their parts\.\*\* (.+?)(?:\n\n|\n##)', cuts, re.S)
    prog = ' '.join(m.group(1).split()) if m else ''
    sel = 'The administration chose which files to post: nothing here is a share of USAID\'s work or budget.'
    if sel not in ' '.join(cuts.split()):
        errs.append('selection sentence not in CUTS.md')
    add('t.selection', 'owner_sentence', sel, 'cuts/CUTS.md line 7 (word for word)', sel)
    add('t.programs', 'owner_sentence', prog, 'cuts/CUTS.md "Programs and their parts" (word for word)', prog)
    vals = {r['id']: r['text'] for r in rec}
    for t in tsv(INP / 'texts.tsv'):
        txt = re.sub(r'\{([\w.]+)\}', lambda m: vals[m.group(1)], t['text'])
        add(t['id'], 'text', txt, t['source'], t['text'])
    for k, lab, d in CLASSES:
        add(f'c.{k}.also', 'class_label_short', lab.lower() if k not in ('notsaid',) else lab, 'lane wording', '')
    if errs:
        print('\n'.join(errs)); sys.exit(f'build_record: {len(errs)} errors')
    out.mkdir(parents=True, exist_ok=True)
    with open(out / 'record.tsv', 'w', encoding='utf-8', newline='') as fo:
        w = csv.DictWriter(fo, ['id', 'kind', 'text', 'source', 'support'], delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_MINIMAL)
        w.writeheader(); w.writerows(rec)
    print('record rows', len(rec))
    for r in rec:
        if r['kind'] == 'count' or r['id'].startswith('n.'):
            print(r['id'], r['text'].replace('\t', ' '), '|', r['support'][:90])
    print('written to', out / 'record.tsv', 'sha256', sha(out / 'record.tsv'))


if __name__ == '__main__':
    main()
