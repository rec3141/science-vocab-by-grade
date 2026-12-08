"""Wyoming science glossaries (grade 4, 8) -> terms.tsv.
Usage: wyoming.py <g4.txt> 4 <g8.txt> 8 <out terms.tsv>   (pdftotext -layout output)
fetch_sources.py then applies five hand fixes for terms wrapped across lines (FIXES).
"""
import re,sys
out=[]
for path,g in zip(sys.argv[1:-1:2],sys.argv[2:-1:2]):
    L=open(path,encoding='utf-8').read().split('\n')
    blocks=[];cur=[]
    for l in L:
        if 'Science Glossary' in l or 'Glossary is assumed' in l or re.fullmatch(r'\s*\d+\s*',l) or '\f' in l and not l.strip('\f').strip():
            l=''
        l=l.replace('\f','')
        if not l.strip():
            if cur: blocks.append(cur);cur=[]
            continue
        cur.append(l)
    if cur: blocks.append(cur)
    for b in blocks:
        terms=[]
        for i,l in enumerate(b):
            m=re.match(r'^(\S.*?)(\s{2,}|$)',l)
            if m and not l[:1].isspace():
                t=m.group(1).strip()
                if len(t.split())>4: t=' '.join(t.split()[:2])
                if i==1 and terms: terms[-1][0]+=' '+t
                else: terms.append([t])
            # col0 empty: continuation
        # merge wrapped terms: if a block has 2 col0 lines and the first ends with 'of'/'and' or second line col0 is single word following term without def-ending period
        merged=[]
        for t in terms:
            if merged and (re.search(r'\b(of|and|the|to|in)$',merged[-1]) or (len(b)>0 and len(terms)==2 and not re.search(r'[.;]\s*$',b[0]) and len(t[0].split())==1 and len(merged[-1].split())==1 and False)):
                merged[-1]+=' '+t[0]
            else: merged.append(t[0])
        for t in merged: out.append((t,int(g)))
seen=set()
with open(sys.argv[-1],'w') as f:
    f.write('term\tgrade\n')
    for t,g in out:
        if (t.lower(),g) in seen: continue
        seen.add((t.lower(),g)); f.write(f'{t}\t{g}\n')
