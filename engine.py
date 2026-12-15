"""REACH Brazil: inspect immutable archives, assemble auditable daily exposure, no downloads."""
from pathlib import Path
from functools import lru_cache
import io, json, zipfile, re
import numpy as np
import pandas as pd
from scipy import stats
ROOT=Path(__file__).resolve().parent
ORIG=ROOT/'data/REACH_BRAZIL_V04_8_RESULTS.zip'; INMET=ROOT/'data/REACH_Brazil_INMET_Heatwave_Data_V03.zip'

def members(z):
 with zipfile.ZipFile(z) as f: return {n.replace('\\','/'):n for n in f.namelist() if not n.endswith('/')}
O=members(ORIG); H=members(INMET)
def read(z,n):
 with zipfile.ZipFile(z) as f: return f.read(n)
def csv(z,n):return pd.read_csv(io.BytesIO(read(z,n)),low_memory=False)
TRACKS={}
for p,n in O.items():
 if p.startswith('stella_daily/') and p.endswith('.csv'):
  key=Path(p).name.split('__climate_day')[0]; city,scenario,gcm=key.split('__'); hp=next((a for a in H if a.endswith('/'+key+'.csv') or a== 'daily/'+key+'.csv'),None)
  assert hp, key
  TRACKS[key]={'id':key,'city':city,'scenario':scenario,'gcm':gcm,'orig':n,'heat':H[hp], 'start':'1981-01-01','end':'2025-12-31' if scenario=='historical_reference' else '2100-12-31'}
TABLES={p.split('/')[-1]:('orig',n) for p,n in O.items() if p.startswith('tables/') and p.endswith('.csv')}
TABLES.update({'INMET_'+p.split('/')[-1]:('heat',n) for p,n in H.items() if '/summary/' in '/'+p and p.endswith('.csv')})
TABLES['independent_csv_audit.csv']=('local','independent_csv_audit.csv')
if (ROOT/'data/dashboard_join_qa.csv').exists():TABLES['dashboard_join_qa.csv']=('local','dashboard_join_qa.csv')
@lru_cache(maxsize=24)
def table(name):
 a,n=TABLES[name];return pd.read_csv(ROOT/'data'/n) if a=='local' else csv(ORIG if a=='orig' else INMET,n)
# Short canonical names; never claim matched to a model not supplied.
DICT={}
def reg(name,unit,group,desc):DICT[name]={'name':name,'unit':unit,'group':group,'description':desc}
for n,u,g,d in [
 ('rain_mm','mm/day','flood','Daily precipitation (meteorological forcing)'),('rain5_mm','mm/5 days','flood','Trailing 5-day precipitation'),('rain7_mm','mm/7 days','flood','Archived antecedent 7-day rainfall; see source method'),('rain_flag','0/1','flood','Archived independent rainfall event membership, not flood'),('rain_event','count','flood','Local sequential ID for contiguous rainfall membership'),('rain_day','day','flood','Elapsed day in contiguous rainfall membership'),('flood_flag','0/1','flood_missing','Verified inundation indicator; unavailable'),('flood_depth_m','m','flood_missing','Verified inundation depth; unavailable'),('flood_area_m2','m²','flood_missing','Verified inundation area; unavailable'),
 ('tmax_c','°C','heat','Daily maximum temperature'),('tmin_c','°C','heat','Daily minimum temperature'),('tmean_c','°C','heat','Daily mean temperature'),('rh_pct','%','heat','Relative humidity, archived'),('solar_wm2','W/m²','heat','Surface radiation, archived'),('wind_ms','m/s','heat','Wind at 10m, archived'),('heat_ref_c','°C','heat','1995–2014 municipality Tmax calendar-day mean, cyclic 31-day smooth'),('heat_thr_c','°C','heat','INMET-aligned reference +5°C'),('heat_anom_c','°C','heat','Tmax minus climatological mean'),('inmet_hit','0/1','heat','Daily +5°C threshold exceedance'),('inmet_flag','0/1','heat','INMET-aligned 5-day event membership, retrospective'),('inmet_event','count','heat','INMET event ID within trajectory'),('inmet_day','day','heat','Elapsed day in INMET event'),('inmet_excess_c','°C','heat','Archived excess above +5°C threshold (event days)'),('t90_day','0/1','heat','Archived daytime T90 proxy; not INMET'),('t90_night','0/1','heat','Archived night-time T90 proxy'),('t90_both','0/1','heat','Archived day-night T90 proxy'),('heat_flag','0/1','heat','Selected heatwave definition flag'),('heat_event','count','heat','Contiguous selected heat event ID within trajectory'),('heat_day','day','heat','Elapsed day of selected heat event'),
 ('joint_flag','0/1','multi','Same-day selected heat and rainfall-event membership, not heat–flood'),('multi_flag','0/1','multi','Either selected heat or rainfall event active'),('seq_flag','0/1','multi','Second hazard day within selected lag after first hazard episode ended; excludes simultaneous days'),('lag_days','day','multi','Days since previous opposite hazard ended on sequential days'),('heat_after_rain','0/1','multi','Heat after rainfall within selected lag'),('rain_after_heat','0/1','multi','Rainfall after heat within selected lag'),('seq_event','count','multi','Contiguous sequential candidate event ID'),('seq_day','day','multi','Elapsed day in sequential candidate event'),('joint_event','count','multi','Contiguous same-day joint event ID'),('joint_day','day','multi','Elapsed day in same-day joint event'),('flood_heat_flag','0/1','flood_missing','Verified compound heat–flood exposure; unavailable'),('wbgt_c','°C','review','Archived WBGT, diagnostic ONLY; extrapolation flags'),('loss_light','fraction','review','Archived worker loss, uncalibrated; excluded from model export'),('loss_mod','fraction','review','Archived worker loss, uncalibrated; excluded from model export'),('loss_high','fraction','review','Archived worker loss, uncalibrated; excluded from model export'),('chw_loss','fraction','review','Archived assumed CHW loss; excluded from model export')]:reg(n,u,g,d)

def numflag(s):return s.map(lambda x: np.nan if pd.isna(x) else int(str(x).lower() in ('true','1','1.0'))).astype(float)
@lru_cache(maxsize=4)
def base(key):
 t=TRACKS[key]; o=csv(ORIG,t['orig']);h=csv(INMET,t['heat']);assert len(o)==len(h) and o.date.equals(h.date) and o.date.is_unique
 assert (pd.to_datetime(o.date).diff().dropna()==pd.Timedelta(days=1)).all()
 # Compare duplicated source calendar flags before ignoring them in compact export.
 dup=[c for c in o if c.startswith('source_calendar_interpolated')]; same=all(o[dup[0]].equals(o[c]) for c in dup[1:]) if dup else True
 d=pd.DataFrame({'date':pd.to_datetime(o.date),'source':o.source_segment,'rain_mm':o.pr_mm_day,'rain5_mm':o.rx5day_rolling_mm,'rain7_mm':o.antecedent7_mm,'rain_flag':o.rain_event_id.notna().astype(float),'rain_source_id':o.rain_event_id,'tmax_c':o.tmax_c,'tmin_c':o.tmin_c,'tmean_c':o.tmean_c,'rh_pct':o.rh_pct,'solar_wm2':o.rsds_wm2,'wind_ms':o.wind10_ms,'heat_ref_c':h.inmet_climatological_tmax_c,'heat_thr_c':h.inmet_threshold_tmax_c,'heat_anom_c':h.tmax_anomaly_c,'inmet_hit':h.inmet_exceedance_day,'inmet_flag':h.inmet_heatwave_flag,'inmet_event':h.inmet_heatwave_event_number,'inmet_day':h.inmet_event_day,'inmet_excess_c':h.inmet_excess_above_5_c,'t90_day':numflag(o.day_heatwave_flag),'t90_night':numflag(o.night_heatwave_flag),'t90_both':numflag(o.daynight_heatwave_flag),'flood_flag':numflag(o.flood_verified),'flood_depth_m':o.flood_depth_m,'flood_area_m2':o.flood_extent_m2,'wbgt_c':o.wbgt_day_c,'loss_light':o.loss_fraction_light,'loss_mod':o.loss_fraction_moderate,'loss_high':o.loss_fraction_high,'chw_loss':o.chw_capacity_loss_fraction_assumed,'qa_source':o.qa_status})
 for c in ['tmax_c','tmin_c','tmean_c','rain_mm']:
  assert np.allclose(d[c],h[{'rain_mm':'pr_mm_day'}.get(c,c)],rtol=1e-7,atol=1e-6,equal_nan=True),c
 assert d[['tmax_c','tmin_c','tmean_c','rain_mm']].notna().all().all() and (d.rain_mm>=0).all()
 d.attrs['duplicate_calendar_agrees']=same
 return d

def runs(flag,source):
 f=flag.eq(1); starts=f & (~f.shift(fill_value=False)|source.ne(source.shift())); ident=starts.cumsum().where(f,0).astype(int); day=(f.groupby((starts|~f).cumsum()).cumcount()+1).where(f,0).astype(int)
 # use group id cumcount only for active events; inactive day zero.
 return ident.astype(float).where(flag.notna()),day.astype(float).where(flag.notna())

def select(key,start,end,heat='inmet',lag=7):
 d=base(key).copy();
 if pd.Timestamp(start)<d.date.iloc[0] or pd.Timestamp(end)>d.date.iloc[-1] or pd.Timestamp(start)>pd.Timestamp(end):raise ValueError('Dates outside trajectory or invalid selection')
 d['heat_flag']=d[{'inmet':'inmet_flag','day':'t90_day','night':'t90_night','both':'t90_both'}[heat]]
 for flag,prefix in [('rain_flag','rain'),('heat_flag','heat')]:d[prefix+'_event'],d[prefix+'_day']=runs(d[flag],d.source)
 h=d.heat_flag;r=d.rain_flag; valid=h.notna()&r.notna();d['joint_flag']=(h.eq(1)&r.eq(1)).astype(float).where(valid);d['multi_flag']=(h.eq(1)|r.eq(1)).astype(float).where(valid)
 # Last day of completed event, reset on data source changes and unknown flags.
 seq1=np.full(len(d),np.nan);seq2=seq1.copy();lags=seq1.copy(); last_h=last_r=None; prev_h=prev_r=False; prev_s=None
 for i,(hh,rr,s) in enumerate(zip(h,r,d.source)):
  if s!=prev_s or pd.isna(hh) or pd.isna(rr):last_h=last_r=None;prev_h=prev_r=False
  if not pd.isna(hh) and not pd.isna(rr):
   if prev_h and hh==0:last_h=i-1
   if prev_r and rr==0:last_r=i-1
   a=hh==1 and rr==0 and last_r is not None and 1<=i-last_r<=lag;b=rr==1 and hh==0 and last_h is not None and 1<=i-last_h<=lag
   seq1[i]=int(a);seq2[i]=int(b);lags[i]=i-(last_r if a else last_h) if a or b else np.nan
   prev_h=hh==1;prev_r=rr==1
  prev_s=s
 d['heat_after_rain']=seq1;d['rain_after_heat']=seq2;d['seq_flag']=pd.Series(np.maximum(seq1,seq2));d['lag_days']=lags;d['joint_event'],d['joint_day']=runs(d.joint_flag,d.source);d['seq_event'],d['seq_day']=runs(d.seq_flag,d.source);d['flood_heat_flag']=np.nan
 d=d[d.date.between(pd.Timestamp(start),pd.Timestamp(end))].copy().reset_index(drop=True)
 if d.empty:raise ValueError('No data for selected period')
 return d

def longest(s):
 a=s.astype(bool);return int(a.groupby((~a).cumsum()).sum().max()) if len(a) else 0
INDEX_UNITS={'TXx':'°C','TXn':'°C','TNx':'°C','TNn':'°C','DTR':'°C','SU25':'days','TR20':'days','FD':'days','ID':'days','RX1day':'mm','RX5day':'mm','R10mm':'days','R20mm':'days','R50mm':'days','PRCPTOT':'mm','SDII':'mm/wet day','CDD':'days','CWD':'days','R95p':'mm','R99p':'mm','TX90p':'%','TN90p':'%','TX10p':'%','TN10p':'%','WSDI':'days','CSDI':'days','INMET_days':'days','INMET_events':'events','heat_days':'days','rain_days':'days','joint_days':'days','sequential_days':'days','multi_days':'days'}
@lru_cache(maxsize=12)
def thresholds(city):
 b=base(city+'__historical_reference__CHIRPS_ERA5'); b=b[b.date.dt.year.between(1995,2014)].copy();md=b.date.dt.strftime('%m-%d'); cal=pd.date_range('2000-01-01','2000-12-31').strftime('%m-%d'); result={}
 for c in ['tmax_c','tmin_c']:
  for q in [.1,.9]:
   result[(c,q)]={day:float(b.loc[md.isin([cal[(i+j)%366] for j in [-2,-1,0,1,2]]),c].quantile(q)) for i,day in enumerate(cal)}
 wet=b.loc[b.rain_mm>=1,'rain_mm'];return result,float(wet.quantile(.95)),float(wet.quantile(.99))
def indices(d,city,scale='annual'):
 d=d.copy();th,q95,q99=thresholds(city);md=d.date.dt.strftime('%m-%d')
 for c,p in [('tmax_c','TX'),('tmin_c','TN')]:
  for q,op in [(.9,'90'),(.1,'10')]:d[p+op]=d[c].gt(md.map(th[(c,q)])) if q==.9 else d[c].lt(md.map(th[(c,q)]))
 # spell lengths across entire selection (context at boundary not available, flag partial).
 def spells(x):
  s=x.groupby((~x).cumsum()).transform('sum');return x & s.ge(6)
 d['ws']=spells(d.TX90);d['cs']=spells(d.TN10);d['period']=d.date.dt.to_period('Y' if scale=='annual' else 'M').astype(str)
 rows=[]
 for period,x in d.groupby('period'):
  pr=x.rain_mm;wet=pr>=1;num=len(x);p=pd.Period(period,freq='Y' if scale=='annual' else 'M');full=x.date.iloc[0]==p.start_time.normalize() and x.date.iloc[-1]==p.end_time.normalize();
  row={'period':period,'complete_period':bool(full),'days':num,'TXx':x.tmax_c.max(),'TXn':x.tmax_c.min(),'TNx':x.tmin_c.max(),'TNn':x.tmin_c.min(),'DTR':(x.tmax_c-x.tmin_c).mean(),'SU25':(x.tmax_c>25).sum(),'TR20':(x.tmin_c>20).sum(),'FD':(x.tmin_c<0).sum(),'ID':(x.tmax_c<0).sum(),'RX1day':pr.max(),'RX5day':pr.rolling(5,min_periods=5).sum().max(),'R10mm':(pr>=10).sum(),'R20mm':(pr>=20).sum(),'R50mm':(pr>=50).sum(),'PRCPTOT':pr[wet].sum(),'SDII':pr[wet].mean(),'CDD':longest(~wet),'CWD':longest(wet),'R95p':pr[pr>q95].sum(),'R99p':pr[pr>q99].sum(),'TX90p':100*x.TX90.mean(),'TN90p':100*x.TN90.mean(),'TX10p':100*x.TX10.mean(),'TN10p':100*x.TN10.mean(),'WSDI':x.ws.sum(),'CSDI':x.cs.sum(),'INMET_days':x.inmet_flag.sum(),'INMET_events':(x.inmet_day==1).sum()}
  for name,col in [('heat_days','heat_flag'),('rain_days','rain_flag'),('joint_days','joint_flag'),('sequential_days','seq_flag'),('multi_days','multi_flag')]:row[name]=x[col].sum() if x[col].notna().all() else np.nan
  rows.append(row)
 return pd.DataFrame(rows)

def event_catalog(d):
 rows=[]
 for kind,col,flag,value in [('heat','heat_event','heat_flag','tmax_c'),('rain','rain_event','rain_flag','rain_mm'),('joint','joint_event','joint_flag','rain_mm'),('seq','seq_event','seq_flag','rain_mm')]:
  for eid,x in d[d[flag].eq(1)].groupby(col):
   rows.append({'hazard':kind,'event_id':int(eid),'start':x.date.min(),'end':x.date.max(),'days_in_window':len(x),'starts_before_window':bool(x.iloc[0][kind+'_day']>1),'peak_tmax_c':x.tmax_c.max(),'peak_rain_mm':x.rain_mm.max(),'total_rain_mm':x.rain_mm.sum(),'max_heat_anom_c':x.heat_anom_c.max(),'verified_flood':None})
 return pd.DataFrame(rows,columns=['hazard','event_id','start','end','days_in_window','starts_before_window','peak_tmax_c','peak_rain_mm','total_rain_mm','max_heat_anom_c','verified_flood'])

def evt(d,family,duration,q,gap,distname):
 if len(d)<365 or d.source.nunique()!=1:raise ValueError('Choose at least a year within one source segment; no mixed-source fit.')
 if d.date.iloc[0].strftime('%m-%d')!='01-01' or d.date.iloc[-1].strftime('%m-%d')!='12-31':raise ValueError('EVT fit needs complete calendar years.')
 v=d.rain_mm if duration==1 else d.rain_mm.rolling(duration,min_periods=duration).sum();years=d.date.dt.year.nunique(); events=[];th=None
 if family=='POT':
  th=float(v[v>=1].quantile(q));hit=np.flatnonzero(v.gt(th));groups=[]
  for i in hit:
   if not groups or i-groups[-1][-1]>gap:groups.append([i])
   else:groups[-1].append(i)
  for g in groups:
   peak=max(g,key=lambda i:v.iloc[i]);events.append({'start':d.date.iloc[g[0]],'end':d.date.iloc[g[-1]],'peak_date':d.date.iloc[peak],'peak_mm':v.iloc[peak],'duration_days':g[-1]-g[0]+1,'exceedance_mm':v.iloc[peak]-th})
  vals=np.array([r['peak_mm']-th for r in events]); specs={'GPD':(stats.genpareto,2,{'floc':0}),'Exponential':(stats.expon,1,{'floc':0})}; minimum=8
 else:
  for y,x in d.groupby(d.date.dt.year):
   i=v.loc[x.index].idxmax(); events.append({'year':y,'peak_date':d.date.iloc[i],'peak_mm':v.iloc[i]})
  vals=np.array([r['peak_mm'] for r in events]);specs={'GEV':(stats.genextreme,3,{}),'Gumbel':(stats.gumbel_r,2,{}),'Gamma':(stats.gamma,2,{'floc':0}),'Lognormal':(stats.lognorm,2,{'floc':0})};minimum=10
 if len(vals)<minimum:raise ValueError('Insufficient independent extremes for fit.')
 fits=[]; curves=[]; qq=[];rps=[2,5,10,20,25,50,100]
 for name,(dist,k,kw) in specs.items():
  try:
   pars=dist.fit(vals,**kw);ll=dist.logpdf(vals,*pars).sum();aicc=2*k-2*ll+2*k*(k+1)/(len(vals)-k-1)
   if not np.isfinite(aicc):continue
   warn=False
   if name=='GEV':
    sh,loc,sc=pars;warn=abs(sh)>3 or sc<=0 or (sh>0 and abs(loc+sc/sh-vals.max())<max(.5,.005*vals.max()))
   fits.append({'distribution':name,'AICc':aicc,'n':len(vals),'threshold_mm':th,'endpoint_warning':warn})
   for t in rps:
    prob=-np.log1p(-1/t)/(len(vals)/years) if family=='POT' else None;rl=(th+dist.isf(prob,*pars) if 0<prob<=1 else np.nan) if family=='POT' else dist.ppf(1-1/t,*pars)
    curves.append({'distribution':name,'return_period_years':t,'return_level_mm':rl,'record_years':years,'long_extrapolation':t>years,'endpoint_warning':warn})
   probs=(np.arange(len(vals))+.5)/len(vals);qq.extend({'distribution':name,'theoretical':a,'observed':b} for a,b in zip(dist.ppf(probs,*pars),sorted(vals)))
  except Exception:continue
 if not fits:raise ValueError('No finite fit.')
 f=pd.DataFrame(fits).sort_values('AICc'); eligible=f[~f.endpoint_warning];best=eligible.iloc[0].distribution if len(eligible) else None
 chosen=best if distname=='Best supported' else distname
 return {'fits':f,'levels':pd.DataFrame(curves),'qq':pd.DataFrame(qq),'sample':pd.DataFrame(events),'chosen':chosen,'years':years,'threshold':th}

def frame_json(d):return json.loads(d.to_json(orient='records',date_format='iso',date_unit='s'))
def make_export(d,track,heat,lag,origin,cols,shock,intervention):
 selected=[c for c in cols if c in DICT and DICT[c]['group'] not in ('review','flood_missing')];time=np.arange(origin,origin+len(d)); matrices={}; groups=['flood','heat','multi'];
 for g in groups:
  c=[n for n in selected if DICT[n]['group']==g];matrices[g]=pd.DataFrame({'Time':time,**{n:d[n] for n in c}})
 full=pd.DataFrame({'Time':time,**{n:d[n] for n in selected}}); dates=pd.DataFrame({'Time':time,'date':d.date.dt.strftime('%Y-%m-%d'),'source_segment':d.source});
 meta={'trajectory':track,'start':str(d.date.min().date()),'end':str(d.date.max().date()),'time_origin':origin,'time_unit':'day','heat_definition':heat,'lag_days':lag,'requested_shock':shock,'intervention_label':intervention,'controls_applied_to_data':False,'verified_flood':'MISSING; no physical flood export','review':'provisional, not tested in target STELLA','missing_counts':{n:int(d[n].isna().sum()) for n in selected},'duplicate_source_calendar_columns_agree':bool(base(track).attrs['duplicate_calendar_agrees']),'source_version':'V04.8 P0 and V03 INMET'}
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
  for g,m in matrices.items():z.writestr({'flood':'flood_rain_proxy','heat':'heatwave','multi':'compound_multi'}[g]+'.csv',m.to_csv(index=False))
  z.writestr('climate_all.csv',full.to_csv(index=False));z.writestr('date_map.csv',dates.to_csv(index=False));z.writestr('event_catalog.csv',event_catalog(d).to_csv(index=False));z.writestr('selected_variables.csv',pd.DataFrame([DICT[n] for n in selected]).to_csv(index=False));z.writestr('scenario.json',json.dumps(meta,indent=2));z.writestr('verified_flood_missing.csv',pd.DataFrame({'Time':time,'flood_flag':d.flood_flag,'flood_depth_m':d.flood_depth_m,'flood_area_m2':d.flood_area_m2,'flood_heat_flag':d.flood_heat_flag}).to_csv(index=False));z.writestr('READ_ME.txt','Candidate inputs, not validated STELLA binding. Import climate_all OR separate matrices, not both. Review missing counts and time origin. Flood file is rainfall proxy, not inundation. Unknown flood fields are in a separate non-import file. Shock/intervention labels do not alter climate or implement model equations. Missing numeric values are blanks; never interpret as zero. Time-varying binary flags need discrete/appropriate interpolation. Annual indices and return levels are not daily inputs. Confirm variable names, units and time settings against target model.')
 return out.getvalue()
