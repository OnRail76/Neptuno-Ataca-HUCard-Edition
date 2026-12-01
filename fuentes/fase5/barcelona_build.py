"""Barcelona RC2: continuous urban road network, native 8x8, lossless tiles.
Every ground entity is authored on traversable geometry, never stamped on buildings.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np, struct,json,random
P=Path(__file__).parent
col=lambda r,g,b:(g<<6)|(r<<3)|b
# Ochre limestone, slate, terracotta, maritime blue. The cold palette maps the same materials.
C=[(1,1,2),(3,3,4),(2,2,3),(4,4,5),(5,5,5),(7,5,3),(7,7,5),(5,3,2),(3,2,2),(0,2,4),(1,3,5),(2,4,6),(1,3,2),(3,5,3),(7,2,1),(7,7,6)]
D=[(1,1,2),(3,3,4),(2,3,4),(4,4,5),(5,6,7),(6,5,4),(7,7,6),(4,4,5),(2,3,5),(0,2,4),(1,3,5),(3,5,7),(2,3,4),(3,5,6),(7,2,1),(7,7,7)]
W,H=256,3072
im=Image.new('P',(W,H),3);d=ImageDraw.Draw(im);rng=random.Random(8227);pm=np.zeros((384,32),np.uint8)
road=np.zeros((H,W),bool); lots=[]
def box(x,y,w,h,c):
 if w>0 and h>0:d.rectangle((x,y,x+w-1,y+h-1),fill=c)
def line(p,c,w=1):d.line(p,fill=c,width=w)
def poly(p,c):d.polygon(p,fill=c)
def chamfer(x,y,w,h,t,c):poly([(x+t,y),(x+w-t-1,y),(x+w-1,y+t),(x+w-1,y+h-t-1),(x+w-t-1,y+h-1),(x+t,y+h-1),(x,y+h-t-1),(x,y+t)],c)
# Two original Mediterranean graphics, extracted from the approved native map.
# Map original indices to the current semantic palette, not nearest-neighbor tile substitutions.
med_remap=np.array([6,4,5,5,11,13,10,7,12,10,8,9,9,12,0,2],np.uint8)
def med_stamp(name,x,y):
 a=np.load(P/(name+'.npz'));vals=med_remap[a['idx']];patch=Image.fromarray(vals).convert('P');mask=Image.fromarray(a['mask'].astype(np.uint8)*255);im.paste(patch,(x,y),mask)
# Repeatable detailed textures. All patterns are deterministic and native, no noise across tile boundaries.
def paving(x,y,w,h,base=3):
 box(x,y,w,h,base)
 for yy in range(y,y+h,4):
  line((x,yy,x+w-1,yy),2 if base==3 else 3)
  for xx in range(x+((yy-y)//4%2)*4,x+w,8):
   line((xx,yy,xx,min(y+h-1,yy+2)),2 if base==3 else 3)
   if xx+1<x+w:d.point((xx+1,min(y+h-1,yy+1)),fill=4)
def grass(x,y,w,h):
 box(x,y,w,h,12)
 for yy in range(y+1,y+h,4):
  for xx in range(x+((yy-y)%8)//2,x+w,8):
   d.point((xx,yy),fill=13)
   if xx+1<x+w and yy+1<y+h:d.point((xx+1,yy+1),fill=2)
def tree(x,y):
 # 12x12 asymmetrical crown with dark cast shadow, foliage clusters and branches.
 poly([(x+3,y+1),(x+8,y),(x+11,y+4),(x+12,y+9),(x+8,y+12),(x+3,y+11),(x+1,y+7)],0)
 poly([(x+1,y+3),(x+3,y),(x+7,y),(x+9,y+2),(x+10,y+6),(x+7,y+9),(x+3,y+10),(x,y+7)],12)
 poly([(x+1,y+3),(x+4,y+1),(x+7,y+2),(x+6,y+4),(x+9,y+4),(x+6,y+6),(x+2,y+5)],13)
 for a,b in [(3,2),(5,3),(2,4),(7,4),(4,6),(6,2),(3,7),(8,5)]:d.point((x+a,y+b),fill=5 if a==3 and b==2 else 13)
 for a,b in ((1,6),(4,5),(7,7),(5,8),(9,6)):d.point((x+a,y+b),fill=2)
 for a,b in ((3,3),(5,5),(6,3)):d.point((x+a,y+b),fill=12)
 line((x+5,y+7,x+5,y+11),8)
def window(x,y):
 box(x,y,3,3,0);d.point((x,y),fill=6);d.point((x+1,y+1),fill=9);line((x,y+3,x+2,y+3),5)
def roof(x,y,w,h,k=0):
 # 3/4 overhead perspective: cornice, sloped roof, ridge, tile courses, facade and windows.
 box(x+3,y+4,w,h,0);box(x,y,w,h,5);box(x+1,y+1,w-2,h-7,8 if k%2==0 else 2)
 r=7 if k%2==0 else 3;s=8 if k%2==0 else 2;light=5 if k%2==0 else 4
 top=y+2;bottom=y+h-8;ridge=top+(bottom-top)//2
 poly([(x+2,top),(x+w-3,top),(x+w-6,ridge),(x+5,ridge)],r)
 poly([(x+5,ridge),(x+w-6,ridge),(x+w-3,bottom),(x+2,bottom)],s)
 for yy in range(top+2,bottom,3):
  if yy<ridge: a=x+3+(yy-top)*3//max(1,ridge-top);b=x+w-4-(yy-top)*3//max(1,ridge-top);cc=s;hi=light
  else:a=x+3+(bottom-yy)*3//max(1,bottom-ridge);b=x+w-4-(bottom-yy)*3//max(1,bottom-ridge);cc=r;hi=r
  if a<=b:
   line((a,yy,b,yy),cc)
   for xx in range(a+((yy-top)%2)*2,b,4):d.point((xx,yy-1),fill=hi)
 line((x+5,ridge,x+w-6,ridge),light);line((x+2,top,x+w-3,top),6)
 line((x+2,top,x+2,bottom),light);line((x+w-3,top,x+w-3,bottom),0)
 for xx in range(x+7,x+w-6,16):
  box(xx,top+3,4,5,0);box(xx,top+2,3,4,5);d.point((xx,top+2),fill=6)
 box(x,y+h-7,w,2,6);box(x+1,y+h-5,w-2,5,5)
 for xx in range(x+4,x+w-4,6):window(xx,y+h-5)
 line((x,y+h-1,x+w-1,y+h-1),8)
def eixample(x,y,w,h,k):
 # Entire chamfered city block and sidewalk, not clipped by roads. Repeated architectural parts.
 paving(x,y,w,h); bx=x+3;by=y+4;bw=w-9;bh=h-11;t=9
 chamfer(bx+3,by+4,bw,bh,t,0);chamfer(bx,by,bw,bh,t,5);chamfer(bx+2,by+2,bw-4,bh-4,t-1,8)
 # roof bands on the four sides; chamfered corners stay part of the continuous outline
 r=7 if k%2==0 else 3;s=8 if k%2==0 else 2;hi=5 if k%2==0 else 4
 chamfer(bx+3,by+3,bw-6,bh-6,t-2,r)
 # roof shingles clipped to outline; repeating tile grid creates visual depth
 for yy in range(by+4,by+bh-4):
  cut=max(0,t-(yy-by),t-(by+bh-1-yy))
  for xx in range(bx+4+cut,bx+bw-4-cut):
   if (yy-by)%4==2:d.point((xx,yy),fill=s)
   elif (yy-by)%4==1 and (xx-bx+(yy//4%2)*2)%4==0:d.point((xx,yy),fill=hi)
 # courtyard, inset facade cast shadow, paved or planted center
 ix=bx+13;iy=by+16;iw=bw-26;ih=bh-32
 if iw>=14 and ih>=12:
  chamfer(ix-2,iy-2,iw+4,ih+4,4,0);chamfer(ix,iy,iw,ih,3,5)
  box(ix+2,iy+2,iw-4,ih-4,12 if k!=2 else 3)
  if k==2:
   box(ix+3,iy+4,iw-6,ih-8,4);box(ix+5,iy+6,iw-10,ih-12,9)
   line((ix+6,iy+7,ix+iw-7,iy+7),11)
  else:
   grass(ix+2,iy+2,iw-4,ih-4)
   if iw>=16:tree(ix+3,iy+3)
   if iw>=32:tree(ix+iw-15,iy+ih-15)
  # inner balconies / shadow window bays
  for xx in range(ix+3,ix+iw-3,6):d.point((xx,iy),fill=6);d.point((xx,iy+ih),fill=8)
 # ridge highlights, outer roof panels and chimneys
 line((bx+t,by+4,bx+bw-t-1,by+4),6);line((bx+4,by+t,bx+4,by+bh-t-1),hi)
 for xx in range(bx+t+1,bx+bw-t-2,8):
  box(xx,by+7,4,4,0);box(xx,by+6,3,3,5);d.point((xx,by+6),fill=6)
  box(xx,by+bh-12,3,3,s);d.point((xx,by+bh-12),fill=hi)
 # distinct south-facing street wall, continuous with the chamfer
 line((bx+t,by+bh-7,bx+bw-t-1,by+bh-7),6)
 box(bx+t,by+bh-6,bw-2*t,5,5)
 for xx in range(bx+t+2,bx+bw-t-3,6):window(xx,by+bh-6)
 line((bx+t,by+bh-1,bx+bw-t-1,by+bh-1),8)
 line((bx+1,by+t,bx+t,by+1),6);line((bx+bw-t-1,by+1,bx+bw-2,by+t),6)
 line((bx+2,by+bh-t-1,bx+t,by+bh-2),4);line((bx+bw-t-1,by+bh-2,bx+bw-2,by+bh-t-1),4)
 # street lamps on pavement rather than in roads
 for xx in (x+2,x+w-5):box(xx,y+h-5,2,3,0);d.point((xx,y+h-6),fill=15)
def mixed_quarter(x,y,w,h,k):
 # Narrow town houses, alley inside the parcel, taller civic blocks; streets stay outside.
 paving(x,y,w,h)
 if w>=88:
  # two ranges of row houses divided by small garden court, no fake lane
  for xx in (x+4,x+52):
   roof(xx,y+4,36,32,k);roof(xx,y+40,36,24,k^1)
  grass(x+42,y+8,8,56)
  for yy in (y+12,y+36):tree(x+40,yy)
 else:
  roof(x+4,y+4,w-12,32,k);roof(x+4,y+40,w-12,24,k^1)
  for xx in (x+4,x+w-12):box(xx,y+37,3,3,0);d.point((xx,y+37),fill=15)

def rail_depot(x,y,w,h):
 # Separate municipal depot / defensive warehouse with roof vents and loading apron.
 paving(x,y,w,h);roof(x+4,y+4,w-12,40,1)
 for xx in range(x+8,x+w-12,8):
  box(xx,y+49,6,10,0);box(xx,y+49,5,9,7);line((xx,y+49,xx+4,y+49),6)
  for yy in (y+52,y+55):line((xx+1,yy,xx+4,yy),8)
def plaza(x,y,w,h,k):
 paving(x,y,w,h); grass(x+4,y+4,w-8,h-8)
 paving(x+w//2-4,y+4,8,h-8,4);paving(x+4,y+h//2-4,w-8,8,4)
 for xx in (x+8,x+w-20):
  for yy in (y+8,y+h-20):tree(xx,yy)
 if k==0:
  cx=x+w//2;cy=y+h//2;d.ellipse((cx-13,cy-13,cx+13,cy+13),fill=0);d.ellipse((cx-13,cy-13,cx+11,cy+11),fill=5);d.ellipse((cx-10,cy-10,cx+8,cy+8),fill=9);d.arc((cx-9,cy-9,cx+8,cy+8),180,340,fill=11,width=2);box(cx-2,cy-2,4,4,6)
 elif k==1:
  for xx in (x+8,x+w-16):box(xx,y+h//2-3,8,5,8);line((xx,y+h//2-3,xx+7,y+h//2-3),6)
def platform(x,y):
 # 32x32 prepared defensive pad, flat center, dark bevel. Entirely in dedicated plaza.
 box(x-16,y-16,32,32,3);chamfer(x-13,y-13,26,26,6,0);chamfer(x-11,y-11,22,22,5,1)
 line((x-6,y-11,x+6,y-11),6);line((x-11,y-6,x-11,y+6),4);line((x-6,y+10,x+6,y+10),2)
 for dx,dy in ((-8,-6),(8,-6),(-8,6),(8,6)):d.point((x+dx,y+dy),fill=6)
 # Ensure consistent palette for platform and center pixel.
 pm[(y-16)//8:(y+16)//8,(x-16)//8:(x+16)//8]=0
# Continuous street grid from plaza to waterfront. 24px transverse and longitudinal avenues.
city0,city1,pitch=256,2560,96
for yy in range(city0,city1,pitch):road[yy:yy+24,:]=True
for xx in (56,176):road[208:2800,xx:xx+24]=True
road[208:256,:]=True;road[2560:2584,:]=True
# Harbor logistics streets join the same avenues, finish on a broad quay instead of dead-end patches.
road[2672:2696,:]=True;road[2784:2808,:]=True
# Ground layout, draw all parcels before roads. Planned military plaza positions, no retroactive stamps.
rows=list(range(city0,city1,pitch));centers=[];routes=[];convoys=[]
# 14 dedicated defensive parcels at regular but varied positions, plus a port platform.
fort_rows={i: ((0,1,2,1,0,2,0)[j%7]) for j,i in enumerate((0,2,4,6,7,9,11,13,14,16,18,19,21,23))}
# Frozen palettes tied to whole district, never breaking across the middle of a building.
for j,yy in enumerate(rows):
 if j<8:pm[yy//8:(yy+pitch)//8,:]=3
 elif j in (8,9,10,11):
  # cold spreads by whole city parcels; avenues remain consistent
  pm[yy//8:(yy+pitch)//8,10:22]=3
 for k,(x,w) in enumerate(((0,56),(80,96),(200,56))):
  y=yy+24;h=72;lots.append((x,y,w,h))
  if fort_rows.get(j)==k:
   plaza(x,y,w,h,1);cx=(x+w//2)//8*8;cy=y+40;platform(cx,cy);centers.append((cx,cy))
  elif (j+k*3)%11==4:plaza(x,y,w,h,0)
  elif (j+k)%8==5 and k==1:
   # large civic building in its own courtyard (no road cuts)
   plaza(x,y,w,h,1);roof(x+12,y+8,w-24,48,1);paving(x+20,y+58,w-40,8,4)
  elif (j+2*k)%7 in (1,4):mixed_quarter(x,y,w,h,(j+k)%2)
  elif (j+k*2)%13==3:rail_depot(x,y,w,h)
  else:eixample(x,y,w,h,(j*3+k*5)%4)
# Tower Glories in its own plaza: curved blue-glazed volume and banded highlights.
y=rows[16]+24;x=80;plaza(x,y,96,72,1)
# The tower must not overwrite a platform: row 16 reserved lot is left, not centre.
d.ellipse((x+26,y+7,x+72,y+63),fill=0);d.ellipse((x+20,y+2,x+64,y+56),fill=2)
for yy in range(y+4,y+55):
 half=max(1,int(20*(1-((yy-(y+29))/28)**2)**.5));cx=x+42
 line((cx-half,yy,cx+half,yy),10);line((cx-half,yy,cx-3,yy),11)
 if yy%4==0:line((cx-half,yy,cx+half,yy),2)
 for xx in range(cx-half+2,cx+half,5):d.point((xx,yy),fill=9 if xx>cx else 11)
 if yy%7==0:d.point((cx,yy),fill=14)
d.arc((x+20,y+2,x+64,y+56),110,280,fill=6,width=2)
# Actual port: dry land, pavement, warehouses, cranes, water, wharves. Broad road terminates at the quay.
for y in range(2560,2848,8):
 for x in range(0,256,8):paving(x,y,8,8)
for x,y,w,h in [(4,2592,44,64),(84,2592,84,64),(204,2592,44,64),(4,2704,44,64),(84,2704,84,64),(204,2704,44,64)]:
 roof(x,y,w,h,1 if x!=84 else 0)
# port platform at dedicated quay
platform(128,2824);centers.append((128,2824))
# water with textured repeating wave patterns, no block boundaries in the coastline
box(0,2848,256,224,9)
for y in range(2848,3072,16):
 for x in range(0,256,16):
  line((x+1,y+4,x+6,y+3,x+10,y+4),10);line((x+9,y+10,x+13,y+11),10);d.point((x+5,y+3),fill=11)
# Main quay, two piers aligned with inland arteries; sidewalls and mooring bollards
box(0,2836,256,12,0);box(0,2836,256,8,5);line((0,2836,255,2836),6)
for xx in range(8,256,16):box(xx,2840,3,3,2);d.point((xx,2840),fill=6)
for x,w,h in ((48,40,160),(168,40,192)):
 box(x+3,2840,w,h,0);box(x,2840,w,h,5);paving(x+3,2844,w-6,h-7,3);line((x,2840,x,2840+h-1),6);line((x+w-1,2840,x+w-1,2840+h-1),8)
 for y in range(2864,2840+h-10,24):box(x+1,y,3,4,0);box(x+w-4,y,3,4,0)
 for y in range(2872,2840+h-20,32):
  for xx in (x+7,x+20):
   box(xx+2,y+2,10,16,0);box(xx,y,10,16,7);line((xx,y,xx+9,y),6)
   for a in range(y+3,y+14,3):line((xx+1,a,xx+8,a),8)
# Reuse the detailed original Mediterranean boat; all stamps stay within open water.
# Identical 8px-aligned copies deliberately share tile patterns.
boats=[(16,2880),(16,2976),(104,2880),(136,2944),(104,3008),(224,2936),(224,3000)]
for x,y in boats:med_stamp('med_ship',x,y)
# Preserve original port architecture as a bridge to the first phase; clear a designed loading lot first.
paving(4,2700,48,68);med_stamp('med_warehouse',3,2708);paving(8,2744,38,16,4)
# Native crane silhouette and lattice on the terminal pier. A small repeated motif.
for cx,cy in ((52,2928),(172,2960)):
 box(cx+2,cy+3,10,10,0);box(cx,cy,10,10,4);box(cx+2,cy+2,6,6,2)
 line((cx+5,cy+4,cx+5,cy-24),0,3);line((cx+4,cy+3,cx+4,cy-24),6)
 line((cx+4,cy-24,cx+24,cy-18),0,3);line((cx+4,cy-25,cx+24,cy-19),5,2)
 for t in range(0,20,4):line((cx+4+t,cy-24+t//3,cx+8+t,cy-20+t//3),8)
 line((cx+24,cy-17,cx+24,cy-8),0);d.point((cx+24,cy-7),fill=6)
# Paint traversable streets as one continuous network. Beveled curbs at the outside mask only.
# Markings are restricted to lane dividers away from junctions; tracks use the actual road surface.
for y in range(208,2808):
 for x in range(256):
  if not road[y,x]:continue
  dist=min([a for a in range(1,4) if (x>=a and not road[y,x-a]) or (x+a<256 and not road[y,x+a]) or not road[y-a,x] or not road[y+a,x]] or [4])
  c=6 if dist==1 else 4 if dist==2 else 1
  if dist>=3 and (x%8,y%8) in ((2,2),(6,6)):c=2
  d.point((x,y),fill=c)
for yy in list(range(city0,city1,pitch))+[2560,2672,2784]:
 for xx in range(0,256,16):
  if not (48<=xx<=88 or 168<=xx<=208):line((xx+2,yy+12,xx+7,yy+12),4)
for x in (56,176):
 for y in range(256,2800,16):
  if not road[y,x-3]:line((x+12,y+2,x+12,y+7),4)
# The terminal plaza joins both avenues at y=208. Basilica gets a dedicated handcrafted monumental composition.
pm[:32]=3
paving(0,0,256,208,3)
# perimeter gardens, planters and procession path. No narrow disconnected roads.
for x in (0,216):
 grass(x+4,0,36,200)
 for y in range(8,193,24):tree(x+8,y);tree(x+24,y+8)
for y in (16,152,184):paving(40,y,176,8,4)
paving(104,136,48,72,4)
# Larger basilica with oblique volume, carved facade, multiple towers, shadow and buttress bays.
poly([(69,22),(177,22),(177,44),(209,44),(209,123),(183,123),(183,153),(73,153),(73,129),(49,129),(49,49),(69,49)],0)
poly([(68,16),(176,16),(176,38),(202,38),(202,118),(176,118),(176,144),(68,144),(68,118),(44,118),(44,38),(68,38)],5)
poly([(78,20),(165,20),(165,40),(190,40),(190,105),(165,105),(165,128),(78,128),(78,105),(56,105),(56,40),(78,40)],8)
# Worked limestone along the apse and outer transept: recesses, little stone blocks, carved bays.
for x,y,w,h in ((69,19,10,19),(165,19,10,19),(46,39,10,78),(192,39,9,78),(69,108,10,34),(169,108,7,34)):
 for yy in range(y+2,y+h-2,4):
  line((x+1,yy,x+w-2,yy),4)
  for xx in range(x+2+(yy%2)*2,x+w-2,4):d.point((xx,yy-1),fill=6)
 for yy in range(y+6,y+h-6,13):
  box(x+3,yy,4,7,3);box(x+4,yy+1,2,5,0);d.point((x+3,yy),fill=6)
# ribbed slate nave and transept roof
poly([(81,22),(126,12),(164,22),(164,112),(126,124),(81,112)],3)
poly([(81,22),(126,12),(126,124),(81,112)],4)
for y in range(24,113,5):
 line((84,y,124,y-5),3);line((128,y-5,161,y),2)
 for x in range(88,121,7):d.point((x,y-1),fill=5)
line((126,12,126,124),6)
# repeated flying buttresses, carved bays and shadows
for x in (52,68,178,194):
 for y in range(44,110,12):
  poly([(x,y),(x+6,y-2),(x+8,y+7),(x+4,y+10),(x,y+9)],0)
  poly([(x,y),(x+4,y-2),(x+6,y+5),(x+3,y+8),(x,y+7)],5)
  line((x,y,x+4,y-2),6);line((x+2,y+1,x+2,y+7),4)
def spire(x,y,w,h,kind=0):
 # tapering Gaudi spire with four tonal facets, fluted slots, masonry and mosaic pinnacle
 cx=x+w//2
 for yy in range(h):
  a=max(1,min(w//2-1,round((w//2-1)*(yy/max(1,h-8))**.56)))
  line((cx-a+3,y+yy+4,cx+a+3,y+yy+4),0)
 for yy in range(h):
  a=max(1,min(w//2-1,round((w//2-1)*(yy/max(1,h-8))**.56)))
  line((cx-a,y+yy,cx+a,y+yy),5);line((cx+1,y+yy,cx+a,y+yy),3)
  d.point((cx-a,y+yy),fill=6);d.point((cx+a,y+yy),fill=2)
  if a>=3:
   d.point((cx-a+2,y+yy),fill=4);d.point((cx-1,y+yy),fill=6)
   if yy%8 in (2,3,4,5):d.point((cx+2,y+yy),fill=0)
  if yy%6==5 and a>=4:
   # Carved bands do not cross the entire tower; deep slits and bevels keep a sculptural silhouette.
   line((cx-a+1,y+yy,cx-2,y+yy),4);line((cx+2,y+yy,cx+a-1,y+yy),2);d.point((cx-a+1,y+yy),fill=6)
  if a>=4 and yy%5 in (1,3):
   d.point((cx-3,y+yy),fill=5 if yy%5==1 else 4)
   d.point((cx+3,y+yy),fill=2 if yy%5==1 else 4)
  if a>=7 and yy%9 in (3,4,5):
   d.point((cx-5,y+yy),fill=3);d.point((cx+5,y+yy),fill=0)
 box(x+1,y+h-9,w-2,2,6);box(x+2,y+h-5,w-4,3,3)
 # colored finials, miniature cross and ceramic highlights
 box(cx-2,y-2,5,4,5);box(cx-1,y-4,3,5,6);d.point((cx,y-3),fill=15 if kind==0 else 14)
 if kind: d.point((cx-1,y-1),fill=10);d.point((cx+1,y),fill=14)
# Rear towers first. Central and inner tower feet stop ABOVE the rose windows.
# Outer towers flank the entire facade, rather than painting across its portals.
for x,y,w,h,k in [(51,43,17,68,1),(69,30,18,62,0),(168,30,18,62,0),(187,43,17,68,1),(88,24,17,63,0),(149,24,17,63,0),(112,9,28,78,0),(57,62,18,78,1),(82,48,20,39,0),(154,48,20,39,0),(181,62,18,78,1)]:spire(x,y,w,h,k)
line((126,0,126,15),6,2);line((120,5,132,5),6,2)
# Dedicated uninterrupted front facade. All three complete glazed windows and
# all three pointed doorways occupy disjoint areas; no tower is drawn afterwards.
box(77,88,102,57,0);box(78,87,98,57,5);box(80,90,94,52,4)
line((78,87,175,87),6);line((78,109,175,109),5);line((78,141,175,141),6)
for yy in range(91,140,4):
 for xx in range(81+(yy%8),174,8):d.point((xx,yy),fill=5)
for cx,r in ((95,8),(126,10),(157,8)):
 cy=99
 # stone frame and dark leading; cross tracery clipped to the inner glass circle
 d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=0,outline=6,width=2)
 ri=r-3;d.ellipse((cx-ri,cy-ri,cx+ri,cy+ri),fill=10)
 for yy in range(-ri,ri+1):
  for xx in range(-ri,ri+1):
   if xx*xx+yy*yy<=ri*ri:
    if xx==0 or yy==0 or abs(xx)==abs(yy):d.point((cx+xx,cy+yy),fill=5)
    elif (xx+yy)%3==0:d.point((cx+xx,cy+yy),fill=11)
 d.point((cx,cy),fill=15)
for cx in (95,126,157):
 x=cx-9
 poly([(x,138),(x,123),(cx,112),(x+18,123),(x+18,138)],0)
 line((x-2,138,x-2,123,cx,111,x+20,123,x+20,138),6,2)
 line((x+2,137,x+2,124,cx,116,x+15,124,x+15,137),3)
 for k in (3,7,11,15):line((x+k,126,x+k,137),2)
for x in (80,110,142,172):
 line((x,112,x,139),5,2);line((x,112,x,139),6)
# Steps and forecourt, patterned stone and ice-lit approach.
for y,w in ((146,112),(150,120),(154,128),(158,136)):
 box(128-w//2,y,w,4,3);line((128-w//2,y,128+w//2-1,y),6)
for x in (56,192):
 for y in (168,192):tree(x,y)
# Soldiers use the actual 24px avenue, centered clear of lane marking. No artificial strips.
for j,yy in enumerate((352,640,928,1216,1504,1792,2080,2656)):
 x=65 if j%2==0 else 185
 # road lane markings lie at center+12. A flat patrol lane is deliberately left free of speckles.
 box(x-8,yy-8,16,40,1);pm[(yy-8)//8:(yy+32)//8,(x-8)//8:(x+8)//8]=0
 routes.append((x,yy,0,1))
# Tanks on wide transverse roads, short 15px patrols and 4px shoulder. No two pairs overlap in view.
for j in (2,4,6,9,11,13,16,18,20,23):
 yy=rows[j]+4;convoys.append((yy,24 if j%2==0 else 88,112 if j%2==0 else 192))
convoys.append((2788,24,160))
# exact tile packing, no lossy remapping
world=np.array(im);arr=world.reshape(384,8,32,8).transpose(0,2,1,3).copy();uniq,inv=np.unique(arr.reshape(-1,64),axis=0,return_inverse=True);print('exact tiles',len(uniq));assert len(uniq)<=1024,len(uniq)
idx=inv.reshape(384,32).astype(np.uint16);tiles=np.zeros((1024,8,8),np.uint8);tiles[:len(uniq)]=uniq.reshape(-1,8,8);recon=tiles[idx].transpose(0,2,1,3).reshape(3072,256);assert np.array_equal(recon,world)
encode=lambda t:bytes(sum(((int(t[y,x])>>k)&1)<<(7-x) for x in range(8)) for b in (0,2) for y in range(8) for k in (b,b+1))
b=b''.join(map(encode,tiles));(P/'tiles.bin').write_bytes(b[:16384]);(P/'tiles_extra.bin').write_bytes(b[16384:]);(P/'mapa_bat_logico.bin').write_bytes((idx+256+(pm.astype(np.uint16)<<12)).astype('<u2').tobytes());(P/'paleta_vce.bin').write_bytes(struct.pack('<16H',*(col(*c) for c in C)));(P/'barcelona_pal.bin').write_bytes(struct.pack('<16H',*(col(*c) for c in D)))
colors=np.array([C,C,C,D],np.uint16)*255//7;out=colors[np.repeat(np.repeat(pm,8,0),8,1),recon].astype(np.uint8);im=Image.fromarray(out);im.save(P/'mapa_reconstruido.png');im.save(P/'mapa_maestro_barcelona.png')
data=bytearray();audit=[]
for i,(x,y,dx,dy) in enumerate(routes):
 for t in range(64):
  t=(t+i*8)&63;forward=t<32;dist=t//2 if forward else (64-t)//2;yy=y+dist;data.extend((x-8,yy&255,yy>>8,(not forward)*2+(t//8&1)))
  assert road[yy-8:yy+8,x-8:x+8].all(),(i,yy,x)
 audit.append(dict(x=x,y=y,dx=dx,dy=dy,length=16,frames=64))
for yy,x0,x1 in convoys:
 for x in (x0,x1):assert road[yy:yy+16,x:x+31].all(),(yy,x)
assert len(centers)==15 and max(sum(y<=t<y+200 for _,t in centers) for _,y in centers)<=4
for x,y in centers:assert not road[y-12:y+12,x-12:x+12].any(),(x,y)
(P/'ground_routes.bin').write_bytes(data);(P/'ground_routes.json').write_text(json.dumps(audit,indent=2));(P/'turrets.json').write_text(json.dumps(centers));(P/'convoys.json').write_text(json.dumps(convoys));np.save(P/'road_mask.npy',road)
(P/'barcelona_stats.json').write_text(json.dumps(dict(used=len(uniq),approximate_cells=0,patrols=8,turrets=15,tanks=2*len(convoys),destination='Sagrada Familia',destination_world_y=0),indent=2))
preview=Image.new('RGB',(6*256,512));
for i in range(6):preview.paste(im.crop((0,(5-i)*512,256,(6-i)*512)),(i*256,0))
preview.save(P/'barcelona_recorrido.png');im.crop((0,0,256,200)).resize((768,600),Image.Resampling.NEAREST).save(P/'sagrada_familia_preview.png')
