import json, os, re, subprocess, random, sys
from playwright.sync_api import sync_playwright
ROOT='/home/user/Network-Kings/videos/cosmos-bank-hack'
A=f'{ROOT}/audio'; W=f'{ROOT}/build'
LONG=[
("L01","7 GHANTE. 28 DESH.","₹78 CR",[],"map","Socho, ek weekend. Sirf saat ghante. Aur ek bank ke debit cards se, atthaais deshon mein, atthattar crore rupaye nikal liye gaye. Bank ko pata bhi nahi chala."),
("L02","COSMOS BANK, PUNE 2018","~₹94 CR",[],"","Yeh koi movie nahi hai. Yeh hua tha Pune ke Cosmos Bank ke saath, August do hazaar atharah mein. Total nuksaan: lagbhag chaurani crore rupaye."),
("L03","ATM SWITCH = GATEKEEPER","",["CARD","ATM","SWITCH","BANK"],"2","Pehle samjho, ATM ka payment kaise chalta hai. Aap card lagate ho, request ek ATM switch ke paas jaati hai. Yeh switch bank se poochta hai: paisa hai? Haan bola, toh cash nikalta hai. Bas, yeh switch hi hackers ka target tha."),
("L04","FAKE SWITCH. SAB APPROVE.","",["CLONED CARD","FAKE SWITCH","APPROVED"],"1","Hackers ne bank ke andar malware pahunchaya. Is malware ne ek nakli, proxy switch bana diya. Ab har payment request is nakli switch se guzarti thi, aur woh sab ko approve kar deta tha."),
("L05","11 AUG: ~₹78 CRORE","14,849",["card transactions","28 countries · 7 hours"],"sub","Ab hackers ke paas cloned Visa aur RuPay debit cards the. Gyaarah August ko, dopahar teen se raat dus baje tak, hazaaron transactions hue. Lagbhag chauda hazaar aath sau unchaas card transactions. Sirf saat ghante mein, atthaais deshon mein, kareeb atthattar crore rupaye."),
("L06","13 AUG: SWIFT ~₹13.9 CR","",["COSMOS BANK","SWIFT","HONG KONG"],"1","Lekin kahani yahan khatam nahi hui. Terah August ko hackers ne SWIFT system se bhi paisa bheja. Lagbhag terah point nau crore rupaye, Hong Kong ki ek company ke account mein."),
("L07","RECONCILIATION NE PAKDA","",["LOGS","MISMATCH","ALERT"],"1","Bank ko pata kaise chala? Reconciliation mein gadbad nazar aayi: bahar ke deshon mein bahut zyada withdrawals. Tab jaake police aur CERT-In ko khabar gayi."),
("L08","CUSTOMERS SAFE. BANK KA LOSS.","",["CUSTOMER ACCOUNTS: SAFE","CORE BANKING: UNTOUCHED","ATTRIBUTION: NOT CONFIRMED"],"ok","Ek important baat. Bank ne kaha ki customers ke accounts safe the, aur core banking system ko haath nahi lagaya gaya. Nuksaan bank ka hua. Kuch reports ke mutabiq, is tarah ke attacks ke peeche North Korea ke Lazarus group jaise gang ho sakte hain, lekin yeh official confirmation nahi hai."),
("L09","MONITOR. SEGMENT. DEFEND.","",["1  SEGMENT NETWORKS","2  MONITOR LIVE","3  SOC TEAM"],"ok","Seekh kya mili? Ek: ATM switch aur payment systems ko alag network mein rakho. Do: har transaction ki real time monitoring karo. Teen: malware aur unusual activity ke liye SOC team rakho. Cybersecurity sirf hacking nahi, defense bhi hai."),
("L10","CYBERSECURITY CAREER START","NETWORK KINGS",[],"","Agar aap cybersecurity mein career banana chahte ho, toh Network Kings ke saath shuruaat karo. Link description mein hai."),
]
SHORT=[
("H1","7 GHANTE. ₹78 CRORE.","₹78 CR",[],"map","Saat ghante mein atthaais deshon se atthattar crore nikal liye. Aur bank ko pata nahi chala."),
("H2","NAKLI ATM SWITCH","",["CARD","FAKE SWITCH","APPROVED"],"1","Pune ka Cosmos Bank, August do hazaar atharah. Hackers ne ATM switch mein malware dala aur ek nakli switch bana diya."),
("H3","TOTAL ~₹94 CRORE","~₹94 CR",["ATM: ~₹78 CR","SWIFT: ~₹13.9 CR"],"sub","Nakli switch har cloned card ko approve karta gaya. Fir SWIFT se Hong Kong mein bhi terah crore bheje. Total: lagbhag chaurani crore."),
("H4","CYBERSECURITY SEEKHO","NETWORK KINGS",["CUSTOMERS SAFE","BANK KA LOSS"],"ok","Customers ke accounts safe the, nuksaan bank ka hua. Yahi hai cybersecurity ki zaroorat. Career banana hai? Link description mein."),
]
CSS="""*{box-sizing:border-box;margin:0}body{width:100vw;height:100vh;background:radial-gradient(circle at 30% 20%,#14305f,#07101f 70%);font-family:'DejaVu Sans',sans-serif;color:#fff;display:flex;align-items:center;justify-content:center;overflow:hidden;position:relative}
.wrap{display:flex;flex-direction:column;align-items:center;gap:4vmin;width:88vw;text-align:center}
h1{font-size:8.2vmin;font-weight:900;line-height:1.1;letter-spacing:.2vmin}
.stat{font-size:17vmin;font-weight:900;color:#ff3b4e;text-shadow:0 0 4vmin #ff3b4e66}
.chips{display:flex;align-items:center;gap:2.5vmin;flex-wrap:wrap;justify-content:center}
.portrait .chips{flex-direction:column}
.chip{padding:2.4vmin 3.6vmin;border:.6vmin solid #4aa3ff;border-radius:2vmin;font-size:4.4vmin;font-weight:700;background:#0c2447}
.chip.hot{border-color:#ff3b4e;background:#4a0f1a;color:#ffd5d9}.chip.ok{border-color:#2ee59d;background:#06382a}
.arr{font-size:5vmin;color:#7fb8ff}.portrait .wrap{margin-top:-24vh}.portrait .arr{transform:rotate(90deg)}
.map{position:absolute;inset:0;opacity:.55}.dot{position:absolute;width:1.6vmin;height:1.6vmin;border-radius:50%;background:#ff3b4e;box-shadow:0 0 2vmin #ff3b4e}
.brand{position:absolute;top:7vmin;left:8vmin;font-size:2.6vmin;font-weight:700;color:#7fb8ff;letter-spacing:.4vmin}
.src{position:absolute;bottom:6vmin;font-size:2vmin;color:#7a8aa8}"""
def html(portrait,title,stat,chips,mode,seed):
    random.seed(seed); h=''
    if mode=='map':
        h+='<div class="map">'+''.join(f'<div class="dot" style="left:{random.randint(5,95)}%;top:{random.randint(8,90)}%"></div>' for _ in range(28))+'</div>'
    body=f'<h1>{title}</h1>'
    if stat: body+=f'<div class="stat">{stat}</div>'
    if chips:
        cs=''
        for i,c in enumerate(chips):
            cls=''
            if mode in('1',) and i==1: cls='hot'
            if mode=='2' and i==2: cls='hot'
            if mode=='ok': cls='ok'
            cs+=f'<div class="chip {cls}">{c}</div>'
            if mode not in('ok','sub') and i<len(chips)-1: cs+='<div class="arr">➜</div>'
        body+=f'<div class="chips">{cs}</div>'
    return f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{"portrait" if portrait else ""}">{h}<div class="brand">NETWORK KINGS</div><div class="wrap">{body}</div><div class="src">Source: news &amp; security reports on 2018 Cosmos Bank cyber attack</div></body></html>'
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
def ts(t):
    h=int(t//3600);m=int(t%3600//60);s=t%60
    return f'{h:02}:{m:02}:{s:06.3f}'.replace('.',',')
def srt(scenes,words_per,offset_fn):
    out=[];n=1;t0=0.0
    for sid,*_r,vo in scenes:
        d=dur(f'{A}/{sid}.mp3'); ws=vo.split(); 
        groups=[ws[i:i+words_per] for i in range(0,len(ws),words_per)]
        tot=sum(len(' '.join(g)) for g in groups); t=t0
        for g in groups:
            l=len(' '.join(g))/tot*(d-0.1)
            out.append(f'{n}\n{ts(t)} --> {ts(t+l)}\n{" ".join(g)}\n'); n+=1; t+=l
        t0+=d+0.2
    return '\n'.join(out)
def build(name,scenes,portrait,words_per):
    size=(1080,1920) if portrait else (1920,1080)
    clips=[]
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox']); pg=b.new_page(viewport={'width':size[0],'height':size[1]})
        for i,(sid,title,stat,chips,mode,vo) in enumerate(scenes):
            pg.set_content(html(portrait,title,stat,chips,mode,i)); png=f'{W}/{sid}.png'; pg.screenshot(path=png)
            d=dur(f'{A}/{sid}.mp3')+0.2; frames=int(d*30); clip=f'{W}/{sid}.mp4'
            zp=f"zoompan=z='1+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={size[0]}x{size[1]}:fps=30"
            subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-i',png,'-i',f'{A}/{sid}.mp3','-vf',zp+f",fade=t=in:st=0:d=0.15,fade=t=out:st={d-0.15:.2f}:d=0.15,format=yuv420p",'-af','apad=pad_dur=0.2','-t',f'{d:.2f}','-c:v','libx264','-r','30','-c:a','aac','-b:a','192k','-ar','44100','-ac','2',clip],check=True)
            clips.append(clip)
        b.close()
    open(f'{W}/{name}.txt','w').write(''.join(f"file '{c}'\n" for c in clips))
    s=srt(scenes,words_per,None); open(f'{ROOT}/{name}.srt','w').write(s)
    style='FontName=DejaVu Sans,Bold=1,FontSize=%d,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=4,Alignment=2,MarginV=%d'%((16,24) if not portrait else (11,70))
    raw=f'{W}/{name}_raw.mp4'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{W}/{name}.txt','-c','copy',raw],check=True)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',raw,'-vf',f"subtitles={ROOT}/{name}.srt:force_style='{style}'",'-af','loudnorm=I=-14:TP=-1.5:LRA=11','-c:v','libx264','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','192k',f'{ROOT}/{name}.mp4'],check=True)
    print(name,dur(f'{ROOT}/{name}.mp4'))
which=sys.argv[1:] or ['long','short']
if 'long' in which: build('final_long',LONG,False,5)
if 'short' in which: build('final_short',SHORT,True,3)
