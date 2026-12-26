# Does each picture setting change the picture? Same moment, same camera, one setting pushed to its far end.
import sys,io; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
from PIL import Image,ImageChops; import numpy as np
serve()
SET="""async()=>{const b=game.BASE[0];const E=[['regret','tracks','cannon'],['shoebox','half','mg']];for(let i=0;i<6;i++){const u=game.addUnit(1,{n:'y',b:E[i%2][0],p:E[i%2][1],w:E[i%2][2]},b.x-8+i*4,b.z+22,Math.PI);game.setO(u,{t:'amove',x:b.x,z:b.z})}for(let i=0;i<70;i++)game.step(.05,0,i>45&&i%5===0)}"""
with sync_playwright() as p:
    b,g,log=open_game(p,'beta','med',960,540); ready(g); g.evaluate("game.begin(false,{map:'isles'})"); g.evaluate(SET); g.evaluate("game.openS('pause');document.getElementById('pause').style.visibility='hidden'")
    def shot():
        g.evaluate("()=>{const t=game.G.uT.value;for(let i=0;i<2;i++){game.step(0,0,true);game.G.uT.value=t}}"); return np.asarray(Image.open(io.BytesIO(g.screenshot(type='png'))).convert('RGB')).astype(int)
    a0=shot(); n=abs(a0-shot()); print('noise between two pictures: %.3f'%n.mean())
    L=g.evaluate("['Graphics','Comfort'].flatMap(k=>game.SETS[k].flatMap(x=>x[1].map((r,i)=>[k,r.n])))")
    G="(n)=>['Graphics','Comfort'].flatMap(k=>game.SETS[k].flatMap(x=>x[1])).find(r=>r.n===n)"
    ok=[];no=[]
    for k,nm in L:
        if nm in('Graphics level','Graphics chip'): continue
        base=shot(); o=g.evaluate("n=>{const r=(%s)(n);const o=r.get();let v=r.on?!o:r.c?r.c[(r.c.findIndex(c=>String(c[0])===String(o))+(r.c.length>2?r.c.length-1:1))%%r.c.length][0]:(Math.abs(o-r.min)>Math.abs(r.max-o)?r.min:r.max);r.set(v);return[o,v]}"%G,nm); g.wait_for_timeout(120); x=shot()
        d=abs(x-base).mean() if x.shape==base.shape else 99; g.evaluate("([n,o])=>(%s)(n).set(o)"%G,[nm,o[0]]); g.wait_for_timeout(120); (ok if d>.05 else no).append((nm,o,round(float(d),2)))
    print('changes the picture:',len(ok),ok); print('no change seen here:',no); print([l for l in log if 'GPU' not in l][:3]); b.close()
