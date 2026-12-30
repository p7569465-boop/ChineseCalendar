import datetime as d,re,urllib.request,pathlib,sys
source='https://waitwhen.app/cal/all.ics'
raw=pathlib.Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urllib.request.urlopen(source,timeout=60).read()
s=re.sub(r'\r?\n[ \t]','',raw.decode()).replace('\r','')
assert 'END:VCALENDAR' in s
names=dict(p.split('=') for p in """ces=国际消费电子展 golden-globe-awards=金球奖 australian-open=澳网 wef-davos=达沃斯论坛 fomc=美联储议息会议 ecb=欧洲央行议息会议 grammy-awards=格莱美奖 berlin-film-festival=柏林电影节 msc=慕尼黑安全会议 super-bowl=超级碗 mwc-barcelona=世界移动通信大会 china-two-sessions=全国两会 f1-season-opener=一级方程式揭幕战 oscars=奥斯卡颁奖礼 nvidia-gtc=英伟达技术大会 boao=博鳌亚洲论坛 canton-fair=广交会 france-presidential=法国总统大选 boston-marathon=波士顿马拉松 berkshire-agm=伯克希尔股东大会 cannes=戛纳电影节 google-io=谷歌开发者大会 microsoft-build=微软开发者大会 uefa-champions-league-final=欧冠决赛 french-open=法网 computex=台北电脑展 nba-finals=美职篮总决赛 monaco-gp=摩纳哥大奖赛 wwdc=苹果开发者大会 paris-air-show=巴黎航展 g7=七国集团峰会 cvpr-conference=计算机视觉大会 fifa-wwc=女足世界杯 fifa-wc=男足世界杯 wimbledon=温网 nato-summit=北约峰会 tour-de-france=环法自行车赛 icml-conference=国际机器学习大会 eclipse=日全食 perseids=英仙座流星雨 gamescom=科隆游戏展 jackson-hole=杰克逊霍尔央行年会 hot-chips=高性能芯片大会 us-open-tennis=美网 venice-film-festival=威尼斯电影节 semicon-taiwan=台湾国际半导体展 ifa-berlin=柏林消费电子展 primetime-emmy-awards=艾美奖 unga=联合国大会 meta-connect=Meta开发者大会 tokyo-game-show=东京电玩展 nobel=诺贝尔奖公布 imf-wb-annual=国际货币基金组织与世行年会 semicon-west=美国西部半导体展 github-universe=GitHub开发者大会 nyc-marathon=纽约马拉松 cop32=联合国气候大会 apec=亚太经合组织会议 g20=二十国集团峰会 msci-index-review=明晟指数审议 aws-reinvent=亚马逊云科技大会 the-game-awards=年度游戏大奖 china-cewc=中央经济工作会议 geminid-meteor-shower=双子座流星雨 neurips-conference=神经信息处理系统大会 boj-rate-decision=日本央行议息会议 sp500-quarterly-rebalance=标普500季度调整 summer-olympics=夏季奥运会 winter-olympics=冬季奥运会""".split())
events={}
for block in s.split('BEGIN:VEVENT\n')[1:]:
 lines=block.split('END:VEVENT')[0].splitlines()
 fields=dict(l.split(':',1) for l in lines if ':' in l)
 uid=fields['UID']
 name=next((v for k,v in names.items() if uid.startswith(k+'-')),None)
 if not name or fields.get('STATUS')=='CANCELLED':continue
 if fields.get('STATUS')!='CONFIRMED':name='暂定·'+name
 data=[l for l in lines if l.split(':')[0].split(';')[0] in ('DTSTART','DTEND','STATUS','SEQUENCE','DTSTAMP','UID','URL') and not l.startswith('URL:') or l.startswith('URL:https://waitwhen.app/')]
 assert sum(l.startswith(('DTSTART','DTEND')) for l in data)==2
 events[uid]=data+['SUMMARY:'+name]
assert len(events)>30
for m,day in [(6,8),(7,27),(9,14),(10,26),(11,16)]:
 if any(k.startswith(f'fomc-2027-{m:02}') for k in events):continue
 a=d.date(2027,m,day)
 uid=f'fomc-{a:%Y-%m}@waitwhen.app'
 title='美联储货币政策战略会议' if m==10 else '美联储议息会议'
 events[uid]=['UID:'+uid,'DTSTAMP:20261230T160000Z',f'DTSTART;VALUE=DATE:{a:%Y%m%d}',f'DTEND;VALUE=DATE:{a+d.timedelta(days=2):%Y%m%d}','SUMMARY:暂定·'+title+'（美国日期）','STATUS:TENTATIVE','URL:https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm']
hol={}
for y in range(2027,max(2032,d.date.today().year+4)):
 for m,day,title in [(2,14,'情人节'),(4,1,'愚人节'),(5,0,'母亲节'),(6,0,'父亲节'),(9,10,'教师节'),(10,31,'万圣夜'),(11,1,'万圣节'),(11,0,'感恩节'),(12,24,'平安夜'),(12,25,'圣诞节')]:
  a=d.date(y,m,day or 1)
  if not day:a+=d.timedelta(days=((3 if m==11 else 6)-a.weekday())%7+{5:7,6:14,11:21}[m])
  uid=f'festival-{a}@zh-events'
  hol[uid]=['UID:'+uid,'DTSTAMP:20261230T160000Z',f'DTSTART;VALUE=DATE:{a:%Y%m%d}',f'DTEND;VALUE=DATE:{a+d.timedelta(days=1):%Y%m%d}','SUMMARY:'+title]
def fold(l):
 t=''
 for c in l:
  if len((t+c).encode())>75:yield t;t=' '
  t+=c
 yield t
for file,title,items in [('events','全球大事',events),('holidays','精选节日',hol),('calendar','节日与全球大事',events|hol)]:
 out=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//ZH Events//Calendar//ZH','X-WR-CALNAME:'+title,'X-PUBLISHED-TTL:PT24H']
 for data in items.values():out+=['BEGIN:VEVENT',*data,'TRANSP:TRANSPARENT','END:VEVENT']
 out+=['END:VCALENDAR']
 pathlib.Path(file+'.ics').write_bytes(''.join(p+'\r\n' for l in out for p in fold(l)).encode())
 print(file,sum(any(l.startswith('DTSTART') and ':2027' in l for l in data) for data in items.values()))
