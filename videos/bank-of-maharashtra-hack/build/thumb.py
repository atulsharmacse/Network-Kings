"""Thumbnail and Short cover from the AI stills."""
from playwright.sync_api import sync_playwright
R='/home/user/Network-Kings/videos/bank-of-maharashtra-hack'
CSS="*{margin:0;box-sizing:border-box}body{width:100vw;height:100vh;overflow:hidden;font-family:Inter,sans-serif;font-weight:900;color:#fff;background-size:cover}h1{font-weight:900;letter-spacing:-.035em;line-height:.92;color:#ffd42e;text-shadow:0 6px 0 #0009,0 0 50px #000c}.r{display:inline-block;background:#e5122f;border-radius:14px;box-shadow:0 12px 40px #000a}.b{position:absolute;letter-spacing:.18em;font-weight:800}.b b{color:#ffc83d}.w{position:absolute}"
J=[('thumbnail_long',1280,720,'01b',"linear-gradient(#0000 30%,#02050ccc 100%)","background-position:center",
 "<div class=w style='left:44px;bottom:34px'><div class=r style='font-size:52px;padding:8px 24px;margin-bottom:14px'>BANK HACKED</div><h1 style='font-size:196px'>₹92.5 CR</h1></div><div class=b style='right:36px;top:30px;font-size:22px'>NETWORK <b>KINGS</b></div>"),
 ('cover_short',1080,1920,'s1',"linear-gradient(#0000 40%,#02050cee 78%)","background-position:center",
 "<div class=w style='left:60px;right:60px;top:1010px;text-align:center'><div class=r style='font-size:64px;padding:12px 32px;margin-bottom:26px'>BANK HACKED</div><h1 style='font-size:250px'>₹92.5<br>CRORE</h1></div><div class=b style='left:0;right:0;text-align:center;top:215px;font-size:32px'>NETWORK <b>KINGS</b></div>")]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox'])
    for n,w,h,img,g,pos,html in J:
        pg=b.new_page(viewport={'width':w,'height':h});open(f'{R}/build/_t.html','w').write(f"<meta charset=utf-8><style>{CSS}body{{background-image:{g},url(../images/{img}.png);{pos}}}</style>{html}")
        pg.goto(f'file://{R}/build/_t.html');pg.wait_for_timeout(400);pg.screenshot(path=f'{R}/{n}.png');pg.close()
    b.close()
import os;os.remove(f'{R}/build/_t.html')
