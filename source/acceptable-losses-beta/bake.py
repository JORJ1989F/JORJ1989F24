# Bakes photographic CC0 surfaces into colour + (normal.xy, height) pairs. Produced for Acceptable Losses Remastered.
import numpy as np, json, os, cv2, sys
B='/home/claude/'; O=B+'_al/out/tex/'
V=B+'jorj1989f06/games/volcano-ring-1974/assets/m/%s_%s.webp'; S=B+'jorj1989f09/games/seven-lanterns/assets/tex/%s_%s'; A=B+'jorj1989f05/games/sunless-atlas/tex/%s_%s.webp'
D=B+'jorj1989f05/games/dead-mile/surf/%s_%s.webp'; C=B+'jorj1989f08/games/cinderglaze/assets/tex/%s_%s.jpg'; K=B+'jorj1989f07/games/workbench-war/tex/%s_%s.webp'
v=lambda n:(V%(n,'c'),V%(n,'n')); s=lambda n:(S%(n,'c.webp'),S%(n,'n.jpg')); a=lambda n:(A%(n,'c'),A%(n,'n')); d=lambda n:(D%(n,'c'),D%(n,'n')); c=lambda n:(C%(n,'a'),C%(n,'n')); k=lambda n:(K%(n,'c'),K%(n,'n'))
M=dict(sand=a('sand'),dune=d('sand'),crackle=a('crackle'),gravel=c('gravel'),clay=c('clay'),grit=v('gravel'),drygrass=s('Ground037'),soil=v('soil'),mud=d('mud'),pave=d('cracked'),asphalt=v('asphaltold'),
 strata=a('strata'),cliff=s('rock_face_03'),cracked=s('rock_boulder_cracked'),greyrock=v('rocklight'),darkrock=v('rockgrey'),tiger=s('tiger_rock'),marble=s('marble_cliff_05'),
 snow=v('snow'),ice=a('ice'),ash=v('ashg'),cinder=v('cinder'),crust=v('crust'),turf=d('turf'),
 h_paint=k('block'),h_steel=c('gunmetal'),h_rust=s('rusty_metal_04'),h_conc=k('brushed_concrete'),h_corr=d('corr'),h_bark=v('bark'))
BIG={'gravel','clay','h_paint'}
def lin(x): return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def integrate(p,q):
    h,w=p.shape; u=np.fft.fftfreq(w)*2*np.pi; vv=np.fft.fftfreq(h)*2*np.pi; U,Vv=np.meshgrid(u,vv); den=U*U+Vv*Vv; den[0,0]=1
    P,Q=np.fft.fft2(p),np.fft.fft2(q); Z=(-1j*U*P-1j*Vv*Q)/den; Z[0,0]=0; return np.real(np.fft.ifft2(Z)), np.mean(np.abs((1j*U*Q-1j*Vv*P))**2)
man={}
for n,(cp,np_) in M.items():
    ci=cv2.imread(cp); ni=cv2.imread(np_)
    if ci is None or ni is None: print('MISSING',n,cp,np_); sys.exit(1)
    z=2048 if n in BIG else 1024
    ci=cv2.resize(ci,(z,z),interpolation=cv2.INTER_AREA if ci.shape[0]>z else cv2.INTER_CUBIC); ni=cv2.resize(ni,(z,z),interpolation=cv2.INTER_AREA if ni.shape[0]>z else cv2.INTER_CUBIC)
    nx=ni[...,2]/127.5-1; ny=ni[...,1]/127.5-1; nx-=nx.mean(); ny-=ny.mean(); nz=np.sqrt(np.clip(1-nx*nx-ny*ny,.05,1))
    # slopes; pick the handedness whose field is a real surface (least curl)
    h1,c1=integrate(-nx/nz, ny/nz); h2,c2=integrate(-nx/nz,-ny/nz)
    flip=c2<c1; H=h2 if flip else h1; ny=-ny if flip else ny
    lo=cv2.GaussianBlur(H,(0,0),z/14,borderType=cv2.BORDER_REFLECT); H=H-lo; l,hh=np.percentile(H,[1,99]); H=np.clip((H-l)/(hh-l+1e-9),0,1)
    out=np.dstack([H*255,(ny*.5+.5)*255,(nx*.5+.5)*255]).clip(0,255).astype(np.uint8)
    cv2.imwrite(O+n+'_c.webp',ci,[cv2.IMWRITE_WEBP_QUALITY,86]); cv2.imwrite(O+n+'_n.webp',out,[cv2.IMWRITE_WEBP_QUALITY,88])
    m=lin(ci[...,::-1]/255.).reshape(-1,3).mean(0); man[n]=[round(float(x),4) for x in m]; print(n,z,'flip' if flip else '', '%.3g %.3g'%(c1,c2), man[n], os.path.getsize(O+n+'_c.webp')//1024, os.path.getsize(O+n+'_n.webp')//1024,flush=True)
json.dump(man,open(B+'_al/out/mean.json','w'))
