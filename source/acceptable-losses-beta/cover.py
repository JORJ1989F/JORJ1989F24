import sys; sys.path.insert(0,'/home/claude/_al/tools'); from run import *
serve(8812)
O='/home/claude/jorj1989f24/games/acceptable-losses-beta/art/'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    g=b.new_page(viewport={'width':600,'height':900}); g.goto('http://127.0.0.1:8812/_al/art/cover.html'); g.wait_for_timeout(600); g.screenshot(path=O+'cover.jpg',type='jpeg',quality=90)
    g.set_viewport_size({'width':512,'height':512}); g.goto('http://127.0.0.1:8812/_al/art/icon.html'); g.wait_for_timeout(600); g.screenshot(path='/home/claude/_al/art/icon512.png'); b.close()
