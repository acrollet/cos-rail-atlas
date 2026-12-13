# DP trace of black ink on the georeferenced 1909 1:125,000 overlay (site/overlays/usgs-topo-1909-125000-402962.jpg)
# along a guide polyline read by eye; same ink model and offset penalty as gis/topo/trace_topo.py, 20 m profiles.
# Usage: trace_1909_125k.py guide.json out.geojson half_width_m
# Used for the D&RG Manitou branch west of Colorado City (gis/rails/drg-manitou-1909-guide.json ->
# gis/rails/drg-manitou-1909-trace.geojson; half width 40 m), checked by eye on the sheet.
import json, math, sys, numpy as np
from PIL import Image
from pyproj import Transformer
from shapely.geometry import LineString
IMG=np.asarray(Image.open('site/overlays/usgs-topo-1909-125000-402962.jpg').convert('RGB')).astype(np.int16)
S,Wb,N,E=38.775,-104.935,38.895,-104.745; H_,W_=IMG.shape[:2]
r,g,b=IMG[...,0],IMG[...,1],IMG[...,2]; mx=np.maximum(np.maximum(r,g),b); mn=np.minimum(np.minimum(r,g),b)
black=np.clip((150-mx)/90.0,0,1)*np.clip(1-(mx-mn)/70.0,0,1)
fwd=Transformer.from_crs(4326,32613,always_xy=True).transform; inv=Transformer.from_crs(32613,4326,always_xy=True).transform
def ink(x,y):
    lon,lat=inv(x,y); px=(lon-Wb)/(E-Wb)*W_; py=(N-lat)/(N-S)*H_; i,j=int(py),int(px)
    return float(black[max(i-1,0):i+2,max(j-1,0):j+2].max())
guide=json.load(open(sys.argv[1])); HALF=float(sys.argv[3]); STEP,DX,LAM=20.0,4.0,0.025
line=LineString([fwd(*p) for p in guide]); offs=np.arange(-HALF,HALF+DX,DX); prof=[]
for i in range(int(line.length//STEP)+1):
    d=min(i*STEP,line.length); p=line.interpolate(d); q=line.interpolate(min(d+5,line.length)); q0=line.interpolate(max(d-5,0))
    tx,ty=q.x-q0.x,q.y-q0.y; tl=math.hypot(tx,ty) or 1; nx,ny=-ty/tl,tx/tl
    prof.append((p,nx,ny,np.array([ink(p.x+nx*o,p.y+ny*o) for o in offs])))
pen=LAM*np.abs(offs[:,None]-offs[None,:]); cost=[1-prof[0][3]]; back=[]
for pr in prof[1:]:
    tot=cost[-1][None,:]+pen; bi=tot.argmin(axis=1); back.append(bi); cost.append(tot[np.arange(len(offs)),bi]+(1-pr[3]))
j=int(cost[-1].argmin()); sel=[j]
for bi in reversed(back): j=int(bi[j]); sel.append(j)
sel.reverse(); pts=[]; weak=0
for pr,j in zip(prof,sel):
    p,nx,ny,v=pr; pts.append([round(c,6) for c in inv(p.x+nx*offs[j],p.y+ny*offs[j])]); weak+=v[j]<0.25
json.dump({'type':'Feature','properties':{'source':'USGS 1:125,000 topo 1909 (Historical Topographic Map Collection scan 402962; public domain)','method':'gis/rails/trace_1909_125k.py, half width '+sys.argv[3]+' m'},'geometry':{'type':'LineString','coordinates':pts}},open(sys.argv[2],'w')); print(len(pts),'pts weak',weak,'mean|off|',np.mean(np.abs(offs[sel])))
