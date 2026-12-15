import engine as e, subprocess,sys,time,urllib.request,urllib.parse,json,io,zipfile,pandas as pd
from pathlib import Path
rows=[]
for k in ([] if "--http-only" in sys.argv else sorted(e.TRACKS)):
 d=e.base(k);rows.append({'track':k,'rows':len(d),'exact_date_join':True,'core_climate_match':True,'calendar_flags_agree':bool(d.attrs['duplicate_calendar_agrees']),'missing_flood_depth':int(d.flood_depth_m.isna().sum()),'INMET_days':int(d.inmet_flag.sum())})
if rows:pd.DataFrame(rows).to_csv(e.ROOT/'data/dashboard_join_qa.csv',index=False);print('All tracks checked:',len(rows),'rows',sum(x['rows'] for x in rows),flush=True)
p=subprocess.Popen([sys.executable,'app.py','--port','8766','--no-browser'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 url='http://127.0.0.1:8766';
 for i in range(60):
  try:meta=json.load(urllib.request.urlopen(url+'/api/meta',timeout=2));break
  except Exception:time.sleep(.2)
 assert len(meta['tracks'])==42
 def get(endpoint,**kw):
  q={'track':'Recife__historical_reference__CHIRPS_ERA5','start':'1981-01-01','end':'2025-12-31','cols':'rain_mm,tmax_c,inmet_flag,joint_flag,seq_flag,flood_depth_m,chw_loss',**kw};return urllib.request.urlopen(url+'/api/'+endpoint+'?'+urllib.parse.urlencode(q),timeout=60).read()
 a=json.loads(get('series'));assert a['rows']==16436 and a['stats'][-2]['missing']==16436
 with zipfile.ZipFile(io.BytesIO(get('matrix'))) as z:
  for f in ['flood_rain_proxy.csv','heatwave.csv','compound_multi.csv','climate_all.csv','date_map.csv']:
   d=pd.read_csv(z.open(f));assert len(d)==16436 and d.Time.iloc[0]==0 and d.Time.iloc[-1]==16435 and d.Time.is_unique
  assert list(pd.read_csv(z.open('climate_all.csv')).columns)==['Time','rain_mm','tmax_c','inmet_flag','joint_flag','seq_flag']
  assert pd.read_csv(z.open('verified_flood_missing.csv')).flood_depth_m.isna().all()
  assert 'flood_depth_m' not in pd.read_csv(z.open('climate_all.csv')).columns
 assert json.loads(get('evt',family='Block',duration=1,dist='GEV'))['years']==45
 assert json.loads(get('evt',family='POT',duration=5,gap=7,dist='GPD'))['years']==45
 assert json.loads(get('indices',scale='annual',indices='TX90p,RX1day,INMET_days'))['rows']==45
 assert 'summary' in json.loads(get('events'))
 assert 'data' in json.loads(get('table',name='observed_rainfall_EVT_return_levels_and_95CI.csv'))
 assert json.loads(get('series',track='Palmares__ssp585__GFDL-ESM4',start='2081-01-01',end='2100-12-31'))['rows']==7304
 r=urllib.request.Request(url+'/api/model',data=b'<xmile><sim_specs><start>0</start><stop>10</stop></sim_specs><model><variables><aux name="rain_mm"><units>mm/day</units></aux></variables></model></xmile>',method='POST');assert json.load(urllib.request.urlopen(r))['matches'][0]['matches']==['rain_mm']
 print('HTTP endpoints, three matrices, selected future track, EVT, indices, archived tables and XML inventory passed.',flush=True)
finally:p.terminate();p.wait()
