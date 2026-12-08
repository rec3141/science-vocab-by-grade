"""Shared helpers for the graded vocabulary build (stdlib only)."""
import csv
import os
import re
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
VOCAB = os.path.dirname(HERE)
CACHE = os.path.join(VOCAB, 'cache')
DATA = os.path.join(VOCAB, 'data')

BANDS = [('basic', 0, 4), ('intermediate', 5, 8), ('advanced', 9, 12), ('beyond', 13, 13)]


def band_of(g):
    if g is None:
        return ''
    for name, lo, hi in BANDS:
        if lo <= g <= hi:
            return name
    return 'beyond'


# Kuperman et al. (2012) adult AoA ratings (years) -> test-based grade scale.
# Anchors from the mean Living Word Vocabulary grade of words in each 1-year
# AoA bin (r = 0.78, n = 26.8k words with both values); below age 6.5 the LWV
# has no data (its floor is grade 2), so we fall back to age - 5.5.
KUP_ANCHORS = [(5.5, 0.0), (6.5, 1.0), (7.5, 3.0), (8.5, 5.0), (9.5, 6.8),
               (10.5, 8.1), (11.5, 9.5), (12.5, 10.6), (13.5, 11.7),
               (14.5, 12.2), (15.5, 12.7), (16.5, 13.0)]


def kuperman_to_grade(aoa):
    if aoa is None:
        return None
    pts = KUP_ANCHORS
    if aoa <= pts[0][0]:
        return 0
    if aoa >= pts[-1][0]:
        return 13
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= aoa <= x1:
            return int(round(y0 + (y1 - y0) * (aoa - x0) / (x1 - x0)))
    return 13


def median_floor(vals):
    """Median; with an even count, the mean of the two middle values rounded down."""
    vals = sorted(vals)
    if not vals:
        return None
    n = len(vals)
    if n % 2:
        return vals[n // 2]
    return int((vals[n // 2 - 1] + vals[n // 2]) // 2)


def parse_grade_cell(cell):
    """'11u, 12c' -> [11, 12]; 'k,1' -> [0, 1]; '[6]' -> [6] (implied);
    '6-8' -> [6, 7, 8]."""
    out = []
    cell = cell.lower().replace('kindergarten', 'k')
    for m in re.finditer(r'(\bk\b|\d+)(?:\s*[-–]\s*(\d+))?', cell):
        a = 0 if m.group(1) == 'k' else int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        out.extend(range(a, b + 1))
    return [g for g in out if 0 <= g <= 13]


KEEP_CASE = {'DNA', 'RNA', 'pH', 'ATP', 'SI', 'UV', 'GTDB', 'CO2', 'Archaea', 'Bacteria',
             'Eukarya', 'Elder'}


def clean_term(t):
    t = t.replace('’', "'").strip()
    t = re.sub(r'\[[^\]]*\]', '', t)          # [+], [energy] editorial marks
    t = re.sub(r'\([^)]*\)', '', t)           # (behavioural / structural)
    t = t.split(' / ')[0].split('/')[0] if ' / ' in t else t
    t = re.sub(r'\s+', ' ', t).strip(' ,;:.*')
    if t not in KEEP_CASE and not re.search(r'[A-Z]{2}', t):
        t = t.lower()
    return t


def read_tsv(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


WORD_RE = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")


_UK_US = [(r'our(s?|ed|ing|ite|ites|able|ful|less)$', r'or\1'), (r'([^aeiou])our$', r'\1or'),
          (r'is(e|es|ed|ing|er|ers|ation|ations|able)$', r'iz\1'), (r'ys(e|es|ed|ing)$', r'yz\1'),
          (r'([bt])re(s?)$', r'\1er\2'), (r'([aeiou])ll(ed|ing|er|ers)$', r'\1l\2'),
          (r'ogue$', 'og'), (r'^(h?)ae', r'\1e'), (r'oe', 'e'), (r'yogourt', 'yogurt')]


def us_variants(word):
    """Canadian/British spelling -> candidate US spellings (the norms are US)."""
    out = []
    for pat, rep in _UK_US:
        v = re.sub(pat, rep, word)
        if v != word and v not in out:
            out.append(v)
    return out
