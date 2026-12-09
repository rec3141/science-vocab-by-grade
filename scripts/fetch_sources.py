"""Download every source into ../cache/ and parse it into cache/<source>/terms.tsv.

Run:  python3 -I fetch_sources.py [--force] [--only name,name]

Needs network access and, for the PDF sources, `pdftotext` (poppler-utils).
The cache is git-ignored: several sources are copyrighted and may not be
redistributed, so the repository only carries the derived grade labels in
science_vocab_by_grade.csv. Total cache size is about 17 MB.
"""
import os
import re
import subprocess
import sys
import tarfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import CACHE  # noqa: E402

PARSERS = os.path.join(HERE, 'parsers')
UA = {'User-Agent': 'Mozilla/5.0 (vocab-list builder)'}
GSHEET = '1nNQPnyeW-lMO6KMyxHaJOeU1JKT1zxmSsqX3WE9pY40'
OS_BIO = 'https://raw.githubusercontent.com/openstax/osbooks-biology-bundle/main/'
OS_MICRO = 'https://raw.githubusercontent.com/openstax/osbooks-microbiology/main/'

SOURCES = {
    'gsheet': [(f'https://docs.google.com/spreadsheets/d/{GSHEET}/export?format=csv', 'sheet0.csv'),
               (f'https://docs.google.com/spreadsheets/d/{GSHEET}/export?format=csv&gid=597975601', 'sheet1.csv')],
    'brysbaert_biemiller': [('https://osf.io/download/x7akt/', 'test_based_AoA_master.xlsx')],
    'kuperman': [('https://osf.io/download/6kauf/', 'AoA_51715_words.xlsx')],
    'awl': [('https://ohsu.edu/sites/default/files/2019-04/Coxhead%20AWL.pdf', 'ohsu_awl.pdf')],
    'swl': [('https://eapfoundation.com/vocab/academic/other/swl', 'swl.html')],
    'marzano': [('https://docs.steinhardt.nyu.edu/pdfs/metrocenter/atn293/pdf/MarzanoVocabListHandouts1-27-2010.pdf',
                 'MarzanoVocabListHandouts1-27-2010.pdf')],
    'district_k8_2010': [('https://s3.amazonaws.com/scschoolfiles/1931/science_aligned_vocabulary_grades_k-8.pdf',
                          'science_aligned_vocabulary_grades_k-8.pdf')],
    'wyoming_glossary': [(f'https://edu.wyoming.gov/downloads/assessments/2015/science-glossary-grade-{g}.pdf',
                          f'science-glossary-grade-{g}.pdf') for g in (4, 8)],
    'openstax_concepts_biology': [(OS_BIO + 'collections/concepts-biology.collection.xml',
                                   'concepts-biology.collection.xml')],
    'openstax_microbiology': [(OS_MICRO + 'collections/microbiology.collection.xml',
                               'microbiology.collection.xml')],
    # Princeton WordNet 3.1 database files (definitions for terms no other open source defines)
    'wordnet': [('https://wordnetcode.princeton.edu/wn3.1.dict.tar.gz', 'wn3.1.dict.tar.gz')],
}
WORDNET_FILES = [f'dict/{k}.{p}' for k in ('index', 'data') for p in ('noun', 'verb', 'adj', 'adv')] + \
                [f'dict/{p}.exc' for p in ('noun', 'verb', 'adj', 'adv')]


def get(url, path, force=False):
    if os.path.exists(path) and not force:
        return
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
            break
        except OSError as e:
            print('  retry', url, e)
            time.sleep(5)
    else:
        raise SystemExit('could not download ' + url)
    with open(path, 'wb') as f:
        f.write(data)
    print('  got', os.path.relpath(path, CACHE))


def pdftext(pdf):
    txt = pdf[:-4] + '.txt'
    subprocess.run(['pdftotext', '-layout', pdf, txt], check=True)
    return txt


def py(script, *args):
    subprocess.run([sys.executable, '-I', os.path.join(PARSERS, script), *args], check=True)


def openstax_modules(d, base, collection):
    mods = os.path.join(d, 'modules')
    os.makedirs(mods, exist_ok=True)
    for mid in re.findall(r'document="(m\d+)"', open(collection, encoding='utf-8').read()):
        get(f'{base}modules/{mid}/index.cnxml', os.path.join(mods, mid + '.cnxml'))
    return mods


# Hand fixes applied after parsing (PDF line wraps and a typo in the source).
FIXES = {
    'district_k8_2010': {'forecastt\t3\t3': 'forecast\t3\t3'},
    'wyoming_glossary': {'consumer decomposer\t4': 'consumer\t4\ndecomposer\t4',
                         'nonrenewable\t4': 'nonrenewable resource\t4',
                         'refraction renewable\t4': 'refraction\t4\nrenewable resource\t4',
                         'frequency gene\t8': 'frequency\t8\ngene\t8',
                         'pressure prism\t8': 'pressure\t8\nprism\t8'},
}


def apply_fixes(name, out):
    if name not in FIXES or not os.path.exists(out):
        return
    lines = open(out, encoding='utf-8').read().split('\n')
    lines = [FIXES[name].get(line, line) for line in lines]
    with open(out, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))


def parse(name, d):
    out = os.path.join(d, 'terms.tsv')
    j = lambda f: os.path.join(d, f)  # noqa: E731
    if name == 'awl':
        txt = pdftext(j('ohsu_awl.pdf'))
        pairs = dict(re.findall(r'([a-z][a-z\-]+)\s+(\d{1,2})\b', open(txt, encoding='utf-8').read()))
        pairs.pop('number', None)   # "followed by the number 1" in the header
        with open(j('awl_headwords.tsv'), 'w', encoding='utf-8') as f:
            f.write('headword\tsublist\n' + ''.join(f'{k}\t{v}\n' for k, v in sorted(pairs.items())))
        os.remove(txt)
    elif name == 'swl':
        py('swl.py', j('swl.html'), out)
    elif name == 'marzano':
        py('marzano.py', pdftext(j('MarzanoVocabListHandouts1-27-2010.pdf')), out)
    elif name == 'district_k8_2010':
        py('district_k8.py', pdftext(j('science_aligned_vocabulary_grades_k-8.pdf')), out)
    elif name == 'wyoming_glossary':
        py('wyoming.py', pdftext(j('science-glossary-grade-4.pdf')), '4',
           pdftext(j('science-glossary-grade-8.pdf')), '8', out)
    elif name == 'openstax_concepts_biology':
        col = j('concepts-biology.collection.xml')
        py('openstax_glossary.py', col, openstax_modules(d, OS_BIO, col), out)
    elif name == 'wordnet':
        with tarfile.open(j('wn3.1.dict.tar.gz')) as tf:
            names = set(tf.getnames())
            for m in WORDNET_FILES:
                if m in names:      # plain data files only; extracted by name, never by archive path
                    data = tf.extractfile(m).read()
                    os.makedirs(j('dict'), exist_ok=True)
                    with open(j(m), 'wb') as f:
                        f.write(data)
        return
    elif name == 'openstax_microbiology':
        col = j('microbiology.collection.xml')
        py('openstax_terms.py', col, openstax_modules(d, OS_MICRO, col), out)
    apply_fixes(name, out)


def main():
    force = '--force' in sys.argv
    only = None
    if '--only' in sys.argv:
        only = set(sys.argv[sys.argv.index('--only') + 1].split(','))
    for name, files in SOURCES.items():
        if only and name not in only:
            continue
        print(name)
        d = os.path.join(CACHE, name)
        os.makedirs(d, exist_ok=True)
        for url, fn in files:
            get(url, os.path.join(d, fn), force)
        parse(name, d)


if __name__ == '__main__':
    main()
