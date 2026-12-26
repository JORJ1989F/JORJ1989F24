import sys; from PIL import Image
B='/home/claude/_al/'; ms=sys.argv[2].split(','); v=sys.argv[3] if len(sys.argv)>3 else 'base'; cols=sys.argv[4].split(',') if len(sys.argv)>4 else ['t0','t3']
W,H=640,360; o=Image.new('RGB',(W*len(cols),H*len(ms)))
for i,m in enumerate(ms):
    for j,d in enumerate(cols): o.paste(Image.open(f'{B}{d}/{m}_{v}.jpg').convert('RGB').resize((W,H),Image.LANCZOS),(j*W,i*H))
o.save(sys.argv[1],quality=86)
