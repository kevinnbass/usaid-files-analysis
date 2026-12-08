#!/usr/bin/env python3
"""build_record.py: the record of the messaging figure (61 activities the USAID Files show as paid for, each a plain fit to the
catalogue's test "Paid or unattributed messaging to shift what audiences believe"). Reads version 2026-12-07c of the catalogue in the
analysis repository (read only) and the choices file spec.tsv and texts.tsv; checks every choice against the catalogue row it names;
counts everything; writes record.tsv (every value and string the figure draws, with its source). Never removes or overwrites a file.
Run:  python3 -I -B build_record.py --analysis <analysis repository> --out <new record.tsv> [--spec <spec.tsv>] [--texts <texts.tsv>]
  --analysis  root of the analysis repository (default: found above this file)
  --out       the record to write (refused if it exists)
  --spec, --texts  default: inputs/spec.tsv and inputs/texts.tsv beside this file, else spec.tsv and texts.tsv beside it
"""
import argparse, collections, csv, hashlib, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
csv.field_size_limit(10**9)
PINS = {'versions/2026-12-07c/catalogue_activities.tsv': 'e1d9857b677701cc0b4a3f68ecdd290047c1afb06465be05427ae86fe725b9d0',
        'versions/2026-12-07c/catalogue_rows.tsv': 'e0c249ea1603527b5acb575c6a69f0e63cd6107dc721e26381b1e199c7b164bc',
        'versions/2026-12-07c/CATALOGUE.md': '31579e6b97bcabbadcb1c208cedca67fcbc813dc57ccef946223efa9a4b3b634',
        'versions/2026-12-07c/cuts/CUTS.md': '89c87b5386e39bd5881ea1225118a597515a71b5a210fcd223977aa5f4f39cb0',
        'method/checks/place_mapping.tsv': '887a232f5625246b5f7170c98ea8c83be1e3fe19769dd163ac046feac3ebe151',
        'row_tests.tsv': '32d10e2ea2f9ff4a61c1eb7885936fe36fafc946813b2cbccd31af04c749ce25'}
TEST = 'Paid or unattributed messaging to shift what audiences believe'
CLASSES = [  # key, label, one-line definition (the order in which a row is drawn under its first class)
    ('ads', 'Ads and boosted posts', 'the quoted words say ads were bought, placed or run, or posts or content boosted'),
    ('creators', 'Influencers and content creators', 'the quoted words name influencers, content creators or producers, creatives or comedians'),
    ('outlets', 'Media and broadcasts', 'the quoted words name broadcasters, radio, TV, the press, channels, media, journalists or reporting'),
    ('partners', 'Partners and local groups', 'the quoted words name a partner, CSOs, a coalition or civic actors making or carrying the messaging'),
    ('social', 'Social media', 'the quoted words name social media, social networks or Facebook'),
    ('campaigns', 'Campaigns or narratives, no channel named', 'the quoted words name only campaigns, messaging, narratives or communications'),
    ('notsaid', 'Messaging not named', 'the quoted words do not name the messaging itself'),
]
CKEYS = [c[0] for c in CLASSES]
TITLE_EDIT = {}   # round 3 (owner's answer R1): every document title is printed as the catalogue row gives it, as the file is posted
SELECTION = "The administration chose which files to post: nothing here is a share of USAID's work or budget."
ATTRIBUTION = ('For {told} of the {n} a passage shows the audience was told that USAID or the U.S. government was behind the messaging. '
               'The catalogue has no passage showing an audience was not told. For the other {ns} the passages do not address it, '
               'which is not a finding that the source was hidden.')
COUNTRY_KINDS = ('country', 'territory', 'part of a country')


def t(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def norm(s):
    s = s.replace('​', '').replace(' ', ' ')
    for a, b in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


def in_order(ex, src):
    pos = 0
    for seg in [x.strip() for x in ex.split('...') if x.strip()]:
        i = src.find(seg, pos)
        if i < 0:
            return False
        pos = i + len(seg)
    return True


def words(s):
    return len([w for w in s.replace('...', ' ').split() if re.search(r'\w', w)])


def find_analysis():
    p = HERE
    for _ in range(8):
        if os.path.exists(os.path.join(p, 'versions', '2026-12-07c', 'catalogue_activities.tsv')):
            return p
        p = os.path.dirname(p)
    sys.exit('STOP: the analysis repository was not found above this file; give --analysis')


def beside(name):
    a = os.path.join(HERE, 'inputs', name)
    return a if os.path.exists(a) else os.path.join(HERE, name)


def parse_deciding(s):
    out = {}
    for part in [x for x in s.split(';') if x.strip()]:
        k, _, v = part.partition('=')
        out[k.strip()] = [w for w in v.split('|') if w.strip()]
    return out


def edit_title(title):
    for a, b in TITLE_EDIT.items():
        if a in title:
            return title.replace(a, b), f'title as the row gives it, with "{a}" printed as "{b}" (no person is named)'
    return title, ''


def build(A_root, spec_p, texts_p):
    for rel, h in PINS.items():
        got = hashlib.sha256(open(os.path.join(A_root, rel), 'rb').read()).hexdigest()
        if got != h:
            sys.exit(f'STOP: {rel} has sha256 {got}, not {h}: not the tables this figure is drawn from')
    V = os.path.join(A_root, 'versions', '2026-12-07c')
    A = t(os.path.join(V, 'catalogue_activities.tsv'))
    R = t(os.path.join(V, 'catalogue_rows.tsv'))
    mp = {r['string_as_recorded']: r for r in t(os.path.join(A_root, 'method/checks/place_mapping.tsv'))}
    attr = {r['uid']: r['attribution'] for r in t(os.path.join(A_root, 'row_tests.tsv'))}
    cuts = open(os.path.join(V, 'cuts', 'CUTS.md'), encoding='utf-8').read()
    catmd = open(os.path.join(V, 'CATALOGUE.md'), encoding='utf-8').read()
    spec = t(spec_p)
    rows_by_id = {r['row']: r for r in R}
    rows_of = collections.defaultdict(list)
    for r in R:
        rows_of[r['activity_id']].append(r)
    errs = []
    if '\n## ' + TEST + '\n' not in catmd:
        errs.append('the test name is not a section heading of CATALOGUE.md')
    t3 = [a for a in A if a['T3_grade']]
    U = [a for a in t3 if a['T3_grade'] == 'paid for' and a['T3_fit'] == 'plain']
    uids = {a['activity_id'] for a in U}
    sp = {s['activity_id']: s for s in spec}
    if set(sp) != uids or len(sp) != len(spec):
        errs.append(f'spec covers {len(sp)} activities, universe {len(uids)}; missing {sorted(uids - set(sp))}, extra {sorted(set(sp) - uids)}')
    rec = []

    def add(i, kind, text, source, support=''):
        for v in (str(text), str(support)):
            if '\n' in v:
                sys.exit(f'{i}: newline in a record value')
        rec.append({'id': i, 'kind': kind, 'text': str(text), 'source': source, 'support': str(support).replace('\t', ' ')})

    src_a = 'versions/2026-12-07c/catalogue_activities.tsv'
    g = collections.Counter(a['T3_grade'] for a in t3)
    f = collections.Counter(a['T3_fit'] for a in t3)
    add('n.all', 'count', len(A), src_a, 'rows of the table')
    add('n.t3', 'count', len(t3), src_a, 'T3_grade not empty')
    for k in ('paid for', 'done', 'proposed', 'discussed'):
        add('n.t3.' + k.replace(' ', '_'), 'count', g[k], src_a, f'T3_grade = {k}')
    for k in ('plain', 'strained', 'split'):
        add('n.t3.' + k, 'count', f[k], src_a, f'T3_fit = {k}')
    add('n.u', 'count', len(U), src_a, 'T3_grade = paid for and T3_fit = plain')
    add('n.u.programs', 'count', sum(1 for a in U if a['umbrella_of'].split()), src_a, 'universe, umbrella_of not empty')
    add('n.u.parts', 'count', sum(1 for a in U if a['part_of'].split()), src_a, 'universe, part_of not empty')
    add('n.u.parts_with_program_in_u', 'count', sum(1 for a in U if set(a['part_of'].split()) & uids), src_a,
        'universe parts whose program is also in the universe')
    add('n.u.t6', 'count', sum(1 for a in U if a['T6_grade']), src_a, 'universe with a T6 grade')
    # attribution: the rule of cuts/CUTS.md "audience.tsv", applied to the universe
    def line(aid):
        vals = {attr.get(r['row'], '') for r in rows_of[aid] if 'T3' in r['tests'].split()}
        return 'told' if 'shown' in vals else 'said to be hidden' if 'not_shown' in vals else 'not stated'
    lines = collections.Counter(line(a['activity_id']) for a in U)
    src_at = 'row_tests.tsv attribution of the rows that carry T3 (catalogue_rows.tsv), by the rule of cuts/CUTS.md "audience.tsv"'
    add('n.u.told', 'count', lines['told'], src_at, 'told: any such row shown')
    add('n.u.hidden', 'count', lines['said to be hidden'], src_at, 'said to be hidden: any such row not_shown and none shown')
    add('n.u.notstated', 'count', lines['not stated'], src_at, 'not stated: else')
    for a in U:
        add(f'a.{a["activity_id"]}.line', 'attribution_line', line(a['activity_id']), src_at, a['attribution_of_messaging'])
    # places
    countries = collections.Counter(); kinds = collections.Counter()
    for a in U:
        strings = [s.strip() for s in a['countries'].split(';') if s.strip()]
        for s in strings:
            if s not in mp:
                errs.append(f'{a["activity_id"]}: place {s!r} not in place_mapping')
        ps = {(mp[s]['place'], mp[s]['kind']) for s in strings if s in mp}
        cs = {p for p, k in ps if k in COUNTRY_KINDS}
        countries.update(cs)
        kinds['with_country' if cs else ('region_or_global' if ps else 'none')] += 1
    src_p = 'method/checks/place_mapping.tsv over the countries field of the universe'
    for n in sorted({v for v in countries.values() if v < 3}):
        add(f'n.u.each{n}', 'count', n, src_p, 'bucket label: countries named by this many activities each')
    add('n.u.countries', 'count', len(countries), src_p, 'distinct countries or territories')
    add('n.u.no_country', 'count', kinds['region_or_global'] + kinds['none'], src_p, 'activities naming no country (a region, global or no place)')
    for i, (c, n) in enumerate(sorted(countries.items(), key=lambda x: (-x[1], x[0])), 1):
        add(f'n.u.place{i}', 'count', f'{c}\t{n}', src_p, 'activities naming it')
    # per activity
    tagn = collections.Counter(); prim = collections.Counter()
    for a in U:
        i = a['activity_id']; s = sp.get(i)
        if not s:
            continue
        r = rows_by_id.get(s['row'])
        if not r or r['activity_id'] != i or 'T3' not in r['tests'].split():
            errs.append(f'{i}: row {s["row"]} is not a T3 row of this activity'); continue
        if r['grade'] != 'paid for':
            errs.append(f'{i}: row {s["row"]} is graded {r["grade"]}, not paid for')
        q = norm(r['quote']); ex = norm(s['excerpt'])
        if ex != s['excerpt']:
            errs.append(f'{i}: the excerpt in spec.tsv is not in its straightened form')
        if not in_order(ex, q):
            errs.append(f'{i}: excerpt not found in row {r["row"]}')
        if words(ex) > 25:
            errs.append(f'{i}: excerpt has {words(ex)} words')
        if re.search(r'\$|\d ?(million|billion)|\bUSD\b|\d+K\b', ex):
            errs.append(f'{i}: dollar sum in drawn words')
        dec = parse_deciding(s['deciding'])
        tags = [k for k in CKEYS if k in dec]
        if not tags or set(dec) - set(CKEYS):
            errs.append(f'{i}: bad classes {list(dec)}')
        for k, ws in dec.items():
            if k != 'notsaid' and not ws:
                errs.append(f'{i}: class {k} without deciding words')
            for w in ws:
                if norm(w).lower() not in ex.lower():
                    errs.append(f'{i}: deciding words {w!r} not in the drawn words')
        if 'notsaid' in dec and len(dec) > 1:
            errs.append(f'{i}: notsaid with other classes')
        p = tags[0] if tags else 'notsaid'
        prim[p] += 1; tagn.update(tags)
        place = a['countries'].strip() or 'No place named'
        place = 'Global' if place == 'global' else place
        place_src = f'{src_a} countries ({i})'
        st = [x.strip() for x in a['countries'].split(';') if x.strip()]
        pl = [mp[x]['place'] for x in st if x in mp]
        if len(pl) == len(st) and len(set(pl)) < len(pl):
            place = '; '.join(dict.fromkeys(pl))
            place_src += ', each place once through method/checks/place_mapping.tsv'
        src = f'versions/2026-12-07c/catalogue_rows.tsv row {r["row"]} ({i})'
        dec_s = ';'.join(f'{k}={"|".join(ws)}' for k, ws in dec.items())
        add(f'a.{i}.class', 'class', p, 'spec.tsv; deciding words inside the drawn words', dec_s)
        add(f'a.{i}.tags', 'classes', ' '.join(tags), 'spec.tsv', dec_s)
        add(f'a.{i}.place', 'place', place, place_src, a['countries'])
        add(f'a.{i}.q', 'quotation', ex, src, r['quote'])
        title, how = edit_title(norm(r['document_title']))
        add(f'a.{i}.doc', 'document', f'{title}, p. {r["page"]}', src + ('; ' + how if how else ''), f'{r["document"]} | {r["address"]}')
        if (s.get('note') or '').strip():
            add(f'a.{i}.note', 'note', s['note'].strip(), "spec.tsv, from the row's words", r['quote'])
            if 'only passage graded paid for' in s['note'] and sum(1 for x in rows_of[i] if 'T3' in x['tests'].split() and x['grade'] == 'paid for') != 1:
                errs.append(f'{i}: the note says one paid-for passage; the rows say otherwise')
        if a['umbrella_of'].split():
            add(f'a.{i}.prog', 'program_mark', 'A program described as a whole; its named parts are also counted', src_a, a['umbrella_of'])
        elif a['part_of'].split():
            inu = bool(set(a['part_of'].split()) & uids)
            add(f'a.{i}.prog', 'program_mark', 'A named part of a program also drawn here' if inu else 'A named part of a program not drawn here', src_a, a['part_of'])
        add(f'a.{i}.meta', 'meta', f'{r["row"]}\t{r["document"]}\t{r["page"]}\t{a["T3_grade"]}\t{a["T3_fit"]}\t{r["grade"]}', src, a['label'])
    for k in CKEYS:
        add(f'n.class.{k}', 'count', prim[k], 'record a.*.class', 'activities drawn under the class')
        add(f'n.tag.{k}', 'count', tagn[k], 'record a.*.tags', 'activities whose drawn words name the class')
    img1 = ('ads', 'creators', 'outlets')
    add('n.img1', 'count', sum(prim[k] for k in img1), 'record classes', 'drawn on image 1: ' + ', '.join(img1))
    add('n.img2', 'count', len(U) - sum(prim[k] for k in img1), 'record classes', 'drawn on image 2: every other class')
    for k, lab, d in CLASSES:
        add(f'c.{k}.label', 'class_label', lab, 'lane wording', d)
        add(f'c.{k}.def', 'class_def', d, 'lane wording', '')
        add(f'c.{k}.also', 'class_label_short', lab.lower(), 'lane wording', '')
    flat = ' '.join(cuts.split())
    m = re.search(r'\*\*Programs and their parts\.\*\* (.+?)(?:\n\n|\n##|\n\S)', cuts, re.S)
    prog = ' '.join(m.group(1).split()) if m else ''
    if not prog or prog not in flat:
        errs.append('programs sentence not found in CUTS.md')
    if SELECTION not in flat:
        errs.append('selection sentence not in CUTS.md')
    add('t.selection', 'owner_sentence', SELECTION, 'versions/2026-12-07c/cuts/CUTS.md (word for word)', SELECTION)
    add('t.programs', 'owner_sentence', prog, 'versions/2026-12-07c/cuts/CUTS.md "Programs and their parts" (word for word)', prog)
    vals = {r['id']: r['text'] for r in rec}
    att = ATTRIBUTION.format(told=vals['n.u.told'], n=vals['n.u'], ns=vals['n.u.notstated'])
    if vals['n.u.hidden'] != '0' or int(vals['n.u.told']) + int(vals['n.u.notstated']) != len(U):
        errs.append('the attribution sentence needs 0 said to be hidden and told + not stated = the universe')
    add('t.attribution', 'owner_sentence', att, "the data owner's wording at its ruling of 2026-12-08 (word for word), with the counts n.u.told, n.u and n.u.notstated", ATTRIBUTION)
    for x in t(texts_p):
        txt = re.sub(r'\{([\w.]+)\}', lambda mm: vals[mm.group(1)], x['text'])
        add(x['id'], 'text', txt, x['source'], x['text'])
        vals[x['id']] = txt
    if errs:
        print('\n'.join(errs)); sys.exit(f'build_record: {len(errs)} errors')
    return rec


def main():
    ap = argparse.ArgumentParser(description='write the record of the messaging figure')
    ap.add_argument('--analysis'); ap.add_argument('--out', required=True)
    ap.add_argument('--spec', default=beside('spec.tsv')); ap.add_argument('--texts', default=beside('texts.tsv'))
    a = ap.parse_args()
    if os.path.exists(a.out):
        sys.exit(f'STOP: {a.out} exists; nothing is overwritten')
    rec = build(os.path.abspath(a.analysis) if a.analysis else find_analysis(), a.spec, a.texts)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, 'w', encoding='utf-8', newline='') as fo:
        w = csv.DictWriter(fo, ['id', 'kind', 'text', 'source', 'support'], delimiter='\t', lineterminator='\n')
        w.writeheader(); w.writerows(rec)
    print('record rows', len(rec))
    for r in rec:
        if r['kind'] == 'count':
            print(r['id'], r['text'].replace('\t', ' '))


if __name__ == '__main__':
    main()
