import sys; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
serve()
with sync_playwright() as p:
    b,g,log=open_game(p,'beta',sys.argv[1]); g.on('console',lambda m:[print(a.evaluate("e=>e&&e.stack||String(e)")[:900]) for a in m.args] if m.type=='error' else None); print(ready(g)); g.wait_for_timeout(300); b.close()
