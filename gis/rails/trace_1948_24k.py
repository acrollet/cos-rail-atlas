# DP trace of black ink on the 2 m/px 1948 1:24,000 crop along a guide polyline (same method as gis/topo/trace_topo.py)
import json, math, sys, numpy as np
from PIL import Image
from pyproj import Transformer
from shapely.geometry import LineString
M=json.load(open('media/local/work/w2/t1948-cc.json')); BB=M['bbox']
IMG=np.asarray(Image.open('media/local/work/w2/t1948-cc.png').convert('RGB')).astype(np.int16); H_,W_=IMG.shape[:2]
r,g,b=IMG[...,0],IMG[...,1],IMG[...,2]; mx=np.maximum(np.maximum(r,g),b); mn=np.minimum(np.minimum(r,g),b)
black=np.clip((165-mx)/60.0,0,1)*np.clip(1-(mx-mn)/85.0,0,1)   # the 1948 sheet prints culture in dark warm grey
my=lambda lat: math.log(math.tan(math.pi/4+math.radians(lat)/2))
fwd=Transformer.from_crs(4326,32613,always_xy=True).transform; inv=Transformer.from_crs(32613,4326,always_xy=True).transform
def ink(x,y):
    lon,lat=inv(x,y); px=(lon-BB[0])/(BB[2]-BB[0])*W_; py=(my(BB[3])-my(lat))/(my(BB[3])-my(BB[1]))*H_
    i,j=int(py),int(px)
    if not(0<i<H_-1 and 0<j<W_-1): return np.nan
    return float(black[i-1:i+2,j-1:j+2].max())
guide=json.load(open(sys.argv[1])); HALF=float(sys.argv[3]) if len(sys.argv)>3 else 40
line=LineString([fwd(*p) for p in guide]); STEP,DX,LAM=10.0,2.0,0.05
offs=np.arange(-HALF,HALF+DX,DX); prof=[]
for i in range(int(line.length//STEP)+1):
    d=min(i*STEP,line.length); p=line.interpolate(d); q=line.interpolate(min(d+3,line.length)); q0=line.interpolate(max(d-3,0))
    tx,ty=q.x-q0.x,q.y-q0.y; tl=math.hypot(tx,ty) or 1; nx,ny=-ty/tl,tx/tl
    prof.append((p,nx,ny,np.array([ink(p.x+nx*o,p.y+ny*o) for o in offs])))
pen=LAM*np.abs(offs[:,None]-offs[None,:]); cost=[1-np.nan_to_num(prof[0][3])]; back=[]
for pr in prof[1:]:
    tot=cost[-1][None,:]+pen; bi=tot.argmin(axis=1); back.append(bi); cost.append(tot[np.arange(len(offs)),bi]+(1-np.nan_to_num(pr[3])))
j=int(cost[-1].argmin()); sel=[j]
for bi in reversed(back): j=int(bi[j]); sel.append(j)
sel.reverse()
pts=[]; weak=0
for pr,j in zip(prof,sel):
    p,nx,ny,v=pr; pts.append([round(c,6) for c in inv(p.x+nx*offs[j],p.y+ny*offs[j])]); weak+= v[j]<0.25
json.dump({'type':'Feature','properties':{},'geometry':{'type':'LineString','coordinates':pts}},open(sys.argv[2],'w'))
print(len(pts),'points; weak',weak, 'mean |off|', np.mean(np.abs(offs[sel])))
