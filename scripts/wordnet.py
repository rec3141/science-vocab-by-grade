"""Short definitions from Princeton WordNet 3.1 (cache/wordnet/dict, fetched by fetch_sources.py).

WordNet 3.1 Copyright 2011 by Princeton University. All rights reserved. Used under the WordNet licence, which
allows use, copying and distribution with the copyright notice; see ../LICENSE and https://wordnet.princeton.edu/license-and-commercial-use

lookup(term) returns (gloss, pos) or None. Sense choice, for a science word list:
  * nouns first (a term is read as a noun when WordNet has a noun for it, unless its verb or adjective senses are
    clearly more common in the tagged corpus);
  * within the chosen part of speech, among the six most common senses, the first with a WordNet science topic
    domain (biology, chemistry, medicine, ...), else the first from a natural-world lexicographer file (noun.animal,
    noun.plant, noun.substance, noun.phenomenon, ...), else the most common sense.
The gloss is cut to its first clause, before WordNet's example sentences, and a leading "(biology)"-style tag is dropped.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CACHE  # noqa: E402

DICT = os.path.join(CACHE, 'wordnet', 'dict')
POS = {'n': 'noun', 'v': 'verb', 'a': 'adj', 'r': 'adv'}
# lexicographer files (fixed numbering in every WordNet 3.x release)
LEXNAMES = ('adj.all adj.pert adv.all noun.Tops noun.act noun.animal noun.artifact noun.attribute noun.body '
            'noun.cognition noun.communication noun.event noun.feeling noun.food noun.group noun.location '
            'noun.motive noun.object noun.person noun.phenomenon noun.plant noun.possession noun.process '
            'noun.quantity noun.relation noun.shape noun.state noun.substance noun.time verb.body verb.change '
            'verb.cognition verb.communication verb.competition verb.consumption verb.contact verb.creation '
            'verb.emotion verb.motion verb.perception verb.possession verb.social verb.stative verb.weather '
            'adj.ppl').split()
SCI_LEX = {'noun.Tops', 'noun.animal', 'noun.plant', 'noun.body', 'noun.substance', 'noun.phenomenon', 'noun.process',
           'noun.object', 'noun.quantity', 'verb.body', 'verb.weather'}
SCI_DOMAIN = re.compile(r'^(biology|chemistry|physics|medicine|geology|astronomy|ecology|genetics|'
                        r'genetic_science|anatomy|physiology|botany|zoology|meteorology|microbiology|'
                        r'biochemistry|immunology|pathology|bacteriology|virology|cytology|embryology|'
                        r'mineralogy|oceanography|optics|acoustics|electronics|electricity|mechanics|'
                        r'thermodynamics|nuclear_physics|atomic_physics|astrophysics|cosmology|'
                        r'paleontology|palaeontology|entomology|ornithology|ichthyology|mycology|'
                        r'biochemistry|organic_chemistry|science|natural_science|earth_science|'
                        r'geography|hydrology|seismology|volcanology|histology|neurology|neuroscience|'
                        r'psychiatry|surgery|pharmacology|epidemiology|endocrinology|hematology|'
                        r'haematology|dermatology|ophthalmology|cardiology|oncology|obstetrics|'
                        r'dentistry|veterinary_medicine|agriculture|horticulture|forestry|'
                        r'mathematics|statistics|geometry|crystallography|metallurgy|nutrition|'
                        r'dietetics|environmentalism|computer_science)$')

_idx, _syn, _exc, _sci_dom = {}, {}, {}, None


def _load():
    global _sci_dom
    if _sci_dom is not None:
        return
    for p in 'nvar':
        name = POS[p]
        with open(os.path.join(DICT, 'index.' + name), encoding='utf-8') as f:
            for line in f:
                if line.startswith(' '):
                    continue
                parts = line.split()
                n_syn, n_ptr = int(parts[2]), int(parts[3])
                rest = parts[4 + n_ptr:]
                tagged = int(rest[1])
                _idx[(parts[0], p)] = (rest[2:2 + n_syn], tagged)
        with open(os.path.join(DICT, 'data.' + name), encoding='utf-8') as f:
            for line in f:
                if line.startswith(' '):
                    continue
                head, _, gloss = line.partition(' | ')
                h = head.split()
                nw = int(h[3], 16)
                words = [h[4 + 2 * i] for i in range(nw)]
                k = 4 + 2 * nw
                np_ = int(h[k])
                ptrs = [(h[k + 1 + 4 * i], h[k + 2 + 4 * i]) for i in range(np_)]
                _syn[(h[0], p)] = dict(lex=LEXNAMES[int(h[1])], words=words,
                                       domains=[o for s, o in ptrs if s == ';c'], gloss=gloss.strip())
        exc = os.path.join(DICT, name + '.exc')
        if os.path.exists(exc):
            for line in open(exc, encoding='utf-8'):
                a = line.split()
                if len(a) >= 2:
                    _exc.setdefault((a[0], p), a[1])
    _sci_dom = {o for (o, p), s in _syn.items() if p == 'n' and any(SCI_DOMAIN.match(w.lower()) for w in s['words'])}


SUFFIXES = {'n': [('ses', 's'), ('xes', 'x'), ('zes', 'z'), ('ches', 'ch'), ('shes', 'sh'), ('ies', 'y'), ('s', '')],
            'v': [('ies', 'y'), ('es', 'e'), ('es', ''), ('ed', 'e'), ('ed', ''), ('ing', 'e'), ('ing', ''), ('s', '')],
            'a': [('er', ''), ('est', ''), ('er', 'e'), ('est', 'e')], 'r': []}


def _forms(w, p):
    yield w
    if (w, p) in _exc:
        yield _exc[(w, p)]
    for suf, rep in SUFFIXES[p]:
        if w.endswith(suf) and len(w) > len(suf) + 2:
            yield w[:-len(suf)] + rep


def _entry(term, p):
    w = term.lower().strip().replace(' ', '_')
    for f in _forms(w, p):
        if (f, p) in _idx:
            return _idx[(f, p)]
    return None


def _clean(gloss):
    g = re.split(r';\s+"|\s+"', gloss, maxsplit=1)[0]     # drop example sentences
    g = re.sub(r'^\((?:[a-z ]+)\)\s*', '', g)              # drop leading "(biology)" etc.
    g = g.split('; ')[0]                                   # first clause only: keep it short
    return g.strip(' ;')


def _sci_score(s):
    return 2 if any(d in _sci_dom for d in s['domains']) else 1 if s['lex'] in SCI_LEX else 0


def _has_sci(ent, p):
    return any(_sci_score(_syn[(o, p)]) for o in ent[0][:6] if (o, p) in _syn)


def lookup(term):
    _load()
    ents = {p: _entry(term, p) for p in 'nvar'}
    ents = {p: e for p, e in ents.items() if e}
    if not ents:
        return None
    # choose the part of speech: noun unless another POS has far more tagged uses
    order = ['n', 'v', 'a', 'r']
    pos = next(p for p in order if p in ents)
    if pos == 'n':
        n_tag = ents['n'][1]
        for p in ('v', 'a'):
            if p in ents and ents[p][1] >= 3 * max(1, n_tag) and ents[p][1] >= 4 and not _has_sci(ents['n'], 'n'):
                pos = p
                break
    offs, _tagged = ents[pos]
    syns = [_syn[(o, pos)] for o in offs if (o, pos) in _syn]
    best = max(range(min(6, len(syns))), key=lambda i: (_sci_score(syns[i]), -i))
    return _clean(syns[best]['gloss']), POS[pos]


if __name__ == '__main__':
    for t in sys.argv[1:]:
        print(t, '->', lookup(t))
