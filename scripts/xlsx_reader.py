"""Minimal stdlib .xlsx reader: rows(path, sheet=1) yields lists of cell strings."""
import zipfile,re,sys,xml.etree.ElementTree as ET
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def rows(path,sheet=1):
    z=zipfile.ZipFile(path)
    ss=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',NS):
            ss.append(''.join(t.text or '' for t in si.iter('{%s}t'%NS['m'])))
    root=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%sheet))
    for r in root.iter('{%s}row'%NS['m']):
        out={}
        for c in r.findall('m:c',NS):
            ref=re.match(r'[A-Z]+',c.get('r')).group()
            col=0
            for ch in ref: col=col*26+ord(ch)-64
            v=c.find('m:v',NS); t=c.get('t')
            if t=='s' and v is not None: val=ss[int(v.text)]
            elif t=='inlineStr': val=''.join(x.text or '' for x in c.iter('{%s}t'%NS['m']))
            else: val=v.text if v is not None else ''
            out[col-1]=val
        n=max(out)+1 if out else 0
        yield [out.get(i,'') for i in range(n)]
if __name__ == '__main__':  # usage: xlsx_reader.py file.xlsx [sheet] [nrows]
    for i,r in enumerate(rows(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 1)):
        if i<int(sys.argv[3] if len(sys.argv)>3 else 8): print(r)
