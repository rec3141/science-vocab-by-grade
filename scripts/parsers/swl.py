"""Science Word List (EAPFoundation HTML table) -> terms.tsv.
Usage: swl.py <swl.html> <out terms.tsv>
"""
import re,sys,html
t=open(sys.argv[1],encoding='utf-8',errors='replace').read()
rows=re.findall(r'<tr><td>(\d+)</td><td>([^<]+)</td><td>(\d)</td><td>([^<]*)</td></tr>',t)
with open(sys.argv[2],'w') as f:
    f.write('term\tgrade\tsublist\tfamily\n')
    for r,h,s,fam in rows: f.write(f'{html.unescape(h).strip()}\t13\t{s}\t{html.unescape(fam).strip()}\n')
print(len(rows))
