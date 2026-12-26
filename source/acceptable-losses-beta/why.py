import sys,json; sys.path.insert(0,'/home/claude/_al/tools'); import same
from run import *
serve(); JS=same.JS.replace("if(t%400===399)row.push(H())","if(t===0||t===19||t===99||t===399)row.push(JSON.stringify(S,(k,v)=>k[0]==='_'?undefined:v instanceof Map?[...v.values()]:v))").replace("let fake=1e6;","let fake=1e9;")
def one(w):
    with sync_playwright() as p:
        b,g,log=open_game(p,w,'low'); ready(g); g.evaluate("p=>{window.PRE=p}",{'beta':'alb.','orig':'al.'}[w]); o=g.evaluate(JS,[[{'m':sys.argv[1]}],21]); b.close(); return o[0]['row']
def diff(a,b,p=''):
    if type(a)!=type(b): return [(p,a,b)]
    if isinstance(a,dict): return [d for k in sorted(set(a)|set(b)) for d in diff(a.get(k),b.get(k),p+'.'+k)]
    if isinstance(a,list):
        r=[] if len(a)==len(b) else [(p+'#',len(a),len(b))]; return r+[d for i,(x,y) in enumerate(zip(a,b)) for d in diff(x,y,p+f'[{i}]')]
    return [] if a==b else [(p,a,b)]
a,b=one('orig'),one(sys.argv[2])
for t,x,y in zip((0,19,99,399),a,b): d=diff(json.loads(x),json.loads(y)); print('tick',t,len(d),d[:5])
