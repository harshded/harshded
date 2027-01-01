"""Draws assets/activity-market.svg and activity-surface.svg from GitHub contributions."""
import datetime as dt,json,os,re,urllib.request as U
from pathlib import Path
USER='harshded'; A=Path(__file__).resolve().parent.parent/'assets'
def get(url,data=None,head={}):
    return U.urlopen(U.Request(url,data,{'User-Agent':USER,**head}),timeout=30).read().decode()
def fetch():
    token=os.getenv('GITHUB_TOKEN')
    if token:
        q='{user(login:"%s"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'%USER
        r=json.loads(get('https://api.github.com/graphql',json.dumps({'query':q}).encode(),{'Authorization':'bearer '+token}))
        weeks=r['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
        return [(d['date'],d['contributionCount']) for w in weeks for d in w['contributionDays']]
    page=get(f'https://github.com/users/{USER}/contributions')
    ids={i:d for d,i in re.findall(r'data-date="([\d-]+)" id="([\w-]+)"',page)}
    days=[(ids[i],0 if n=='No' else int(n.replace(',',''))) for i,n in re.findall(r'<tool-tip[^>]*for="([\w-]+)"[^>]*>(No|[\d,]+) contribution',page) if i in ids]
    return sorted(days)
days=fetch()
assert len(days)>300,'contribution data incomplete; keeping the old images'
n=[c for _,c in days]
FONT=re.search(r'<style>(.*?)@media',(A/'hero.svg').read_text(),re.S).group(1)
def T(x,y,s,size,fill='#EAF6F3',c='b',a='start'):
    return f'<text x="{x}" y="{y}" class="{c}" font-size="{size}" fill="{fill}" text-anchor="{a}">{s}</text>'
def save(name,h,body,label):
    (A/f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {h}" width="1200" height="{h}" role="img" aria-label="{label}"><style>{FONT}.in{{animation:in 1.2s ease-out}}@keyframes in{{from{{opacity:0}}}}@media (prefers-reduced-motion:reduce){{.in{{animation:none}}}}</style><rect width="1200" height="{h}" rx="20" fill="#071A1F"/>{body}</svg>')
best=run=0
for c in n:
    run=run+1 if c else 0; best=max(best,run)
# market chart: candles of the rolling 7-day total
roll=[sum(n[max(0,i-6):i+1]) for i in range(len(n))]
weeks=[roll[i:i+7] for i in range(0,len(roll),7)]
top=max(max(roll),1); Y=lambda v:460-v/top*230
b=T(36,52,'Contribution market',30,c='h')+T(1164,50,f'Updated {days[-1][0]}',18,'#9DBBB7',a='end')
for i,(v,l,col) in enumerate([(sum(n),'contributions in a year','#3EE6B5'),(sum(1 for c in n if c),'active days','#FFC857'),(best,'day best streak','#FF7A6B'),(max(n),'most in one day','#6BB8FF')]):
    x=36+i*285; b+=T(x,116,f'{v:,}',38,col,'h')+T(x,144,l,18,'#9DBBB7')
for k in range(3):
    v=round(top*k/2); b+=f'<path d="M36 {Y(v)}H1120" stroke="#fff" stroke-opacity=".08"/>'+T(1164,Y(v)+5,v,16,'#9DBBB7',a='end')
b+='<g>'
for i,w in enumerate(weeks):
    x=44+i*20.3; o,c=w[0],w[-1]; col='#3EE6B5' if c>=o else '#FF7A6B'
    b+=f'<path d="M{x+6} {Y(max(w))}V{Y(min(w))}" stroke="{col}" stroke-width="2"/><rect x="{x}" y="{Y(max(o,c))}" width="12" height="{max(3,abs(Y(o)-Y(c)))}" rx="2" fill="{col}"/>'
b+='</g>'+T(36,498,'Weekly candles of the 7-day running total. Green closed level or higher, red closed lower.',18,'#9DBBB7')
save('activity-market',520,b,f'{sum(n)} contributions in the last year, best streak {best} days')
# 3D surface: weeks across, weekdays deep
pad=(dt.date.fromisoformat(days[0][0]).weekday()+1)%7
cells=[0]*pad+n; cells+=[0]*(-len(cells)%7)
g=[cells[i:i+7] for i in range(0,len(cells),7)]
peak=max(max(n),1)
def P(w,d): 
    z=(g[w][d]/peak)**.5
    return (70+w*18+d*22, 250+d*24-w*1.2-z*150), z
b=T(36,52,'Activity surface',30,c='h')+T(36,86,'Each peak is a busy day. Weeks run left to right, Sunday at the back, Saturday in front.',18,'#9DBBB7')+'<g>'
for d in range(6):
    for w in range(len(g)-1):
        q=[P(w,d),P(w+1,d),P(w+1,d+1),P(w,d+1)]
        z=max(v for _,v in q)
        col='#FFC857' if z>.75 else '#3EE6B5' if z>.3 else '#1C7C72' if z>0 else '#0F3A3F'
        pts=' '.join(f'{x:.0f},{y:.0f}' for (x,y),_ in q)
        b+=f'<polygon points="{pts}" fill="{col}" fill-opacity=".92" stroke="#7FF5D4" stroke-opacity=".35"/>'
save('activity-surface',430,b+'</g>','3D surface of daily GitHub contributions over the last year')
