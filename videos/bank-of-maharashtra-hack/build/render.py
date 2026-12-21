import json, re, subprocess, sys, os
from playwright.sync_api import sync_playwright
R='/home/user/Network-Kings/videos/bank-of-maharashtra-hack'; A=f'{R}/audio'; B=f'{R}/build'
GAP=0.35; FPS=30
LONG=[
 ("L01","hook",dict(tag='SARKARI BANK'),"₹92.5 CRORE","4 DIN · 1 SARKARI BANK",True,
  "Chaar din. Ek sarkari bank. Aur hackers ne uda diye... baanve point paanch crore rupaye. Kisi ATM se nahi. Kisi customer ke phone se nahi. Seedha bank ke system ke andar se."),
 ("L02","bankIntro",dict(dateAt='w:chaudah'),"KYA HUA?","POLICE KE MUTABIQ",False,
  "Ye hai Bank of Maharashtra, Pune ka ek public sector bank. Police ke mutabiq, chaudah se satrah December ke beech, bank ke corporate accounts se paisa chupchaap nikalta raha."),
 ("L03","makerChecker",dict(at=['w:maker,','w:checker,','w:Saath','w:Isse'],eyesAt='w:four'),"MAKER + CHECKER + OTP","BADE PAYMENT KA SAFETY LOCK",False,
  "Pehle ek cheez samjho. Bank mein bada payment do log milkar karte hain. Ek maker, jo payment banata hai. Aur ek checker, jo use approve karta hai. Saath mein OTP. Isse kehte hain four eyes principle. Do aankhon ki jagah, chaar aankhein."),
 ("L04","attack",dict(server='MAHAPAY SERVER',serverSub='Corporate payments',hitAt='w:attack',tags=['MAKER-CHECKER ROLES: TAMPERED','OTP: MANIPULATED','ENTRY: MAHAPAY (PRIMA FACIE)'],tagAt=['w:Maker','w:manipulate','w:Shuruaati']),"SYSTEM HACKED","POLICE KE MUTABIQ · SHURUAATI JAANCH",True,
  "Police ke mutabiq, hackers ne bank ke server aur systems par attack kiya. Maker aur checker ke roles ke saath chhed-chhaad ki, aur OTP facility ko manipulate kiya. Shuruaati jaanch mein lagta hai ki entry bank ke MahaPay server se hui."),
 ("L05","flow",dict(flowAt='w:Ek',countDur=3),"PAISA BIKHER DIYA","TAAKI TRAIL TOOT JAAYE",False,
  "Iske baad shuru hua paisa bhejne ka khel. Ek hazaar ek sau terah transactions. Sattaavan alag alag banks ke accounts mein. Taaki paise ka trail toot jaaye."),
 ("L06","victims",dict(bAt='w:BCCI',okAt='w:Lekin'),"KISKA PAISA GAYA?","CORPORATE ACCOUNTS",False,
  "Sabse bada jhatka laga Maharashtra ki Mukhyamantri Gram Sadak Yojana ke account ko. Lagbhag atthaasi crore rupaye. BCCI ka account bhi target hua. Lekin BCCI ka kehna hai ki uska poora paisa wapas aa gaya, aur use koi nuksaan nahi hua."),
 ("L07","safe",dict(exAt='w:Bank'),"AAM CUSTOMERS?","POLICE KE MUTABIQ",False,
  "Aur aam customers? Police ke mutabiq, kisi aam aadmi ke account se paisa nahi nikla. Bank ne stock exchange ko bataya ki iska business par koi material impact hone ki ummeed nahi hai."),
 ("L08","police",dict(at=['w:FIR','w:kareeb','w:Abhi']),"JAANCH JAARI HAI","PUNE CYBER POLICE",False,
  "Pune cyber police ne FIR darj ki hai, aur kareeb do sau police karmi jaanch mein lage hain. Abhi tak kisi giraftaari ki khabar nahi hai. Paisa wapas milega ya nahi, ye kehna abhi jaldbaazi hogi."),
 ("L09","lessons",dict(at=['w:Ek:','w:Do:','w:Teen:']),"KAISE ROKEIN?","3 ZAROORI CONTROLS",False,
  "Seekh kya hai? Ek: admin aur approval roles par kadi nazar. Isse kehte hain privileged access management. Do: ek saath hazaaron transfers ho, toh turant alert. Teen: chaubees ghante chalne waali SOC team. Kyunki ek kamzor control, aur baanve crore gaayab."),
 ("L10","cta",dict(ctaAt='w:Agar'),"AAPKA NEXT STEP","CYBERSECURITY CAREER",False,
  "Aise attacks rokne waale cybersecurity experts ki demand tezi se badh rahi hai. Agar aap ye career banana chahte ho, toh Network Kings ke saath shuruaat karo. Link description mein hai."),
]
SHORT=[
 ("H1","hook",dict(tag='SARKARI BANK'),"₹92.5 CRORE","4 DIN MEIN GAAYAB",True,
  "Chaar din mein ek sarkari bank se baanve point paanch crore gaayab. Aur hackers ne kisi ATM ko nahi, bank ke system ko hi hack kar liya."),
 ("H2","attack",dict(server='BANK SERVER',serverSub='Bank of Maharashtra',hitAt=1.0,tags=['MAKER-CHECKER: TAMPERED','OTP: MANIPULATED'],tagAt=['w:maker','w:OTP']),"SYSTEM HACKED","DEC 2026 · POLICE KE MUTABIQ",True,
  "Bank of Maharashtra, December do hazaar chabbees. Police ke mutabiq, hackers ne maker checker approval aur OTP system ke saath chhed-chhaad ki."),
 ("H3","flow",dict(flowAt=0.4,countDur=2.5),"PAISA BIKHER DIYA","~₹88 CR GRAM SADAK YOJANA SE",False,
  "Fir ek hazaar ek sau terah transactions, sattaavan banks mein. Sabse zyada, lagbhag atthaasi crore, Gram Sadak Yojana ke account se."),
 ("H4","cta",dict(ctaAt='w:Aise'),"CUSTOMERS SAFE","JAANCH JAARI HAI",False,
  "Aam customers ka paisa safe hai, aur jaanch jaari hai. Aise attacks rokna seekhna hai? Link description mein."),
]
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
def silences(f):
    out=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','silencedetect=n=-35dB:d=0.15','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',out)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',out)]
    return list(zip(st,en))
def word_times(f,text):
    d=dur(f); sil=silences(f)
    speech_start = sil[0][1] if sil and sil[0][0]<0.05 else 0.0
    sil=[s for s in sil if s[0]>0.05]
    end = sil[-1][0] if sil and sil[-1][1]>d-0.1 else d
    clauses=[c.strip() for c in re.split(r'(?<=[,.?!:])\s+',text) if c.strip()]
    # proportional boundaries snapped to silences
    lens=[len(c) for c in clauses]; tot=sum(lens); bounds=[speech_start]; acc=0
    mids=[(a+b)/2 for a,b in sil if b<end-0.01]; used=set()
    for L in lens[:-1]:
        acc+=L; tgt=speech_start+(end-speech_start)*acc/tot
        cands=[(abs(m-tgt),i) for i,m in enumerate(mids) if i not in used and m>bounds[-1]+0.2]
        if cands and min(cands)[0]<0.9:
            _,i=min(cands); used.add(i); bounds.append(mids[i])
        else: bounds.append(tgt)
    bounds.append(end)
    words=[]
    for ci,c in enumerate(clauses):
        s=bounds[ci]; e=bounds[ci+1]
        # trim silence inside the boundary
        for a,b in sil:
            if abs((a+b)/2-s)<0.01: s=b
            if abs((a+b)/2-e)<0.01: e=a
        ws=c.split(); wl=[len(w)+2 for w in ws]; T=sum(wl); t=s
        for w,l in zip(ws,wl):
            dd=(e-s)*l/T; words.append(dict(t=w,s=t,e=t+dd)); t+=dd
    return words
def resolve(v,words):
    if isinstance(v,list): return [resolve(x,words) for x in v]
    if isinstance(v,str) and v.startswith('w:'):
        k=v[2:].lower().strip(',.:?')
        for w in words:
            if w['t'].lower().strip(',.:?!').startswith(k): return round(w['s'],2)
        raise SystemExit(f'word not found {v}')
    return v
def build(name,scenes,size):
    T=0; sc=[]; caps=[]; srt=[]; n=1
    for sid,typ,cfg,h1,h2,red,vo in scenes:
        f=f'{A}/{sid}.mp3'; d=dur(f)+GAP; words=word_times(f,vo)
        cfg={k:resolve(v,words) for k,v in cfg.items()}
        sc.append(dict(start=T,dur=d,type=typ,cfg=cfg,h1=h1,h2=h2,red=red))
        per=4 if size[0]>size[1] else 3
        for i in range(0,len(words),per):
            g=words[i:i+per]; s=T+g[0]['s']; e=T+g[-1]['e']
            # break groups at clause ends
            caps.append(dict(s=s,e=e+0.12,w=[dict(t=w['t'],s=T+w['s'],e=T+w['e']) for w in g]))
            def ts(x):h=int(x//3600);m=int(x%3600//60);s_=x%60;return f'{h:02}:{m:02}:{s_:06.3f}'.replace('.',',')
            srt.append(f"{n}\n{ts(s)} --> {ts(e+0.12)}\n{' '.join(w['t'] for w in g)}\n"); n+=1
        T+=d
    open(f'{R}/{name}.srt','w').write('\n'.join(srt))
    json.dump(dict(scenes=sc,caps=caps),open(f'{B}/{name}_timeline.json','w'),indent=1)
    total=T; frames=int(total*FPS)
    if os.environ.get('PREVIEW'):
        with sync_playwright() as p:
            b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox'])
            pg=b.new_page(viewport={'width':size[0],'height':size[1]})
            pg.goto(f'file://{B}/engine.html'); pg.evaluate('d=>setup(d)',dict(scenes=sc,caps=caps,src='Source: Outlook India, PTI / Millennium Post, Pune Police (Dec 2026)'))
            for i,s_ in enumerate(sc):
                tt=s_['start']+s_['dur']*0.7
                pg.evaluate(f'render({tt})'); pg.screenshot(path=f'{B}/pv_{name}_{i:02}.jpg',type='jpeg',quality=70)
            b.close()
        print('preview',name,total); return
    # audio: voice track
    ins=[];fl=[]
    for i,(sid,*_ ) in enumerate(scenes):
        ins+=['-i',f'{A}/{sid}.mp3']; fl.append(f'[{i}:a]aresample=44100,apad=pad_dur={GAP}[a{i}]')
    fl.append(''.join(f'[a{i}]' for i in range(len(scenes)))+f'concat=n={len(scenes)}:v=0:a=1[v]')
    subprocess.run(['ffmpeg','-y','-loglevel','error',*ins,'-filter_complex',';'.join(fl),'-map','[v]','-ac','2',f'{B}/{name}_voice.wav'],check=True)
    # music bed: dark synth drone + pulse, plus whoosh at scene changes
    starts=[s['start'] for s in sc[1:]]
    bed=(f"aevalsrc='0.22*sin(2*PI*55*t)*(0.6+0.4*sin(2*PI*0.25*t))+0.12*sin(2*PI*82.4*t)+0.08*sin(2*PI*110*t)*(0.5+0.5*sin(2*PI*0.5*t))"
         f"+0.18*sin(2*PI*48*t)*exp(-8*mod(t,0.75))':s=44100:d={total:.2f}")
    wh=[]; 
    for i,s0 in enumerate(starts):
        wh.append(f"anoisesrc=d=0.6:c=pink:a=0.5,highpass=f=600,lowpass=f=5000,afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.35,adelay={int((s0-0.3)*1000)}|{int((s0-0.3)*1000)}[w{i}]")
    fc=[f"{bed},lowpass=f=900,volume=0.5[bed]"]+wh
    mix='[bed]'+''.join(f'[w{i}]' for i in range(len(wh)))+f'amix=inputs={len(wh)+1}:normalize=0,aformat=channel_layouts=stereo[music]'
    fc.append(mix)
    fc.append(f"[0:a]asplit=2[vo][sc];[music][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];[duck]volume=0.35[m2];[vo][m2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{B}/{name}_voice.wav','-filter_complex',';'.join(fc),'-map','[out]','-ar','48000','-t',f'{total:.2f}',f'{B}/{name}_mix.wav'],check=True)
    # video frames
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-i',f'{B}/{name}_mix.wav',
        '-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-r',str(FPS),'-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{R}/{name}.mp4'],stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader'])
        pg=b.new_page(viewport={'width':size[0],'height':size[1]})
        pg.goto(f'file://{B}/engine.html'); pg.evaluate('d=>setup(d)',dict(scenes=sc,caps=caps,src='Source: Outlook India, PTI / Millennium Post, Pune Police briefing (Dec 2026). Figures as reported; probe ongoing.'))
        lim=int(sys.argv[3]) if len(sys.argv)>3 else frames
        for fr in range(min(frames,lim)):
            pg.evaluate(f'render({fr/FPS})')
            ff.stdin.write(pg.screenshot(type='jpeg',quality=90))
            if fr%300==0: print(name,fr,'/',frames,flush=True)
        b.close()
    ff.stdin.close(); ff.wait(); print(name,'done',total)
def still(name,scenes,size,times):
    # quick preview frames
    pass
which=sys.argv[1] if len(sys.argv)>1 else 'both'
if which in('long','both'): build('final_long',LONG,(1920,1080))
if which in('short','both'): build('final_short',SHORT,(1080,1920))
