"""Conservative command-line STELLA binding: inspect XML and rename only approved mapped CSV columns."""
import argparse,csv,json,sys,zipfile,io,re
from pathlib import Path
from xml.etree import ElementTree as ET

def inventory(path):
 root=ET.parse(path).getroot();names={}
 for x in root.iter():
  kind=x.tag.split('}')[-1]
  if kind in ('aux','stock','flow') and x.get('name'):
   n=x.get('name');names.setdefault(n,[]).append({'kind':kind,'units':next((v.text for v in x if v.tag.split('}')[-1]=='units'),None)})
 return names

def main():
 p=argparse.ArgumentParser();p.add_argument('model');p.add_argument('matrix_zip');p.add_argument('--mapping',help='Approved JSON object: canonical_name to exact target model name');p.add_argument('--out',default='STELLA_bound.csv');a=p.parse_args();names=inventory(a.model);norm=lambda x:re.sub(r'[^a-z0-9]','',x.lower())
 with zipfile.ZipFile(a.matrix_zip) as z:rows=list(csv.reader(io.StringIO(z.read('climate_all.csv').decode('utf-8'))))
 if not rows or rows[0][0]!='Time':raise ValueError('Expected Time-first climate_all.csv')
 headers=rows[0][1:]; suggestions={c:[n for n in names if norm(n)==norm(c) and len(names[n])==1] for c in headers}
 if not a.mapping:
  print(json.dumps({'suggestions':suggestions,'model_inventory':names,'instruction':'Review units, importability, module scope and time settings; create approved JSON mapping for all desired columns. No model is changed.'},indent=2));return
 mapping=json.loads(Path(a.mapping).read_text());assert isinstance(mapping,dict) and mapping,'Empty mapping';assert all(c in headers and n in names and len(names[n])==1 for c,n in mapping.items()),'Unmatched or ambiguous variable';assert len(set(mapping.values()))==len(mapping),'Duplicate target names';assert 'Time' not in mapping.values(),'Reserved Time heading';out=Path(a.out);assert not out.exists(),'Output already exists';cols=[rows[0].index(c) for c in mapping]
 with out.open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow(['Time',*mapping.values()]);w.writerows([r[0],*[r[i] for i in cols]] for r in rows[1:])
 print('Wrote',out,'with',len(rows)-1,'rows. Import and validate inside STELLA; no model equations modified.')
if __name__=='__main__':main()
