import re,json
o=open('/home/claude/jorj1989f05/games/acceptable-losses/index.html',encoding='utf-8').read(); n=open('/home/claude/jorj1989f24/games/acceptable-losses-beta/game.js',encoding='utf-8').read()
def sec(s,a,b): i=s.index(a); return s[i:s.index(b,i+5)]
S=[('Game data: bodies, engines, weapons, buildings, research','/* ================= game data','/* ================= script'),('Script: every spoken line','/* ================= script','/* ================= renderer and quality'),('Terrain heights and collisions','function rawH(','/* ---- terrain mesh'),('Simulation, orders, combat, movement, buildings','/* ================= simulation','/* ================= Gary, the enemy'),('Gary (enemy AI)','/* ================= Gary, the enemy','/* ================= DOLORES'),('DOLORES, events and director','/* ================= DOLORES','/* ================= campaign'),('Campaign, Moon, Mars and outer worlds','/* ================= campaign','/* ================= effects'),('Sound and soundtrack','/* ================= sound','/* ================= camera'),('Selection and orders','/* ================= selection','/* ================= dock'),('Controller','/* ================= controller','/* ================= input'),('Mouse, keyboard and touch input','/* ================= input','/* ================= saving'),('Saving','/* ================= saving','/* ================= flow')]
rep=[]
for t,a,b in S:
    x,y=sec(o,a,b),sec(n,a,b) if a in n and b in n else ''
    same=x==y; d=0 if same else sum(1 for p,q in zip(x.split('\n'),y.split('\n')) if p!=q)+abs(x.count('\n')-y.count('\n')); rep.append((t,len(x),same,d)); print('identical' if same else f'{d} lines differ',t,len(x))
json.dump(rep,open('/home/claude/_al/text.json','w'))
