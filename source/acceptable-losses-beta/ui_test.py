import sys,time,json; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
serve(); O='/home/claude/_al/ui/'; os.makedirs(O,exist_ok=True)
with sync_playwright() as p:
    b,g,log=open_game(p,'beta','med',store={}); g.evaluate("localStorage.removeItem('alb.noask');localStorage.removeItem('alb.q')"); b.close()
    # chooser: a clean first visit, counting what is downloaded before and after the choice
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--mute-audio'])
    c=b.new_context(viewport={'width':1280,'height':720}); g=c.new_page(); log=[]; sz=[]
    g.on('response',lambda r:sz.append((r.url.split('8811/')[-1],int(r.headers.get('content-length',0)))) if '8811' in r.url else None)
    g.on('pageerror',lambda e:log.append('PAGEERROR '+str(e)[:300])); g.on('console',lambda m:log.append(m.text[:300]) if m.type=='error' else None)
    g.goto('http://127.0.0.1:8811/jorj1989f24/games/acceptable-losses-beta/index.html'); g.wait_for_timeout(1500)
    print('before choice: %.0f KB in %d files'%(sum(s for _,s in sz)/1024,len(sz)),[u for u,s in sz if s>90000]); g.screenshot(path=O+'ask.png')
    g.set_viewport_size({'width':390,'height':844}); g.screenshot(path=O+'ask_phone.png'); g.set_viewport_size({'width':1280,'height':720})
    g.keyboard.press('ArrowDown'); g.keyboard.press('ArrowUp'); f=g.evaluate("document.activeElement.dataset.q"); n0=len(sz); g.keyboard.press('Enter'); t=time.time(); ready(g)
    print('focused',f,'| after Quick: %.1f MB, %.0fs'%(sum(s for _,s in sz)/1e6,time.time()-t), 'quality',g.evaluate("game.quality+' '+localStorage.getItem('alb.boot')"),flush=True)
    g.wait_for_timeout(1500); g.screenshot(path=O+'title.png')
    g.set_viewport_size({'width':390,'height':844}); g.wait_for_timeout(700); g.screenshot(path=O+'title_phone.png'); g.set_viewport_size({'width':1280,'height':720})
    g.click('#bSet0'); g.wait_for_timeout(400); g.screenshot(path=O+'set.png'); n=g.evaluate("Object.fromEntries(Object.entries(game.SETS).map(([k,v])=>[k,v.reduce((a,x)=>a+x[1].length,0)]))"); print('settings',n)
    # change every setting, check it took, reload and check it was kept
    r=g.evaluate("""()=>{const bad=[],got={};for(const k in game.SETS)for(const[,l]of game.SETS[k])for(const r of l){if(['Graphics level','Graphics chip'].includes(r.n))continue;const o=r.get();let v=r.on?!o:r.c?r.c[(r.c.findIndex(c=>String(c[0])===String(o))+1)%r.c.length][0]:(+o+r.st<=r.max?+o+r.st:+o-r.st);r.set(v);if(String(r.get())!==String(v))bad.push(r.n+': '+o+' > '+v+' got '+r.get());got[r.n]=String(r.get())}return{bad,got}}"""); print('did not take:',r['bad'])
    g.screenshot(path=O+'extreme.png'); g.reload(); 
    if g.evaluate("!document.getElementById('ask').hidden"): g.click('#qs button.on')
    ready(g); k=g.evaluate("got=>{const bad=[];for(const k in game.SETS)for(const[,l]of game.SETS[k])for(const r of l)if(r.n in got&&String(r.get())!==got[r.n])bad.push(r.n+': '+got[r.n]+' got '+r.get());return bad}",r['got']); print('not kept after reload:',k)
    g.evaluate("game.openSet();document.getElementById('sR2').click()"); print('after reset:',g.evaluate("JSON.stringify(game.O)")); g.evaluate("game.closeS('sett')")
    for s,i in(('camp','game.openCamp()'),('skir','game.openSkir()'),('worlds','game.openMoon()'),('help',"game.openS('help')")): g.evaluate(i); g.wait_for_timeout(300); g.screenshot(path=O+s+'.png'); g.keyboard.press('Escape')
    g.evaluate("game.begin(false,{map:'flats'})"); g.wait_for_timeout(2500); g.screenshot(path=O+'hud.png'); g.keyboard.press('Escape'); g.wait_for_timeout(400); g.screenshot(path=O+'pause.png'); g.evaluate("game.closeS('pause');game.openResearch()"); g.wait_for_timeout(300); g.screenshot(path=O+'research.png'); g.evaluate("game.closeS('research');game.openDesigner()"); g.wait_for_timeout(900); g.screenshot(path=O+'design.png')
    print('bed',g.evaluate("JSON.stringify(game.bed)")); print('errors',log[:8]); b.close()
