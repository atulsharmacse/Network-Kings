"""Online scam awareness video (long 16:9 + Short 9:16) from existing OpenArt images.
usage: make.py prep|segs|audio|hud|mux|preview long|short [k/n]"""
import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));B=R+'/build';I=R+'/images';A=R+'/audio'
W=os.environ.get('WORK','/tmp/claude-0/s/895066079027/scratchpad/scam');FPS=30;GAP=.3
SIZE=dict(long=(1920,1080),short=(1080,1920))
# narration chunks: text + start of each word in 1/100 s (from VocalLab word captions) + end
VO=dict(
A=("Ek call. Ek link. Ek OTP. Aur bank account khaali. Sarkari data ke mutabiq, saal do hazaar pachchees mein Indians ne cyber fraud mein baais hazaar crore se zyada gawaye. Ye chhe scam pehchaan lo, taaki agla number aapka na ho. Scam number ek: OTP scam. Bahana kuch bhi ho sakta hai. KYC update, courier delivery, ya refund. Lekin jaise hi koi OTP maange, samajh jao scam hai. Bank kabhi phone par OTP nahi maangta. Scam number do: digital arrest. Video call par nakli police ya CBI officer. Kehte hain aapke naam par case hai, camera ke saamne raho, aur paise transfer karo. Yaad rakho, kanoon mein digital arrest jaisa kuch hota hi nahi. Call kaato. Scam number teen: nakli customer care. Internet par search kiya hua helpline number, scammer ka bhi ho sakta hai. Wo madad ke bahaane screen sharing app install karwata hai, aur aapki poori screen dekh leta hai. Number hamesha official app ya website se hi lo.",
 "0 22 75 99 148 171 241 265 297 327 382 432 460 473 543 576 589 612 661 701 749 760 797 826 863 909 934 959 974 1004 1066 1086 1105 1137 1173 1208 1245 1272 1299 1329 1344 1391 1431 1460 1504 1558 1615 1658 1680 1692 1701 1739 1772 1833 1885 1927 1992 2016 2079 2112 2142 2148 2169 2209 2266 2305 2316 2350 2390 2428 2452 2476 2491 2527 2543 2610 2647 2676 2718 2764 2827 2865 2886 2902 2933 2966 2976 3020 3092 3123 3129 3154 3174 3189 3220 3254 3298 3309 3345 3385 3410 3443 3484 3544 3577 3628 3673 3681 3720 3748 3773 3796 3818 3827 3889 3912 3970 4008 4034 4087 4124 4164 4221 4266 4280 4310 4330 4347 4387 4442 4489 4504 4517 4526 4560 4601 4625 4657 4668 4700 4729 4765 4784 4821 4865 4902 4929 4957 4985 5015 5033 5062 5102 5138 5185 5228 5248 5259 5302 5314 5327",5378),
B=("Scam number chaar: shaadi ka card. WhatsApp par invitation aaya, lekin file A P K hai? Toh wo card nahi, ek app hai. Install karte hi aapke messages aur OTP scammer tak pahunch sakte hain. Sarkar ke mutabiq, do hazaar chabbees mein aisi chhabbees hazaar se zyada complaints aayi. Scam number paanch: phishing link. Page bilkul bank jaisa dikhta hai, lekin web address alag hota hai. Password daala, toh gaya. Click karne se pehle address zaroor padho. Scam number chhe: SIM swap. Achanak phone ka network gayab ho jaaye, toh ho sakta hai kisi ne aapke number ka duplicate SIM nikalwa liya ho. Turant operator aur bank ko batao.",
 "0 35 61 115 156 169 230 277 289 332 381 414 445 458 474 492 529 552 563 591 620 648 665 699 741 769 780 805 865 891 929 966 983 1004 1036 1077 1123 1135 1204 1227 1249 1290 1298 1321 1361 1384 1397 1422 1472 1514 1548 1574 1639 1678 1733 1769 1802 1827 1855 1888 1924 1959 1979 2010 2034 2060 2093 2141 2190 2213 2263 2293 2316 2328 2358 2380 2406 2460 2494 2520 2567 2599 2650 2702 2721 2732 2768 2798 2806 2846 2870 2881 2911 2917 2943 2953 2977 3006 3019 3070 3088 3126 3149 3186 3225 3263 3276 3303 3309",3379),
C=("Aur ye sanket dikhein toh saavdhaan: battery achanak jaldi khatam, koi anjaan app, ya bina maange OTP aana. Ab bachav. Ek: OTP aur PIN kisi ko mat batao. Do: anjaan link aur A P K se door raho. Teen: har account par two step verification on karo. Aur agar fraud ho jaaye, toh turant unnees sau tees par call karo, ya cybercrime dot gov dot in par report karo. Jitni jaldi report, utna paisa bachne ka chance. Ye video apne mummy papa ko zaroor bhejo. Aur agar aap aise scam rokne waale expert banna chahte ho, toh cybersecurity seekho Network Kings ke saath. Link description mein hai.",
 "0 17 28 68 95 106 183 230 266 296 350 385 421 456 476 505 535 578 622 646 711 762 812 824 848 873 884 901 974 1023 1070 1097 1112 1125 1141 1153 1167 1187 1245 1304 1327 1361 1374 1396 1417 1477 1493 1541 1570 1590 1622 1631 1674 1696 1730 1770 1779 1803 1820 1846 1896 1915 1979 1998 2015 2042 2061 2075 2106 2165 2208 2238 2285 2325 2354 2385 2397 2459 2484 2513 2532 2562 2590 2601 2632 2686 2715 2734 2752 2776 2808 2838 2860 2892 2920 2953 2990 3011 3083 3146 3191 3215 3227 3273 3306 3356 3367",3420),
S=("Ye teen galtiyan aapka bank account khaali kar sakti hain. Ek: kisi ko OTP batana. Bank kabhi phone par OTP nahi maangta. Do: WhatsApp par aayi A P K file install karna. Wo shaadi ka card nahi, ek khatarnaak app ho sakta hai. Teen: kisi anjaan ke kehne par screen share karna. Aur agar fraud ho jaaye, toh turant unnees sau tees par call karo. Ye video mummy papa ko zaroor bhejo.",
 "0 16 43 84 115 146 175 205 219 250 290 346 374 388 426 492 530 554 579 594 631 652 721 774 814 827 847 860 875 889 913 947 1004 1024 1057 1069 1094 1133 1157 1204 1220 1229 1263 1300 1358 1392 1425 1437 1467 1483 1512 1537 1587 1620 1640 1671 1679 1721 1744 1774 1809 1820 1843 1858 1882 1930 1954 1985 2013 2042 2054 2083",2151))
PARTS=dict(long='ABC',short='S')
MERGE=[('a p k','APK'),('unnees sau tees','1930'),('cybercrime dot gov dot in','cybercrime.gov.in'),('do hazaar pachchees','2025'),('do hazaar chabbees','2026'),('baais hazaar','22,000'),('chhabbees hazaar','26,000')]
def c(at,b,i='',col='',**k): return dict(at=at,b=b,i=i,c=col,**k)
# shot: (image, cue word, (zoom,cx,cy) from, (zoom,cx,cy) to). scene: (first words, tag, headline, red, cards, shots)
SC=dict(long=[
 ('Ek call.','SAAVDHAAN','6 ONLINE SCAM',1,[c('Sarkari','₹22,495 crore ka fraud','2025 · Cyber fraud · Sarkari data','red'),c('Ye','6 scam pehchaan lo','','gold')],[('Azg0nt',0,(1.5,.72,.55),(1.12,.56,.5)),('5lTExO','Sarkari',(1.05,.5,.5),(1.3,.52,.5))]),
 ('Scam number ek:','SCAM 1','OTP SCAM',0,[c('KYC','Bahana: KYC · Courier · Refund'),c('Bank','Bank phone par OTP nahi maangta','','green')],[('0ZsArg',0,(1.35,.36,.5),(1.35,.36,.5)),('0ZsArg','Lekin',(1.35,.36,.5),(1.3,.66,.5))]),
 ('Scam number do:','SCAM 2','DIGITAL ARREST',1,[c('nakli','Nakli police / CBI officer','Video call par','red'),c('Yaad','Kanoon mein "digital arrest" nahi hota','Call kaato','green')],[('m6jm4N',0,(1.0,.5,.5),(1.25,.62,.45)),('m6jm4N','Yaad',(1.5,.66,.42),(1.35,.6,.45))]),
 ('Scam number teen:','SCAM 3','NAKLI CUSTOMER CARE',0,[c('screen','Screen sharing app = poori screen unke paas','','red'),c('Number','Number sirf official app / website se','','green')],[('ZIxvJv',0,(1.3,.36,.5),(1.3,.4,.5)),('ZIxvJv','Wo',(1.3,.4,.5),(1.3,.68,.5))]),
 ('Scam number chaar:','SCAM 4','SHAADI KA CARD',1,[c('APK','.APK file = app, card nahi','','red'),c('Sarkar','26,000+ APK scam complaints','2026 · Sarkar ke mutabiq','gold')],[('3jqBlx',0,(1.0,.5,.5),(1.3,.56,.5)),('3jqBlx','Install',(1.45,.7,.42),(1.25,.6,.48))]),
 ('Scam number paanch:','SCAM 5','PHISHING LINK',0,[c('web','Web address alag hota hai','','red'),c('Click','Click se pehle address padho','','green')],[('ew30Xq',0,(1.0,.5,.5),(1.5,.64,.42))]),
 ('Scam number chhe:','SCAM 6','SIM SWAP',1,[c('network','Network achanak gayab?','','red'),c('Turant','Turant operator + bank ko batao','','green')],[('5yPgfb',0,(1.35,.38,.5),(1.3,.4,.5)),('5yPgfb','kisi',(1.3,.4,.5),(1.3,.68,.5))]),
 ('Aur ye sanket','WARNING SIGNS','YE SANKET DIKHEIN?',0,[c('battery','Battery jaldi khatam','','red'),c('koi','Anjaan app','','red'),c('ya','Bina maange OTP','','red')],[('JtNduQ',0,(1.6,.34,.32),(1.5,.36,.34)),('JtNduQ','koi',(1.6,.68,.32),(1.5,.66,.34)),('JtNduQ','ya',(1.6,.34,.68),(1.5,.36,.66))]),
 ('Ab bachav.','3 ZAROORI KADAM','BACHAV',0,[c('Ek:','1. OTP / PIN kisi ko nahi','','gold'),c('Do:','2. Anjaan link, APK se door'),c('Teen:','3. Two-step verification ON','','green')],[('44b9bh',0,(1.0,.5,.5),(1.3,.62,.6))]),
 ('Aur agar fraud','FRAUD HO GAYA?','CALL 1930',1,[c('1930','1930','Cyber crime helpline','red'),c('cybercrime.gov.in','cybercrime.gov.in','Online report','gold'),c('Jitni','Jaldi report = paisa bachne ka chance','','green')],[('5lTExO',0,(1.3,.52,.5),(1.05,.5,.5)),('qhRPxf','Jitni',(1.0,.5,.5),(1.35,.7,.5))]),
 ('Ye video apne','SHARE KARO','MUMMY PAPA KO BHEJO',0,[],[('smND2s',0,(1.0,.5,.5),(1.25,.55,.5))]),
 ('Aur agar aap','AAPKA NEXT STEP','SCAM ROKNE WAALE BANO',0,[c('cybersecurity','Cybersecurity seekho','Network Kings · Link description mein','gold')],[('pf1bjO',0,(1.3,.6,.5),(1.0,.5,.5))])],
short=[
 ('Ye teen galtiyan','BANK ACCOUNT KHAALI?','3 GALTIYAN',1,[],[('Azg0nt',0,(1.2,.36,.545),(1.2,.62,.545))]),
 ('Ek:','GALTI 1','OTP BATANA',0,[c('Bank','Bank phone par OTP nahi maangta','','green')],[('0ZsArg',0,(1.2,.28,.545),(1.2,.72,.545))]),
 ('Do:','GALTI 2','APK INSTALL',1,[c('Wo','Shaadi ka card nahi, app hai','','red')],[('3jqBlx',0,(1.2,.38,.545),(1.2,.58,.545))]),
 ('Teen:','GALTI 3','SCREEN SHARE',0,[c('screen','Anjaan ko screen mat dikhao','','red')],[('ZIxvJv',0,(1.2,.3,.545),(1.2,.72,.545))]),
 ('Aur agar fraud','FRAUD HO GAYA?','CALL 1930',1,[c('Ye','Mummy papa ko bhejo','Ek share, ek family safe','gold')],[('5lTExO',0,(1.2,.5,.5),(1.2,.54,.5)),('smND2s','Ye',(1.2,.42,.545),(1.2,.56,.545))])])
SRC='Sources: MHA reply in Rajya Sabha (2025 data), I4C / cybercrime.gov.in, ThePrint (Dec 2026). Visuals: AI-generated illustration.'
PY=450 # top of the square picture panel in the Short
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
def words(f):
    ws=[];T=0
    for p in PARTS[f]:
        txt,st,end=VO[p];tk=txt.split();st=[int(x)/100 for x in st.split()];assert len(tk)==len(st),(p,len(tk),len(st))
        ws+=[dict(t=t,s=T+s,e=T+(st[i+1] if i+1<len(st) else end/100)) for i,(t,s) in enumerate(zip(tk,st))];T+=dur(f'{A}/{p}.mp3')+GAP
    for seq,rep in MERGE:
        q=seq.split();i=0
        while i<=len(ws)-len(q):
            if [x['t'].lower().strip('.,:?') for x in ws[i:i+len(q)]]==q:
                last=ws[i+len(q)-1];tail=last['t'][len(last['t'].rstrip('.,:?')):];ws[i:i+len(q)]=[dict(t=rep+tail,s=ws[i]['s'],e=last['e'])]
            i+=1
    return ws,T-GAP+.6
def find(ws,key,lo=0):
    for i in range(lo,len(ws)):
        if ws[i]['t']==key: return i
    for i in range(lo,len(ws)):
        if ws[i]['t'].lower().strip('.,:?')==key.lower().strip('.,:?'): return i
    raise SystemExit(f'cue {key!r} not found after word {lo}')
def load(f):
    ws,tot=words(f);S=SC[f];idx=[];lo=0
    for s in S:
        q=s[0].split();i=lo
        while True:
            i=find(ws,q[0],i)
            if all(ws[i+j]['t'].lower().strip('.,:?')==q[j].lower().strip('.,:?') for j in range(len(q))): break
            i+=1
        idx.append(i);lo=i+1
    st=[0]+[ws[i]['s'] for i in idx[1:]]+[tot];sc=[]
    for n,(_,h2,h1,red,cards,shots) in enumerate(S):
        a=st[n];hi=idx[n+1] if n+1<len(idx) else len(ws);cs=[];lo=idx[n]
        for x in cards: k=find(ws[:hi],x['at'],lo);lo=k+1;cs.append(dict(x,at=max(.05,ws[k]['s']-a)))
        sh=[];lo=idx[n]
        for x in shots:
            if x[1]==0: sh.append((x[0],a,*x[2:]))
            else: k=find(ws[:hi],x[1],lo);lo=k+1;sh.append((x[0],ws[k]['s'],*x[2:]))
        sc.append(dict(start=a,dur=st[n+1]-a,h1=h1,h2=h2,red=bool(red),cards=cs,shots=sh,layout=''))
    per=4 if f=='long' else 3;lim=30 if f=='long' else 23;caps=[];g=[]
    for x in ws:
        g.append(x)
        if len(g)==per or x['t'][-1] in ',.?:' or sum(len(y['t'])+1 for y in g)>lim-6: caps.append(dict(s=g[0]['s'],e=g[-1]['e'],w=g));g=[]
    if g: caps.append(dict(s=g[0]['s'],e=g[-1]['e'],w=g))
    out=[]
    for q in caps:
        if out and len(q['w'])==1 and out[-1]['w'][-1]['t'][-1] not in ',.?:' and sum(len(x['t'])+1 for x in out[-1]['w']+q['w'])<lim:
            out[-1]=dict(s=out[-1]['s'],e=q['e'],w=out[-1]['w']+q['w'])
        else: out.append(q)
    return dict(scenes=sc,caps=out,src=SRC,total=tot)
def seglist(f):
    d=load(f);s=[x for q in d['scenes'] for x in q['shots']];o=[]
    for i,x in enumerate(s):
        e=s[i+1][1] if i+1<len(s) else d['total'];o.append((x,round(e*FPS)-round(x[1]*FPS)))
    return o
def prep(f):
    d=load(f);ts=lambda x:f'{int(x//3600):02}:{int(x%3600//60):02}:{x%60:06.3f}'.replace('.',',')
    open(f"{R}/{'scam_long' if f=='long' else 'scam_short'}.srt",'w').write('\n'.join(f"{i+1}\n{ts(q['s'])} --> {ts(q['e'])}\n{' '.join(x['t'] for x in q['w'])}\n" for i,q in enumerate(d['caps'])))
    for s in d['scenes']: print(f"{s['start']:6.2f} {s['dur']:5.2f} {s['h1']:22}",[round(c['at'],1) for c in s['cards']],[(x[0],round(x[1]-s['start'],1)) for x in s['shots']])
    print('total',round(d['total'],2),'caps',len(d['caps']),'longest',max(len(' '.join(x['t'] for x in q['w'])) for q in d['caps']))
def vf(f,x,n,still=None):
    """filter for one shot; still=progress 0..1 renders one frame"""
    w,h=SIZE[f];_,_,a,b=x;pw,ph=(w,h) if f=='long' else (1080,608)
    P=f'{still}' if still is not None else f'(on/{max(1,n-1)})';L=lambda i:f'({a[i]}+({b[i]-a[i]})*{P})'
    zp=(f"crop=ih*16/9:ih,scale={pw*3}:-2:flags=lanczos,zoompan=z='{L(0)}':x='max(0,min(iw-iw/zoom,{L(1)}*iw-iw/zoom/2))':y='max(0,min(ih-ih/zoom,{L(2)}*ih-ih/zoom/2))':d={n if still is None else 1}:s={pw}x{ph}:fps={FPS}")
    if f=='long': return f'[0:v]{zp},setsar=1[v]'
    # Short: square window panning over the picture (zoom fixed per shot), on a blurred copy
    k=n if still is None else 1;Q=f'{still}' if still is not None else f'(n/{max(1,n-1)})';M=lambda i:f'({a[i]}+({b[i]-a[i]})*{Q})'
    return (f"[0:v]split[p][q];[q]scale=-2:{h},crop={w}:{h},boxblur=28:4,eq=brightness=-0.22:saturation=0.8[bg];"
            f"[p]scale=-2:{int(2160*a[0])}:flags=lanczos,crop=2160:2160:x='max(0,min(iw-2160,{M(1)}*iw-1080))':y='max(0,min(ih-2160,{M(2)}*ih-1080))',scale=1080:1080:flags=lanczos,pad=1080:1088:0:4:white[fg];[bg][fg]overlay=0:{PY-4},setsar=1[v]")
def segs(f):
    os.makedirs(f'{W}/{f}',exist_ok=True);L=seglist(f)
    def one(a):
        i,(x,n)=a
        subprocess.run(['ffmpeg','-y','-loglevel','error','-threads','2',*(['-loop','1','-framerate',str(FPS)] if f=='short' else []),'-i',f'{I}/{x[0]}.png','-filter_complex',vf(f,x,n),'-map','[v]','-frames:v',str(n),'-an','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-r',str(FPS),f'{W}/{f}/seg{i:02}.mp4'],check=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(one,enumerate(L)))
    open(f'{W}/{f}/l.txt','w').write(''.join(f"file seg{i:02}.mp4\n" for i in range(len(L))))
def audio(f):
    os.makedirs(f'{W}/{f}',exist_ok=True);d=load(f);t=d['total'];st=[s['start'] for s in d['scenes'][1:]];P=PARTS[f];ins=[]
    for p in P: ins+=['-i',f'{A}/{p}.mp3']
    fc=[f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur={GAP}[p{i}]' for i in range(len(P))]
    fc.append(''.join(f'[p{i}]' for i in range(len(P)))+f'concat=n={len(P)}:v=0:a=1,apad=whole_dur={t},asplit=2[vo][sc]')
    fc.append(f"[{len(P)}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{t},volume=0.55,afade=t=out:st={t-1.5}:d=1.5[mu]")
    for i,s in enumerate(st): m=int((s-.3)*1000);fc.append(f'anoisesrc=d=0.6:c=pink:a=0.4:r=48000,highpass=f=600,lowpass=f=5000,afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.35,aformat=channel_layouts=stereo,adelay={m}|{m}[w{i}]')
    fc.append('[mu]'+''.join(f'[w{i}]' for i in range(len(st)))+f'amix=inputs={len(st)+1}:normalize=0[bed]')
    fc.append('[bed][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350,volume=0.4[m2];[vo][m2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]')
    subprocess.run(['ffmpeg','-y','-loglevel','error',*ins,'-stream_loop','-1','-i',f'{A}/music.mp3','-filter_complex',';'.join(fc),'-map','[out]','-ar','48000','-t',str(t),f'{W}/{f}/mix.wav'],check=True)
def page(p,f,d):
    w,h=SIZE[f];b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':w,'height':h});pg.goto(f'file://{B}/hud.html');pg.evaluate('d=>setup(d)',d);return b,pg
def hud(f,part='0/1'):
    from playwright.sync_api import sync_playwright
    k,m=map(int,part.split('/'));N=sum(x[1] for x in seglist(f));o=f'{W}/{f}/hud';os.makedirs(o,exist_ok=True);prev=None
    with sync_playwright() as p:
        b,pg=page(p,f,load(f))
        for fr in range(N*k//m,N*(k+1)//m):
            ch=pg.evaluate(f'render({fr/FPS})');fn=f'{o}/{fr:05}.png'
            if os.path.lexists(fn):os.remove(fn)
            if ch or not prev: pg.screenshot(path=fn,omit_background=True);prev=fn
            else: os.link(prev,fn)
        b.close()
def mux(f):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'{W}/{f}/l.txt','-framerate',str(FPS),'-i',f'{W}/{f}/hud/%05d.png','-i',f'{W}/{f}/mix.wav','-filter_complex','[0:v][1:v]overlay=format=auto,format=yuv420p[v]','-map','[v]','-map','2:a','-c:v','libx264','-preset','medium','-crf','19','-r',str(FPS),'-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{R}/scam_{f}.mp4'],check=True)
def preview(f):
    from playwright.sync_api import sync_playwright
    d=load(f);os.makedirs(f'{W}/{f}',exist_ok=True);L=seglist(f);w,h=SIZE[f]
    def bg(a):
        i,(x,n)=a;subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{I}/{x[0]}.png','-filter_complex',vf(f,x,n,.9),'-map','[v]','-frames:v','1',f'{W}/{f}/bg{i:02}.png'],check=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(bg,enumerate(L)))
    with sync_playwright() as p:
        b,pg=page(p,f,d)
        for i,(x,n) in enumerate(L):
            t=x[1]+n/FPS*.9
            pg.evaluate(f"document.body.style.background='url(file://{W}/{f}/bg{i:02}.png) center/cover'");pg.evaluate(f'render({t})');pg.wait_for_timeout(150)
            pg.screenshot(path=f'{W}/{f}/pv{i:02}.png')
        b.close()
    cols=5 if f=='long' else 6;rows=-(-len(L)//cols)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{W}/{f}/pv%02d.png','-vf',f"scale={480 if f=='long' else 300}:-1,tile={cols}x{rows}",'-frames:v','1',f'{W}/{f}_pv.png'],check=True)
if __name__=='__main__': globals()[sys.argv[1]](*sys.argv[2:])
