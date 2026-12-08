"""OpenStax book glossary (collection XML + module cnxml files) -> terms.tsv with definitions.
Usage: openstax_glossary.py <collection.xml> <dir with mNNNNN.cnxml> <out terms.tsv>
"""
import re,sys,os,html
col=open(sys.argv[1],encoding='utf-8').read(); d=sys.argv[2]
# chapter numbering: each <col:subcollection> top-level is a chapter
order=[];ch=0
toks=list(re.finditer(r'<col:subcollection>|document="(m\d+)"',col))
for i,m in enumerate(toks):
    if m.group(1) is None:
        if i+1<len(toks) and toks[i+1].group(1) is not None: ch+=1
    else: order.append((m.group(1),ch))
def clean(s):
    s=re.sub(r'<[^>]+>','',s); return html.unescape(re.sub(r'\s+',' ',s)).strip()
rows=[];seen=set()
for mid,c in order:
    p=os.path.join(d,mid+'.cnxml')
    if not os.path.exists(p): continue
    t=open(p,encoding='utf-8').read()
    g=re.search(r'<glossary>(.*?)</glossary>',t,re.S)
    if not g: continue
    for dm in re.finditer(r'<definition[^>]*>(.*?)</definition>',g.group(1),re.S):
        tm=re.search(r'<term[^>]*>(.*?)</term>',dm.group(1),re.S); mm=re.search(r'<meaning[^>]*>(.*?)</meaning>',dm.group(1),re.S)
        if not tm: continue
        term=clean(tm.group(1)); mean=clean(mm.group(1)) if mm else ''
        if term.lower() in seen: continue
        seen.add(term.lower()); rows.append((term,c,mean))
with open(sys.argv[3],'w') as f:
    f.write('term\tgrade\tchapter\tdefinition\n')
    for term,c,mean in rows: f.write(f"{term}\t13\t{c}\t{mean.replace(chr(9),' ')}\n")
print(len(rows))
