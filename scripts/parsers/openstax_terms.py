"""OpenStax bolded <term> elements (books without a glossary) -> terms.tsv.
Usage: openstax_terms.py <collection.xml> <dir with mNNNNN.cnxml> <out terms.tsv>
"""
import re,sys,os,html
col=open(sys.argv[1],encoding='utf-8').read(); d=sys.argv[2]
toks=list(re.finditer(r'<col:subcollection>|document="(m\d+)"',col)); order=[];ch=0
for i,m in enumerate(toks):
    if m.group(1) is None:
        if i+1<len(toks) and toks[i+1].group(1) is not None: ch+=1
    else: order.append((m.group(1),ch))
seen={};rows=[]
for mid,c in order:
    p=os.path.join(d,mid+'.cnxml')
    if not os.path.exists(p): continue
    for t in re.findall(r'<term[^>]*>(.*?)</term>',open(p,encoding='utf-8').read(),re.S):
        t=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',t))).strip()
        if t and t.lower() not in seen: seen[t.lower()]=1; rows.append((t,c))
with open(sys.argv[3],'w') as f:
    f.write('term\tgrade\tchapter\n')
    for t,c in rows: f.write(f'{t}\t13\t{c}\n')
print(len(rows))
