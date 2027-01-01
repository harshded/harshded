"""Draws assets/city.svg and fish.svg from GitHub contributions."""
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
def T(x,y,s,size,fill='#F2F2F0',c='b',a='start'):
    return f'<text x="{x}" y="{y}" class="{c}" font-size="{size}" fill="{fill}" text-anchor="{a}">{s}</text>'
def save(name,h,body,label,css=''):
    (A/f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {h}" width="1200" height="{h}" role="img" aria-label="{label}"><style>{FONT}{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><rect x="1" y="1" width="1198" height="{h-2}" rx="16" fill="#101114" stroke="#26282E" stroke-width="2"/>{body}</svg>')
pad=(dt.date.fromisoformat(days[0][0]).weekday()+1)%7
cells=[(pad+i,c) for i,c in enumerate(n)]
peak=max(max(n),1)
# city: one lot per day, a building where there was work
def poly(pts,fill): return '<polygon points="'+' '.join(f'{x:.0f},{y:.0f}' for x,y in pts)+f'" fill="{fill}"/>'
b=T(36,52,'Contribution city',28,c='h')+T(1164,50,f'{sum(n):,} contributions in the last year',18,'#96989F',a='end')
for i,c in sorted(cells,key=lambda t:(t[0]//7)*5+(t[0]%7)*11):
    w,d=divmod(i,7); x=130+w*19-d*14; y=170+w*5+d*11
    h=12+120*(c/peak)**.5 if c else 0
    q=[(x,y),(x+15,y+4),(x+4,y+13),(x-11,y+9)]
    up=[(px,py-h) for px,py in q]
    if c:
        b+=poly([q[3],q[2],up[2],up[3]],'#7563C4')+poly([q[2],q[1],up[1],up[2]],'#55478F')+poly(up,'#CFC2FF')
    else: b+=poly(q,'#1E2026')
save('city',540,b,f'3D city of {sum(n)} contributions')
# fish tank: food sits in empty days and disappears as the fish passes
S=49; X=lambda w:52+w*21; Y=lambda d:96+d*26
cols=max(i//7 for i,_ in cells)+1
b=T(36,52,'Fish tank',28,c='h')+T(1164,50,'Empty days are food. Working days stay.',18,'#96989F',a='end')
for i,c in cells:
    w,d=divmod(i,7)
    if c: b+=f'<rect x="{X(w)-7}" y="{Y(d)-7}" width="14" height="14" rx="3" fill="#B9A7FF"/>'
    else:
        frac=w/(cols-1); t=(d+(frac if d%2==0 else 1-frac))*S/7
        b+=f'<circle class="f" style="animation-delay:{t:.2f}s" cx="{X(w)}" cy="{Y(d)}" r="3" fill="#6C6E76"/>'
keys=''
for d in range(7):
    a,z=(0,cols-1) if d%2==0 else (cols-1,0); face=1 if d%2==0 else -1
    for p,w in [(d*100/7,a),((d+1)*100/7-.01,z)]:
        keys+=f'{p:.2f}%{{transform:translate({X(w)}px,{Y(d)}px) scaleX({face})}}'
b+='<g class="swim"><path d="M-14 0L-27-10V10Z" fill="#F2A27A"/><ellipse rx="17" ry="10" fill="#F2A27A"/><circle cx="9" cy="-3" r="2.5" fill="#101114"/></g>'
css=f'.f{{animation:eat {S}s linear infinite}}@keyframes eat{{0%,96%{{opacity:0}}100%{{opacity:1}}}}.swim{{transform:translate({X(0)}px,{Y(0)}px);animation:go {S}s linear infinite}}@keyframes go{{{keys}}}'
save('fish',290,b,'Animated fish tank made from the contribution graph',css)
