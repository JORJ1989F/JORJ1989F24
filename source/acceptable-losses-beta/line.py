import sys; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
serve()
with sync_playwright() as p:
    b,g,log=open_game(p,'beta','med',1920,1080); ready(g); g.add_style_tag(content='#hud,#title,#ov,#wait,#end{visibility:hidden!important}')
    for n,js in list((('blds',"Object.keys(game.BLD).forEach((t,i)=>{try{const s=game.addStruct(t,0,C.x-36+(i%8)*10.5,C.z-22+Math.floor(i/8)*11,1);s.lvl=2}catch(e){B.push(t+' '+e.message)}})"),
     ('units',"const W=Object.keys(game.WEPS),P=Object.keys(game.PROPS),D=Object.keys(game.BODIES);W.forEach((w,i)=>{try{game.addUnit(0,{n:'x',b:D[i%D.length],p:P[i%P.length],w},C.x-22+(i%7)*7.4,C.z-10+Math.floor(i/7)*8,.5)}catch(e){B.push(w+' '+e.message)}});P.forEach((q,i)=>{game.addUnit(1,{n:'x',b:D[(i*3+1)%D.length],p:q,w:W[(i*2+1)%W.length]},C.x-26+(i%10)*5.8,C.z+15,.5)})")))[1:]:
        r=g.evaluate("async()=>{await game.begin(false,{map:'flats'});const B=[],C={x:128,z:128};const m=[128,60,90,150,190,200];let best=1e9;for(let x=50;x<206;x+=6)for(let z=50;z<206;z+=6){let a=1e9,b2=-1e9;for(let i=-36;i<=40;i+=8)for(let j=-24;j<=26;j+=8){const h=game.hAt(x+i,z+j);a=Math.min(a,h);b2=Math.max(b2,h)}if(b2-a<best){best=b2-a;C.x=x;C.z=z}}"+js+";for(let i=0;i<4;i++)game.step(.05,0,false);game.G.uFow.value=0;const v=game.view;v.x=C.x;v.z=C.z+"+('2' if n=='blds' else '3')+";v.d="+('72' if n=='blds' else '44')+";v.yaw=0;v.tilt=0;for(let i=0;i<4;i++)game.placeCam(1);game.step(.02,0,true);game.G.uFow.value=0;game.step(.02,0,true);return [B,best.toFixed(1)]}")
        g.screenshot(path=f'/home/claude/_al/ui/line_{n}.jpg',type='jpeg',quality=88,timeout=200000); print(n,r,[l for l in log if 'GPU' not in l][:3])
    b.close()
