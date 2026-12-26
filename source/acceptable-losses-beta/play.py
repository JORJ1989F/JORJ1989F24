# Plays every campaign mission in order with nothing but the orders a player has: build, research, design, queue, move, attack-move.
# No healing, no free money, no damage from outside. Progress carries from mission to mission, as it does for a player.
import sys,time,json; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
serve(8811)
BOT=r"""async ([m,seed,maxT])=>{let sd=seed*7919+13;Math.random=()=>{sd|=0;sd=sd+0x6D2B79F5|0;let t=Math.imul(sd^sd>>>15,1|sd);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 const g=game;await g.begin(false,{m,map:g.MI[m].map});const S=g.S,B=g.BASE[0],P=S.P[0],hyp=Math.hypot,TX=Object.fromEntries(g.TECH.map(t=>[t.id,t]));
 const has=t=>g.structs.filter(s=>s.team===0&&s.type===t),done=t=>has(t).filter(s=>s.built>=1),mine=()=>g.units.filter(u=>u.team===0&&u.hp>0),army=()=>mine().filter(u=>!['spade','cargo','wrench','aura'].includes(u.des.w)),foe=()=>g.structs.filter(s=>s.team===1&&s.hp>0),fu=()=>g.units.filter(u=>u.team===1&&u.hp>0);
 const near=(a,x,z)=>a.slice().sort((p,q)=>hyp(p.x-x,p.z-z)-hyp(q.x-x,q.z-z))[0];
 const spot=(t,cx,cz,r0,r1)=>{for(let r=r0;r<=r1;r+=2)for(let k=0;k<20;k++){const a=k/20*6.283+r;const q=g.snap(t,cx+Math.cos(a)*r,cz+Math.sin(a)*r);if(g.canPlace(t,0,...q))return q}return null};
 const trucks=()=>mine().filter(u=>u.des.w==='spade'),idle=()=>trucks().filter(u=>u.o.t!=='build');
 const build=(t,x,z)=>{const T=idle();if(!T.length)return false;return!!g.placeBuild(t,0,x,z,[near(T,x,z)])};
 const want=(t,n,r0=9,r1=34,c=B)=>{if(has(t).length>=n||P.power<g.BLD[t].cost)return false;const q=spot(t,c.x,c.z,r0,r1);return q&&build(t,...q)};
 const need=g.BLD,open=t=>!need[t].need||P.tech[need[t].need];
 const best=()=>{const b=['overcomp','regret','shoebox'].find(k=>k==='shoebox'||P.tech[k]),q=['tracks','half','wheels'].find(k=>k==='wheels'||P.tech[k]);const W=['rocket','cannon','mg'].filter(k=>k==='mg'||P.tech[k]);const mor=P.tech.mortar&&army().filter(u=>u.des.w==='mortar').length<army().length*.3;const rail=P.tech.rail&&P.power>420;const w=rail?'rail':mor?'mortar':(W[S.bq=((S.bq||0)+1)%Math.min(2,W.length)]);return{n:'Army',b,p:q,w}};
 const RS=['derr1','cannon','half','regret','dmg1','arm1','repair','tracks','mortar','walls','tcan','speed','fac1','rocket','overcomp','dmg2','arm2','dmg3','arm3','laser','rail'];
 let phase='mass',wave=0,lastO=-9,note=[],rally={x:B.x,z:B.z},min=99;const [cx,cz]=[128,128];const dx=cx-B.x,dz=cz-B.z,dl=hyp(dx,dz)||1;rally={x:B.x+dx/dl*20,z:B.z+dz/dl*20};
 const defend=['m2','m9'].includes(m),squad=!!g.MI[m].squad;const go=(us,x,z,t='amove')=>{us=us.filter(u=>!(u.o.t===t&&hyp((u.hx??u.o.x)-x,(u.hz??u.o.z)-z)<14));if(us.length)g.order(us,t,x,z)};
 let T=0;for(;T<maxT&&!S.over;T++){for(let i=0;i<20&&!S.over;i++)g.step(.05,0,false);if(S.over)break;if(T%120===0)await new Promise(r=>setTimeout(r));
  const A=army();
  if(!squad){
   if(has('hq').some(h=>h.built>=1&&!h.queue.length)&&trucks().length<5&&P.power>60&&done('factory').length)g.queueUnit(done('factory').sort((a,b)=>a.queue.length-b.queue.length)[0],{n:'Truck',b:'shoebox',p:'wheels',w:'spade'});
   for(const s of has('power').concat(has('factory'),has('lab'),has('derrick')))if(s.built<1&&!trucks().some(u=>u.o.t==='build'&&u.o.id===s.id)&&idle().length)g.setO(near(idle(),s.x,s.z),{t:'build',id:s.id});
   const hurt=g.structs.filter(s=>s.team===0&&s.built>=1&&s.hp<s.max*.8);if(hurt.length&&idle().length&&T%4===0)g.setO(near(idle(),hurt[0].x,hurt[0].z),{t:'build',id:hurt[0].id});
   const dn=has('derrick').length;want('power',Math.max(1,Math.ceil((dn+1)/4)));
   if(has('power').length){const f=near(g.OILS.filter(o=>!g.structs.some(s=>s.type==='derrick'&&hyp(s.x-o.x,s.z-o.z)<3)&&hyp(o.x-B.x,o.z-B.z)<78),B.x,B.z);if(f&&P.power>=45&&idle().length&&dn<12&&(dn<4||has('factory').length))build('derrick',f.x,f.z)}
   if(dn>=2)want('factory',1);if(dn>=3)want('lab',1);if(dn>=4)want('repair',P.tech.repair||open('repair')?1:0);
   const tw=['trkt','tcan','tmg'].find(t=>g.BLD[t]&&open(t));if(has('lab').length&&tw)want(tw,defend?Math.min(26,6+T/25):T>150?4:2,defend?12:16,defend?30:28,defend?B:rally);
   if(P.power>500)want('factory',3);if(P.power>650)want('lab',2);
   for(const l of done('lab'))if(!l.res){const t=RS.concat(g.TECH.map(t=>t.id)).find(id=>TX[id]&&!TX[id].moon&&!P.tech[id]&&P.power>TX[id].c*(done('factory').length?1.2:1)&&g.startRes(l,id))}
   for(const f of done('factory'))if(f.queue.length<2&&mine().length<56&&P.power>90)g.queueUnit(f,best());
   if(P.power>700)for(const f of done('factory').concat(done('power')))g.startUpgrade(f)}
  // the wounded go home to be mended
  const rb=done('repair')[0]||(squad?mine().find(u=>u.des.w==='wrench'):null)||B;for(const u of A)if(u.hp<u.max*.33&&!u.rt){u.rt=1;g.order([u],'move',rb.x+3,rb.z+3)}else if(u.rt&&u.hp>u.max*.8)u.rt=0;
  const F=A.filter(u=>!u.rt),c={x:F.reduce((a,u)=>a+u.x,0)/(F.length||1),z:F.reduce((a,u)=>a+u.z,0)/(F.length||1)};if(T%3)continue;
  const threat=near(fu().filter(u=>hyp(u.x-B.x,u.z-B.z)<48),B.x,B.z);
  if(m==='m3'){const z=S.zones[0],car=mine().filter(u=>u.des.w==='cargo'),Q=[[60,170],[58,107],[60,72],[96,58],[142,66],[180,76],[z.x,z.z]];S.wp=S.wp||0;const w=Q[S.wp],e=near(foe().concat(fu()),c.x,c.z),clear=!e||hyp(e.x-c.x,e.z-c.z)>24;if(F.length){if(!clear)go(F,e.x,e.z);else if(hyp(c.x-w[0],c.z-w[1])>13)go(F,...w);else if(S.wp<Q.length-1&&A.every(u=>u.hp>u.max*.5||T%60===0))S.wp++;const wr=mine().filter(u=>u.des.w==='wrench');go(wr,c.x,c.z,'move')}const b=Q[Math.max(0,S.wp-1)];go(car,...(!F.length||S.wp===Q.length-1&&hyp(c.x-z.x,c.z-z.z)<16&&clear?[z.x,z.z]:S.wp?b:[B.x,B.z+8]),'move');continue}
  if(m==='m7'){const R=foe().filter(s=>s.type==='refinery'),wr=mine().filter(u=>['wrench','aura'].includes(u.des.w));if(!R.length)continue;const t=near(R,c.x,c.z),e=near(foe().filter(s=>s.type!=='refinery').concat(fu()),c.x,c.z);const mort=F.filter(u=>u.des.w==='mortar'),rest=F.filter(u=>u.des.w!=='mortar');const weak=A.filter(u=>u.hp<u.max*.6).length>A.length*.4;if(weak&&!(e&&hyp(e.x-c.x,e.z-c.z)<22)){go(A,c.x,c.z,'move');go(wr,c.x,c.z,'move');continue}
    if(e&&hyp(e.x-t.x,e.z-t.z)<26&&hyp(e.x-c.x,e.z-c.z)<44){go(F,e.x,e.z)}else go(F,t.x,t.z);go(wr,c.x-2,c.z-2,'move');continue}
  if(defend){const bo=S.ms.boss&&g.ent(S.ms.boss);if(bo&&hyp(bo.x-B.x,bo.z-B.z)<70)go(F,bo.x,bo.z);else if(threat)go(F,threat.x,threat.z);else go(F,rally.x,rally.z);continue}
  if(m==='m4'){const Z=S.zones;if(threat&&F.length<14){go(F,threat.x,threat.z);continue}if(phase==='mass'&&F.length>=12)phase='go';if(phase==='go'){if(F.length<5)phase='mass';const n=Z.filter(z=>z.own===0).length;const tgt=near(Z.filter(z=>z.own!==0),c.x,c.z);if(tgt){const keep=Z.filter(z=>z.own===0);let k=0;const hold=[];for(const z of keep){const h=F.filter(u=>!hold.includes(u)).sort((a,b)=>hyp(a.x-z.x,a.z-z.z)-hyp(b.x-z.x,b.z-z.z)).slice(0,4);hold.push(...h);go(h,z.x,z.z)}go(F.filter(u=>!hold.includes(u)),tgt.x,tgt.z)}else F.forEach((u,i)=>go([u],Z[i%3].x,Z[i%3].z))}else go(F,rally.x,rally.z);continue}
  let tg=null;if(m==='m5'){const C=S.crates.filter(c=>c.k==='file');tg=near(C,c.x,c.z)}else if(m==='m6')tg=foe().find(s=>s.type==='uplink');const bo=S.ms.boss&&g.ent(S.ms.boss);if(bo)tg=bo;if(!tg)tg=near(foe().filter(s=>['hq','factory'].includes(s.type)),c.x,c.z);
  const bar=Math.min(m==='m1'?12:30,14+T/40);if(phase==='mass'&&F.length>=bar){phase='go';wave++}if(phase==='go'&&F.length<Math.max(4,bar*.3))phase='mass';
  if(phase==='go'&&tg){const e=near(foe().filter(s=>s.type!=='wall').concat(fu()),c.x,c.z);if(e&&hyp(e.x-c.x,e.z-c.z)<26&&hyp(tg.x-c.x,tg.z-c.z)>20)go(F,e.x,e.z);else{const near2=F.filter(u=>hyp(u.x-c.x,u.z-c.z)<30);if(near2.length>F.length*.6)go(F,tg.x,tg.z);else go(F,c.x,c.z)}if(m==='m5'&&hyp(tg.x-c.x,tg.z-c.z)<18&&(!e||hyp(e.x-tg.x,e.z-tg.z)>14))g.order([near(F,tg.x,tg.z)],'move',tg.x,tg.z)}else go(F,...(threat?[threat.x,threat.z]:[rally.x,rally.z]))}
 for(let i=0;i<30;i++)g.step(.05,0,false);
 return{over:S.over,t:Math.round(S.t),wave,lost:P.lost,kills:P.kills,units:mine().length,power:Math.round(P.power),tech:Object.keys(P.tech).length,medals:S.over>0?g.camp().done[m]:0,ms:JSON.stringify({h:S.ms.hold,f:S.ms.foe,e:S.ms.esc,g:S.ms.got,left:foe().filter(s=>['hq','factory','uplink','refinery'].includes(s.type)).length})}}"""
if __name__=='__main__':
    ms=(sys.argv[1] if len(sys.argv)>1 and sys.argv[1] else ','.join(f'm{i}' for i in range(1,11))).split(','); diffs=[int(x) for x in (sys.argv[2] if len(sys.argv)>2 else '1,0').split(',')]
    with sync_playwright() as p:
        b,g,log=open_game(p,'beta','low'); ready(g); g.evaluate("localStorage.removeItem('alb.camp')")
        g.set_default_timeout(400000)
        for m in ms:
            for d in diffs:
                win=False
                for sd in(1,2,3):
                    g.evaluate("d=>localStorage.setItem('alb.diff',String(d))",d); t=time.time(); r=g.evaluate(BOT,[m,sd,2400]); print(m,['Tourist','Commander','Masochist'][d],'try',sd,'WON' if r['over']==1 else 'lost' if r['over']==-1 else 'time ran out',r,'%.0fs'%(time.time()-t),flush=True); win=r['over']==1
                    if win: break
                if win: break
        print('errors',[x for x in log if 'GPU' not in x][:5]); b.close()
