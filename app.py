from pathlib import Path
import streamlit as st
import pandas as pd
import altair as alt
from datetime import date,timedelta

st.set_page_config(page_title="Night Owl | Zippto",page_icon="🌙",layout="wide")
from design import styles,banner,tiles
styles()
def compact(n):
    for size,unit in [(1e7,'Cr'),(1e5,'L'),(1e3,'K')]:
        if n>=size:return f'₹{n/size:.2f} {unit}'
    return f'₹{n:.2f}'
@st.cache_data
def load(name):
    return pd.read_csv(Path(__file__).parent/'report'/(name+'.csv'))
data=load('dashboard')
def view(city='All',store='All',band='All',arm='All',week=0):
    d=data
    for col,val in zip(['city','store_id','band','arm','week'],[city,store,band,arm,week]):
        if val is None: d=d[d[col].ne(0 if col=='week' else 'All')]
        else: d=d[d[col]==val]
    d=d.copy()
    d['AOV']=d.gmv/d.orders
    d['Margin/order']=d.cm/d.orders
    d['Repeat %']=100*d.repeaters/d.buyers
    d['On time %']=100*d.on_time/d.orders
    d['Refund %']=100*d.refund/d.gmv
    return d.rename(columns={'orders':'Orders','gmv':'GMV','city':'City','store_id':'Store','week':'Week'})
with st.sidebar:
    st.html('<div class="brand"><b>☾</b> Zippto</div><div class="cap">Filter deliveries</div>')
    city=st.selectbox('City',sorted(data.city.unique()))
    band=st.selectbox('Hour band (IST)',['Night','Day','All'])
    week=st.selectbox('Launch week',range(9),format_func=lambda w:'All weeks' if not w else f"W{w} · {(date(2026,9,28)+timedelta(weeks=w-1)):%d %b}")
    arm=st.selectbox('Experiment group',['All','control','free_delivery'],format_func=lambda a:a.replace('_',' ').capitalize())
    store=st.selectbox('Store',sorted(data[(data.city==city)&(data.band==band)].store_id.unique()))
    st.divider()
    st.caption('Select a city to open its stores. Night includes 00:00 through 03:59 IST. Only delivered orders count.')
    st.caption('Filters apply to Operations and Ask the data.')
    st.caption('Repeat = buyers with at least two orders in the current selection divided by all buyers in that selection.')
st.html('<div class="head"><strong>Night Owl</strong><span>28 Sep – 22 Nov 2026 &nbsp; · &nbsp; INR &nbsp; / &nbsp; IST</span></div>')
ops,exp,plan,ask,audit=st.tabs(['Operations','Fee experiment','Demand outlook','Ask the data','Evidence'])
with ops:
    v=view(city,store,band,arm,week)
    if v.empty:st.warning('No deliveries for this selection.')
    else:
        r=v.iloc[0]
        margin=r['Margin/order']
        scope=' · '.join([city if city!='All' else 'All cities',band if band!='All' else '24 hours','Week '+str(week) if week else '8 weeks']+([store] if store!='All' else [])+([arm.replace('_',' ')] if arm!='All' else []))
        banner(scope,margin,r)
        fields=['Orders','GMV','AOV','Margin/order','Repeat %','On time %']
        with st.container(key='kpis'):
            for col,k,fmt in zip(st.columns(3)+st.columns(3),fields,['{:,.0f}','₹{:,.0f}','₹{:,.2f}','₹{:,.2f}','{:.2f}%','{:.2f}%']):
                col.metric(k,compact(r.GMV) if k=='GMV' else fmt.format(r[k]))
        st.caption(f"Gross sales ₹{r.GMV:,.2f}  ·  Net of refunds ₹{r.net_gmv:,.2f}  ·  Total contribution ₹{r.cm:,.2f}  ·  L = lakh, Cr = crore, K = thousand")
        left,right=st.columns([1.25,1])
        with left,st.container(border=True):
            st.html('<div class="panel">Weekly performance</div>')
            metric=st.selectbox('Trend metric',fields,index=3,label_visibility='collapsed')
            trend=view(city,store,band,arm,None).sort_values('Week')
            track=alt.Chart(trend).encode(x=alt.X('Week:O',title=None,axis=alt.Axis(labelExpr="'W' + datum.label",labelAngle=0)),y=alt.Y(metric+':Q',title=None,scale=alt.Scale(zero=True)),tooltip=['Week',alt.Tooltip(metric+':Q',format=',.2f')])
            bar=track.mark_bar(cornerRadius=4,size=20).encode(color=alt.condition(alt.datum.Week==week,alt.value('#d27839'),alt.value('#118577')))
            st.altair_chart(bar.properties(height=154).configure_view(stroke=None),theme=None,use_container_width=True)
            st.caption('All eight weeks for context.'+(' Orange marks the selected week.' if week else ''))
        with right,st.container(border=True):
            st.html('<div class="panel">Inside one order</div>')
            ledger=[('Goods margin',.22*(r.GMV-r.discount)),('Delivery fee',r.delivery_fee),('Net revenue',r.revenue),('Rider',-r.rider),('Packaging',-r.pack),('Night store',-r.allocated),('Contribution',r.cm)]
            st.html('<div>'+''.join(f'<div class="ledger"><span>{k}</span><b style="color:{("#ab4523" if value<0 else "#097365")}">{"−" if value<0 else ""}₹{abs(value/r.Orders):,.2f}</b></div>' for k,value in ledger)+'</div>')
        st.caption('Goods margin is 22% of sales after discounts. Net revenue includes the delivery fee. Each night order shares its store’s nightly cost before filters are applied.')
        group='City' if city=='All' else 'Store' if store=='All' else 'Week'
        st.subheader('Breakdown by '+group.lower())
        d=view(None if group=='City' else city,None if group=='Store' else store,band,arm,None if group=='Week' and week==0 else week)
        if group!='Week':
            st.altair_chart(alt.Chart(d).mark_bar(size=17,cornerRadius=3).encode(
                y=alt.Y(group+':N',sort='-x',title=None),
                x=alt.X('Margin/order:Q',title='Contribution per order (₹)'),
                color=alt.condition(alt.datum['Margin/order']<0,alt.value('#ed8652'),alt.value('#23aa98')),
                tooltip=[group,'Orders',alt.Tooltip('Margin/order:Q',format='.2f')]).properties(height=max(110,30*len(d))),use_container_width=True)
        if group!='Week':
            d=d.sort_values('Margin/order')
            worst=d.iloc[0]
            overall=d.loc[d.cm.idxmin()]
            st.write(f"Lowest contribution per order **{worst[group]}** (₹{worst['Margin/order']:.2f}). Lowest total contribution **{overall[group]}** (₹{overall.cm:,.2f}).")
        st.dataframe(d[[group,'cm']+fields+['Refund %','buyers','repeaters']].round(2),hide_index=True,width='stretch')
        st.download_button('Download breakdown',d.to_csv(index=False),'breakdown.csv')
        st.caption('cm = total contribution in INR. Refunds affect net GMV separately. Delivery exactly at the promise counts as on time.')
        if band=='Night' and arm=='All':
            with st.container(border=True):
                st.subheader('What would it take to break even?')
                st.caption('Night only · all assigned groups · same stores, nights, order mix and per-order costs.')
                grid=load('stores' if store!='All' else 'by_city')
                grid=grid[grid.band=='Night']
                if city!='All':grid=grid[grid.city==city]
                if store!='All':grid=grid[grid.store_id==store]
                nights=int(grid.store_nights.sum())//(8 if week else 1)
                if nights and r.variable>0:
                    unit=r.variable/r.Orders
                    fixed=nights*2300
                    st.write(f"Actual **{r.Orders/nights:.1f} orders** per store-night. Break-even **{2300/unit:.1f}** at ₹{unit:.2f} contribution before store costs.")
                    pct=st.slider('Change in night orders (%)',-50,100,0,5)
                    projected=round(r.Orders*(1+pct/100))
                    st.write(f"At **{projected:,} orders**, estimated contribution is **₹{projected*unit-fixed:,.2f}** after ₹{fixed:,.0f} for {nights:,} store-nights.")
                    st.caption('Scenario only. Higher volume could change rider costs and delivery times.')
        elif band=='Night':
            st.caption('Choose All experiment groups to model break-even across shared stores.')
with exp:
    st.subheader('Free delivery boosted volume, then faded')
    st.caption('Full experiment · all 42,000 assigned users including non-buyers. Sidebar filters apply to Operations and Ask only.')
    e=load('experiment')
    tiles(('Orders per user','+14.85%'),('Conversion','+0.35 pp'),('Variable margin / user','−₹12.48'))
    st.write('**14.85% more night orders per assigned user** (95% CI 10.09% to 19.83%). Night contribution before store costs fell **₹12.48 per assigned user**.')
    st.caption('The conversion difference was +0.35 percentage points (95% CI −0.43 to +1.14). The trial did not establish a change in reach.')
    f=e[(e.metric=='night orders/user')&e.window.str.isnumeric()].copy()
    f['Week']=f.window.astype(int)
    st.line_chart(f.set_index('Week')[['free','control']],color=['#157F73','#D67B2D'])
    st.write('The extra orders fell from 29 per 1,000 assigned users in week one to roughly zero in week eight. The difference between the second and first four-week effects was −0.0477 orders per user (95% CI −0.0637 to −0.0317).')
    with st.expander('How reliable is the fee comparison?'):
        st.write('21,098 free and 20,902 control users. Checks found no clear imbalance in assignment counts (p = .341), cities (p = .492) or earlier order frequency (p = .826).')
        st.dataframe(load('assignment'),hide_index=True,width='stretch')
        st.write('The unit of analysis is the assigned customer, including zero orders. Intervals for per-order ratios use customer-level variation. Only prices were randomised. Shared stores and changing order mix complicate attribution. The trial cannot tell us how demand would respond to store closures.')
    st.caption('Night orders per assigned user. Absolute differences below are free minus control with 95% intervals. Conversion is in percentage points.')
    summary=e[~e.window.str.isnumeric()].copy()
    summary['p']=summary.p.map(lambda v:'<0.001' if v<.001 else f'{v:.3f}')
    st.dataframe(summary.round(5),hide_index=True,width='stretch')
    st.write('Use variable contribution per assigned user to evaluate the fee decision. Allocated margin shifts shared store costs between arms. AOV measures order mix. The CSV retains more precision.')
    st.download_button('Download unrounded experiment table',e.to_csv(index=False),'experiment.csv')
with plan:
    st.subheader('Four weeks at the current offer mix')
    st.caption('All cities · night only. Fixed baseline and ±10% planning scenarios, not prediction intervals.')
    fc=load('forecast')
    st.write(f"**{fc.orders.sum():,.0f} night orders** across the next four weeks if the final observed week repeats.")
    tiles(('Lower scenario','12,736'),('Baseline','14,152'),('Upper scenario','15,568'))
    hist=view('All','All','Night','All',None).set_index('Week').Orders
    line=pd.DataFrame({'Actual':hist,'Baseline':pd.concat([hist.tail(1),fc.set_index('week').orders])})
    st.line_chart(line,color=['#10776a','#c56833'],height=240)
    st.caption('Observed volume through week 8. Weeks 9–12 show the baseline forecast.')
    st.dataframe(load('forecast'),hide_index=True,width='stretch')
    st.write('Last week’s volume beat a three-week average by only 2.25 orders in mean absolute error across four one-step trials. Eight weeks cannot establish seasonality.')
    st.dataframe(load('backtest').round(1),hide_index=True)
    st.subheader('Do night buyers order more in daytime?')
    st.dataframe(load('day_association').round(4),hide_index=True)
    st.caption('Observed groups differ by just 0.002 daytime orders per customer after launch. Buyers self-select.')
with ask:
    st.subheader('Ask about this selection')
    st.caption(f'City {city} · store {store} · {band} · {arm} · week {week or "all"}. Named cities and day/night override the selection. Week and group follow the sidebar. Rule-based calculations. Try “Compare day vs night AOV in Mumbai”.')
    if v.empty:st.info('No orders match. Try a different selection.')
    else:
        def reply(q):
            q=q.lower()
            import re
            words=set(re.findall(r'[a-z]+',q))
            names=[c for c in sorted(data.city.unique()) if c!='All' and c.lower() in words]
            bands=[b for b in ['Night','Day'] if b.lower() in words]
            if words & {'loss','losses','lose','loses','losing'} and words & {'most','largest','biggest','highest','worst','least','smallest'}:
                if not ('per' in words or '/order' in q):
                    q='total contribution '+q
                if words & {'least','smallest'}:
                    words.discard('least')
                    words.add('highest')
                else:
                    words.add('lowest')
            if ('total' in words and words & {'margin','loss','profit','contribution'}) or 'total losses' in q:
                q='total contribution '+q
            if 'week' in words or 'control' in words or 'free' in words or re.search(r'\bw[1-8]\b',q):
                return 'Use the week and experiment filters first, then ask for a metric. The Fee experiment tab compares the two groups.'
            if 'most negative' in q:q=q.replace('most negative','lowest');words.add('lowest')
            rank=bool(words & {'best','worst','rank','highest','lowest','most','fewest','least'})
            comparing=rank or len(names)>1 or len(bands)>1 or 'compare' in words or 'vs' in words
            if comparing or names or bands:
                if store!='All':
                    return 'Choose All stores for comparisons or ask about the selected store without naming a city or band.'
                if len(bands)>1 and (rank or len(names)>1):
                    return 'Compare cities within one band or compare day and night within one city.'
                metric='Margin/order'
                for term,k in [('total contribution','cm'),('repeat','Repeat %'),('refund','Refund %'),('on time','On time %'),('on-time','On time %'),('net gmv','net_gmv'),('gmv','GMV'),('aov','AOV'),('average order value','AOV'),('margin','Margin/order'),('orders','Orders')]:
                    if term in q:
                        metric=k
                        break
                if not comparing and not any(w in q for w in ['margin','profit','loss','gmv','orders','aov','repeat','refund','on time','on-time','average order value']):
                    return 'Please specify orders, margin per order, repeat, refunds, on-time rate, GMV or AOV.'
                locations=names or (list(sorted(set(data.city)-{'All'})) if comparing and len(bands)<2 else [city])
                results=[]
                for place in locations:
                    for period in bands or [band]:
                        subset=view(place,'All',period,arm,week)
                        if not subset.empty:
                            results.append((place,period,float(subset.iloc[0][metric])))
                reverse=not bool(words & {'worst','lowest','fewest','least'})
                if 'Refund' in metric and words & {'best','worst'}:reverse=not reverse
                def show(val):
                    if metric=='Orders':return f'{val:,.0f}'
                    if '%' in metric:return f'{val:.2f}%'
                    return f'₹{val:,.2f}'
                ordered=sorted(results,key=lambda t:t[2],reverse=reverse)
                return f"**{'Total contribution' if metric=='cm' else metric}** · group {arm} · week {week or 'all'}"+''.join(f"\n\n- {loc} · {period} · {show(value)}" for loc,period,value in ordered)
            if 'why' in words and not words & {'margin','cost','loss','profit','contribution'}:
                return 'These tables cannot establish the cause. Ask for a metric or use the Fee experiment tab for the randomised comparison.'
            if 'why' in q or 'cost' in q:
                return f"Each order brings ₹{r.revenue/r.Orders:.2f} in revenue. Rider and packaging cost ₹{(r.rider+r.pack)/r.Orders:.2f}, leaving ₹{r.variable/r.Orders:.2f}. Store costs take ₹{r.allocated/r.Orders:.2f}, leaving ₹{margin:.2f}."
            if 'break' in q:
                if band!='Night' or arm!='All':return 'Select Night and All experiment groups to estimate break-even.'
                return f"At the current mix, ₹2,300 divided by ₹{r.variable/r.Orders:.2f} gives {2300*r.Orders/r.variable:.1f} orders per store-night." if r.variable>0 else 'No volume covers fixed costs at this unit margin.'
            options=[(['repeat'],f"{int(r.repeaters):,} of {int(r.buyers):,} buyers repeated ({r['Repeat %']:.2f}%)."),(['refund'],f"Refunds were ₹{r.refund:,.2f} or {r['Refund %']:.2f}% of GMV."),(['margin','profit','los','contribution'],f"Contribution was ₹{r.cm:,.2f}, or ₹{margin:,.2f} per order after ₹{r.allocated:,.2f} of store costs."),(['net gmv'],f'Net GMV was ₹{r.net_gmv:,.2f}.'),(['gmv'],f'Gross GMV was ₹{r.GMV:,.2f}.'),(['time'],f"On time: {r['On time %']:.2f}%."),(['aov','average'],f'AOV was ₹{r.AOV:,.2f}.'),(['order'],f'{int(r.Orders):,} delivered orders.')]
            return next((a for keys,a in options if any(k in q for k in keys)),'Try orders, GMV, AOV, margin, refunds, repeat or on-time.')
        prompts=['Why this margin?', 'Rank cities', 'Break-even volume']
        choice=next((p for p,clicked in zip(prompts,[col.button(p) for col,p in zip(st.columns(3),prompts)]) if clicked),None)
        scope=(city,store,band,arm,week)
        if st.session_state.get('chat_scope')!=scope:
            st.session_state.chat_scope=scope
            st.session_state.thread=[]
        q=st.chat_input('Ask about one metric') or choice
        if q:st.session_state.thread=(st.session_state.thread+[(q,reply(q))])[-5:]
        for question,answer in st.session_state.thread:
            st.chat_message('user').text(question)
            st.chat_message('assistant').write(answer)

with audit:
    st.subheader('From raw orders to the decision')
    st.caption('Full v1.1 analysis · independent of sidebar filters')
    folder=Path(__file__).parent/'report'
    for col,(title,filename) in zip(st.columns(3),[('CFO memo','CFO_Memo.pdf'),('Full report','Zippto_Report.pdf'),('12 answers + SQL','answers.csv')]):
        col.download_button(title,(folder/filename).read_bytes(),file_name=filename,mime='application/pdf' if filename.endswith('pdf') else 'text/csv')
    tiles(('Raw records','340,249'),('Delivered','316,981'),('Since launch','173,726'))
    st.write('**340,249 raw rows → 316,981 deliveries → 173,726 after launch.** Diagnostics overlap. Only duplicate, test, refund and cancellation exclusions reduce the full-period count.')
    st.dataframe(load('quality'),hide_index=True,width='stretch')
    st.subheader('City economics')
    st.caption('Fixed costs include every enabled store-night. The refund sensitivity deducts an additional 22% of refunds from contribution.')
    st.dataframe(load('by_city').round(2),hide_index=True,width='stretch')
    st.subheader('Check the SQL')
    for item in load('answers').itertuples():
        with st.expander(item.Question):
            st.text(item.Answer)
            st.code(item.SQL,language='sql')
