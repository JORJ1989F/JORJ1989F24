import sys,json,time; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
serve(); R={}
bad=lambda log:[x for x in log if 'GPU stall' not in x and 'favicon' not in x]
CNT="""()=>{const o={};for(const k of['BODIES','PROPS','WEPS','BLD','TECH','MAPS','MISS','WORLDS'])if(game[k])o[k]=Array.isArray(game[k])?game[k].length:Object.keys(game[k]).length;return o}"""
with sync_playwright() as p:
    for w in('orig','beta'):
        b,g,log=open_game(p,w,'low'); ready(g); R['count '+w]=g.evaluate(CNT); b.close()
    print(R['count orig'],R['count beta'],flush=True)
    # the four levels each start as asked, with nothing in the console
    for q in('low','med','high','ultra'):
        t=time.time(); b,g,log=open_game(p,'beta',q); s=ready(g); print('level',q,'->',g.evaluate("game.quality"),'%.0fs'%(time.time()-t),'errors',bad(log)[:3],flush=True); b.close()
    # phone sizes, touch
    for n,w,h in(('ph',390,844),('pl',844,390),('ipad',820,1180),('uw',2560,1080)):
        b,g,log=open_game(p,'beta','low',w,h,has_touch=w<1200,is_mobile=w<1200,device_scale_factor=1); ready(g); g.wait_for_timeout(300); g.evaluate("game.step(.05,0,true)"); g.screenshot(path=f'/home/claude/_al/ui/{n}_title.png')
        g.evaluate("game.openSet()"); g.wait_for_timeout(200); g.screenshot(path=f'/home/claude/_al/ui/{n}_set.png'); over=g.evaluate("document.documentElement.scrollWidth>innerWidth+1"); g.evaluate("game.closeS('sett')")
        g.evaluate("game.begin(false,{m:'m1',map:'flats'})"); g.evaluate("for(let i=0;i<60;i++)game.step(.05,0,false);game.step(.05,0,true)"); g.wait_for_timeout(200); g.screenshot(path=f'/home/claude/_al/ui/{n}_play.png'); print('size',n,'sideways scroll' if over else 'fits',bad(log)[:2],flush=True); b.close()
    # save, reload the page, load; save code into a clean browser; graphics card lost
    b,g,log=open_game(p,'beta','low'); ready(g); g.evaluate("game.begin(false,{m:'m4',map:'frost'})"); g.evaluate("for(let i=0;i<1200;i++)game.step(.05,0,false)")
    A="()=>{const S=game.S;return{t:Math.round(S.t),n:S.ents.size,m:S.m,p:Math.round(S.P[0].power),hold:S.ms.hold?.toFixed(3),hp:Math.round([...S.ents.values()].reduce((a,e)=>a+e.hp,0))}}"
    g.evaluate("game.openS('pause')"); g.click('#pzS'); a=g.evaluate(A); code=g.evaluate("game.saveCode()"); g.reload(); ready(g); print('continue shown',g.evaluate("!document.getElementById('bCont').hidden")); g.evaluate("game.begin(true)"); c=g.evaluate(A); print('saved',a,'loaded',c,'SAME' if a==c else 'DIFFERENT',flush=True)
    g.evaluate("document.querySelector('canvas').getContext('webgl2')?.getExtension('WEBGL_lose_context')?.loseContext()"); g.wait_for_timeout(1500); print('graphics lost: boot mark',g.evaluate("localStorage.getItem('alb.boot')"),'save kept',g.evaluate("!!localStorage.getItem('alb.save')"),'text',g.evaluate("(document.body.innerText.match(/The graphics card[^\\n]*/)||[''])[0]")); b.close()
    b,g,log=open_game(p,'beta','low'); ready(g); g.evaluate("c=>game.useCode(c)",code); g.reload(); ready(g); g.evaluate("game.begin(true)"); d=g.evaluate(A); print('save code on a clean browser','SAME' if a==d else ('DIFFERENT',a,d)); 
    print('original saves untouched',g.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('al.')).length===0")); b.close()
    # controller: every button of a pretend standard pad
    b,g,log=open_game(p,'beta','low'); g.add_init_script("window.__pad={id:'Test pad (STANDARD GAMEPAD)',index:0,connected:true,mapping:'standard',timestamp:1,axes:[0,0,0,0],buttons:Array.from({length:17},()=>({pressed:false,value:0,touched:false}))};navigator.getGamepads=()=>[window.__pad,null,null,null]"); g.reload(); ready(g)
    PR="(i)=>{const B=__pad.buttons;__pad.timestamp++;B[i]={pressed:true,value:1};game.step(.05,0,false);game.step(.05,0,false);B[i]={pressed:false,value:0};__pad.timestamp++;game.step(.05,0,false);game.step(.05,0,false)}"
    vis="['title','camp','help','sett','pause','designer','research','lunar','skir'].filter(i=>!document.getElementById(i).hidden).join('+')"
    g.evaluate(PR,3); g.evaluate("game.step(.4,0,false)"); s=[g.evaluate(vis)]
    foc="document.querySelector('.gpf')?.textContent.trim().slice(0,24)"
    f0=g.evaluate(foc); g.evaluate(PR,13); f1=g.evaluate(foc); g.evaluate(PR,12); g.evaluate(PR,0); s.append(g.evaluate(vis)); f2=g.evaluate(foc); g.evaluate(PR,1); s.append(g.evaluate(vis)); print('pad menus',s,f0,'>',f1,'| in campaign',f2)
    g.evaluate("game.begin(false,{m:'m1',map:'flats'})"); g.evaluate("for(let i=0;i<20;i++)game.step(.05,0,false)")
    x0=g.evaluate("[game.view.x,game.view.z,game.view.yaw,game.view.d]"); g.evaluate("()=>{__pad.axes=[1,0,0,0];for(let i=0;i<20;i++)game.step(.05,0,false);__pad.axes=[0,0,1,1];for(let i=0;i<20;i++)game.step(.05,0,false);__pad.axes=[0,0,0,0];game.step(.05,0,false)}"); x1=g.evaluate("[game.view.x,game.view.z,game.view.yaw,game.view.d]"); print('sticks move/turn/zoom',[round(b-a,2) for a,b in zip(x0,x1)])
    g.evaluate(PR,4); print('LB whole army selected',g.evaluate("document.body.innerText.length>0&&game.units.filter(u=>u.team===0).length")); g.evaluate(PR,9); print('Start opens',g.evaluate(vis)); g.evaluate(PR,1); print('B closes',repr(g.evaluate(vis))); g.evaluate(PR,8); print('View opens',g.evaluate(vis)); g.evaluate(PR,1); g.evaluate(PR,13); g.evaluate("game.step(.05,0,true)"); g.screenshot(path='/home/claude/_al/ui/pad_play.png'); print('pad errors',bad(log)[:3]); b.close()
