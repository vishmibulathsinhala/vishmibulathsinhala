import os,json,subprocess,math
from pathlib import Path
from datetime import datetime,timezone,timedelta

def render(weeks, label='', frame=None):
    weeks=weeks[-26:]
    counts=[d['contributionCount'] for w in weeks for d in w]
    peak=max(counts,default=0)
    title=label or f'{sum(counts):,} contributions'
    svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="365" viewBox="0 0 1100 365">
<style>
@keyframes pulse{0%,100%{opacity:0} 6%{opacity:.85} 19%{opacity:0}}
@media (prefers-reduced-motion:reduce){.beam{animation:none!important}}
</style>
<rect width="1100" height="365" rx="20" fill="#0d1932"/>
<g font-family="Arial,sans-serif">
<text x="40" y="42" fill="#6cebdc" font-size="16" letter-spacing="3">GITHUB  /  26 WEEKS</text>''',
    f'<text x="38" y="86" font-size="34" font-weight="bold" fill="#ffffff">{title}</text>',
    '<text x="1055" y="46" text-anchor="end" font-size="18" fill="#bfd5ee">Each column represents one day</text>']
    colors=[('#213957','#152b47','#192e49'),('#556cdf','#3548a3','#283883'),('#469ff0','#2169bd','#254d91'),('#16c9ca','#12899b','#086376'),('#68ffe0','#17c6b6','#11968e')]
    for i,c in enumerate(colors):
        svg.append(f'<rect x="{871+i*26}" y="68" width="20" height="10" rx="3" fill="{c[0]}"/>')
    svg.append('<g fill="#bfd5ee" font-size="15"><text x="832" y="79">Less</text><text x="1007" y="79">More</text></g>')
    for i,w in enumerate(weeks):
        for j,d in enumerate(w):
            n=d['contributionCount']
            weight=math.log1p(n)/math.log1p(peak or 1)
            h=3+round(78*weight)
            x=151+i*35-j*17
            y=190+j*20
            a,b,c=colors[math.ceil(weight*4)]
            top=f'M{x} {y-h-9}l16 8 -16 8 -16 -8Z'
            svg.append(f'<path fill="{b}" d="M{x-16} {y-h-1}l16 8v{h}l-16 -8Z"/><path fill="{c}" d="M{x} {y-h+7}l16 -8v{h}l-16 8Z"/><path fill="{a}" d="{top}"/>')
            delay=(i+j*.24)*.23
            phase=((frame or 0)-delay)%8
            opacity=0 if frame is None else max(0,min(phase/.48,(1.52-phase)/1.04))*(.85 if n else .22)
            svg.append(f'<path class="beam" fill="{"white" if n else "#477397"}" opacity="{opacity:.3f}" style="animation:pulse 8s linear {delay-8:.2f}s infinite" d="{top}"/>')
    if weeks:
        for i in [0,5,10,15,20,25]:
            if i<len(weeks):
                date=datetime.fromisoformat(weeks[i][0]['date'])
                svg.append(f'<text x="{40+i*35}" y="345" fill="#abc1dc" font-size="16">{date:%d %b}</text>')
    return ''.join(svg)+'</g></svg>'

if __name__=='__main__':
    query='''query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'''
    raw=json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+query,'-f','login='+os.environ['GITHUB_REPOSITORY_OWNER']]))
    weeks=[w['contributionDays'] for w in raw['data']['user']['contributionsCollection']['contributionCalendar']['weeks']]
    if len(weeks)<26 or not all(weeks[-26:]):
        raise ValueError('Incomplete contribution calendar')
    Path('activity.svg').write_text(render(weeks))
