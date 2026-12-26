import cv2,numpy as np,sys,base64
D='/home/claude/_al/art/'; O='/home/claude/jorj1989f24/games/acceptable-losses-beta/art/'
for n in['shot1','shot2','shot3','shot4','shot5','shot6','hero','cover']:
    a=cv2.imread(D+n+'.jpg'); h,w=a.shape[:2]
    best=None
    # the little pause tab sits on the right edge: find it by its two light bars, then fill it in from its surroundings
    for y in range(int(h*.2),int(h*.45)):
        r=a[y:y+18,w-27:w-12].astype(int)
        c=abs(r[:,0:5].mean()-r[:,5:9].mean())
        if best is None or c>best[0]: best=(c,y)
    y=best[1]; m=np.zeros((h,w),np.uint8); m[max(0,y-20):y+38,w-44:]=255
    a=cv2.inpaint(a,m,5,cv2.INPAINT_TELEA); print(n,best)
    if n=='cover': cv2.imwrite('/home/claude/_al/art/cover_clean.png',a)
    else: cv2.imwrite(O+n+'.jpg',a,[cv2.IMWRITE_JPEG_QUALITY,86])
