""""Science Aligned Vocabulary Grades K-8" PDF -> terms.tsv.
Usage: district_k8.py <pdftotext -layout output.txt> <out terms.tsv>
"""
import re,sys
L=open(sys.argv[1],encoding='utf-8').read().split('\n')
heads=[('Kindergarten',0,0),('First Grade',1,1),('Second Grade',2,2),('Third Grade',3,3),('Fourth Grade',4,4),('5th Grade',5,5),('Sixth, Seventh, Eighth',6,8)]
skip=re.compile(r'^(Objective \d+:?|Earth Science|Life Science|Physical Science|Nature of Science|Science Vocabulary|\(Vertically Aligned\).*|Life Science \(continued\)|.*\(continued\))$',re.I)
cur=None;out=[];seen=set()
for l in L:
    hit=[h for h in heads if l.strip().startswith(h[0]) and 'Science Vocabulary' in l]
    if hit: cur=hit[0][1:];continue
    if cur is None or not l.strip(): continue
    if cur==(5,5):
        if l[:1].isspace(): continue
        toks=[re.split(r'\s{2,}',l.strip())[0][:23].strip()]
        if toks[0]=='nonrenewable resources up before they can be replaced by nature'[:23].strip(): toks=['nonrenewable resources']
    else:
        toks=re.split(r'\s{2,}',l.strip())
    for t in toks:
        t=t.strip()
        if len(t)<3 or skip.match(t) or re.fullmatch(r'[a-z]{1,2}( [a-z]{1,2})*',t): continue
        t=t.replace('partst','parts')
        k=(t.lower(),cur)
        if k in seen: continue
        seen.add(k);out.append((t,)+cur)
with open(sys.argv[2],'w') as f:
    f.write('term\tgrade\tgrade_hi\n')
    for t,a,b in out: f.write(f'{t}\t{a}\t{b}\n')
