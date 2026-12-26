# Every mission from its first second to its last: real simulation, with a helping hand that heals ours and hurts the objective.
import sys,time; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
serve()
with sync_playwright() as p:
    b,g,log=open_game(p,'beta','low'); print(ready(g)); g.evaluate("localStorage.removeItem('alb.camp')")
    for i in range(1,11):
        m=f'm{i}'; t=time.time(); lock=g.evaluate("m=>{const c=game.camp();const k=game.MISS.findIndex(x=>x.id===m);return k===0||!!c.done[game.MISS[k-1].id]}",m)
        g.evaluate("m=>game.begin(false,{m,map:game.MI[m].map})",m)
        r=g.evaluate("""async m=>{const S=()=>game.S,E=()=>[...S().ents.values()];let saved=null,cnt=0;
          for(let T=0;T<1400&&!S().over;T++){for(let i=0;i<20&&!S().over;i++)game.step(.05,0,false);
            for(const e of E())if(e.team===0){if(e.max)e.hp=Math.max(e.hp,e.max*.9)}
            const U=E().filter(e=>e.k==='u'&&e.team===0);
            if(T===20){localStorage.removeItem('alb.save');game.saveGame&&game.saveGame();saved=!!localStorage.getItem('alb.save')}
            if(m==='m3'&&T%15===5){const z=S().zones[0];for(const u of U)game.setO(u,{t:'move',x:z.x,z:z.z})}
            if(m==='m4'&&T%30===5)U.filter(u=>u.des.w!=='spade').forEach((u,i)=>{const z=S().zones[i%3];game.setO(u,{t:'move',x:z.x,z:z.z})});
            if(m==='m5'&&T%20===5){const c=S().crates.filter(c=>c.k==='file');U.filter(u=>u.des.w!=='spade').forEach((u,i)=>{const z=c[i%Math.max(1,c.length)];if(z)game.setO(u,{t:'move',x:z.x,z:z.z})})}
            if(T>30&&['m1','m6','m7','m8','m10','m9'].includes(m)){for(const e of E())if(e.team===1&&(e.id===S().ms.boss||e.k==='s'&&(m==='m6'?e.type==='uplink':m==='m7'?e.type==='refinery':['hq','factory'].includes(e.type))))game.hurt(e,e.max*.12+60,null,0,null)}
            if(T%50===0)await new Promise(r=>setTimeout(r))}
          return{over:S().over,t:Math.round(S().t),saved}}""",m)
        g.evaluate("for(let i=0;i<160;i++)game.step(.05,0,false)"); g.wait_for_timeout(7200)
        e=g.evaluate("m=>({end:!document.getElementById('end').hidden,h:document.getElementById('endH').textContent,next:document.getElementById('endN').hidden?'':document.getElementById('endN').textContent,medals:game.camp().done[m]})",m)
        # and lose it
        g.evaluate("m=>{game.closeS('end');return game.begin(false,{m,map:game.MI[m].map})}",m)
        l=g.evaluate("""()=>{for(let i=0;i<60;i++)game.step(.05,0,false);for(let k=0;k<40&&!game.S.over;k++){for(const e of [...game.S.ents.values()])if(e.team===0)game.hurt(e,1e6,null,1,null);for(let i=0;i<10;i++)game.step(.05,0,false)}return game.S.over}""")
        g.evaluate("game.closeS('end')")
        print(m,'open' if lock else 'LOCKED','win' if r['over']==1 else 'NOT WON '+str(r['over']),r,e,'lose ok' if l==-1 else 'LOSE '+str(l),'%.0fs'%(time.time()-t),flush=True)
    print([x for x in log if '404' not in x and 'GPU' not in x][:6]); b.close()
