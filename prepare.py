"""Run from the project root. Only fetch the nine named data files."""
from pathlib import Path
import json,zipfile,hashlib,io,urllib.request
import pandas as pd
import numpy as np
D=Path('data')
OUT=Path('report')
START=pd.Timestamp('2026-09-28')
URL='https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip'
DIGEST='51695f151f550dbf3268389acac242c2fae7973002977125c353b34df342946e'
def fetch():
    if (D/'orders.csv').exists(): return
    file=Path('zippto.zip')
    buf=file.read_bytes() if file.exists() else urllib.request.urlopen(URL,timeout=90).read()
    if hashlib.sha256(buf).hexdigest()!=DIGEST: raise ValueError('Expected official Zippto v1.1 archive')
    D.mkdir(exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(buf)) as z:
        for name in ['README.md','questions.md','cost_sheet.json','stores.csv','customers.csv','experiment_assignment.csv','riders.csv','cost_rider_by_hour.csv','orders.csv']:
            (D/name).write_bytes(z.read(name))
def prepare():
    fetch()
    read=lambda s: pd.read_csv(D/(s+'.csv'))
    o,stores,cust,a,riders,rates=map(read,['orders','stores','customers','experiment_assignment','riders','cost_rider_by_hour'])
    c=json.loads((D/'cost_sheet.json').read_text())
    users=a.merge(cust,validate='1:1',on='customer_id')
    assert len(users)==len(a)==len(cust) and users.assigned_at.eq('2026-09-28').all()
    audit=[]
    def log(step,n,b,e,action): audit.append([step,n,b,e,action])
    raw=len(o)
    utc=o.created_at.str.endswith('Z')
    assert utc.equals(o.source_system.eq('legacy_pos'))
    wall=pd.to_datetime(o.created_at.str.rstrip('Z'),format='mixed',errors='raise')
    o['ts']=wall+pd.to_timedelta(utc.astype(int)*330,unit='m')
    log('UTC timestamps',utc.sum(),raw,raw,'Shift Z rows +330 minutes. App times already IST.')
    log('Band changes',((wall.dt.hour<4)!=(o.ts.dt.hour<4)).sum(),raw,raw,'Diagnostic before deduplication')
    log('Launch boundary changes',((wall>=START)!=(o.ts>=START)).sum(),raw,raw,'Use IST placement time')
    exact=o.duplicated().sum()
    city=o.store_id.map(stores.set_index('store_id').city)
    assert city.notna().all() and city.ne(o.customer_id.map(users.set_index('customer_id').city)).equals(o.is_test)
    log('QA customer mismatch',o.is_test.sum(),raw,raw,'Only test rows lack a customer. Count overlaps later exclusions.')
    assert city.eq(o.rider_id.map(riders.set_index('rider_id').city)).all()
    log('City aliases',o.city.ne(city).sum(),raw,raw,'Use store city, cross-check customer and rider')
    aliases=o.groupby(['city',city.rename('standard')]).size().reset_index(name='raw_rows')
    o['city']=city
    dup=o.duplicated('order_id')
    assert dup.equals(o.drop(columns=['source_system','created_at']).duplicated())
    raw_flags=o[['order_id','status','is_test','source_system']].copy()
    raw_flags['duplicate']=dup.astype(int)
    log('Duplicate IDs',dup.sum(),raw,raw-dup.sum(),f'{exact} exact, {dup.sum()-exact} other redundant rows. All business fields agree after normalization.')
    o=o[~dup].copy()
    keep=~o.is_test
    log('Test orders',(~keep).sum(),len(o),keep.sum(),'Exclude all test statuses')
    o=o[keep]
    ref=o[o.status.eq('REFUNDED')].copy()
    assert ref.gmv.lt(0).all() and ref.order_id.str.endswith('-R').all()
    ref['parent']=ref.order_id.str[:-2]
    log('Refund rows',len(ref),len(o),len(o)-len(ref),'Strip -R, link absolute GMV to original order')
    o=o[o.status.ne('REFUNDED')]
    x=o[o.status.eq('DELIVERED')].copy()
    log('Cancelled',o.status.eq('CANCELLED').sum(),len(o),len(x),'Exclude from every outcome')
    assert ref.parent.isin(x.order_id).all() and x.order_id.is_unique and x.delivered_minutes.notna().all()
    assert ref.customer_id.eq(ref.parent.map(x.set_index('order_id').customer_id)).all()
    x['refund']=x.order_id.map((-ref.gmv).groupby(ref.parent).sum()).fillna(0)
    assert np.isclose(x.refund.sum(),-ref.gmv.sum()) and (x.refund<=x.gmv).all()
    x['net_gmv']=x.gmv-x.refund
    x['hour']=x.ts.dt.hour
    x['date']=x.ts.dt.normalize()
    x['week']=(x.date-START).dt.days//7+1
    x['band']=np.where(x.hour.lt(4),'Night','Day')
    x['on_time']=x.delivered_minutes.le(x.promised_minutes).astype(int)
    x['arm']=x.customer_id.map(users.set_index('customer_id').experiment_group)
    x['rider']=x.hour.map(rates.set_index('hour').rider_cost_per_order)
    assert x.rider.notna().all() and x.arm.notna().all()
    x['pack']=c['packaging_cost_per_order']
    x['revenue']=c['gross_margin_on_goods']*(x.gmv-x.discount)+x.delivery_fee
    x['variable']=x.revenue-x.rider-x.pack
    n=x[x.band.eq('Night')]
    s=stores[stores.night_enabled][['city','store_id']].merge(pd.DataFrame({'date':pd.date_range(START,periods=56)}),how='cross')
    s['week']=(s.date-START).dt.days//7+1
    keys=['store_id','date']
    s=s.merge(n.groupby(keys).size().rename('orders').reset_index(),how='left',on=keys).fillna({'orders':0})
    s['fixed']=c['night_store_cost_per_store_per_night_inr']
    s['unit']=s.fixed/s.orders.replace(0,np.nan)
    assert s.orders.sum()==len(n)
    x=x.merge(s[keys+['unit']],how='left',on=keys,validate='m:1')
    x['allocated']=x.unit.where(x.band.eq('Night'),0)
    x['cm']=x.variable-x.allocated
    assert np.isclose(x.allocated.sum()+s.loc[s.orders.eq(0),'fixed'].sum(),s.fixed.sum())
    log('Zero-order store nights',s.orders.eq(0).sum(),len(s),len(s),'Keep cost in full grid for pooled results')
    log('Delivered post-launch',x.week.gt(0).sum(),len(x),x.week.gt(0).sum(),'Weeks 1 to 8 for post-launch metrics')
    return x,users,s,raw_flags,pd.DataFrame(audit,columns=['check','affected','before','after','handling']),aliases
if __name__=='__main__':
    x,u,s,r,a,b=prepare()
    print(a.to_string(index=False));print(x[x.week>0].groupby(['band','city']).agg({'cm':['size','mean','sum'],'variable':'mean','gmv':'mean','on_time':'mean'}));print(s.orders.min())
