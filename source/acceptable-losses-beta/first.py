import sys,time; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
serve(); q=sys.argv[1] if len(sys.argv)>1 else 'med'
with sync_playwright() as p:
    for w in (sys.argv[2:] or ['beta']):
        t=time.time(); b,g,log=open_game(p,w,q); print(w,ready(g),'%.0fs'%(time.time()-t),flush=True); print('\n'.join(log[:12]),flush=True)
        g.evaluate("document.getElementById('title').style.visibility='hidden';for(let i=0;i<40;i++)game.step(.05,0,false);game.step(.016)")
        g.screenshot(path=f'/home/claude/_al/title_{w}.png',timeout=120000); print('shot','%.0fs'%(time.time()-t),log[12:20],flush=True); b.close()
