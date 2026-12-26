import sys; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
serve()
with sync_playwright() as p:
    for q in('low','med','high','ultra'):
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--mute-audio']); g=b.new_context(viewport={'width':1280,'height':720}).new_page(); sz=[]
        g.add_init_script("window.requestAnimationFrame=f=>1"); g.on('response',lambda r:sz.append((r.url,len(r.body()) if r.ok else 0)) if '8811' in r.url else None)
        g.goto('http://127.0.0.1:8811/jorj1989f24/games/acceptable-losses-beta/index.html'); g.wait_for_timeout(1200); a=sum(s for _,s in sz); g.click(f'#ask [data-q="{q}"]'); ready(g); print(q,'after choice %.1f MB'%((sum(s for _,s in sz)-a)/1e6),flush=True); b.close()
    b,g,log=open_game(p,'beta','low'); ready(g)
    for n,js in(('lose','{map:"flats"}'),('win','{map:"flats"}'),('mlose','{m:"m1",map:"flats"}')):
        g.evaluate(f"game.begin(false,{js})"); t=1 if n=='win' else 0
        g.evaluate("t=>{for(let i=0;i<40;i++)game.step(.05,0,false);for(let k=0;k<60&&!game.S.over;k++){for(const e of [...game.S.ents.values()])if(e.team===t)game.hurt(e,1e6,null,1-t,null);for(let i=0;i<10;i++)game.step(.05,0,false)}}",t); g.wait_for_timeout(7500); g.evaluate("game.step(.05,0,true)"); g.screenshot(path=f'/home/claude/_al/ui/end_{n}.png'); print(n,g.evaluate("[game.S.over,!document.getElementById('end').hidden,document.getElementById('endH').textContent]"),flush=True); g.evaluate("game.closeS('end')")
    g.evaluate("game.begin(false,{map:'city'})"); print('city landmark',g.evaluate("game.landAt")); g.evaluate("()=>{game.G.uFow.value=0;const l=game.landAt;if(l){const v=game.view;v.x=l[0];v.z=l[2];v.d=46;v.yaw=.3;v.tilt=-.1}game.step(.02,0,true);game.G.uFow.value=0;for(let i=0;i<4;i++)game.placeCam(1);game.step(.02,0,true)}"); g.add_style_tag(content='#hud{visibility:hidden}'); g.screenshot(path='/home/claude/_al/ui/city_land.png'); print([l for l in log if 'GPU' not in l][:3]); b.close()
