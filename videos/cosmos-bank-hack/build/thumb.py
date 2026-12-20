from playwright.sync_api import sync_playwright
R='/home/user/Network-Kings/videos/cosmos-bank-hack'
def page(big,small,tag):
    return f'''<html><meta charset="utf-8"><body style="margin:0;width:100vw;height:100vh;background:radial-gradient(circle at 25% 20%,#1a3d7a,#050b17 75%);font-family:'DejaVu Sans';color:#fff;display:flex;flex-direction:column;justify-content:center;padding:0 7vw;box-sizing:border-box;gap:2vmin">
<div style="font-size:3vmin;font-weight:700;color:#7fb8ff;letter-spacing:.5vmin">{tag}</div>
<div style="font-size:15vmin;font-weight:900;line-height:1;color:#ff3b4e;text-shadow:0 0 4vmin #ff3b4e88">{big}</div>
<div style="font-size:7vmin;font-weight:900;line-height:1.1">{small}</div>
<div style="font-size:3.2vmin;font-weight:700;color:#7fb8ff;margin-top:2vmin">NETWORK KINGS</div></body></html>'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox'])
    for name,vp,args in [('thumbnail_long',(1280,720),('₹94 CRORE<br>GAYAB','BANK KO PATA<br>BHI NAHI CHALA','COSMOS BANK HACK')),('cover_short',(1080,1920),('₹78 CRORE<br>7 GHANTE','NAKLI ATM<br>SWITCH','CYBER HEIST'))]:
        pg=b.new_page(viewport={'width':vp[0],'height':vp[1]}); pg.set_content(page(*args)); pg.screenshot(path=f'{R}/{name}.png'); pg.close()
