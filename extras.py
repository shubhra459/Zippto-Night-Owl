"""Small dashboard extract. Retain no customer identifiers. Only predefined filter combinations."""
from prepare import OUT
import numpy as np
import pandas as pd
from itertools import product
def build(post):
    tables=[]
    for dims in product([False,True],repeat=3):
        keys=[k for k,b in zip(['week','arm','band'],dims) if b]
        for geo in [[],['city'],['city','store_id']]:
            k=keys+geo+['scope']
            g=post.assign(scope='post').groupby(k,observed=True)
            out=g[['gmv','net_gmv','cm','variable','on_time','refund','discount','delivery_fee','rider','pack','allocated','revenue']].sum()
            out['orders']=g.size()
            freq=g.customer_id.value_counts()
            out['buyers']=g.customer_id.nunique()
            out['repeaters']=freq.ge(2).groupby(level=list(range(len(k)))).sum()
            tables.append(out.reset_index())
    cube=pd.concat(tables,ignore_index=True)
    cube['week']=cube.week.fillna(0).astype(int)
    cube=cube.fillna('All')
    assert (cube.repeaters<=cube.buyers).all()
    cube.to_csv(OUT/'dashboard.csv',index=False,float_format='%.8f')
    series=post[post.band=='Night'].groupby('week').size().to_numpy()
    predictions=[]
    for t in range(4,len(series)):
        predictions.append([t+1,series[t],series[t-1],series[t-3:t].mean()])
    bt=pd.DataFrame(predictions,columns=['week','actual','last','ma3'])
    bt.to_csv(OUT/'backtest.csv',index=False)
    print('MAE',bt[['last','ma3']].sub(bt.actual,axis=0).abs().mean())
    base=series[-1]
    fc=pd.DataFrame({'week':range(9,13),'start':pd.date_range('2026-11-23',periods=4,freq='7D'),'orders':np.round(base),'low_scenario':np.round(base*.9),'high_scenario':np.round(base*1.1)})
    fc.to_csv(OUT/'forecast.csv',index=False)
