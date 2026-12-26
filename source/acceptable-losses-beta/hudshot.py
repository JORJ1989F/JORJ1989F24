import sys; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
serve()
with sync_playwright() as p:
    b,g,log=open_game(p,'beta','high',1280,720,device_scale_factor=1.5); ready(g)
    g.evaluate("""async()=>{await game.begin(false,{m:'m10',map:'plaza'});const b=game.BASE[0];const D=[['overcomp','tracks','rocket'],['mortgage','legs','laser'],['regret','tracks','cannon'],['overcomp','quad','rail'],['taxbr','hover','laser'],['overcomp','legs','rocket']],E=[['regret','half','mg'],['overcomp','tracks','cannon'],['shoebox','half','cannon'],['regret','tracks','rocket'],['overcomp','quad','laser']];
      D.forEach((d,i)=>game.addUnit(0,{n:'x',b:d[0],p:d[1],w:d[2]},b.x-7+(i%3)*6,b.z+12+(i/3|0)*6,.4));E.forEach((d,i)=>{const u=game.addUnit(1,{n:'y',b:d[0],p:d[1],w:d[2]},b.x-10+i*5,b.z+28,Math.PI);if(u)game.setO(u,{t:'amove',x:b.x,z:b.z+8})})}""")
    g.evaluate("()=>{const b=game.BASE[0],v=game.view;v.x=b.x+1;v.z=b.z+15;v.d=33;v.yaw=.35;for(let i=0;i<130;i++)game.step(.05,0,i>90&&i%8===0);for(let i=0;i<3;i++)game.step(.03,0,true)}"); g.wait_for_timeout(400); g.evaluate("game.step(.03,0,true)")
    g.screenshot(path='/home/claude/_al/art/shot7.jpg',type='jpeg',quality=90,timeout=200000); print([l for l in log if 'GPU' not in l][:2]); b.close()
