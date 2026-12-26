import sys; from PIL import Image,ImageDraw
out=sys.argv[1]; n=int(sys.argv[2]); W=int(sys.argv[3]); fs=sys.argv[4:]
ims=[Image.open(f).convert('RGB') for f in fs]; H=int(W*ims[0].height/ims[0].width); o=Image.new('RGB',(n*W,-(-len(ims)//n)*H)); d=ImageDraw.Draw(o)
for i,m in enumerate(ims): o.paste(m.resize((W,H),Image.LANCZOS),(i%n*W,i//n*H)); d.text((i%n*W+6,i//n*H+4),fs[i].split('/')[-2][:9]+' '+fs[i].split('/')[-1][:-4],fill='white')
o.save(out,quality=86)
