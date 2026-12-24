"""Night Owl visual components. All interpolated values come from project data."""
import streamlit as st
import base64
from random import Random

def skyline():
    rng=Random(31)
    shapes=['<circle cx="331" cy="77" r="72" fill="#d7ffce" opacity=".08"/>',
            '<circle cx="331" cy="77" r="51" fill="#ffe6a1"/>']
    for _ in range(47):
        x,y=rng.randrange(18,470),rng.randrange(5,123)
        shapes.append(f'<circle cx="{x}" cy="{y}" r="{rng.choice([.7,1,1.4])}" fill="#ebf9f7" opacity=".65"/>')
    for i,color in enumerate(['#3e807c','#21575e','#103645']):
        x=0
        while x<490:
            w=rng.randint(18,48)
            y=rng.randrange(61+i*36,146+i*14)+max(0,100-x//2)
            shapes.append(f'<path d="M{x} 200V{y}h{w}V200" fill="{color}"/>')
            if rng.random()<.45: shapes.append(f'<path d="M{x+8} {y}v-9h9v9" fill="{color}"/>')
            for a in range(x+5,x+w-4,7):
                for b in range(y+7,195,9):
                    if rng.random()<.28:
                        shapes.append(f'<rect x="{a}" y="{b}" width="3" height="4" fill="{rng.choice(["#ffe4a4","#8ad3bd"])}" opacity=".75"/>')
            x+=w+2
    shapes.append('<path d="M25 194 C155 145 123 47 246 106 S372 162 430 103" stroke="#f6cf7d" fill="none" stroke-width="2" stroke-dasharray="4 6"/><path d="M430 108Q397 71 430 70Q463 71 430 108" fill="#ffab77"/><circle cx="430" cy="84" r="6" fill="#143b48"/>')
    svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 200">'+''.join(shapes)+'</svg>'
    return base64.b64encode(svg.encode()).decode()

def styles():
    st.html("""<style>
    .stMainBlockContainer{max-width:1530px;padding:3.65rem clamp(1rem,3vw,3.6rem) 5rem}
    [data-testid=stSidebar]{border-right:1px solid #879b942d}
    [data-testid=stSidebarUserContent]{padding-top:1rem}
    [data-testid=stSidebar] [data-baseweb=select]>div{border:1px solid #9ab5ae66;border-radius:10px}
    [data-testid=stSidebar] label p{font-weight:600;font-size:13px}
    .brand{display:flex;align-items:center;gap:10px;font-size:24px;letter-spacing:-1px;font-weight:800;margin-bottom:20px}
    .brand b{display:grid;place-content:center;width:39px;height:39px;border-radius:13px;background:#0b615a;color:#fff2b0;font-size:25px}
    .cap{font-size:11px;letter-spacing:1.55px;font-weight:750;text-transform:uppercase;color:#56746e}
    .head{display:flex;align-items:center;justify-content:space-between;gap:7px;flex-wrap:wrap}
    .head strong{font-size:23px;letter-spacing:-.8px}
    .head span{font-size:12px;font-weight:600}
    .stTabs [data-baseweb=tab-list]{gap:clamp(12px,2vw,32px)}
    .stTabs [data-baseweb=tab] p{font-weight:600;font-size:14px}
    .scene{background:linear-gradient(110deg,#102b40 5%,#103c4c 53%,#197368);position:relative;isolation:isolate;overflow:hidden;border-radius:19px;color:#fff;padding:26px 28px;min-height:176px}
    .scene:before{content:"";position:absolute;inset:0;background:url("data:image/svg+xml;base64,SKY") right bottom / auto 100% no-repeat;z-index:-1;mask-image:linear-gradient(90deg,transparent 40%,black 75%)}
    .scene .cap{color:#a9e9d2}
    .scene strong{display:block;font-size:clamp(27px,3vw,42px);letter-spacing:-1.2px;line-height:1.17;margin:12px 0 9px;max-width:65%}
    .scene small{display:block;font-size:14px;color:#e3f0ed;max-width:62%;line-height:1.5}
    .scene em{color:#ffca9d;font-style:normal}
    .scene .gain{color:#98f3c2}
    [data-testid=stMetric],[data-testid=stVerticalBlockBorderWrapper]:has(>div>div>div .panel){background:white;border-radius:15px!important;border:1px solid #dce6e1!important;box-shadow:0 3px 7px #102b4005;color:#16333a}
    [data-testid=stMetric]{padding:14px 17px!important;color:#123843}
    [data-testid=stMetricLabel] p{color:#45635e!important;font-weight:600!important;font-size:13px!important}
    [data-testid=stMetricValue]{font-weight:700!important;font-size:clamp(20px,2.1vw,31px)!important;letter-spacing:-.7px;color:#123843!important}
    [data-testid=stMetricValue] div{white-space:normal;overflow-wrap:anywhere}
    .panel{font-weight:720;font-size:18px;letter-spacing:-.3px;margin-bottom:2px}
    .ledger{display:flex;justify-content:space-between;gap:10px;font-size:14px;padding:9px 0;border-bottom:1px solid #99aba938;font-variant-numeric:tabular-nums}
    .ledger:last-child{font-weight:700;border:0}
    .sub{font-size:13px;opacity:.8;margin-top:5px}
    .tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
    .tiles div{background:#e3f1eb;color:#14463f;border-radius:14px;padding:16px;font-size:14px}
    .tiles b{display:block;font-size:26px;letter-spacing:-.8px}
    @media(max-width:760px){
    .scene{padding:19px;min-height:158px}.scene:before{opacity:.55;background-size:auto 65%;background-position:right -56px bottom;mask-image:linear-gradient(90deg,transparent 45%,black)}
    .scene strong{max-width:100%;font-size:26px}.scene small{max-width:77%;font-size:13px}.tiles{grid-template-columns:1fr}
    .st-key-kpis [data-testid=stColumn]{min-width:0!important;width:calc(33% - 6px)!important;flex:1 1 0!important}
    .st-key-kpis [data-testid=stHorizontalBlock]{gap:6px!important;flex-wrap:nowrap}
    [data-testid=stMetric]{padding:8px 6px!important}
    [data-testid=stMetricValue]{font-size:clamp(14px,4.1vw,20px)!important;letter-spacing:-.3px}
    [data-testid=stMetricLabel] p{font-size:11px!important}
    .stTabs [data-baseweb=tab] p{font-size:13px}
    }
    </style>""".replace('SKY',skyline()))

def banner(scope,margin,row):
    verb='loss' if margin<0 else 'gain' if margin>0 else 'break-even'
    kind='gain' if margin>=0 else ''
    st.html(f'<section class="scene"><div class="cap">{scope}</div><strong><em class="{kind}">₹{abs(margin):,.2f} {verb}</em> per order</strong><small>Each order contributes ₹{row.variable/row.Orders:.2f} before store costs. Night staffing and operations cost ₹{row.allocated/row.Orders:.2f} per order in this selection.</small></section>'.replace('Night staffing and operations','Night store costs').replace('costs cost','costs average'))

def tiles(*pairs):
    st.html('<div class="tiles">'+''.join(f'<div>{label}<b>{value}</b></div>' for label,value in pairs)+'</div>')
