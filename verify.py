"""Independent stdlib pass, using the last copy of each ID, city aliases and integer paise."""
import csv,datetime as dt,collections as co,math
from decimal import Decimal
def read(file):
    with open(file+'.csv',encoding='utf8') as f: yield from csv.DictReader(f)
def money(x):return int(Decimal(x)*100)
def verify():
    aliases={'Bombay':'Mumbai','Bangalore':'Bengaluru','BLR':'Bengaluru','Gurgaon':'Gurugram','Hyd':'Hyderabad'}
    arm={x['customer_id']:x['experiment_group'] for x in read('data/experiment_assignment')}
    ids={};utc=raw=0
    for x in read('data/orders'):
        raw+=1;utc+=x['created_at'].endswith('Z')
        ids[x['order_id']]=x
    ref={k[:-2]:-money(x['gmv']) for k,x in ids.items() if x['status']=='REFUNDED'}
    stats=co.defaultdict(co.Counter);city=co.Counter();night=co.Counter();count=co.Counter();users=co.Counter(arm.values());total=0
    for k,x in ids.items():
        if x['status']!='DELIVERED' or x['is_test']=='True':continue
        total+=1
        time=dt.datetime.fromisoformat(x['created_at'].replace('Z','+00:00'))
        if time.tzinfo:time=time.astimezone(dt.timezone(dt.timedelta(hours=5,minutes=30)))
        if time.date()<dt.date(2026,9,28):continue
        h=time.hour;band='Night' if h<=3 else 'Day';c=aliases.get(x['city'].strip(),x['city'].strip().title())
        g=money(x['gmv']);r=ref.get(k,0);city[c]+=g-r
        rider=58 if h<4 else 42 if h in [4,5,22,23] else 34
        cm=(g-money(x['discount']))*22+money(x['delivery_fee'])*100-(rider+7)*10000
        stats[band].update(n=1,g=g,r=r,cm=cm,ok=float(x['delivered_minutes'])<=int(x['promised_minutes']))
        if h<4:
            stats[c].update(n=1,cm=cm)
            night[x['customer_id']]+=1;count[arm[x['customer_id']]]+=1
    a=[x['Answer'] for x in read('report/answers')]
    def check(i,*tokens):
        for token in tokens:assert token in a[i-1],(i,token,a[i-1])
    check(1,f'delivered={total}')
    assert a[1]==' | '.join(f'city={k}, net_gmv_inr={v/100}' for k,v in city.most_common())
    check(3,'night_pct='+str(round(100*sum(night.values())/sum(stats[b]['n'] for b in ['Day','Night']),4)))
    for band in ['Night','Day']:
        v=stats[band];n=v['n'];cost=2300*16*56 if band=='Night' else 0
        for i,label,value,digits in [(4,'aov_inr',v['g']/100/n,2),(5,'on_time_pct',100*v['ok']/n,4),(6,'cm_inr',(v['cm']/10000-cost)/n,4),(9,'refund_pct',100*v['r']/v['g'],4)]:
            check(i,f'band={band}, {label}={round(value,digits)}')
    low,c=min(((stats[c]['cm']/10000-2300*4*56)/stats[c]['n'],c) for c in city)
    check(7,f'city={c}, cm_inr={round(low,4)}')
    reps=sum(n>1 for n in night.values())
    check(8,f'buyers={len(night)}, repeaters={reps}, repeat_pct={round(100*reps/len(night),4)}')
    check(10,f'duplicates={raw-len(ids)}');check(11,f'utc_rows={utc}')
    f=count['free_delivery']/users['free_delivery'];b=count['control']/users['control']
    check(12,f'free={round(f,6)}, control={round(b,6)}, lift_pct={round(100*(f/b-1),4)}')
    print('All 12 SQL answers reconciled using a separate raw-file pass.')
if __name__=='__main__':verify()
