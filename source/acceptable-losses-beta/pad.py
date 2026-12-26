import sys,json,time; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
serve(); R={}
bad=lambda log:[x for x in log if 'GPU stall' not in x and 'favicon' not in x]
CNT="""()=>{const o={};for(const k of['BODIES','PROPS','WEPS','BLD','TECH','MAPS','MISS','WORLDS'])if(game[k])o[k]=Array.isArray(game[k])?game[k].length:Object.keys(game[k]).length;return o}"""
with sync_playwright() as p:
    # controller: every button of a pretend standard pad
    b,g,log=open_game(p,'beta','low'); ready(g); g.add_init_script("window.__pad={id:'Test pad (STANDARD GAMEPAD)',index:0,connected:true,mapping:'standard',timestamp:1,axes:[0,0,0,0],buttons:Array.from({length:17},()=>({pressed:false,value:0,touched:false}))};navigator.getGamepads=()=>[window.__pad,null,null,null]"); g.reload(); ready(g)
    PR="(i)=>{const B=__pad.buttons;__pad.timestamp++;B[i]={pressed:true,value:1};game.step(.05,0,false);game.step(.05,0,false);B[i]={pressed:false,value:0};__pad.timestamp++;game.step(.05,0,false);game.step(.05,0,false)}"
    vis="['title','camp','help','sett','pause','designer','research','lunar','skir'].filter(i=>!document.getElementById(i).hidden).join('+')"
    g.evaluate(PR,3); s=[g.evaluate(vis)]
    foc="document.querySelector('.gpf')?.textContent.trim().slice(0,24)"
    f0=g.evaluate(foc); g.evaluate(PR,13); f1=g.evaluate(foc); g.evaluate(PR,12); g.evaluate(PR,0); s.append(g.evaluate(vis)); f2=g.evaluate(foc); g.evaluate(PR,1); s.append(g.evaluate(vis)); print('pad menus',s,f0,'>',f1,'| in campaign',f2)
    g.evaluate("game.begin(false,{m:'m1',map:'flats'})"); g.evaluate("for(let i=0;i<20;i++)game.step(.05,0,false)")
    x0=g.evaluate("[game.view.x,game.view.z,game.view.yaw,game.view.d]"); g.evaluate("()=>{__pad.axes=[1,0,0,0];for(let i=0;i<20;i++)game.step(.05,0,false);__pad.axes=[0,0,1,1];for(let i=0;i<20;i++)game.step(.05,0,false);__pad.axes=[0,0,0,0];game.step(.05,0,false)}"); x1=g.evaluate("[game.view.x,game.view.z,game.view.yaw,game.view.d]"); print('sticks move/turn/zoom',[round(b-a,2) for a,b in zip(x0,x1)])
    g.evaluate(PR,4); print('LB whole army selected',g.evaluate("document.body.innerText.length>0&&game.units.filter(u=>u.team===0).length")); g.evaluate(PR,9); print('Start opens',g.evaluate(vis)); g.evaluate(PR,1); print('B closes',repr(g.evaluate(vis))); g.evaluate(PR,8); print('View opens',g.evaluate(vis)); g.evaluate(PR,1); g.evaluate(PR,13); g.evaluate("game.step(.05,0,true)"); g.screenshot(path='/home/claude/_al/ui/pad_play.png'); print('pad errors',bad(log)[:3]); b.close()
