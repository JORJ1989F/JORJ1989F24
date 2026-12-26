import sys; sys.path.insert(0,'/home/claude/_al/tools'); import same, concurrent.futures as cf
from run import *
def one(w,m,secs):
    with sync_playwright() as p:
        b,g,log=open_game(p,w,'low'); ready(g); g.evaluate("p=>{window.PRE=p;game.view.x=0;const f=1e6;performance.now=()=>f;window.speechSynthesis&&(speechSynthesis.speak=()=>{});window.setInterval=()=>0;const st=window.setTimeout;window.setTimeout=(f,ms,...a)=>ms>200?0:st(f,ms,...a)}",{'beta':'alb.','orig':'al.'}[w])
        o=g.evaluate(same.JS.replace("let fake=1e6;","let fake=1e9;"),[[{'m':m}],secs]); b.close(); return o[0]
ms=sys.argv[2].split(','); s=int(sys.argv[1]); ok=0
for m in ms:
    with cf.ThreadPoolExecutor(2) as ex: a,b=[f.result() for f in(ex.submit(one,'orig',m,s),ex.submit(one,'beta',m,s))]
    n=sum(x==y for x,y in zip(a['row'],b['row'])); ok+=n==len(a['row']); print(m,f"{n}/{len(a['row'])} checks equal, t={a['t']:.0f}, over {a['over']}, units {a['u']}",flush=True)
print(ok,'of',len(ms))
