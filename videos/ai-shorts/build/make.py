"""Three AI Shorts from existing OpenArt clips. usage: make.py prep|segs|audio|hud|mux|preview NAME [k/n]"""
import json,os,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));B=R+'/build';C=R+'/clips';A=R+'/audio'
W=os.environ.get('WORK','/tmp/claude-0/s/895066079027/scratchpad/ai');FPS=30;w,h=1080,1920
def c(at,b,i='',col='',**k): return dict(at=at,b=b,i=i,c=col,**k)
AI=' Visuals: AI-generated illustration.'
# scene: (first word no., small tag, headline, red, cards[at word no.], shots[(clip, word no., offset sec, zoom, x, y)]). Word nos. are 1-based.
V={
'hacker':dict(src='Source: Anthropic, "Disrupting the first reported AI-orchestrated cyber espionage campaign" (Nov 2025).'+AI,scenes=[
 (1,'YE INSAAN NAHI HAI','AI HACKER',1,[c(6,'Na sota hai, na thakta hai',off=19),c(22,'AI hai','','red')],[('sv55qZ',1,.6),('OULRlo',19,5.2)]),
 (24,'ANTHROPIC KE MUTABIQ','2025 KA CASE',0,[c(35,'Claude Code ka misuse','AI coding tool','gold'),c(46,'~30 organizations','Target par','red')],[('v8voJr',24,1.2),('OULRlo',45,5)]),
 (52,'ANTHROPIC KE MUTABIQ','80–90% KAAM',1,[c(57,'AI ne khud kiya','','red',off=68),c(61,'Insaan: sirf bade faisle','','',off=68),c(68,'Kuch hamle kaamyaab hue','','red')],[('BNmq7T',52,.6),('1VhGrw',68,3.6)]),
 (74,'3 ZAROORI KADAM','BACHAV KYA?',0,[c(78,'1. Strong password + MFA','','gold'),c(83,'2. Time par patching'),c(87,'3. Firewall + 24×7 monitoring','','green')],[('7kxGDd',74,1.2)]),
 (93,'AAPKA NEXT STEP','AB AAPKI BAARI',0,[c(103,'Cybersecurity seekho','Network Kings · Link description mein','gold')],[('ODxOLu',93,.6)])]),
'private':dict(src='Simplified explanation.'+AI,scenes=[
 (1,'OFFICE MEIN AI USE KARTE HO?','RUKO!',1,[c(3,'Confidential file','Public AI chatbot mein paste','red'),c(13,'Data company ke bahar','','red')],[('JL0yOq',1,0,1,.5,.5,210),('KK84Fn',12,0,1,.5,.5,210)]),
 (22,'SOLUTION','PRIVATE AI',0,[c(31,'AI model','Arbon numbers ka dhaancha',''),c(44,'Company ke apne cloud mein','','green')],[('HvsatU',22,0),('KK84Fn',31,3.5,1,.5,.5,230)]),
 (51,'STEP 1','PRIVATE RAASTA',0,[c(53,'Private connection','','green'),c(58,'Public internet: no entry','','red')],[('FDDkNz',51,0)]),
 (63,'STEP 2','LEAST PRIVILEGE',0,[c(67,'Jitna kaam, utna access','','gold'),c(75,'Permission nahi = band','','red')],[('sTFj5i',63,0,1,.5,.5,210),('pGqXbd',75,.1,1,.5,.5,130)]),
 (85,'HAR LAYER, EK ENGINEER','YE CAREER HAI',0,[c(85,'Network · GPU · Storage · Security',off=102),c(102,'Cloud security seekho','Network Kings · Link description mein','gold')],[('HvsatU',85,3),('sTFj5i',96,.9,1.12,.5,.1,210)])]),
'network':dict(src='Source: Engineering at Meta, "RoCE network for distributed AI training" (Aug 2024).'+AI,scenes=[
 (1,'AI KA ASLI KHEL','SIRF GPU NAHI',1,[c(12,'GPU ke peeche ka network','','gold')],[('8OUDkC',1,4.5),('Euk19d',7,.2)]),
 (15,'AI TRAINING','HAZAARON GPU',0,[c(25,'Ek saath kaam'),c(38,'Aapas mein data exchange','','gold')],[('ndzz2i',15,0),('ndzz2i',30,1,1.45,.5,.55)]),
 (43,'PROBLEM','EK RAASTA SLOW',1,[c(50,'Baaki GPU wait karte hain','','red'),c(57,'Mehenga hardware khaali','','red')],[('Euk19d',43,1.5,1.6,.75,.35),('ndzz2i',56,2.5,1.25,.5,.75)]),
 (62,'SOLUTION','SPINE-LEAF',0,[c(68,'Har leaf ↔ har spine','','green'),c(76,'Ek busy? Doosra taiyaar','','gold'),c(82,'Meta bhi isi tarah','AI training network')],[('Euk19d',62,0),('8OUDkC',82,6.3)]),
 (95,'ISE BANATA KAUN HAI?','NETWORK ENGINEER',0,[c(105,'Router · Switch · Firewall','Yahin se shuruaat',''),c(110,'Networking seekho','Network Kings · Link description mein','gold')],[('sTFj5i',95,0,1,.5,.5,330),('59U3pe',102,.3)])])}
def load(n):
    ws=json.load(open(f'{A}/{n}_words.json'));v=V[n];tot=ws[-1]['e']+.7;T=lambda k:ws[k-1]['s']
    sc=[]
    st=[0]+[T(s[0]) for s in v['scenes'][1:]]+[tot]
    for i,(k,h2,h1,red,cards,shots) in enumerate(v['scenes']):
        a=st[i];cs=[dict(x,at=max(.05,T(x['at'])-a),**({'off':T(x['off'])-a} if 'off' in x else {})) for x in cards]
        sc.append(dict(start=a,dur=st[i+1]-a,h1=h1,h2=h2,red=bool(red),cards=cs,shots=[(x[0],max(a,T(x[1])) if j else a,*x[2:]) for j,x in enumerate(shots)]))
    caps=[];g=[]
    for x in ws:
        g.append(x)
        if len(g)==3 or x['t'][-1] in ',.?:': caps.append(dict(s=g[0]['s'],e=g[-1]['e'],w=g));g=[]
    # avoid one-word leftovers: join with the previous group when it fits
    out=[]
    for q in caps:
        if out and len(q['w'])==1 and len(out[-1]['w'])==3 and out[-1]['w'][-1]['t'][-1] not in ',.?:' and sum(len(x['t']) for x in out[-1]['w']+q['w'])<23:
            out[-1]=dict(s=out[-1]['s'],e=q['e'],w=out[-1]['w']+q['w'])
        else: out.append(q)
    return dict(scenes=sc,caps=out,src=v['src'],total=tot)
def seglist(n):
    d=load(n);s=[x for q in d['scenes'] for x in q['shots']];o=[]
    for i,x in enumerate(s):
        e=s[i+1][1] if i+1<len(s) else d['total'];o.append((x,round(e*FPS)-round(x[1]*FPS)))
    return o
def prep(n):
    d=load(n);ts=lambda x:f'{int(x//3600):02}:{int(x%3600//60):02}:{x%60:06.3f}'.replace('.',',')
    open(f'{R}/{n}.srt','w').write('\n'.join(f"{i+1}\n{ts(q['s'])} --> {ts(q['e'])}\n{' '.join(x['t'] for x in q['w'])}\n" for i,q in enumerate(d['caps'])))
    for x,k in seglist(n):
        D=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{C}/{x[0]}.mp4']))-x[2]
        print(n,x[0],round(x[1],2),'need',round(k/FPS,2),'have',round(D,2),'SLOW x%.2f'%(k/FPS/D) if k/FPS>D else '')
def segs(n):
    os.makedirs(f'{W}/{n}',exist_ok=True);L=seglist(n)
    def one(a):
        i,(x,k)=a;name,_,off,*r=x;z,fx,fy,dy=(*r,0)[:4] if r else (1,.5,.5,0);src=f'{C}/{name}.mp4';need=k/FPS
        D=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]))-off-.05;q=max(1,need/D)
        vf=(f'setpts={q:.4f}*(PTS-STARTPTS),'+(f'minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,' if q>1.02 else f'fps={FPS},')
            +f'crop=min(iw\\,ih*9/16)/{z}:min(iw\\,ih*9/16)*16/9/{z}:(iw-ow)*{fx}:(ih-oh)*{fy},scale={w}:{h}:flags=lanczos,setsar=1,'+(f'crop={w}:{h-dy}:0:0,pad={w}:{h}:0:{dy},fillborders=top={dy}:mode=mirror,' if dy else '')+f'tpad=stop_mode=clone:stop_duration=1')
        subprocess.run(['ffmpeg','-y','-loglevel','error','-threads','1','-ss',str(off),'-t',f'{D:.3f}','-i',src,'-vf',vf,'-frames:v',str(k),'-an','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-r',str(FPS),f'{W}/{n}/seg{i:02}.mp4'],check=True)
    with ThreadPoolExecutor(2) as ex: list(ex.map(one,enumerate(L)))
    open(f'{W}/{n}/l.txt','w').write(''.join(f"file seg{i:02}.mp4\n" for i in range(len(L))))
def audio(n):
    os.makedirs(f'{W}/{n}',exist_ok=True);d=load(n);t=d['total'];st=[s['start'] for s in d['scenes'][1:]]
    fc=[f'[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={t},asplit=2[vo][sc]']
    dark=n=='hacker'
    fc.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{t},{'lowpass=f=700,volume=0.9,' if dark else 'volume=0.55,'}afade=t=out:st={t-1.2}:d=1.2[mu]")
    fc.append(f"aevalsrc='{0.3 if dark else 0.0001}*(sin(2*PI*55*t)*(0.6+0.4*sin(2*PI*0.25*t))+0.5*sin(2*PI*82.4*t))':s=48000:d={t},aformat=channel_layouts=stereo[dr]")
    for i,s in enumerate(st): m=int((s-.3)*1000);fc.append(f'anoisesrc=d=0.6:c=pink:a=0.4:r=48000,highpass=f=600,lowpass=f=5000,afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.35,aformat=channel_layouts=stereo,adelay={m}|{m}[w{i}]')
    fc.append('[mu][dr]'+''.join(f'[w{i}]' for i in range(len(st)))+f'amix=inputs={len(st)+2}:normalize=0[bed]')
    fc.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350,volume=0.4[m2];[vo][m2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{A}/{n}.mp3','-i',f'{A}/music.mp3','-filter_complex',';'.join(fc),'-map','[out]','-ar','48000','-t',str(t),f'{W}/{n}/mix.wav'],check=True)
def page(p,d):
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':w,'height':h});pg.goto(f'file://{B}/hud.html');pg.evaluate('d=>setup(d)',d);return b,pg
def hud(n,part='0/1'):
    from playwright.sync_api import sync_playwright
    k,m=map(int,part.split('/'));N=sum(x[1] for x in seglist(n));o=f'{W}/{n}/hud';os.makedirs(o,exist_ok=True);prev=None
    with sync_playwright() as p:
        b,pg=page(p,load(n))
        for f in range(N*k//m,N*(k+1)//m):
            ch=pg.evaluate(f'render({f/FPS})');fn=f'{o}/{f:05}.png'
            if os.path.lexists(fn):os.remove(fn)
            if ch or not prev: pg.screenshot(path=fn,omit_background=True);prev=fn
            else: os.link(prev,fn)
        b.close()
def mux(n):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'{W}/{n}/l.txt','-framerate',str(FPS),'-i',f'{W}/{n}/hud/%05d.png','-i',f'{W}/{n}/mix.wav','-filter_complex','[0:v][1:v]overlay=format=auto,format=yuv420p[v]','-map','[v]','-map','2:a','-c:v','libx264','-preset','medium','-crf','19','-r',str(FPS),'-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{R}/{n}.mp4'],check=True)
def preview(n):
    from playwright.sync_api import sync_playwright
    d=load(n);os.makedirs(f'{W}/{n}',exist_ok=True);L=[x[0] for x in seglist(n)];ims=[]
    with sync_playwright() as p:
        b,pg=page(p,d)
        for i,x in enumerate(L):
            e=L[i+1][1] if i+1<len(L) else d['total'];t=e-.35;z,fx,fy,dy=(*x[3:],0)[:4] if x[3:] else (1,.5,.5,0)
            subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(min(x[2]+t-x[1],x[2]+3)),'-i',f'{C}/{x[0]}.mp4','-frames:v','1','-vf',f'crop=iw/{z}:ih/{z}:(iw-ow)*{fx}:(ih-oh)*{fy},scale={w}:{h}'+(f',crop={w}:{h-dy}:0:0,pad={w}:{h}:0:{dy},fillborders=top={dy}:mode=mirror' if dy else ''),f'{W}/{n}/bg{i}.png'],check=True)
            pg.evaluate(f"document.body.style.background='url(file://{W}/{n}/bg{i}.png) center/cover'");pg.evaluate(f'render({t})');pg.wait_for_timeout(200)
            pg.screenshot(path=f'{W}/{n}/pv{i:02}.png')
        b.close()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{W}/{n}/pv%02d.png','-vf','scale=330:-1,tile=5x2','-frames:v','1',f'{W}/{n}_pv.png'],check=True)
if __name__=='__main__': globals()[sys.argv[1]](*sys.argv[2:])
