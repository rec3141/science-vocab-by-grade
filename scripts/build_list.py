"""Merge all graded sources into ../science_vocab_by_grade.csv.

Run (stdlib Python 3.8+):
    python3 -I fetch_sources.py     # downloads into ../cache/
    python3 -I norms.py             # ../general_word_grades.tsv
    python3 -I build_list.py        # ../science_vocab_by_grade.csv

Merging rule (see ../README.md):
  * Each term gets up to four "primary" grade values:
      lwv        test-based grade (Brysbaert & Biemiller 2017 / Living Word
                 Vocabulary), easiest meaning, 13+ -> 13
      kuperman   adult AoA rating mapped onto the test-based grade scale
      curriculum median over curriculum sources (each source = the earliest
                 grade at which it lists the term; provinces/states/districts)
      marzano    midpoint of Marzano's grade band (K-2 -> 1, 3-5 -> 4,
                 6-8 -> 7, 9-12 -> 10)
  * grade_estimate = median of the primary values (even count: mean of the two
    middle values, rounded down).
  * No primary value: textbook-glossary level (CK-12 middle school 7, high
    school 10; OpenStax college 13), else, for multi-word terms, the hardest
    component word from general_word_grades.tsv.
  * AWL/SWL membership is recorded but never sets a grade.
"""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (CACHE, DATA, VOCAB, band_of, clean_term, median_floor,  # noqa: E402
                    parse_grade_cell, read_tsv, us_variants)
import norms  # noqa: E402
import wordnet  # noqa: E402

# ---------------------------------------------------------------- registry
# dir under cache/ (or data/)  ->  (column name, group)
#   group 'curriculum' : taught-grade lists (province/state/district)
#   group 'marzano'    : Marzano grade bands
#   group 'textbook'   : glossary of a graded textbook (fallback only)
#   group 'flag'       : membership only (AWL, SWL)
TSV_SOURCES = [
    ('district_k8_2010', 'district_k8', 'curriculum'),
    ('wyoming_glossary', 'wyoming', 'curriculum'),
    ('texas_teks', 'texas', 'curriculum'),
    ('nc_science', 'north_carolina', 'curriculum'),
    ('utah_seed', 'utah', 'curriculum'),
    ('ngss_vocab', 'ngss', 'curriculum'),
    ('bc_curriculum', 'bc_curr', 'curriculum'),
    ('ontario_curriculum', 'ontario_curr', 'curriculum'),
    ('marzano', 'marzano', 'marzano'),
    ('ck12_ms', 'ck12', 'textbook'),
    ('ck12_life_science', 'ck12', 'textbook'),
    ('ck12_earth_science', 'ck12', 'textbook'),
    ('ck12_physical_science', 'ck12', 'textbook'),
    ('ck12_biology', 'ck12', 'textbook'),
    ('openstax_concepts_biology', 'openstax', 'textbook'),
    ('openstax_microbiology', 'openstax', 'textbook'),
    ('openstax_biology', 'openstax', 'textbook'),
    ('openstax_chemistry', 'openstax', 'textbook'),
]
GSHEET_COLS = {'Ont. El.': 'ontario', 'Ont. Hi.': 'ontario', 'BC El.': 'bc',
               'MB El.': 'manitoba', 'SK El.': 'saskatchewan', 'NL El.': 'newfoundland'}

# Living Word Vocabulary meanings that mark a science/nature sense. Words whose
# easiest such meaning is graded <= 12 are added to the list even if no other
# source names them (they fill in the everyday nature words Basic text needs).
SCI_KW = re.compile(r"\b(plants?|animals?|insects?|birds?|fish(es)?|trees?|flowers?|seeds?|"
                    r"cells?|germs?|bacteria|microbes?|living|organisms?|body|blood|bones?|"
                    r"organs?|disease|chemicals?|gas|liquid|solid|metal|minerals?|rock|soil|"
                    r"earth|water|lakes?|rivers?|ocean|sea|weather|rain|snow|ice|air|"
                    r"climate|sun|light|heat|energy|electric\w*|magnet\w*|atoms?|elements?|"
                    r"acid|salt|sugar|food|digest\w*|breath\w*|grow\w*|science|scientific|"
                    r"experiment|measure\w*|temperature|planets?|stars?|moon|fossil|"
                    r"species|nature|natural|environment\w*)\b", re.I)
SCI_EXCLUDE = re.compile(r"\b(slang|person who|nickname|insult|sports?|game|money|music)\b", re.I)

MARZANO_MID = {(0, 2): 1, (3, 5): 4, (6, 8): 7, (9, 12): 10}
TEXTBOOK_LEVEL = {'ck12': None, 'openstax': 13}   # ck12 uses the file's grade


AFTER_PREP = {'of', 'and', 'or', 'among', 'for', 'in', 'to', 'the', 'from', 'by', 'with', '&'}


PLURAL_KEEP = {'aids', 'genetics', 'epigenetics', 'electrostatics', 'scales', 'testes', 'vitals'}


def load_exclusions():
    """data/excluded_terms.tsv: lowercase term -> replacement ('' = leave the term out)."""
    out = {}
    with open(os.path.join(DATA, 'excluded_terms.tsv'), encoding='utf-8') as f:
        rows = [line for line in f if not line.startswith('#')]
    for r in csv.DictReader(rows, delimiter='\t'):
        out[r['term'].strip().lower()] = (r.get('use_instead') or '').strip()
    return out


def load_written():
    """data/written_definitions.tsv: our own short definitions (term -> definition)."""
    p = os.path.join(DATA, 'written_definitions.tsv')
    if not os.path.exists(p):
        return {}
    with open(p, encoding='utf-8') as f:
        rows = [line for line in f if not line.startswith('#')]
    return {r['term'].strip().lower(): r['definition'].strip() for r in csv.DictReader(rows, delimiter='\t')
            if r.get('definition', '').strip()}


def key_of(term, kup):
    """Normalise plural/inflected last word using the Kuperman lemma column."""
    t = clean_term(term)
    if not t or len(t) > 60 or not re.search(r'[A-Za-z]', t):
        return None
    parts = t.split(' ')
    if len(parts) > 1 and parts[-2].lower() in AFTER_PREP:
        return t                  # "laws of motion", "periodic table of elements": keep the plural
    last = parts[-1].lower()
    lem = kup.get(last, {}).get('lemma')
    regular = lem and (last in (lem + 's', lem + 'es') or
                       (lem.endswith('y') and last == lem[:-1] + 'ies'))
    if regular and len(lem) >= 3 and not parts[-1][:1].isupper():
        parts[-1] = lem
    return ' '.join(parts)


class Term:
    __slots__ = ('term', 'src', 'flags', 'defs')

    def __init__(self, term):
        self.term = term
        self.src = {}      # column -> grade (int)
        self.flags = {}    # awl_sublist, swl_sublist
        self.defs = []     # (definition, source)

    def add(self, col, g):
        if g is None:
            return
        self.src[col] = min(g, self.src.get(col, 99))


def main():
    print('loading norms ...')
    lwv = norms.load_lwv()
    kup = norms.load_kuperman()
    general = norms.build(lwv, kup)
    terms = {}
    excl = load_exclusions()
    dropped = set()

    def get(t, follow=True):
        k = key_of(t, kup)
        if k is None:
            return None
        lk = k.lower()
        hit = next((x for x in (clean_term(t).lower(), lk) if x in excl), None) if follow else None
        if hit is not None:
            if not excl[hit]:
                dropped.add(hit)
                return None
            return get(excl[hit], follow=False)
                              # one row per term, whatever the case
        if lk not in terms:
            terms[lk] = Term(k)
        elif k != lk and terms[lk].term == lk:
            terms[lk].term = k              # prefer DNA / pH over dna / ph
        return terms[lk]

    groups = {'curriculum': set(), 'marzano': set(), 'textbook': set()}

    # Google Sheet (provincial curricula)
    gs = os.path.join(CACHE, 'gsheet', 'sheet0.csv')
    with open(gs, newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            name = row['Term']
            for variant in re.split(r'\s+/\s+', name) if ' / ' in name and '(' not in name else [name]:
                t = get(variant)
                if not t:
                    continue
                for col, src in GSHEET_COLS.items():
                    gr = parse_grade_cell(row.get(col, '') or '')
                    if gr:
                        t.add(src, min(gr))
                        groups['curriculum'].add(src)

    # Manitoba curriculum (our curated list from docs/curriculum-mb.md)
    for r in read_tsv(os.path.join(DATA, 'mb_curriculum_terms.tsv')):
        t = get(r['term'])
        if t:
            t.add('manitoba', int(r['grade']))
    groups['curriculum'].add('manitoba')

    # Other cached TSV sources
    for d, col, grp in TSV_SOURCES:
        p = os.path.join(CACHE, d, 'terms.tsv')
        if not os.path.exists(p):
            continue
        n = 0
        for r in read_tsv(p):
            raw = r.get('term', '').strip()
            if grp == 'textbook' and re.match(r'[A-Z][a-z]', raw):
                continue    # names and genera (Margulis, EpiPen, Escherichia coli)
            t = get(raw)
            if not t:
                continue
            g = r.get('grade', '').strip()
            if not g.lstrip('-').isdigit():
                continue
            g = int(g)
            hi = r.get('grade_hi', '').strip()
            hi = int(hi) if hi.isdigit() else g
            if grp == 'marzano':
                g = MARZANO_MID.get((g, hi), (g + hi) // 2)
            elif grp == 'curriculum' and hi != g:
                g = (g + hi) // 2
            elif grp == 'textbook' and TEXTBOOK_LEVEL.get(col):
                g = TEXTBOOK_LEVEL[col]
            t.add(col, g)
            groups[grp].add(col)
            dfn = (r.get('definition') or '').strip()
            if dfn:
                t.defs.append((dfn, col))
            n += 1
        print(f'  {d}: {n} rows')

    # AWL / SWL membership
    p = os.path.join(CACHE, 'awl', 'awl_headwords.tsv')
    if os.path.exists(p):
        for r in read_tsv(p):
            t = get(r['headword'])
            if t:
                t.flags['awl_sublist'] = r['sublist']
    p = os.path.join(CACHE, 'swl', 'terms.tsv')
    if os.path.exists(p):
        for r in read_tsv(p):
            t = get(r['term'])
            if t:
                t.flags['swl_sublist'] = r.get('sublist', '')

    # Science/nature words from the Living Word Vocabulary meanings
    n = 0
    for w, ms in lwv.items():
        if ' ' in w or not w.isalpha():
            continue
        sci = [m for m in ms if SCI_KW.search(m[1]) and not SCI_EXCLUDE.search(m[1])]
        if sci and min(m[0] for m in sci) <= 12:
            t = get(w)
            if t is not None:
                t.flags['lwv_science_sense'] = '1'
                n += 1
    print(f'  lwv science-sense words: {n}')

    # General explanation words (graded by the norms)
    p = os.path.join(DATA, 'explanation_words.txt')
    for line in open(p, encoding='utf-8'):
        if line.startswith('#'):
            continue
        for w in line.split():
            t = get(w)
            if t is not None:
                t.flags['explanation_word'] = '1'

    # Curated grades (our expert judgement, for microbiology/genome words that
    # no graded source covers). Used only when no primary value exists.
    curated = {}
    p = os.path.join(DATA, 'curated_terms.tsv')
    if os.path.exists(p):
        for r in read_tsv(p):
            t = get(r['term'])
            if t:
                curated[t.term.lower()] = int(r['grade'])
                if r.get('definition'):
                    t.defs.insert(0, (r['definition'], 'curated'))

    # Fold leftover plurals into their singular when both are listed (balanced forces -> balanced force).
    for lk in [k for k in terms if k not in PLURAL_KEEP]:
        sing = next((lk[:-n] for n in (1, 2) if lk.endswith('es'[2 - n:]) and lk[:-n] in terms), None)
        if sing is None or lk not in terms:
            continue
        a, b = terms.pop(lk), terms[sing]
        for c, g in a.src.items():
            b.add(c, g)
        for f, v in a.flags.items():
            b.flags.setdefault(f, v)
        b.defs += a.defs
        if lk in curated and sing not in curated:
            curated[sing] = curated.pop(lk)

    # ------------------------------------------------------------ resolve
    cur_cols = sorted(groups['curriculum'])
    mz_cols = sorted(groups['marzano'])
    tb_cols = sorted(groups['textbook'])
    written = load_written()
    out = []
    for k, t in terms.items():
        low = t.term.lower()
        if ' ' not in low and low not in general and low not in lwv:
            low = next((v for v in us_variants(low) if v in general or v in lwv), low)
        gw = general.get(low) if ' ' not in low else None
        lwv_meanings = lwv.get(low) or (lwv.get(kup.get(low, {}).get('lemma', '')) if ' ' not in low else None)
        if ' ' in low and low in lwv:
            lwv_meanings = lwv[low]
        lg = norms.lwv_grade(lwv_meanings) if lwv_meanings else None
        kg = gw['kuperman_grade'] if gw and gw['kuperman_grade'] != '' else None
        kaoa = gw['kuperman_aoa'] if gw and kg is not None else ''
        cur_vals = [t.src[c] for c in cur_cols if c in t.src]
        cur = median_floor(cur_vals)
        mz = min((t.src[c] for c in mz_cols if c in t.src), default=None)
        primary = {'lwv': lg, 'kuperman': kg, 'curriculum': cur, 'marzano': mz}
        prim = [v for v in primary.values() if v is not None]
        method = 'median'
        if prim:
            g = median_floor(prim)
        elif low in curated:
            g = curated[low]
            method = 'curated'
        else:
            tb = [t.src[c] for c in tb_cols if c in t.src]
            if tb:
                g = min(tb)
                method = 'textbook'
            else:
                comp = [general.get(w.lower(), {}).get('grade') for w in WORDS(low)]
                if comp and all(c is not None for c in comp):
                    g = max(comp)
                    method = 'components'
                else:
                    continue
        # confidence
        spread = (max(prim) - min(prim)) if prim else None
        has_test = lg is not None or kg is not None
        if len(prim) >= 3 and has_test and spread <= 3:
            conf = 'high'
        elif len(prim) >= 2 and spread <= 4:
            conf = 'medium'
        elif len(prim) == 1 and lg is not None:
            conf = 'medium'
        else:
            conf = 'low'
        # definition, first found: our curated or written definition; the easiest science-sense LWV gloss; a short
        # OpenStax glossary definition; the WordNet gloss of the science (or most common) sense
        dfn, dsrc = next(((d, s) for d, s in t.defs if s == 'curated'), ('', ''))
        wk = next((x for x in (t.term.lower(), low) if x in written), None)
        if not dfn and wk:
            dfn, dsrc = written[wk], 'written'
        if lwv_meanings and not dfn:
            sci = sorted((m for m in lwv_meanings if SCI_KW.search(m[1])), key=lambda m: m[0])
            pick = sci[0] if sci else min(lwv_meanings, key=lambda m: m[0])
            if len(lwv_meanings) == 1 or sci:
                dfn, dsrc = pick[1], 'lwv'
        if not dfn:
            for d, s in t.defs:
                d = d.split('; ')[0]                     # first clause of the glossary entry
                if s.startswith('openstax') and len(d.split()) <= 30:
                    dfn, dsrc = d, s
                    break
        if not dfn:
            wn = wordnet.lookup(t.term)
            if wn:
                dfn, dsrc = wn[0], 'wordnet'
        out.append(dict(term=t.term, grade_estimate=g, band=band_of(g),
                        lwv_grade='' if lg is None else lg,
                        kuperman_grade='' if kg is None else kg, kuperman_aoa=kaoa,
                        in_openstax='1' if 'openstax' in t.src else '',
                        curriculum_grade='' if cur is None else cur,
                        marzano_grade='' if mz is None else mz,
                        **{c: t.src.get(c, '') for c in cur_cols + mz_cols + tb_cols if c != 'marzano'},
                        awl_sublist=t.flags.get('awl_sublist', ''),
                        swl_sublist=t.flags.get('swl_sublist', ''),
                        lwv_science_sense=t.flags.get('lwv_science_sense', ''),
                        explanation_word=t.flags.get('explanation_word', ''),
                        curated_grade=curated.get(t.term.lower(), ''),
                        n_primary=len(prim), method=method, confidence=conf,
                        definition=dfn, definition_source=dsrc))
    out.sort(key=lambda r: (r['grade_estimate'], r['term'].lower()))
    cols = (['term', 'grade_estimate', 'band', 'lwv_grade', 'kuperman_aoa', 'kuperman_grade',
             'curriculum_grade', 'marzano_grade'] + [c for c in cur_cols] +
            [c for c in tb_cols] + ['curated_grade', 'awl_sublist', 'swl_sublist', 'lwv_science_sense',
                                    'explanation_word',
                                    'n_primary', 'method', 'confidence', 'definition',
                                    'definition_source'])
    # The full table, with every source's grade, stays local (cache/ is git-ignored): several sources are
    # copyrighted lists whose per-term labels we don't redistribute. The published table keeps the openly
    # licensed norm grades (CC BY-NC-SA 4.0) and our own derived columns only.
    with open(os.path.join(CACHE, 'science_vocab_by_grade_full.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols, lineterminator='\n', extrasaction='ignore')
        w.writeheader()
        w.writerows(out)
    for r in out:
        r['n_sources'] = r['n_primary']
        if r['definition_source'] not in ('lwv', 'openstax', 'curated', 'written', 'wordnet'):
            r['definition'] = r['definition_source'] = ''
    public = ['term', 'grade_estimate', 'band', 'confidence', 'method', 'n_sources', 'lwv_grade', 'kuperman_aoa',
              'kuperman_grade', 'curriculum_grade', 'curated_grade', 'in_openstax', 'lwv_science_sense',
              'explanation_word', 'definition', 'definition_source']
    path = os.path.join(VOCAB, 'science_vocab_by_grade.csv')
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, public, lineterminator='\n', extrasaction='ignore')
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    print('wrote', path, len(out))
    print(' bands', Counter(r['band'] for r in out))
    print(' confidence', Counter(r['confidence'] for r in out))
    print(' method', Counter(r['method'] for r in out))
    print(' definitions', Counter(r['definition_source'] or 'none' for r in out))
    print(' excluded (data/excluded_terms.tsv):', len(dropped))
    unused = sorted(k for k, v in excl.items() if not v and k not in dropped)
    if unused:
        print('  exclusions that matched nothing:', '; '.join(unused))


def WORDS(s):
    return re.findall(r"[a-z]+(?:'[a-z]+)?", s)


if __name__ == '__main__':
    main()
