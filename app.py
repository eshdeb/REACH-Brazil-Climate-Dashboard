from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlparse,parse_qs,unquote
from pathlib import Path
import argparse, json, threading, webbrowser, io, zipfile, traceback
import engine as e
import pandas as pd
from xml.etree import ElementTree as ET

def as_csv(d):return d.to_csv(index=False).encode('utf-8')
class Handler(BaseHTTPRequestHandler):
 def send(self,data,typ='application/json',name=None,status=200):
  if isinstance(data,str):data=data.encode()
  self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store')
  if name:self.send_header('Content-Disposition',f'attachment; filename="{name}"')
  self.end_headers();self.wfile.write(data)
 def js(self,obj):self.send(json.dumps(obj,allow_nan=False,default=str))
 def do_GET(self):
  u=urlparse(self.path);q={k:v[-1] for k,v in parse_qs(u.query).items()};path=u.path
  try:
   if path=='/':return self.send((e.ROOT/'web/index.html').read_bytes(),'text/html; charset=utf-8')
   if path=='/plotly.js':return self.send((e.ROOT/'web/plotly.min.js').read_bytes(),'text/javascript')
   if path.startswith('/figure/'):
    p=e.ROOT/'figures'/Path(unquote(path)).name;return self.send(p.read_bytes(),'image/png')
   if path=='/factsheet':return self.send((e.ROOT/'data/REACH_Brazil_Climate_Parameterisation_Factsheet_Stakeholder_V05.pdf').read_bytes(),'application/pdf')
   if path=='/api/meta':return self.js({'tracks':[{k:v for k,v in t.items() if k not in ('orig','heat')} for t in e.TRACKS.values()],'variables':list(e.DICT.values()),'indices':e.INDEX_UNITS,'tables':sorted(e.TABLES),'figures':sorted(p.name for p in (e.ROOT/'figures').glob('*.png'))})
   if path=='/api/table':
    d=e.table(q['name']);city=q.get('city'); col=next((c for c in ['district','municipality','city'] if c in d),None)
    if city and city!='All' and col:d=d[d[col]==city]
    if q.get('download')=='1':return self.send(as_csv(d),'text/csv',q['name'])
    return self.js({'rows':len(d),'columns':list(d.columns),'data':e.frame_json(d.head(300))})
   key=q['track'];t=e.TRACKS[key];start=q.get('start',t['start']);end=q.get('end',t['end']);heat=q.get('heat','inmet');lag=int(q.get('lag',7));assert 0<=lag<=30
   d=e.select(key,start,end,heat,lag);cols=[n for n in q.get('cols','rain_mm,tmax_c,inmet_flag,joint_flag').split(',') if n in e.DICT];
   if path=='/api/series':
    chosen=d[['date','source',*cols]]; stats=[]
    for c in cols:
     v=d[c];stats.append({'variable':c,'unit':e.DICT[c]['unit'],'valid':int(v.notna().sum()),'missing':int(v.isna().sum()),'min':v.min() if v.notna().any() else None,'max':v.max() if v.notna().any() else None,'mean':v.mean() if v.notna().any() else None})
    return self.js({'rows':len(d),'stats':stats,'data':e.frame_json(chosen),'sources':d.source.value_counts().to_dict(),'calendar_duplicates_agree':bool(e.base(key).attrs['duplicate_calendar_agrees'])})
   if path=='/api/daily':return self.send(as_csv(d[['date','source',*cols]]),'text/csv','selected_daily_review.csv')
   if path=='/api/matrix':return self.send(e.make_export(d,key,heat,lag,int(q.get('origin',0)),cols,q.get('shock','baseline'),q.get('intervention','none')),'application/zip','REACH_selected_STELLA_matrices.zip')
   if path=='/api/events':
    r=e.event_catalog(d)
    if q.get('download')=='1':return self.send(as_csv(r),'text/csv','selected_event_catalog.csv')
    valid=d.heat_flag.notna() & d.rain_flag.notna(); n=int(valid.sum()); summary={'valid_days':n,'unknown_days':len(d)-n,'heat_days':int(d.loc[valid,'heat_flag'].sum()),'rain_days':int(d.loc[valid,'rain_flag'].sum()),'same_day_joint_days':int(d.loc[valid,'joint_flag'].sum()),'joint_fraction':float(d.loc[valid,'joint_flag'].mean()) if n else None,'sequential_days':int(d.seq_flag.sum()),'heat_after_rain_days':int(d.heat_after_rain.sum()),'rain_after_heat_days':int(d.rain_after_heat.sum())};return self.js({'rows':len(r),'data':e.frame_json(r.head(500)),'summary':summary})
   if path=='/api/indices':
    r=e.indices(d,t['city'],q.get('scale','annual'));ic=[n for n in q.get('indices',','.join(e.INDEX_UNITS)).split(',') if n in e.INDEX_UNITS];r=r[['period','complete_period','days',*ic]]
    if q.get('download')=='1':return self.send(as_csv(r),'text/csv','selected_climate_indices.csv')
    return self.js({'rows':len(r),'data':e.frame_json(r),'units':{n:e.INDEX_UNITS[n] for n in ic}})
   if path=='/api/evt':
    r=e.evt(d,q.get('family','Block'),int(q.get('duration',1)),float(q.get('quantile',.97)),int(q.get('gap',3)),q.get('dist','Best supported'))
    if q.get('download')=='1':
     buf=io.BytesIO()
     with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
      for k in ['fits','levels','qq','sample']:z.writestr(k+'.csv',as_csv(r[k]));
      z.writestr('metadata.json',json.dumps({'track':key,'start':start,'end':end,'family':q.get('family'),'duration':q.get('duration'),'quantile':q.get('quantile'),'gap':q.get('gap'),'chosen':r['chosen'],'status':'exploratory point estimates only; no validated flood level or confidence intervals'},indent=2))
     return self.send(buf.getvalue(),'application/zip','selected_EVT_review.zip')
    return self.js({k:e.frame_json(v) if isinstance(v,pd.DataFrame) else v for k,v in r.items()})
   self.send('Unknown path','text/plain',status=404)
  except Exception as ex:self.send(json.dumps({'error':str(ex) or type(ex).__name__}),'application/json',status=400)
 def do_POST(self):
  if self.path!='/api/model':return self.send('Unknown path','text/plain',status=404)
  try:
   size=int(self.headers['Content-Length']);assert 0<size<15_000_000,'Model XML must be <15 MB';root=ET.fromstring(self.rfile.read(size));norm=lambda x:''.join(c.lower() for c in x if c.isalnum());names=[]
   for x in root.iter():
    if x.tag.split('}')[-1] in ('aux','flow','stock') and x.get('name'):names.append({'name':x.get('name'),'type':x.tag.split('}')[-1],'units':next((v.text for v in x if v.tag.split('}')[-1]=='units'),None)})
   specs=[]
   for x in root.iter():
    if x.tag.split('}')[-1]=='sim_specs':specs.append({'attributes':x.attrib,'fields':{v.tag.split('}')[-1]:v.text for v in x}})
   self.js({'variables':names,'sim_specs':specs,'matches':[{'canonical':c,'matches':[n['name'] for n in names if norm(n['name'])==norm(c)]} for c in e.DICT]})
  except Exception as ex:self.send(json.dumps({'error':str(ex) or 'Invalid XML model'}),'application/json',status=400)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);p.add_argument('--no-browser',action='store_true');a=p.parse_args();server=ThreadingHTTPServer(('127.0.0.1',a.port),Handler);url=f'http://127.0.0.1:{a.port}';print('REACH Brazil dashboard:',url,flush=True)
 if not a.no_browser:threading.Timer(.6,lambda:webbrowser.open(url)).start()
 server.serve_forever()
