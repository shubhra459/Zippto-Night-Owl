"""Reconcile the published filters without downloading private order data."""
import numpy as np
import pandas as pd

d = pd.read_csv('report/dashboard.csv')
keys = ['city','store_id','week','arm','band']
assert len(d)==2349 and not d.duplicated(keys).any()
def check(a,b):
    np.testing.assert_allclose(a,b,rtol=0,atol=0.0001)
check(d.revenue,.22*(d.gmv-d.discount)+d.delivery_fee)
check(d.variable,d.revenue-d.rider-d.pack)
check(d.cm,d.variable-d.allocated)
check(d.net_gmv,d.gmv-d.refund)
assert (d.orders>=d.buyers).all() and (d.buyers>0).all()
assert d.repeaters.between(0,d.buyers).all() and d.on_time.between(0,d.orders).all()
# Unique customers can appear in multiple segments. Only add flows and order counts.
cols=['orders','gmv','net_gmv','discount','delivery_fee','revenue','rider','pack',
      'allocated','variable','cm','on_time','refund']
for key in keys:
    f=d
    if key=='city': f=d[d.store_id=='All']
    if key=='store_id': f=d[d.city!='All']
    total=f[key].eq(0 if key=='week' else 'All')
    rest=[k for k in keys if k!=key]
    target=f[total].set_index(rest)[cols].sort_index()
    actual=f[~total].groupby(rest)[cols].sum().sort_index()
    assert actual.index.equals(target.index),key
    check(actual,target)
for report,group in [('stores',['city','band','store_id']),('by_city',['city','band'])]:
    source=pd.read_csv('report/'+report+'.csv').set_index(group).sort_index()
    mask=(d.store_id!='All') if report=='stores' else (d.store_id=='All')
    rows=d[mask & (d.city!='All') & (d.week==0) & (d.arm=='All') & (d.band!='All')].set_index(group).sort_index()
    assert rows.index.equals(source.index)
    for k in ['cm','orders','gmv','revenue','rider','pack','variable']:check(rows[k],source[k])
    check(rows.allocated,source.fixed)
print(len(d),'filter rows passed. All five dimensions, city and store tables reconciled.')
