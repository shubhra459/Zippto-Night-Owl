from prepare import prepare,OUT
import sqlite3,re
import pandas as pd
import numpy as np
from scipy.stats import norm,binomtest,chi2_contingency
from pathlib import Path
def write(df,name):
    df.to_csv(OUT/(name+'.csv'),index=False,float_format="%.12g")
def queries(x,u,s,r):
    db=sqlite3.connect(':memory:')
    for frame,name in [(x.drop(columns=['date','ts']), 'orders'),(u,'users'),(s.drop(columns='date'),'grid'),(r,'raw')]:
        frame.to_sql(name,db,index=False,chunksize=5000)
    db.execute('CREATE VIEW post AS SELECT * FROM orders WHERE week>0')
    parts=re.split(r'^-- (Q\d+ .+)$',Path('answers.sql').read_text(),flags=re.M)
    rows=[]
    for label,sql in zip(parts[1::2],parts[2::2]):
        result=pd.read_sql_query(sql,db)
        answer=' | '.join(', '.join(f'{k}={v}' for k,v in row.items()) for row in result.to_dict('records'))
        print(label,answer)
        rows.append([label,answer,sql.strip()])
    assert len(rows)==12
    write(pd.DataFrame(rows,columns=['Question','Answer','SQL']),'answers')
    db.close()
def econ(d,s,keys):
    df=d.groupby(keys).agg(orders=('gmv','size'),gmv=('gmv','sum'),discount=('discount','sum'),fees=('delivery_fee','sum'),refunds=('refund','sum'),revenue=('revenue','sum'),rider=('rider','sum'),pack=('pack','sum'),variable=('variable','sum'))
    cost=s.assign(band='Night').groupby(keys).agg(store_nights=('fixed','size'),fixed=('fixed','sum'))
    df=df.join(cost,how='outer').fillna(0)
    df['cm']=df.variable-df.fixed
    df['cm_order']=df.cm/df.orders.replace(0,np.nan)
    df['cm_order_refund_sensitivity']=(df.cm-.22*df.refunds)/df.orders.replace(0,np.nan)
    df['orders_per_store_night']=df.orders/df.store_nights.replace(0,np.nan)
    df['break_even_orders_per_store_night']=2300/(df.variable/df.orders)
    df.loc[df.store_nights==0,'break_even_orders_per_store_night']=np.nan
    return df.reset_index()
def stats(post,x,u):
    arm=u.set_index('customer_id').experiment_group
    f=arm.eq('free_delivery').to_numpy()
    tab=pd.crosstab(u.city,u.experiment_group)
    write(tab.reset_index(),'assignment')
    rows=[]
    def compare(window,metric,y,den=None):
        v=np.asarray(y,dtype=float)
        w=np.ones(len(v)) if den is None else np.asarray(den,dtype=float)
        def mean_var(i):
            b=v[i].sum()/w[i].sum()
            return b,((v[i]-b*w[i])/w[i].mean()).var(ddof=1)/i.sum()
        a,va=mean_var(f);b,vb=mean_var(~f)
        se=np.sqrt(va+vb);dif=a-b
        rows.append([window,metric,a,b,dif,dif-1.96*se,dif+1.96*se,2*norm.sf(abs(dif/se))])
        if window=='8 weeks' and metric=='night orders/user':
            sl=np.sqrt(va/a**2+vb/b**2)
            rows.append([window,'relative lift %',np.nan,np.nan,100*(a/b-1),100*(a/b*np.exp(-1.96*sl)-1),100*(a/b*np.exp(1.96*sl)-1),2*norm.sf(abs(dif/se))])
    def agg(d):
        return d.groupby('customer_id').agg(n=('gmv','size'),gmv=('gmv','sum'),cm=('cm','sum'),var_cm=('variable','sum')).reindex(arm.index,fill_value=0)
    pre=agg(x[x.week<=0]);compare('baseline','orders/user',pre.n);compare('baseline','GMV/user',pre.gmv)
    day=agg(post[post.band=='Day'])
    compare('8 weeks','day orders/user',day.n)
    compare('8 weeks','all-hours variable CM/user',agg(post).var_cm)
    n=post[post.band=='Night']
    assert n.delivery_fee.eq(n.arm.map({'free_delivery':0,'control':25})).all()
    total=agg(n)
    for label,d in [('8 weeks',total)]+[(str(i),agg(n[n.week==i])) for i in range(1,9)]:
        compare(label,'conversion %',100*(d.n>0))
        compare(label,'night orders/user',d.n)
        compare(label,'AOV',d.gmv,d.n)
        compare(label,'variable CM/user',d.var_cm)
        compare(label,'allocated CM/user',d.cm)
        compare(label,'allocated CM/order',d.cm,d.n)
    early=agg(n[n.week<=4]); late=agg(n[n.week>4])
    compare('late minus early','change in 4-week effect',late.n-early.n)
    res=pd.DataFrame(rows,columns=['window','metric','free','control','difference','lo95','hi95','p'])
    write(res,'experiment')
    print('SRM, city',binomtest(f.sum(),len(f)).pvalue,chi2_contingency(tab)[1])
    write(pd.DataFrame([{'free':f.sum(),'control':(~f).sum(),'split_p':binomtest(f.sum(),len(f)).pvalue,'city_p':chi2_contingency(tab)[1]}]),'balance')
    print(res[~res.window.str.isnumeric() | (res.metric=='night orders/user')].to_string(index=False))
    assoc=pd.DataFrame({'night_buyer':total.n.gt(0),'day':day.n,'pre':pre.n}).groupby('night_buyer').agg(users=('day','size'),pre_day_mean=('pre','mean'),post_day_mean=('day','mean')).reset_index()
    print(assoc);write(assoc,'day_association')
def main():
    OUT.mkdir(exist_ok=True)
    x,u,s,r,a,b=prepare()
    write(a,'quality');write(b,'cities')
    queries(x,u,s,r)
    d=x[x.week>0];stats(d,x,u)
    from extras import build
    build(d)
    for keys,name in [(['band'],'economics'),(['band','city'],'by_city'),(['band','city','week'],'by_week'),(['band','city','store_id'],'stores')]:
        t=econ(d,s,keys);write(t,name)
        if name=='economics':print(t.T)
    print(d[d.band=='Night'].groupby('week').size())
if __name__=='__main__':main()
