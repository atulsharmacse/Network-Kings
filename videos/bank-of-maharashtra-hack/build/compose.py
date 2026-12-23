"""AI clips (../clips/*.mp4) + hud.html overlay + existing narration mix -> final videos.
usage: compose.py segs|hud|mux|preview long|short [worker/total]"""
import json,os,subprocess,sys,shutil
from concurrent.futures import ThreadPoolExecutor
R='/home/user/Network-Kings/videos/bank-of-maharashtra-hack';B=R+'/build';C=R+'/clips';I=R+'/images'
W=os.environ.get('WORK','/tmp/claude-0/s/895066079027/scratchpad/work');FPS=30
SRC='Source: Outlook India, PTI / Millennium Post, Pune Police (Dec 2026). Figures as reported; probe ongoing. Visuals: AI-generated illustration.'
X=dict
# cards: at = seconds in scene. shots: (clip, start sec in scene, zoom, x, y, clip offset)
CARDS={'long':[
 [X(at='nahi.',b='ATM se nahi',off='Seedha'),X(at='nahi.',b='Customer ke phone se nahi',off='Seedha'),X(at='Seedha',b='Bank ke system ke andar se',c='red')],
 [X(at='Bank',b='Bank of Maharashtra',i='Public sector bank, Pune',c='gold'),X(at='chaudah',b='14–17 December 2026',c='red')],
 [X(at='maker,',b='Maker',i='Payment banata hai'),X(at='checker,',b='Checker',i='Payment approve karta hai',c='gold'),X(at='Saath',b='OTP',i='Extra verification',c='green')],
 [X(at='Maker',b='Maker-checker roles',i='Tampered',c='red'),X(at='manipulate',b='OTP facility',i='Manipulated',c='red'),X(at='Shuruaati',b='MahaPay server',i='Prima facie entry point',c='gold')],
 [X(at='Ek',b='# transactions',n=1113,c='red'),X(at='Sattaavan',b='# banks',n=57,i='Alag alag accounts mein',c='gold')],
 [X(at='Lagbhag',b='~₹88 crore',i='Mukhyamantri Gram Sadak Yojana',c='red'),X(at='Lekin',b='BCCI: paisa wapas',i='BCCI ke mutabiq',c='green')],
 [X(at='kisi',b='Customer accounts safe',i='Police ke mutabiq',c='green'),X(at='Bank',b='No material impact expected',i='Bank ki exchange filing')],
 [X(at='FIR',b='FIR darj'),X(at='kareeb',b='~200 police karmi',i='Jaanch mein',c='gold'),X(at='Abhi',b='Giraftaari ki khabar nahi',i='21 Dec tak ki reports',c='red')],
 [X(at='Ek:',b='1. Privileged access management',i='Admin roles par kadi nazar',c='gold'),X(at='Do:',b='2. Real-time alerts',i='Bulk transfers par turant',c='red'),X(at='Teen:',b='3. 24×7 SOC team',c='green')],
 [X(at='Agar',b='Network Kings ke saath shuruaat karo',i='Link description mein',c='gold')]],
'short':[
 [X(at='system',b='Bank ka system hack',c='red')],
 [X(at='maker',b='Maker-checker: tampered',c='red'),X(at='OTP',b='OTP: manipulated',c='red')],
 [X(at='ek',b='# transactions',n=1113,c='red'),X(at='sattaavan',b='# banks',n=57,c='gold'),X(at='lagbhag',b='~₹88 crore',i='Gram Sadak Yojana account',c='red')],
 [X(at='Aam',b='Customer accounts safe',i='Police ke mutabiq',c='green',off='Aise'),X(at='Aise',b='Network Kings',i='Link description mein',c='gold')]]}
SHOTS={'long':[
 [('01a',0,1),('01b','Kisi',1),('01a','Seedha',1.35,.45,.55,1.5)],
 [('02a',0,1),('02b','chaudah',1)],
 [('03a',0,1),('03a','checker,',1.3,.8,.35,2.5),('03b','Saath',1)],
 [('04a',0,1),('04b','Maker',1),('04a','Shuruaati',1.3,.5,.45,1.5)],
 [('05a',0,1),('05b','Sattaavan',1)],
 [('06a',0,1),('06b','BCCI',1)],
 [('07a',0,1),('07b','Bank',1)],
 [('08a',0,1),('08b','Abhi',1)],
 [('09a',0,1),('09b','Do:',1),('09b','Teen:',1.35,.3,.75,1)],
 [('10a',0,1),('10b','Agar',1)]],
'short':[
 [('s1',0,1),('01b.png','Hackers',1),('s2','system',1,.5,.5,.3)],
 [('02a.png',0,1),('s2','Police',1,.5,.5,2.2),('04b.png','OTP',1)],
 [('s3',0,1),('06a.png','Sabse',1)],
 [('07a.png',0,1),('s4','Aise',1)]]}
ENDS={'03a':4.3,'04b':5.3,'05a':3.2} # usable end of clips whose last second glitches
def load(f):
    d=json.load(open(f'{B}/final_{f}_timeline.json'));d['src']=SRC
    for i,s in enumerate(d['scenes']):
        ws=[w for c in d['caps'] for w in c['w'] if s['start']-.01<=w['s']<s['start']+s['dur']-.01]
        def cue(v,lo=0):
            if not isinstance(v,str): return v
            k,_,n=v.partition('#');n=int(n or 1);h=[w['s']-s['start'] for w in ws if (w['t']==k if k[-1] in '.,:' or k[0].isupper() else w['t'].strip('.,:?')==k) and w['s']-s['start']>=lo]
            if len(h)<n: raise SystemExit(f'cue {v} not in {f} scene {i}: '+' '.join(w['t'] for w in ws))
            return round(h[n-1],3)
        s['cards']=[]
        if f=='long': s['layout']={2:'low',7:'low',8:'right',9:'low'}.get(i,'')
        elif i==3: s['headOff']=cue('Aise')
        for c in CARDS[f][i]:
            c=dict(c);c['at']=cue(c['at'],s['cards'][-1]['at']+.05 if s['cards'] else 0)
            if 'off' in c:c['off']=cue(c['off'])
            s['cards'].append(c)
        sh=[];
        for x in SHOTS[f][i]: sh.append((x[0],cue(x[1],sh[-1][1]+1 if sh else 0),*x[2:]))
        s['shots']=sh
    return d
def seglist(f):
    d=load(f);o=[]
    for s in d['scenes']:
        for j,x in enumerate(s['shots']):
            e=s['shots'][j+1][1] if j+1<len(s['shots']) else s['dur']
            a=round((s['start']+x[1])*FPS);b=round((s['start']+e)*FPS);o.append((x,b-a))
    return o
def segs(f):
    w,h=(1920,1080) if f=='long' else (1080,1920);os.makedirs(f'{W}/{f}',exist_ok=True);L=seglist(f)
    def one(a):
        i,(x,n)=a;name,_,z,*r=x;out=f'{W}/{f}/seg{i:02}.mp4';need=n/FPS
        enc=['-frames:v',str(n),'-an','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-r',str(FPS),out]
        if name.endswith('.png'):
            vf=f"scale=-2:3840,crop=2160:3840,zoompan=z='1.03+0.12*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s={w}x{h}:fps={FPS}"
            inp=['-i',f'{I}/{name}']
        else:
            fx,fy,off=(r+[.5,.5,0])[:3] if r else (.5,.5,0);src=f'{C}/{name}.mp4'
            D=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]));D=min(D,ENDS.get(name,99))-off-.05
            k=max(1,need/D);inp=['-ss',str(off),'-t',f'{D:.3f}','-i',src]
            vf=(f'setpts={k:.4f}*(PTS-STARTPTS),'+(f'minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,' if k>1.02 else f'fps={FPS},')
               +f'crop=iw/{z}:ih/{z}:(iw-ow)*{fx}:(ih-oh)*{fy},scale={w}:{h}:flags=lanczos,unsharp=5:5:0.5,setsar=1,tpad=stop_mode=clone:stop_duration=1')
        subprocess.run(['ffmpeg','-y','-loglevel','error','-threads','1',*inp,'-vf',vf,*enc],check=True);return f'{name} {need:.1f}s'
    with ThreadPoolExecutor(4) as ex: print(list(ex.map(one,enumerate(L))))
    open(f'{W}/{f}/l.txt','w').write(''.join(f"file seg{i:02}.mp4\n" for i in range(len(L))))
def page(p,f,d):
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox']);w,h=(1920,1080) if f=='long' else (1080,1920)
    pg=b.new_page(viewport={'width':w,'height':h});pg.goto(f'file://{B}/hud.html');pg.evaluate('d=>setup(d)',d);return b,pg
def hud(f,part):
    from playwright.sync_api import sync_playwright
    k,n=map(int,part.split('/'));N=sum(x[1] for x in seglist(f));d=load(f);o=f'{W}/{f}/hud';os.makedirs(o,exist_ok=True);prev=None
    with sync_playwright() as p:
        b,pg=page(p,f,d)
        for fr in range(N*k//n,N*(k+1)//n):
            ch=pg.evaluate(f'render({fr/FPS})');fn=f'{o}/{fr:05}.png'
            if os.path.lexists(fn):os.remove(fn)
            if ch or not prev: pg.screenshot(path=fn,omit_background=True);prev=fn
            else: os.link(prev,fn)
        b.close()
def mux(f):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'{W}/{f}/l.txt','-framerate',str(FPS),'-i',f'{W}/{f}/hud/%05d.png','-i',f'{B}/final_{f}_mix.wav','-filter_complex','[0:v][1:v]overlay=format=auto,format=yuv420p[v]','-map','[v]','-map','2:a','-c:v','libx264','-preset','medium','-crf','20','-r',str(FPS),'-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{R}/final_{f}.mp4'],check=True)
def preview(f):
    from playwright.sync_api import sync_playwright
    d=load(f);os.makedirs(f'{W}/{f}',exist_ok=True)
    with sync_playwright() as p:
        b,pg=page(p,f,d)
        for i,s in enumerate(d['scenes']):
            t=s['dur']*.86;nm=[x for x in s['shots'] if x[1]<=t][-1][0].replace('.png','')
            pg.evaluate(f"document.body.style.background='url(file://{I}/{nm}.png) center/cover'");pg.evaluate(f"render({s['start']+t})");pg.wait_for_timeout(150)
            pg.screenshot(path=f'{W}/{f}/pv{i:02}.jpg',type='jpeg',quality=80)
        b.close()
    print([(x[0],round(n/FPS,1)) for x,n in seglist(f)])
if __name__=='__main__': globals()[sys.argv[1]](*sys.argv[2:])
