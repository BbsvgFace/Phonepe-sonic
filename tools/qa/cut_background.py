import sys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
src,out,thr=sys.argv[1],sys.argv[2],int(sys.argv[3])
im=Image.open(src).convert('RGB')
w,h=im.size
# flood fill near-white from all edges into a mask
a=np.array(im).astype(int)
near=(a.min(axis=2)>=thr)
from collections import deque
bg=np.zeros((h,w),bool); q=deque()
for x in range(w):
    for y in (0,h-1):
        if near[y,x] and not bg[y,x]: bg[y,x]=True; q.append((y,x))
for y in range(h):
    for x in (0,w-1):
        if near[y,x] and not bg[y,x]: bg[y,x]=True; q.append((y,x))
while q:
    y,x=q.popleft()
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
        ny,nx=y+dy,x+dx
        if 0<=ny<h and 0<=nx<w and near[ny,nx] and not bg[ny,nx]:
            bg[ny,nx]=True; q.append((ny,nx))
alpha=Image.fromarray(np.where(bg,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
rgba=im.convert('RGBA'); rgba.putalpha(alpha)
bb=alpha.point(lambda v:255 if v>20 else 0).getbbox(); rgba=rgba.crop(bb)
rgba.thumbnail((320,320),Image.LANCZOS)
rgba.save(out,optimize=True); print(out,rgba.size)
