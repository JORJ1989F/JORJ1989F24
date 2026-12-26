# Runs the original and the Beta with the same dice, clock and orders, and compares the whole war state.
import sys,json,hashlib; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
serve()
JS=r"""async ([jobs,secs])=>{let sd=1;const R=()=>{sd|=0;sd=sd+0x6D2B79F5|0;let t=Math.imul(sd^sd>>>15,1|sd);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 let fake=1e6;Math.random=R;Date.now=()=>1.7e12;performance.now=()=>fake;for(const k in game.FX)game.FX[k]=()=>{};const out=[];
 const H=()=>{const S=game.S,q=v=>Math.round(v*1e6)/1e6;let h=5381,n=0;const s=JSON.stringify(S,(k,v)=>k[0]==='_'||k==='seen'?undefined:v instanceof Map?[...v.values()]:typeof v==='number'?q(v):v);for(let i=0;i<s.length;i++)h=(h*33^s.charCodeAt(i))>>>0;return h+':'+s.length};
 for(const o of jobs){sd=77;localStorage.setItem(PRE+'diff',String(o.diff??1));localStorage.removeItem(PRE+'camp');const G0=o.m?{m:o.m,...(o.map?{map:o.map}:{})}:{map:o.map};await game.begin(false,G0);sd=77;await game.begin(false,G0);sd=4242;const row=[],S=game.S,b=game.BASE[0];const T=[['power',9,-9],['factory',-11,-6],['lab',3,-14],['power',14,3],['tmg',4,16],['tcan',-6,16],['derrick']];let ti=0;
  for(let t=0;t<secs*20;t++){fake+=50;game.step(.05,0,false);
   if(t%60===0&&ti<T.length&&!S.over){const tr=game.units.filter(u=>u.team===0&&u.des.w==='spade');const[k,x,z]=T[ti];if(tr.length){if(k==='derrick'){for(const p of game.OILS)if(Math.hypot(p.x-b.x,p.z-b.z)<34)game.placeBuild(k,0,p.x,p.z,tr)}else{const p=game.snap(k,b.x+x,b.z+z);game.placeBuild(k,0,p[0],p[1],tr)}}ti++}
   if(t%200===100&&!S.over){const f=game.have(0,'factory')[0];if(f&&S.P[0].designs[0])game.queueUnit(f,S.P[0].designs[0]);const a=game.units.filter(u=>u.team===0&&u.des.w!=='spade');if(a.length)game.order(a,'amove',128+(t%7)*4,128);const l=game.have(0,'lab')[0];if(l){const q=game.TECH.find(q=>!S.P[0].tech[q.id]&&!(q.q||[]).some(y=>!S.P[0].tech[y]));q&&game.startRes(l,q.id)}}
   if(t%400===399)row.push(H())}
  out.push({k:(o.m||'')+' '+(o.map||'')+' d'+(o.diff??1),row,t:S.t,u:game.units.length,s:game.structs.length,kills:S.P.map(p=>p.kills),pow:S.P.map(p=>Math.round(p.power)),over:S.over})}
 return out}"""
def run(which,jobs,secs):
    with sync_playwright() as p:
        b,g,log=open_game(p,which,'low'); r=ready(g); pre={'beta':'alb.','orig':'al.'}[which]
        g.evaluate("p=>{window.PRE=p}",pre); o=g.evaluate(JS,[jobs,secs]); b.close(); return o
if __name__=='__main__':
    with sync_playwright() as p:
        b,g,log=open_game(p,'orig','low'); ready(g); d=g.evaluate("({m:game.MISS.map(m=>m.id),maps:Object.entries(game.MAPS).map(([k,v])=>[k,v.world||(v.moon?'moon':v.mars?'mars':null)])})"); b.close()
    jobs=[{'m':m} for m in d['m']]+[{'map':k,**({'m':w} if w else {})} for k,w in d['maps']]+[{'map':'flats','diff':0},{'map':'flats','diff':2},{'map':'city','diff':2}]
    secs=int(sys.argv[1]); res=[]
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(2) as ex: a,b=[f.result() for f in (ex.submit(run,'orig',jobs,secs),ex.submit(run,'beta',jobs,secs))]
    ok=0
    for x,y in zip(a,b):
        same=x['row']==y['row'] and x['t']==y['t']; ok+=same
        n=next((i for i,(p,q) in enumerate(zip(x['row'],y['row'])) if p!=q),None)
        print('SAME' if same else f'DIFF at check {n}',x['k'],'t=%.0f units %d buildings %d kills %s power %s over %s'%(x['t'],x['u'],x['s'],x['kills'],x['pow'],x['over']),'' if same else str(y))
    print(ok,'of',len(a),'identical;',sum(len(x['row']) for x in a),'checks')
