"""Word-knowledge norms: test-based grades (Brysbaert & Biemiller 2017, from
Dale & O'Rourke's Living Word Vocabulary) and adult AoA ratings (Kuperman et al.
2012, via the AoA_51715_words file). Writes ../general_word_grades.tsv, the
fallback lookup used to grade any English word (not only science terms).

Run: python3 -I norms.py   (after fetch_sources.py)
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xlsx_reader  # noqa: E402
from common import CACHE, VOCAB, kuperman_to_grade, median_floor  # noqa: E402

LWV_XLSX = os.path.join(CACHE, 'brysbaert_biemiller', 'test_based_AoA_master.xlsx')
KUP_XLSX = os.path.join(CACHE, 'kuperman', 'AoA_51715_words.xlsx')


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def load_lwv():
    """word -> list of (grade, meaning). Grades: 2,4,6,8,10,12 = school grade at
    which about two thirds of tested pupils knew that meaning; 13 = college
    freshman; 14 = college senior (LWV level 16)."""
    out = {}
    rows = xlsx_reader.rows(LWV_XLSX)
    next(rows)
    for r in rows:
        if len(r) < 3 or not r[2].strip().isdigit():
            continue
        w = r[0].strip().lower()
        out.setdefault(w, []).append((int(r[2]), r[1].strip()))
    return out


def load_kuperman():
    """word -> dict(lemma, aoa, aoa_lem, known, known_lem, freq)."""
    out = {}
    rows = xlsx_reader.rows(KUP_XLSX)
    head = next(rows)
    ix = {h: i for i, h in enumerate(head)}
    for r in rows:
        r = r + [''] * (len(head) - len(r))
        w = r[ix['Word']].strip().lower()
        if not w:
            continue
        out[w] = dict(lemma=r[ix['Lemma_highest_PoS']].strip().lower() or w,
                      aoa=_f(r[ix['AoA_Kup']]), aoa_lem=_f(r[ix['AoA_Kup_lem']]),
                      known=_f(r[ix['Perc_known']]), known_lem=_f(r[ix['Perc_known_lem']]),
                      freq=_f(r[ix['Freq_pm']]))
    return out


def lwv_grade(meanings):
    g = min(m[0] for m in meanings)
    return min(g, 13)


def word_grade(lwv_g, kup_g):
    vals = [v for v in (lwv_g, kup_g) if v is not None]
    return median_floor(vals)


def build(lwv=None, kup=None):
    lwv = lwv if lwv is not None else load_lwv()
    kup = kup if kup is not None else load_kuperman()
    table = {}
    for w in set(lwv) | set(kup):
        if ' ' in w:
            continue
        k = kup.get(w, {})
        lemma = k.get('lemma', w)
        meanings = lwv.get(w) or lwv.get(lemma)
        lg = lwv_grade(meanings) if meanings else None
        aoa = k.get('aoa') if k.get('aoa') is not None else k.get('aoa_lem')
        kg = kuperman_to_grade(aoa)
        known = k.get('known') if k.get('known') is not None else k.get('known_lem')
        if known is not None and known < 0.8 and kg is not None:
            kg = 13          # under 80% of adult raters knew the word at all
        g = word_grade(lg, kg)
        if g is None:
            continue
        table[w] = dict(word=w, lemma=lemma, grade=g, lwv_grade='' if lg is None else lg,
                        kuperman_aoa='' if aoa is None else round(aoa, 2),
                        kuperman_grade='' if kg is None else kg,
                        adult_known='' if known is None else round(known, 2))
    return table


def main():
    table = build()
    path = os.path.join(VOCAB, 'general_word_grades.tsv')
    cols = ['word', 'lemma', 'grade', 'lwv_grade', 'kuperman_aoa', 'kuperman_grade', 'adult_known']
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols, delimiter='\t', lineterminator='\n')
        w.writeheader()
        for k in sorted(table):
            w.writerow(table[k])
    print('wrote', path, len(table))


if __name__ == '__main__':
    main()
