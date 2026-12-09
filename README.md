# Science vocabulary by grade

A list of 7,725 science words, plus the everyday words used to explain them. Each word has the school grade at which
a typical student knows it or is taught it, and a band:
**basic** (K–4), **intermediate** (5–8), **advanced** (9–12) or **beyond** (post-secondary).
**Explore, filter and download it at https://cryomics.org/science-vocab/** (by level, grade, confidence and more; export CSV, TSV, JSON or a word list).

It was built for [Manitoba Micro](https://github.com/rec3141/manitoba-micro), a K–12 microscope game.
There it tells the writers, and the chat model that voices the microbes, which words fit each level, and it flags
words that are too hard. It works for any K–12 science writing.

| file | what it is |
|---|---|
| `science_vocab_by_grade.csv` | **the list**: term, grade estimate (K = 0 … 12, 13 = post-secondary), band, confidence, how it was graded, the evidence it rests on, and a short definition with its source |
| `general_word_grades.tsv` | a grade for any of 58,348 English word forms, from the two open norm datasets; use it as a fallback for everyday words |
| `data/mb_curriculum_terms.tsv` | 316 terms with the grade at which Manitoba's science curriculum introduces them |
| `data/curated_terms.tsv` | 100 microbiology and genome words that no graded source covers, with our grade judgement and a kid-friendly definition |
| `data/explanation_words.txt` | general words used when explaining (process, produce, energy, …) and basic chemistry and lake words |
| `data/written_definitions.tsv` | about 3,250 short definitions we wrote: for terms no open source defines, and to replace source glosses that had the wrong sense or were wrong |
| `data/excluded_terms.tsv` | 489 terms left out of the list (list headings, word strings such as *animal feature*, fragments, names) and 63 typos and slash or inverted forms folded into their natural term, each with its reason |
| `scripts/` | stdlib Python 3 build scripts; `vocab_lookup.py` flags words that are too hard for a band |
| `web/index.html` | the explorer page (static, no dependencies); `scripts/deploy_explorer.sh` publishes it with the current list |

```sh
python3 -I scripts/vocab_lookup.py intermediate "My rhodopsin pumps protons."
# rhodopsin  13  beyond
# protons     9  advanced
```

## What is published, and the licence

The grades combine openly licensed testing and rating norms with several copyrighted expert lists: curriculum
sheets, Marzano's academic vocabulary, state glossaries, and the Academic and Science Word Lists. The CSV carries
only our **derived** grade estimate and band for each term, plus the open norm values (`lwv_grade`, `kuperman_aoa`,
`kuperman_grade`), the median curriculum grade, our curated grade and whether an OpenStax textbook uses the term (`in_openstax`). It doesn't carry the per-source grades or list memberships from the copyrighted
lists. Those sources are cited below and re-downloaded by `scripts/fetch_sources.py` into `cache/`, which is
git-ignored. A full local table with every source's column is written to `cache/science_vocab_by_grade_full.csv`.

The data adapt CC BY-NC-SA 4.0 material: the Brysbaert & Biemiller test-based norms, Kuperman et al.'s
age-of-acquisition ratings, and the OpenStax glossary definitions. So the data files here are released under
**CC BY-NC-SA 4.0**. Definitions marked `wordnet` are glosses from Princeton WordNet 3.1 (© 2011 Princeton
University), whose permissive licence asks only that its notice travel with copies; `LICENSE` carries it.
The code in `scripts/` is MIT-licensed. See `LICENSE`.

**Cite:** Brysbaert, M. & Biemiller, A. (2017) *Behav Res Methods* 49:1520–1523; Kuperman, V., Stadthagen-Gonzalez, H.
& Brysbaert, M. (2012) *Behav Res Methods* 44:978–990; Montgomerie, A. (2016) "Do kids know that word?" (science
vocabulary by grade sheet); Princeton University (2010) "About WordNet", https://wordnet.princeton.edu; plus the
sources in the table below.

## Bands and grades

`grade_estimate` runs from 0 (kindergarten) to 12, and 13 means post-secondary.
`band` is **basic** for 0–4, **intermediate** for 5–8, **advanced** for 9–12 and **beyond** for 13.

Size of the merged list:

| band | terms | high confidence | medium | low |
|---|---:|---:|---:|---:|
| basic (K–4) | 1,501 | 213 | 1,070 | 218 |
| intermediate (5–8) | 1,490 | 108 | 915 | 467 |
| advanced (9–12) | 1,742 | 76 | 1,057 | 609 |
| beyond (13) | 2,992 | 12 | 86 | 2,894 |
| **total** | **7,725** | 409 | 3,128 | 4,188 |

Every term has a definition: 3,256 written by us, 2,824 from the Living Word Vocabulary
glosses, 870 from WordNet, 675 from OpenStax and 100 curated.

Most "beyond" rows are college-textbook terms (OpenStax) that no K–12 source
mentions. They are in the list so the flagger can recognise them as too hard.

## Sources

We checked these sources. "Used" means the source feeds the merged list. In the
licence column, **labels only** means we publish only our derived grade label
for each term, with a citation, and never the list or its text.

| source | covers | size | grade granularity | derivation | licence / reuse | used |
|---|---|---|---|---|---|---|
| **"science vocabulary by grade"** Google Sheet, A. Montgomerie, ["Do kids know that word?"](https://sci-why.blogspot.com/2016/07/do-kids-know-that-word.html) (2016); [sheet](https://docs.google.com/spreadsheets/d/1nNQPnyeW-lMO6KMyxHaJOeU1JKT1zxmSsqX3WE9pY40) | K–12 science terms from Canadian curricula: Ontario elementary and high school, BC, MB, SK and NL elementary | 1,109 terms (tab 1); tab 2 is a 62-row scratch copy | grade where each term first appears in each province's expectations. High-school cells look like `11u, 12c` (course stream). `[6]` marks an implied ("collateral") term | expert reading of ministry curriculum documents | no licence stated, so all rights reserved: **labels only** | yes: one column per province |
| **Test-based AoA**, Brysbaert & Biemiller (2017), *Behav Res Methods* 49:1520, [OSF kz2px](https://osf.io/kz2px/), built on Dale & O'Rourke's *Living Word Vocabulary* (1981) | general English, including many science meanings | 44k word meanings, 31k words | grades 2, 4, 6, 8, 10, 12; 13 = college freshman; 14 = college senior (we use 13). The LWV tested from Grade 4, and the value 2 marks meanings known by Grade 2 | **testing**: 3-choice vocabulary tests in schools. A meaning gets the grade at which 67–80% of pupils answered correctly | OSF materials are **CC BY-NC-SA 4.0**: may be redistributed and adapted non-commercially, with credit, under the same licence | yes: `lwv_grade` (the easiest meaning) and the `lwv` definitions |
| **AoA ratings**, Kuperman, Stadthagen-Gonzalez & Brysbaert (2012), *Behav Res Methods* 44:978; file `AoA_51715_words.xlsx` on the same OSF project | general English | 30k rated lemmas (51,715 rows with inflections, lemma links and % of raters who knew the word) | continuous age in years | **rating**: adults estimated the age at which they learned each word | same OSF project, CC BY-NC-SA 4.0 | yes: `kuperman_grade`, calibrated to the test-based grade scale (see below) |
| Word prevalence, Brysbaert et al. (2019), *Behav Res Methods* 51:467 | 62k words | n/a | % of adults who know the word (adults only, no grade) | testing (online yes/no) | open on OSF | no. We use Kuperman's "% known" to mark rare words as 13 |
| **Academic Word List**, Coxhead (2000), *TESOL Quarterly* 34:213; [Victoria Univ. of Wellington](https://www.wgtn.ac.nz/lals/resources/academicwordlist) | general academic words | 570 word families in 10 sublists | none | **corpus** (3.5M words of university text) | © Coxhead, free for teaching and research: **labels only** (we publish the sublist number) | yes: `awl_sublist` (membership only) |
| **Science Word List**, Coxhead & Hirsh (2007), *Revue française de linguistique appliquée* 12:65; [EAPFoundation copy](https://eapfoundation.com/vocab/academic/other/swl) | science words outside the GSL and AWL | 318 families | none (university EAP) | **corpus** (1.7M words, 14 sciences) | belongs to the authors; the copy allows non-commercial educational reuse with acknowledgement: **labels only** | yes: `swl_sublist` (membership only) |
| **Marzano** academic vocabulary, from *Building Background Knowledge for Academic Achievement* (2004); Marzano Research "Sample Vocabulary Terms" handout (2009), [PDF](https://docs.steinhardt.nyu.edu/pdfs/metrocenter/atn293/pdf/MarzanoVocabListHandouts1-27-2010.pdf) | science terms (also other subjects) | 802 science terms | bands K–2, 3–5, 6–8, 9–12 | **expert** analysis of US standards documents | © Marzano Research 2009: **labels only** | yes: `marzano_grade` (band midpoint) |
| Marzano, Rogers & Simms, *Vocabulary for the New Science Standards* (2015) | NGSS-aligned | n/a | bands | expert | commercial book, no free copy | no |
| "Science Aligned Vocabulary Grades K–8", school-district list (2010), [PDF](https://s3.amazonaws.com/scschoolfiles/1931/science_aligned_vocabulary_grades_k-8.pdf) | K–8 science | 554 terms | K–5 single grades; 6–8 as one band | expert/teacher list keyed to state objectives (looks like Texas TAKS, not verified) | unknown author: **labels only** | yes: `district_k8` |
| Wyoming Science Glossary, grades 4 and 8 (2015 assessment), [PDF](https://edu.wyoming.gov/downloads/assessments/2015/science-glossary-grade-8.pdf) | terms used on state science tests | 91 + 65 | Grade 4, Grade 8 | state assessment glossary | no open licence: **labels only** | yes: `wyoming` |
| **Manitoba curriculum** (renewed K–10 framework 2025; legacy clusters; Senior Years courses), via `docs/curriculum-mb.md` | MB science outcomes | 316 terms we extracted | grade of first appearance | expert (our reading of official outcomes) | facts from Crown documents; our list is our own | yes: `manitoba` (merged with the sheet's MB column) |
| OpenStax *Concepts of Biology* glossary, [osbooks-biology-bundle](https://github.com/openstax/osbooks-biology-bundle) | intro college biology | 952 terms with definitions | none (we use 13) | textbook authors | openstax.org says CC BY 4.0; the repository's collection file says CC BY-NC-SA 4.0. We follow the stricter one | fallback grade and short definitions |
| **Princeton WordNet 3.1**, [wordnet.princeton.edu](https://wordnet.princeton.edu/) | general English dictionary database | 117k synsets with glosses | none | lexicographers | WordNet licence: use, copy, modify and distribute for any purpose, keeping the copyright notice | definitions only (`wordnet`), for terms no other open source defines |
| OpenStax *Microbiology*, [osbooks-microbiology](https://github.com/openstax/osbooks-microbiology) | college microbiology | 4,038 bolded terms (no glossary in the source) | none (we use 13) | textbook authors | as above | fallback grade only |
| CK-12 middle-school life and earth science | Grades 6–8 | n/a | 6–8 | textbook | CC BY-NC-SA 3.0 | no: no downloadable glossary found |
| Texas TEKS, North Carolina, Utah SEEd, NGSS | US standards | n/a | per grade | state | varies | no: none publishes a standalone per-grade K–8 vocabulary list. Third-party TEKS lists (e.g. vocabulary.com) are not reusable |
| BC curriculum; Ontario Science & Technology 2022 glossary | Canadian standards | n/a | per grade | ministry | BC: gov.bc.ca copyright (no reproduction without permission); Ontario: not verified | no (both are already covered through the sheet's BC and Ontario columns) |
| Ontario High School Science Word List (Western Univ. thesis, 2021), [PDF](https://core.ac.uk/download/475152392.pdf) | technical lemmas in Ontario HS science texts | 803 | none | corpus | thesis, likely all rights reserved | no |

**Best sources.** The two norm datasets are the backbone. They are the only
sources based on testing or rating, they cover about 4,000 of our terms, and
their licence allows redistribution. Montgomerie's sheet (Canadian, per province)
and the Manitoba curriculum best show *when terms are taught*. Marzano adds
US expert bands.

**From the education literature**

- Yager (1983, *J Res Sci Teach* 20:577) analysed 25 K–12 science textbooks. The
  new terms at each level often exceed what learning a foreign language would
  require, and approach a student's whole expected vocabulary growth for that grade.
- Groves (2016, *School Sci & Math* 116:320) compared post-2010 middle and
  secondary textbooks with studies back to 1983. The vocabulary load is still
  heavy and some books exceed recommended foreign-language loads. Many terms have
  no everyday English equivalent, which makes them hard for English learners.
- Expert lists (Marzano, curricula) say when a term is *taught*. Test norms say
  when it is *known*. These differ: for example, the sources teach *photosynthesis*
  anywhere from Grade 3 to Grade 7, but about two thirds of students know it only in Grade 8.
- In our data, Kuperman's adult ratings and the test-based grades correlate at
  r = 0.78 (26.8k words that have both).

## How the merged list is built

1. **Terms.** The list takes every term from the sheet, the Manitoba list,
   Marzano, the district and Wyoming lists, the two OpenStax books, the AWL and
   SWL headwords, our explanation and curated words, and about 2,300 words whose
   test-based meaning is a science or nature sense (meanings mentioning plants,
   animals, cells, water, rock and so on). Names are skipped (capitalised
   glossary entries such as *Margulis*). Terms are joined case-insensitively, and
   regular plurals are folded with the Kuperman lemma column, so *nutrients*
   becomes *nutrient* but *algae* stays *algae*. A plural after *of*, *and* and
   similar words is kept (*laws of motion*), and a plural is merged into its
   singular when both are listed (*balanced forces* → *balanced force*).
   Terms in `data/excluded_terms.tsv` are left out: curriculum headings and outcome
   labels (*properties of light*, *days of the week*), phrases that only string
   generic words together (*animal feature*, *star brightness*, *earth's material*),
   fragments and typos (*sound d*, *most likely*), people and brands (*marie curie*,
   *pyrex*), abbreviated species names (*e. coli*), and a few words that came in
   only because a test meaning mentioned a keyword (*congress*, "lawmaking body").
   Slash pairs, inverted index forms and typos are folded into the natural term
   (*lever, first-class* → *first-class lever*, *rain guage* → *rain gauge*).
2. **Up to four primary grade values per term:**
   - `lwv_grade`: the test-based grade of the word's easiest meaning (14 → 13).
   - `kuperman_grade`: the adult AoA rating mapped onto the test-based grade
     scale. We fitted it on the 26.8k words that have both, using the anchors
     AoA 7.5 → 3, 8.5 → 5, 9.5 → 6.8, 10.5 → 8.1, 11.5 → 9.5, 12.5 → 10.6,
     13.5 → 11.7, 14.5 → 12.2, ≥ 16.5 → 13, with linear steps between them.
     Below 6.5 years the test data stop (they start at Grade 2), so there we use
     age − 5.5. Words that fewer than 80% of adult raters knew are set to 13.
   - `curriculum_grade`: the median, across curriculum sources (Ontario, BC,
     Manitoba, Saskatchewan, Newfoundland and Labrador, the district list,
     Wyoming), of the earliest grade each source lists the term at. A grade band
     counts as its midpoint.
   - `marzano_grade`: the Marzano band's midpoint (K–2 → 1, 3–5 → 4, 6–8 → 7, 9–12 → 10).
3. **Rule: `grade_estimate` = median of the available primary values.** With an
   even number of values it is the mean of the two middle ones, rounded down.
   This weights testing and taught-grade evidence equally, gives each kind of
   evidence one vote, and lets no single list dominate.
4. **Fallbacks, when there is no primary value:** our curated grade
   (`method = curated`); else the textbook level: OpenStax = 13 (`method = textbook`);
   else, for multi-word terms, the hardest component word (`method = components`).
5. **`confidence`:**
   - **high**: at least 3 primary values, including one from testing, that agree within 3 grades.
   - **medium**: 2 or more values within 4 grades, or a test-based value alone.
   - **low**: everything else (wide disagreement, one rating or curriculum
     value only, or a fallback).
6. **Definitions.** Every term has one, from the first of these that has it
   (`definition_source` says which):
   - `curated`: our definitions in `data/curated_terms.tsv`;
   - `written`: our own short, plain definitions in `data/written_definitions.tsv`,
     pitched at or below the term's grade. They cover terms no open source defines,
     and replace source glosses that had the wrong sense (*corn*: "growth on toe"),
     were wrong (*pluto*: "a large asteroid") or were too quaint to use;
   - `lwv`: the test-based file's short meaning glosses, preferring a science sense
     (CC BY-NC-SA). The original LWV items are © World Book 1981; they reach us
     through the CC BY-NC-SA release on OSF;
   - `openstax`: the first clause of an OpenStax *Concepts of Biology* glossary entry, if 30 words or fewer;
   - `wordnet`: the Princeton WordNet 3.1 gloss (first clause, examples removed).
     `scripts/wordnet.py` reads the term as a noun when WordNet has a noun for it,
     and takes the first of its six most common senses with a science topic
     (biology, chemistry, medicine, …), else one from a natural-world category
     (animal, plant, substance, phenomenon, …), else the most common sense.

   We read every `lwv`, `openstax` and `wordnet` definition once and rewrote the
   ones that were wrong. Each still gives one sense only and some are adult-level:
   check them before showing them to students.

Published columns besides the grade: `lwv_grade` (test-based grade), `kuperman_aoa` (rated age of acquisition,
years) and `kuperman_grade` (its grade), `curriculum_grade`, `curated_grade`, `in_openstax`, `n_sources` (how many
primary values the grade rests on, Marzano included), `lwv_science_sense`, `explanation_word`, `method`,
`confidence`, `definition`, `definition_source`. The local full table adds one column per source with its raw grade,
`awl_sublist` and `swl_sublist`.

**Licence of the outputs.** `science_vocab_by_grade.csv` and
`general_word_grades.tsv` adapt the CC BY-NC-SA 4.0 norm data, so they are
released under **CC BY-NC-SA 4.0** (non-commercial use, credit the sources
above, share alike). The columns from all-rights-reserved lists (the sheet,
Marzano, the district and Wyoming lists, AWL, SWL) are derived grade labels with
citations, not copies of those lists. Definitions from WordNet keep the WordNet
copyright notice, which `LICENSE` reproduces.

## Using it

- **Flag a text:** `python3 -I scripts/vocab_lookup.py intermediate "My rhodopsin pumps protons."`
  prints each word above the band's ceiling with its grade.
- **In code:** `from vocab_lookup import Lookup; Lookup().grade("decomposers")` returns `(grade, source)`.
- **Allow-lists for prompts:** use rows where `band` equals the target band, or
  `grade_estimate` is at most the target grade, and `confidence` is not `low`.

## Regenerating

```sh
cd scripts
python3 -I fetch_sources.py      # downloads into ../cache (about 33 MB with WordNet; needs pdftotext)
python3 -I norms.py              # ../general_word_grades.tsv
python3 -I build_list.py         # ../science_vocab_by_grade.csv
```

The pipeline is stdlib Python 3 only (`xlsx_reader.py` reads the norm
spreadsheets). The one external tool is `pdftotext` (poppler) for the PDF
sources. `fetch_sources.py` skips files already in `cache/`. Pass `--force` to
download again, or `--only marzano,swl` to fetch only some sources.
Six hand fixes (five Wyoming terms that wrap across lines and one typo in the
district list) are applied after parsing; they are listed in `FIXES` in `fetch_sources.py`.

## Known gaps and caveats

- **Sense ambiguity.** The test-based grade is that of the word's *easiest*
  meaning. *Cell* gets Grade 4, but the "jail room" meaning tested just as
  early as "unit of living matter". *Carbon dioxide* gets 10 because its test
  item was "the dry-ice gas". Watch for words whose science sense is harder
  than their everyday sense (culture, host, bloom, base, cycle).
- **Known vs taught.** The curriculum and Marzano columns give the grade a term
  is *introduced*, which is earlier than the grade most students *know* it. The
  median mixes the two on purpose. For Basic text, read a curriculum-only grade
  as optimistic.
- **Some norms disagree sharply with curricula.** *Algae* is 13 in both norm
  sets, yet Manitoba uses it by Grade 10 and our text uses it at every level.
  *Hypothesis* is taught from Grade 1–3 but known at about Grade 10–12 (low
  confidence). The writing rules ask for a definition at first use.
- **Old and US-centred norms.** The LWV tests date from the 1950s–70s (US
  pupils), and Kuperman's raters are US adults. Canadian spellings are folded to
  US spellings when looking words up (colour → color, -ise → -ize, -tre → -ter).
- **K–1 resolution.** The test data start at Grade 2, so K versus Grade 1
  differences come only from the adult ratings.
- **Coverage.** Few multi-word terms are in the norms, so they rely on curricula
  or their component words. About 2,800 OpenStax-only terms default to 13 with
  low confidence; a few of these are everyday words. Enzyme, molecule and gene
  names (*xylanase*, *rhamnose*, *nosZ*) are mostly not in any list; `vocab_lookup.py` reports them as ungraded.
- **Sources we could not use.** We found no machine-readable per-grade lists
  for Texas TEKS, NGSS, North Carolina, Utah, BC or Ontario. CK-12 has no
  downloadable glossary. The district list's author and state are unverified.
- **Flagging counts words, not ideas.** A hard word that is defined in the same
  sentence still counts as too hard.
