"""Fills the local homeserver with an invented observatory. Usage: seed.py DIR, after art.py DIR"""
import json,sys,time,urllib.request,urllib.parse,datetime,random,math,mimetypes,subprocess,os
B='http://127.0.0.1:18008'; T='seed-as-token-local'; IMG=sys.argv[1]; H='example.org'; n=0
def q(m,p,b=None,u=None,ts=None,raw=None,ct='application/json'):
    a={}
    if u:a['user_id']=f'@{u}:{H}'
    if ts:a['ts']=int(ts)
    url=B+p+('&' if '?' in p else '?')+urllib.parse.urlencode(a)
    r=urllib.request.Request(url,method=m,data=raw if raw is not None else (json.dumps(b).encode() if b is not None else None),headers={'Authorization':'Bearer '+T,'Content-Type':ct})
    try:
        return json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e: print(m,p,e.read()[:300]); raise
C='/_matrix/client/v3'; E=lambda s:urllib.parse.quote(s,safe='')
now=datetime.datetime.now()
def at(day,hm):
    h,m=map(int,hm.split(':')); d=(now-datetime.timedelta(days=day)).replace(hour=h,minute=m,second=random.randint(0,50),microsecond=0); return d.timestamp()*1000
def up(name,u='ada'):
    f=open(f'{IMG}/{name}','rb').read()
    return q('POST',f'/_matrix/media/v3/upload?filename={name}',u=u,raw=f,ct=mimetypes.guess_type(name)[0] or 'application/octet-stream')['content_uri']
def ev(room,u,ts,typ,content):
    global n; n+=1
    return q('PUT',f'{C}/rooms/{E(room)}/send/{typ}/s{n}-{time.time_ns()}',content,u,ts)['event_id']
def say(room,u,ts,body,html=None,reply=None,thread=None,mention=None,typ='m.text'):
    c={'msgtype':typ,'body':body}
    if html:c|={'format':'org.matrix.custom.html','formatted_body':html}
    if reply:c['m.relates_to']={'m.in_reply_to':{'event_id':reply}}
    if thread:c['m.relates_to']={'rel_type':'m.thread','event_id':thread,'is_falling_back':True,'m.in_reply_to':{'event_id':thread}}
    if mention:c['m.mentions']={'user_ids':[f'@{x}:{H}' for x in mention]}
    return ev(room,u,ts,'m.room.message',c)
def react(room,u,ts,e,k): return ev(room,u,ts,'m.reaction',{'m.relates_to':{'rel_type':'m.annotation','event_id':e,'key':k}})
def pic(room,u,ts,name,body,w,h,**k):
    return ev(room,u,ts,'m.room.message',{'msgtype':'m.image','body':body,'filename':name,'url':up(name,u),'info':{'mimetype':'image/png','w':w,'h':h,'size':os.path.getsize(f'{IMG}/{name}')}}|k)
def state(room,u,typ,c,key=''): return q('PUT',f'{C}/rooms/{E(room)}/state/{typ}/{E(key)}',c,u)
def acct(u,typ,c,room=None): return q('PUT',f'{C}/user/{E(f"@{u}:{H}")}'+(f'/rooms/{E(room)}' if room else '')+f'/account_data/{typ}',c,u)

names={'ada':'Ada Fenn','mira':'Mira Okafor','jonas':'Jonas Lind','priya':'Priya Raman','tomas':'Tomás Vidal','lena':'Lena Hoff','yuki':'Yuki Arai'}
for u in names:
    r=urllib.request.Request(B+C+'/register',method='POST',data=json.dumps({'username':u,'password':'clear-skies-ahead','inhibit_login':True,'auth':{'type':'m.login.dummy'}}).encode(),headers={'Content-Type':'application/json'})
    urllib.request.urlopen(r)
    q('PUT',f'{C}/profile/{E(f"@{u}:{H}")}/displayname',{'displayname':names[u]},u)
    q('PUT',f'{C}/profile/{E(f"@{u}:{H}")}/avatar_url',{'avatar_url':up(f'av_{u}.png',u)},u)
allu=list(names)
def room(name,by='mira',members=allu,topic=None,av=None,alias=None,enc=False,space=False,public=False,direct=False):
    init=[]
    if enc:init.append({'type':'m.room.encryption','content':{'algorithm':'m.megolm.v1.aes-sha2'}})
    if av:init.append({'type':'m.room.avatar','content':{'url':up(av,by)}})
    init.append({'type':'m.room.history_visibility','content':{'history_visibility':'shared'}})
    b={'preset':'public_chat' if public else 'private_chat','visibility':'public' if public else 'private','initial_state':init,'invite':[f'@{m}:{H}' for m in members if m!=by],'is_direct':direct,'power_level_content_override':{'users':{f'@ada:{H}':100}}}
    if name:b['name']=name
    if topic:b['topic']=topic
    if alias:b['room_alias_name']=alias
    if space:b['creation_content']={'type':'m.space'}
    r=q('POST',f'{C}/createRoom',b,by)['room_id']
    for m in members:
        if m!=by:q('POST',f'{C}/join/{E(r)}',{},m)
    return r
R={}
R['kestrel']=room('Kestrel Observatory','mira',topic='Six people, one dome, not enough clear nights.',av='sp_kestrel.png',space=True,alias='kestrel')
R['press']=room('Letterpress Club','tomas',['tomas','ada','lena'],topic='Type, ink and an 1894 platen press.',av='sp_press.png',space=True)
R['choir']=room('Harbour Choir','lena',['lena','ada','jonas'],topic='Rehearsals on Tuesdays.',av='sp_choir.png',space=True)
R['log']=room('Observing log',topic='What we saw, when, and through what',av='rm_log.png',alias='observing-log')
R['spec']=room('Spectroscopy',topic='Lines, widths and calibration lamps')
R['mount']=room('Mount control',topic='Firmware for the drive, and the bugs it causes')
R['trips']=room('Dark sky trips',topic='Where to next, and who drives',av='rm_trips.png')
R['gen']=room('General',topic='Everything else',public=True,alias='kestrel-general')
R['keys']=room('Dome keys',topic='Door codes and the alarm',enc=True)
R['type']=room('Type cabinet','tomas',['tomas','ada','lena'],topic='What is in which drawer')
R['reh']=room('Rehearsals','lena',['lena','ada','jonas'],topic='Dates and scores')
dm={u:room(None,u,[u,'ada'],direct=True) for u in ['mira','jonas','lena']}
for u,r in dm.items(): state(r,u,'m.room.avatar',{'url':up(f'av_{u}.png',u)})
def child(sp,by,rs):
    for i,r in enumerate(rs): state(R[sp],by,'m.space.child',{'via':[H],'order':f'{i:02d}','suggested':i==0},R[r])
child('kestrel','mira',['log','spec','mount','trips','gen','keys']); child('press','tomas',['type']); child('choir','lena',['reh'])
acct('ada','m.direct',{f'@{u}:{H}':[r] for u,r in dm.items()})
acct('ada','m.tag',{'tags':{'m.favourite':{'order':0.1}}},R['log'])
# --- Observing log
L=R['log']
say(L,'jonas',at(1,'21:04'),'Dome is open. Humidity 61%, no wind, seeing about 1.8 arcsec.')
say(L,'jonas',at(1,'21:06'),'Cooling the camera to -10 °C now.')
a=say(L,'mira',at(1,'21:31'),'Starting on the nebula. 40 × 180 s, H-alpha first, then OIII if the clouds stay west.')
react(L,'priya',at(1,'21:32'),a,'🤞'); react(L,'lena',at(1,'21:33'),a,'🤞'); react(L,'ada',at(1,'21:34'),a,'🤞')
q('PUT',f'{C}/rooms/{E(L)}/state/m.room.pinned_events/',{'pinned':[a]},'mira',at(1,'21:33'))
say(L,'ada',at(1,'21:40'),'I will watch the guiding from home. Ping me if the star is lost.')
say(L,'yuki',at(0,'00:12'),'Clouds at the horizon, still clear overhead.')
p=pic(L,'mira',at(0,'01:47'),'nebula.png','Stack 01, H-alpha',1280,853)
say(L,'mira',at(0,'01:48'),'First stack, 22 frames, no processing except a stretch. The dark lane is already there.')
react(L,'ada',at(0,'01:50'),p,'🔭'); react(L,'jonas',at(0,'01:50'),p,'🔭'); react(L,'priya',at(0,'01:51'),p,'🔭'); react(L,'lena',at(0,'01:55'),p,'❤️'); react(L,'yuki',at(0,'01:57'),p,'❤️')
x=say(L,'priya',at(0,'01:53'),'That is lovely. What was the full width at half maximum on the last ten frames?')
for u,t,b in [('mira','01:56','2.1 to 2.4 arcsec. It got worse after midnight.'),('jonas','01:58','The primary was still two degrees warmer than the air.'),('priya','02:01','So the fan stays on next time.'),('mira','02:02','Agreed. I will add it to the checklist.')]: say(L,u,at(0,t),b,thread=x)
r=say(L,'ada',at(0,'02:05'),'Guiding stayed under 0.6 arcsec all night, so the blur is not the mount.',reply=x)
react(L,'jonas',at(0,'02:06'),r,'👍')
say(L,'mira',at(0,'02:09'),'Ada, can you flat-field these tomorrow?','<a href="https://matrix.to/#/@ada:example.org">Ada Fenn</a>, can you flat-field these tomorrow?',mention=['ada'])
say(L,'ada',at(0,'02:11'),'Yes. Send me the flats from Tuesday too.')
# --- Spectroscopy
P=R['spec']
say(P,'priya',at(0,'09:20'),'The sodium lines are finally resolved. Slit at 25 µm.')
pic(P,'priya',at(0,'09:21'),'spectrum.png','Sodium doublet, 25 µm slit',1200,420)
tex=r'\Delta\lambda = \frac{\lambda}{R} = \frac{589.3\,\mathrm{nm}}{5400} \approx 0.11\,\mathrm{nm}'
say(P,'priya',at(0,'09:24'),'With R = 5400 we should separate anything wider than $$'+tex+'$$',f'With <span data-mx-maths="R = 5400"><code>R = 5400</code></span> we should separate anything wider than<div data-mx-maths="{tex}"><code>{tex}</code></div>')
s=say(P,'ada',at(0,'09:31'),'And the pair is 0.6 nm apart, so there is room to spare.')
react(P,'priya',at(0,'09:32'),s,'💯')
tex2=r'v = c\,\frac{\lambda_{\mathrm{obs}} - \lambda_0}{\lambda_0}'
say(P,'jonas',at(0,'09:40'),'Then radial velocity is next: $$'+tex2+'$$',f'Then radial velocity is next:<div data-mx-maths="{tex2}"><code>{tex2}</code></div>')
say(P,'priya',at(0,'09:44'),'Tonight, if it stays clear.')
# --- Mount control
M=R['mount']
say(M,'tomas',at(0,'11:02'),'Found the drift. The step counter wrapped after 9.1 hours.')
code='''/// The step counter wraps after 9.1 hours, so only a difference is safe.
const elapsed = now -% index_mark;
const drift = expected(elapsed) - measured;'''
c=say(M,'tomas',at(0,'11:03'),'```zig\n'+code+'\n```',f'<pre><code class="language-zig">{code}</code></pre>')
react(M,'jonas',at(0,'11:05'),c,'🎯'); react(M,'ada',at(0,'11:06'),c,'🎯')
say(M,'jonas',at(0,'11:08'),'Nine hours. That is why it only failed in winter.')
b1='Before the next night:\n\n- flash the drive board\n- run the tracking test for **10 hours**\n- write down the backlash values'
say(M,'ada',at(0,'11:15'),b1,'<p>Before the next night:</p><ul><li>flash the drive board</li><li>run the tracking test for <strong>10 hours</strong></li><li>write down the backlash values</li></ul>')
say(M,'tomas',at(0,'11:21'),'Flashed. Test is running until nine.')
# --- Trips
D=R['trips']
say(D,'lena',at(1,'18:10'),'New moon is on the 7th. Where do we go?')
opts=['The pass, 1900 m','North shore','Stay at the dome']
pl=ev(D,'lena',at(1,'18:12'),'m.poll.start',{'m.text':[{'body':'Where do we observe on the 7th?\n1. '+opts[0]+'\n2. '+opts[1]+'\n3. '+opts[2]}],'m.poll':{'kind':'m.disclosed','max_selections':1,'question':{'m.text':[{'body':'Where do we observe on the 7th?'}]},'answers':[{'m.id':f'o{i}','m.text':[{'body':o}]} for i,o in enumerate(opts)]}})
for u,o in [('mira',0),('jonas',0),('ada',0),('priya',1),('yuki',0),('tomas',2)]: ev(D,u,at(1,'18:20'),'m.poll.response',{'m.relates_to':{'rel_type':'m.reference','event_id':pl},'m.selections':[f'o{o}']})
say(D,'yuki',at(1,'18:31'),'The pass is open until the 12th, I checked.')
pic(D,'yuki',at(1,'18:33'),'veil.png','Last year, from the pass',1280,960)
say(D,'jonas',at(0,'12:40'),'I can take three people and the small scope.')
ev(D,'lena',at(0,'12:42'),'m.sticker',{'body':'Clear sky','url':up('clearsky.png','lena'),'info':{'mimetype':'image/png','w':256,'h':256}})
# --- General
G=R['gen']
say(G,'lena',at(0,'08:15'),'Coffee machine is repaired. It was the fuse.')
say(G,'tomas',at(0,'08:22'),'Best news of the week.')
say(G,'yuki',at(0,'13:05'),'Open evening on Friday: 14 people signed up, two of them under ten.')
g=say(G,'mira',at(0,'13:09'),'Then we start with the Moon.'); react(G,'lena',at(0,'13:10'),g,'🌙')
pic(G,'mira',at(0,'13:11'),'moon.png','Tonight, 18:40',900,900)
# --- DMs, others
V='/tmp/none'
say(dm['mira'],'mira',at(0,'14:02'),'Are you coming up tonight?')
say(dm['mira'],'ada',at(0,'14:05'),'Yes, around eight. I will bring the flats.')
wav=[int(200+700*abs(math.sin(i/5.3)*math.sin(i/1.9+1))) for i in range(100)]
ogg=f'{IMG}/voice.ogg'
if not os.path.exists(ogg): subprocess.run(['ffmpeg','-loglevel','error','-f','lavfi','-i','sine=f=220:r=48000:d=14','-c:a','libopus','-b:a','16k',ogg],check=True)
ev(dm['mira'],'mira',at(0,'14:06'),'m.room.message',{'msgtype':'m.audio','body':'Voice message.ogg','filename':'Voice message.ogg','url':up('voice.ogg','mira'),'info':{'mimetype':'audio/ogg','duration':14000,'size':os.path.getsize(ogg)},'org.matrix.msc1767.audio':{'duration':14000,'waveform':wav},'org.matrix.msc3245.voice':{}})
say(dm['mira'],'mira',at(0,'14:07'),'Short version: bring a jacket.')
say(dm['jonas'],'jonas',at(0,'10:30'),'The spare key is with Lena.')
say(dm['lena'],'lena',at(1,'19:12'),'See you at rehearsal on Tuesday?')
say(R['type'],'tomas',at(0,'10:02'),'Drawer 14 is sorted again: 12 pt, no missing sorts.')
say(R['reh'],'lena',at(1,'20:45'),'Scores are printed.')
# packs, read state
acct('ada','im.ponies.user_emotes',{'pack':{'display_name':'Kestrel'},'images':{'clearsky':{'url':up('clearsky.png'),'body':'Clear sky'},'scope':{'url':up('scope.png'),'body':'Scope'}}})
def read(r):
    m=q('GET',f'{C}/rooms/{E(r)}/messages?dir=b&limit=1',u='ada')['chunk']
    q('POST',f'{C}/rooms/{E(r)}/receipt/m.read/{E(m[0]["event_id"])}',{},'ada')
for r in [*R.values(),*dm.values()]: read(r)
for u in ['mira','jonas','priya']:
    m=q('GET',f'{C}/rooms/{E(L)}/messages?dir=b&limit=1',u=u)['chunk'][0]['event_id']; q('POST',f'{C}/rooms/{E(L)}/receipt/m.read/{E(m)}',{},u)
# unread afterwards
say(G,'yuki',at(0,'14:20'),'Ada, do you still have the red torches?','<a href="https://matrix.to/#/@ada:example.org">Ada Fenn</a>, do you still have the red torches?',mention=['ada'])
say(M,'jonas',at(0,'14:24'),'Six hours in, zero drift.'); say(M,'tomas',at(0,'14:25'),'Do not say it out loud.')
say(dm['jonas'],'jonas',at(0,'14:31'),'I left the dew heater on the shelf.')
json.dump({'R':R,'dm':dm},open(IMG+'/rooms.json','w'))
print('ok',n)
