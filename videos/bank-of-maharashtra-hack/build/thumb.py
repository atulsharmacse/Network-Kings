from playwright.sync_api import sync_playwright
R='/home/user/Network-Kings/videos/bank-of-maharashtra-hack'; B=R+'/build'
jobs=[('thumbnail_long',(1280,720),'₹92.5 CRORE','BANK KA SYSTEM HACK',(150,52,200,470)),('cover_short',(1080,1920),'₹92.5<br>CRORE','4 DIN MEIN GAAYAB',(190,60,980,1400))]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox'])
    for name,(w,h),h1,h2,(f1,f2,t1,t2) in jobs:
        pg=b.new_page(viewport={'width':w,'height':h}); pg.goto(f'file://{B}/engine.html')
        pg.evaluate("d=>setup(d)",dict(scenes=[dict(start=0,dur=10,type='hook',cfg={},h1=h1,h2=h2,red=True)],caps=[],src=''))
        pg.evaluate("render(2.2)")
        pg.evaluate(f"""()=>{{const a=document.getElementById('h1'),b=document.getElementById('h2');a.style.fontSize='{f1}px';a.style.top='{t1}px';a.style.transform='none';a.style.opacity=1;a.style.lineHeight='1.05';
          b.style.fontSize='{f2}px';b.style.top='{t2}px';b.style.opacity=1;b.style.color='#fff';b.style.fontWeight='900';b.style.background='#e0263c';b.style.display='inline-block';b.style.left='50%';b.style.right='auto';b.style.transform='translateX(-50%) rotate(-2deg)';b.style.padding='8px 28px';b.style.whiteSpace='nowrap';b.style.borderRadius='12px';
          document.getElementById('cam').style.setProperty('--camtop','{'72%' if w>h else '38%'}');document.getElementById('viewport').style.opacity=1;}}""")
        pg.evaluate("render(2.2)")
        pg.evaluate(f"()=>{{const a=document.getElementById('h1');a.style.transform='none';a.style.opacity=1;a.style.fontSize='{f1}px';a.style.top='{t1}px';const b=document.getElementById('h2');b.style.opacity=1;document.getElementById('viewport').style.opacity=1;document.getElementById('flash').style.opacity=0}}")
        pg.screenshot(path=f'{R}/{name}.png'); pg.close()
    b.close()
