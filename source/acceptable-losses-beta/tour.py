import sys,time,json; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
serve(); which=sys.argv[1]; q=sys.argv[2]; maps=sys.argv[3].split(',') if len(sys.argv)>3 and sys.argv[3] else None; out=sys.argv[4] if len(sys.argv)>4 else f'/home/claude/_al/tour_{which}'
os.makedirs(out,exist_ok=True)
VIEWS={'base':"const b=game.BASE[0];game.view.x=b.x+3;game.view.z=b.z-2;game.view.d=34;game.view.yaw=.35;game.view.tilt=-.12",'mid':"game.view.x=128;game.view.z=136;game.view.d=62;game.view.yaw=-.4;game.view.tilt=-.2",'low':"const b=game.BASE[0];game.view.x=b.x-6;game.view.z=b.z-14;game.view.d=20;game.view.yaw=.9;game.view.tilt=-.45"}
with sync_playwright() as p:
    b,g,log=open_game(p,which,q); print(ready(g),flush=True)
    al=g.evaluate("Object.keys(game.MAPS)"); maps=maps or al
    g.add_style_tag(content='#hud,#title,#ov,#wait{visibility:hidden!important}body>div[id^=gk],.gk{display:none!important}')
    for m in maps:
        t=time.time(); n=len(log)
        g.evaluate("""async m=>{const w=game.MI, M=game.MAPS[m];const md=M.world||(M.moon?'moon':M.mars?'mars':null);await game.begin(false,md?{map:m,m:md}:{map:m});game.S.crates.length=0;
          const b=game.BASE[0],put=(t,x,z,l)=>{const p=game.snap(t,b.x+x,b.z+z);if(game.canPlace(t,0,...p)){const s=game.addStruct(t,0,p[0],p[1],1);s.lvl=l||1}};
          put('factory',-13,-3,2);put('power',12,-5,2);put('lab',3,-15,2);put('repair',-10,12);for(const o of game.OILS)if(Math.hypot(o.x-b.x,o.z-b.z)<32)put('derrick',o.x-b.x,o.z-b.z);
          const D=[['regret','tracks','cannon'],['overcomp','legs','rocket'],['shoebox','wheels','mg'],['taxbr','hover','rail'],['regret','half','mortar']];D.forEach((d,i)=>game.addUnit(0,{n:'x',b:d[0],p:d[1],w:d[2]},b.x+1+i*4-4,b.z+12+(i%2)*3,.6));
          game.view.it=0;}""",m)
        g.evaluate("for(let i=0;i<30;i++)game.step(.05,0,false)")
        for v in (sys.argv[5].split(',') if len(sys.argv)>5 else ['base','mid']):
            if v=='land': js="const q=window.__land||(window.__land={});const l=game.landAt;if(l){game.view.x=l[0];game.view.z=l[2]+4;game.view.d=30;game.view.yaw=.3;game.view.tilt=-.35}"
            else: js=VIEWS[v]
            g.evaluate("()=>{"+js+";for(let i=0;i<3;i++)game.step(1.2,0,true);}") if False else g.evaluate("()=>{"+js+";const S=game.S,o=S.over;for(let i=0;i<4;i++){if(game.G)game.G.uFow.value=window.__fow??1;game.placeCam(1);}game.step(.3,0,true);game.step(.02,0,true)}")
            g.screenshot(path=f'{out}/{m}_{v}.jpg',type='jpeg',quality=88,timeout=200000)
        print(m,'%.1fs'%(time.time()-t),[l for l in log[n:] if 'GPU stall' not in l and '404' not in l][:4],flush=True)
    b.close()
