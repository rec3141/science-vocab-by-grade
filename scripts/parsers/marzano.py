"""Marzano Research "Sample Vocabulary Terms" PDF -> terms.tsv.
Usage: marzano.py <pdftotext -layout output.txt> <out terms.tsv>
"""
import re,sys
lines=open(sys.argv[1],encoding='utf-8').read().split('\n')
bands={'Science Lower Elementary':(0,2),'Science Upper Elementary':(3,5),'Science Middle School/Jr. High School':(6,8),'Science High School':(9,12)}
cur=None;out=[];seen=set()
for i,l in enumerate(lines):
    s=l.strip()
    if i>40 and s in bands: cur=bands[s];continue
    if s.startswith('Social Studies'): cur=None
    if cur is None or not s or re.fullmatch(r'\d+',s) or s=='Science': continue
    for t in re.split(r'\s{2,}',s):
        t=t.strip().replace('’',"'")
        if t and not re.fullmatch(r'\d+',t):
            k=(t.lower(),cur)
            if k in seen: continue
            seen.add(k); out.append((t,cur))
with open(sys.argv[2],'w') as f:
    f.write('term\tgrade\tgrade_hi\n')
    for t,(a,b) in out: f.write(f'{t}\t{a}\t{b}\n')
