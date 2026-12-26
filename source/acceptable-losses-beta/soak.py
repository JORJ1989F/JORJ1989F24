# Real mouse, keys and touch; ten minutes on every map; memory after many maps; how much is drawn compared with the first game
import sys,json,time; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
serve()
step="n=>{for(let i=0;i<n;i++)game.step(.05,0,false);game.step(.01,0,true)}"
with sync_playwright() as p:
    b,g,log=open_game(p,'beta','low'); ready(g); g.evaluate("game.begin(false,{map:'flats'})"); g.evaluate(step,10)
    scr=lambda js:g.evaluate("()=>{"+js+"}")
    def pt(x,z): return g.evaluate("([x,z])=>{const v=game.proj(x,game.hAt(x,z),z);return Array.isArray(v)?v:[v.x,v.y]}",[x,z])
    try:
        print('proj',pt(*g.evaluate("[game.BASE[0].x,game.BASE[0].z]")))
        g.keyboard.press('b'); g.evaluate(step,2); cards=g.evaluate("[...document.querySelectorAll('#cards .card')].map(c=>c.textContent.slice(0,18))"); print('B opens build:',cards[:4])
        g.locator('#cards .card',has_text='Power Generator').first.click(); g.evaluate(step,2)
        q=g.evaluate("()=>{const B=game.BASE[0];for(let r=9;r<20;r++)for(let k=0;k<16;k++){const s=game.snap('power',B.x+Math.cos(k*.39)*r,B.z+Math.sin(k*.39)*r);if(game.canPlace('power',0,...s)){const v=game.proj(s[0],game.hAt(...s),s[1]);const X=v.x??v[0],Y=v.y??v[1];if(X>250&&X<1000&&Y>140&&Y<480)return[X,Y,...s]}}}"); n0=g.evaluate("game.structs.length"); g.mouse.move(q[0],q[1]); g.evaluate(step,2); g.mouse.click(q[0],q[1]); g.evaluate(step,4); print('mouse places a generator:',g.evaluate("game.structs.length")-n0==1, 'a truck is building:',g.evaluate("game.units.some(u=>u.o.t==='build')"))
        g.keyboard.press('Escape'); g.keyboard.press('f'); g.evaluate(step,1); s1=g.evaluate("game.units.filter(u=>u.team===0&&u.des.w!=='spade').length"); g.mouse.click(620,430,button='right'); g.evaluate(step,2); print('F then right click moves the army:',g.evaluate("game.units.filter(u=>u.team===0&&u.o.t==='move').length"),'of',s1)
        g.keyboard.press('a'); g.evaluate(step,1); g.mouse.click(700,300); g.evaluate(step,1); print('A then click attack-moves:',g.evaluate("game.units.filter(u=>u.team===0&&u.o.t==='amove').length"))
        g.keyboard.press('s'); g.evaluate(step,1); print('S stops:',g.evaluate("game.units.filter(u=>u.team===0&&u.o.t==='amove').length===0"))
        v0=g.evaluate("[game.view.x,game.view.z,game.view.yaw,game.view.d]"); g.keyboard.down('ArrowUp'); g.evaluate(step,10); g.keyboard.up('ArrowUp'); g.keyboard.down('q'); g.evaluate(step,8); g.keyboard.up('q'); g.mouse.wheel(0,400); g.evaluate(step,10); v1=g.evaluate("[game.view.x,game.view.z,game.view.yaw,game.view.d]"); print('arrows, Q, wheel:',[round(y-x,2) for x,y in zip(v0,v1)])
        g.keyboard.press('Escape'); g.evaluate(step,1); g.wait_for_timeout(100); print('Escape opens pause:',g.evaluate("!document.getElementById('pause').hidden")); g.keyboard.press('Escape'); g.keyboard.press('v'); g.evaluate(step,1); g.keyboard.press('g'); g.wait_for_timeout(100); print('G opens the design bureau:',g.evaluate("!document.getElementById('designer').hidden")); g.keyboard.press('Escape')
    except Exception as e: print('INPUT STOPPED',str(e)[:400])
    print('errors',[l for l in log if 'GPU' not in l][:4],flush=True); b.close()
    b,g,log=open_game(p,'beta','low',390,844,has_touch=True,is_mobile=True); ready(g); g.evaluate("game.begin(false,{map:'flats'})"); g.evaluate(step,10)
    try:
        u=g.evaluate("()=>{const u=game.units.find(u=>u.team===0&&u.des.w!=='spade');const v=game.proj(u.x,game.hAt(u.x,u.z)+.6,u.z);return[v.x??v[0],v.y??v[1]]}"); g.touchscreen.tap(*u); g.evaluate(step,2); g.touchscreen.tap(200,330); g.evaluate(step,2); print('touch: tap a tank, tap the ground, it moves:',g.evaluate("game.units.filter(u=>u.team===0&&u.o.t==='move').length"))
    except Exception as e: print('TOUCH STOPPED',str(e)[:300])
    b.close()
    # ten minutes everywhere
    b,g,log=open_game(p,'beta','low'); ready(g); al=g.evaluate("Object.entries(game.MAPS).map(([k,M])=>[k,M.world||(M.moon?'moon':M.mars?'mars':null)])"); bad=0; row=[]
    for k,w in al:
        g.evaluate("([m,w])=>game.begin(false,w?{map:m,m:w}:{map:m})",[k,w]); r=g.evaluate("()=>{for(let i=0;i<12000&&!game.S.over;i++)game.step(.05,0,false);game.step(.02,0,true);const N=[...game.S.ents.values()].filter(e=>!isFinite(e.x)||!isFinite(e.hp)).length;return[game.S.over,Math.round(game.S.t),N,game.units.length]}"); row.append((k,r)); bad+=r[2]
    print('ten minutes each:',row,'broken numbers',bad,'errors',[l for l in log if 'GPU' not in l][:4],flush=True)
    m=[]
    for i in range(3):
        for k,w in al[:8]: g.evaluate("([m,w])=>game.begin(false,w?{map:m,m:w}:{map:m})",[k,w]); g.evaluate("game.step(.02,0,true)")
        m.append(g.evaluate("[game.renderer.info.memory.geometries,game.renderer.info.memory.textures,Math.round(performance.memory.usedJSHeapSize/1e6)]"))
    print('geometries, textures, MB after 8, 16, 24 more maps',m,flush=True); b.close()
    for w in('orig','beta'):
        b,g,log=open_game(p,w,'med'); ready(g); o={}
        for k in('flats','frost','isles','plaza'):
            g.evaluate("m=>game.begin(false,{map:m})",k); o[k]=g.evaluate("()=>{const R=game.renderer;R.info.autoReset=false;game.step(.02,0,true);R.info.reset();game.step(.02,0,true);return[R.info.render.calls,Math.round(R.info.render.triangles/1000)]}")
        print(w,'draw calls, thousand triangles',o,flush=True); b.close()
