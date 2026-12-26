import sys,time; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter; import io
serve(); D='/home/claude/_al/art/'; os.makedirs(D,exist_ok=True)
only=sys.argv[1].split(',') if len(sys.argv)>1 else None
# name, map, camera (dx,dz,distance,yaw,tilt), size, seconds of fighting
S=[('shot1','flats',(3,-2,30,.35,-.22),(1920,1080),7),('shot2','frost',(-3,-1,29,-.35,-.22),(1920,1080),7),('shot3','plaza',(2,0,32,.5,-.24),(1920,1080),8),('shot4','moon1',(0,-2,33,-.35,-.2),(1920,1080),5),('shot5','isles',(4,2,32,.8,-.24),(1920,1080),7),('shot6','mars2',(2,0,30,.3,-.26),(1920,1080),7),('hero','canyon',(2,4,34,.45,-.30),(1920,880),7),('cover','flats',(0,-4,27,.30,-.13),(1200,1800),6)]
with sync_playwright() as p:
    b,g,log=open_game(p,'beta','high'); print(ready(g),flush=True)
    g.add_style_tag(content='#hud,#title,#ov,#wait,#end{visibility:hidden!important}body>div[id^=gk],.gk{display:none!important}')
    g.evaluate("for(const e of document.body.children)if(!e.querySelector('canvas')&&e.tagName!=='CANVAS'&&(e.shadowRoot||/gk|kit/i.test(e.id+e.className)))e.style.display='none'")
    for n,m,c,sz,T in S:
        if only and n not in only: continue
        t=time.time(); g.set_viewport_size({'width':sz[0],'height':sz[1]})
        g.evaluate("""async m=>{const M=game.MAPS[m],md=M.world||(M.moon?'moon':M.mars?'mars':null);await game.begin(false,md?{map:m,m:md}:{map:m});game.S.crates.length=0;const b=game.BASE[0];
          const put=(t,x,z,l)=>{const p=game.snap(t,b.x+x,b.z+z);if(game.canPlace(t,0,...p)){const s=game.addStruct(t,0,p[0],p[1],1);s.lvl=l||1}};
          put('factory',-13,-3,2);put('power',12,-5,2);put('lab',3,-15,2);put('repair',-10,12);put('tcan',9,8);put('tmg',-4,9);for(const o of game.OILS)if(Math.hypot(o.x-b.x,o.z-b.z)<32)put('derrick',o.x-b.x,o.z-b.z);
          const D=[['regret','tracks','cannon'],['overcomp','legs','rocket'],['shoebox','wheels','mg'],['taxbr','hover','rail'],['regret','half','mortar'],['overcomp','tracks','cannon'],['mortgage','quad','cannon'],['regret','half','flamer']];
          D.forEach((d,i)=>game.addUnit(0,{n:'x',b:d[0],p:d[1],w:d[2]},b.x-9+(i%4)*5,b.z+9+(i>>2)*5,.4));
          const E=[['overcomp','tracks','cannon'],['regret','half','mg'],['regret','tracks','rocket'],['shoebox','half','cannon'],['overcomp','quad','laser'],['regret','half','flamer'],['regret','tracks','cannon'],['shoebox','wheels','mg']];
          E.forEach((d,i)=>{const u=game.addUnit(1,{n:'y',b:d[0],p:d[1],w:d[2]},b.x-8+(i%4)*6,b.z+27+(i>>2)*5,Math.PI);if(u)game.setO(u,{t:'amove',x:b.x,z:b.z+6})})}""",m)
        g.evaluate("""([c,T])=>{const b=game.BASE[0],v=game.view;for(let i=0;i<T*20;i++)game.step(.05,0,i%6===0&&i>T*20-50);game.G.uFow.value=0;v.x=b.x+c[0];v.z=b.z+c[1]+9;v.d=c[2];v.yaw=c[3];v.tilt=c[4];game.S.over=0;for(let i=0;i<3;i++){game.placeCam(1);game.step(.04,0,true)}}""",[list(c),T])
        g.screenshot(path=D+n+'.jpg',type='jpeg',quality=92,timeout=300000); print(n,'%.0fs'%(time.time()-t),flush=True)
    b.close()
