import http.server,threading,functools,sys,json,time,os
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
def serve(port=8811,root='/home/claude'):
    global _p
    if port is None: port=8811
    http.server.ThreadingHTTPServer.allow_reuse_address=True
    if getattr(serve,'on',0): return port
    serve.on=1
    s=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(H,directory=root)); threading.Thread(target=s.serve_forever,daemon=True).start(); return port
def open_game(p,which='beta',q='med',w=1280,h=720,store={},**kw):
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--mute-audio','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':w,'height':h},**kw); g=c.new_page(); log=[]
    g.on('console',lambda m:log.append(m.type+': '+m.text[:600]) if m.type in('error','warning') else None); g.on('pageerror',lambda e:log.append('PAGEERROR '+str(e)[:600])); g.on('response',lambda r:log.append('HTTP %d %s'%(r.status,r.url)) if r.status>=400 else None)
    pre={'beta':'alb.','orig':'al.'}[which]; st={pre+'q':q,'alb.noask':'1',**{pre+k:v for k,v in store.items()}}
    g.add_init_script("for(const[k,v]of Object.entries(%s))if(localStorage.getItem(k)===null)localStorage.setItem(k,v);"%json.dumps(st))
    # drawing only happens when a test asks for it
    g.add_init_script("window.__raf=[];window.requestAnimationFrame=f=>{window.__raf.push(f);return 1};")
    path={'beta':'jorj1989f24/games/acceptable-losses-beta/','orig':'jorj1989f05/games/acceptable-losses/'}[which]
    g.goto(f'http://127.0.0.1:8811/{path}index.html'); return b,g,log
def ready(g,t=280000):
    g.wait_for_function("(!document.getElementById('menu').hidden)||/broke|gave up/.test(document.getElementById('loadT').textContent)",timeout=t,polling=500); return g.evaluate("document.getElementById('loadT').textContent+' | menu hidden: '+document.getElementById('menu').hidden")
