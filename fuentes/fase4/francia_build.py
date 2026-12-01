"""France remastered: exact native tilemap, continuous streets, no overlapping routes."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np, struct,json,random
P=Path(__file__).parent
col=lambda r,g,b:(g<<6)|(r<<3)|b
C=[(0,0,1),(1,1,2),(1,1,1),(2,2,3),(3,3,4),(4,4,5),(7,5,2),(3,3,5),(1,1,3),(0,0,2),(0,1,3),(2,2,4),(0,1,1),(1,2,2),(6,1,1),(7,7,5)]
D=C.copy();D[5]=(5,4,4);D[6]=(7,6,3);D[7]=(4,3,4);D[15]=(7,7,6)
W,H=256,3072
im=Image.new('P',(W,H),3);d=ImageDraw.Draw(im);rng=random.Random(4427);pm=np.zeros((384,32),np.uint8)
road=np.zeros((H,W),bool); lots=[]
def box(x,y,w,h,c):
 if w>0 and h>0:d.rectangle((x,y,x+w-1,y+h-1),fill=c)
def line(p,c,w=1):d.line(p,fill=c,width=w)
def poly(p,c):d.polygon(p,fill=c)
def chamfer(x,y,w,h,t,c):poly([(x+t,y),(x+w-t-1,y),(x+w-1,y+t),(x+w-1,y+h-t-1),(x+w-t-1,y+h-1),(x+t,y+h-1),(x,y+h-t-1),(x,y+t)],c)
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
 box(x,y,3,3,0);d.point((x,y),fill=6);d.point((x+1,y+1),fill=15);line((x,y+3,x+2,y+3),5)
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

# Parisian slate mansards, row houses and civic blocks, distinct from Barcelona.
def mansard(x,y,w,h,k):
 box(x+3,y+4,w,h,0);box(x,y,w,h,5);box(x+1,y+1,w-2,h-8,8)
 top=y+2;bottom=y+h-9;ridge=top+(bottom-top)//2
 poly([(x+2,top),(x+w-3,top),(x+w-6,ridge),(x+5,ridge)],7)
 poly([(x+5,ridge),(x+w-6,ridge),(x+w-3,bottom),(x+2,bottom)],3)
 for yy in range(top+2,bottom,3):
  a=x+4 if yy<ridge else x+3;b=x+w-5 if yy<ridge else x+w-4
  line((a,yy,b,yy),8 if yy<ridge else 2)
  for xx in range(a+((yy-top)%2)*2,b,5):d.point((xx,yy-1),fill=4)
 line((x+5,ridge,x+w-6,ridge),5);line((x+2,top,x+w-3,top),4)
 for xx in range(x+6,x+w-5,10):
  box(xx,top+4,4,6,0);line((xx,top+4,xx+3,top+4),5);d.point((xx+1,top+6),fill=6 if k%2 else 4)
  box(xx,bottom-7,4,5,0);line((xx,bottom-7,xx+3,bottom-7),4);d.point((xx+1,bottom-5),fill=6)
 box(x,y+h-8,w,2,5);box(x+1,y+h-6,w-2,5,4)
 for xx in range(x+4,x+w-4,6):window(xx,y+h-6)
 line((x,y+h-1,x+w-1,y+h-1),0)
 for xx in range(x+7,x+w-8,16):box(xx,top,3,3,0);d.point((xx,top),fill=5)
def paris_block(x,y,w,h,k):
 paving(x,y,w,h)
 if k==0:
  mansard(x+4,y+4,w-12,32,1);mansard(x+4,y+40,w-12,24,0)
 elif k==1:
  mansard(x+3,y+4,24,56,1);mansard(x+w-30,y+4,24,56,0)
  grass(x+28,y+8,w-60 if w>60 else 4,48)
  if w>64:tree(x+28,y+24)
 elif k==2:
  mansard(x+8,y+5,w-18,40,1);grass(x+5,y+49,w-10,16)
  for xx in range(x+8,x+w-12,16):tree(xx,y+50)
 elif k==3:
  plaza(x,y,w,h,0)
 else:
  mansard(x+4,y+4,w-12,24,0);mansard(x+4,y+36,w-12,28,1)
 for xx in (x+3,x+w-5):box(xx,y+h-5,2,3,0);d.point((xx,y+h-6),fill=6)
# North/south quays and transverse boulevards. All parcels are rendered inside their envelopes.
centers=[];routes=[];convoys=[]
river0,river1=384,2496
rows=list(range(192,3072,96))
bridge_rows=[576,864,1152,1440,1728,2016,2304]
# Align districts to 8-pixel tile boundaries.
for x in (72,160):road[192:3072,x:x+24]=True
for y in rows:
 if y<river0 or y>=river1 or y in bridge_rows:road[y:y+24,:]=True
 else:road[y:y+24,:96]=True;road[y:y+24,160:]=True
# Planned positions, one defensive parcel every two rows, always off-road.
fort_rows={j:(0 if (j//2)%2==0 else 2) for j in range(0,len(rows),2)}
for j,y in enumerate(rows):
 h=min(72,3072-y-24)
 if h<32:continue
 for k,(x,w) in enumerate(((0,72),(96,64),(184,72))):
  yy=y+24
  if k==1 and river0<=y<river1:continue
  if k==0 and y in (384,2400):paving(x,yy,w,h);continue
  # reserve monuments before assigning parcels
  if y in (2496,2688) and k==1:continue
  if fort_rows.get(j)==k:
   plaza(x,yy,w,h,1);cx=x+w//2;cy=yy+36;platform(cx,cy);centers.append((cx,cy))
  elif (j+k*3)%9==3:plaza(x,yy,w,h,0)
  else:paris_block(x,yy,w,h,(j*3+k*2)%5)
# Deep night river; coherent stone banks, repeatable glints and reflections.
for y in range(river0,river1):
 cx=128 if 480<=y<2400 else -40+168*((y-384) if y<480 else (2495-y))//96
 lo,hi=cx-32,cx+32
 for x in range(max(0,lo),min(256,hi)):
  c=9
  if x in (lo,hi-1):c=4
  elif x in (lo+1,hi-2):c=3
  elif x<lo+5 or x>=hi-5:c=2 if y%4 else 3
  elif (x%16,y%16) in ((2,4),(3,4),(4,4),(10,11),(11,11)):c=10
  elif (x%16,y%16)==(3,3):c=11
  elif (x%32 in (10,11,12) and y%32 in (4,8,12,16,24)):c=7 if y%8==4 else 10
  d.point((x,y),fill=c)
# Bridges at every third avenue. The bridge deck is the same road mask as its approaches.
for y in bridge_rows:
 for x in range(96,160):
  d.point((x,y-1),fill=0);d.point((x,y+24),fill=0)
  for a in range(2):d.point((x,y+a),fill=5);d.point((x,y+22+a),fill=4)
# Two monumental courts in complete non-river parcels.
def arc_m(x,y):
 paving(x,y,64,72);cx=x+32;cy=y+36
 d.ellipse((cx-29,cy-29,cx+29,cy+29),fill=1,outline=5,width=2)
 box(cx-18,cy-21,40,48,0);box(cx-20,cy-24,40,48,5);box(cx-18,cy-22,36,8,4);line((cx-20,cy-24,cx+19,cy-24),6)
 for yy in range(cy-13,cy+19,4):line((cx-18,yy,cx+17,yy),4)
 d.ellipse((cx-10,cy-9,cx+10,cy+11),fill=0);box(cx-10,cy+1,21,21,0)
 for xx in (cx-15,cx+13):box(xx,cy-12,3,33,6);line((xx+2,cy-12,xx+2,cy+20),4)
 line((cx-20,cy+22,cx+19,cy+22),6);box(cx-16,cy+24,32,3,3)
 for xx in (cx-25,cx+25):d.point((xx,cy+24),fill=15)
def louvre(x,y):
 paving(x,y,64,72);roof(x+4,y+2,52,24,1);roof(x+4,y+48,52,20,1)
 for xx in (x+4,x+54):box(xx,y+26,6,20,4);line((xx,y+26,xx,y+45),6)
 cx=x+32;poly([(cx,y+26),(cx-18,y+44),(cx+18,y+44)],11);poly([(cx,y+26),(cx,y+44),(cx+18,y+44)],7)
 line((cx-18,y+44,cx,y+26,cx+18,y+44,cx-18,y+44),6);line((cx,y+26,cx,y+44),15)
 for dy in (6,12):line((cx-dy,y+26+dy,cx+dy,y+26+dy),5)
arc_m(96,2520);louvre(96,2712);pm[315:324,12:20]=3;pm[339:348,12:20]=3
# Road surface has stone curbs and repeated fine asphalt grain; no abrupt lane endings.
for y in range(192,3072):
 for x in range(256):
  if not road[y,x]:continue
  edge=min([a for a in range(1,3) if (x>=a and not road[y,x-a]) or (x+a<256 and not road[y,x+a]) or not road[y-a,x] or (y+a<3072 and not road[y+a,x])] or [3])
  c=4 if edge==1 else 3 if edge==2 else 1
  if edge==3 and (x%8,y%8) in ((2,2),(6,6)):c=2
  d.point((x,y),fill=c)
for yy in rows:
 for x in range(0,256,16):
  if road[yy+12,min(x+7,255)] and not (64<=x<=96 or 152<=x<=184):line((x+2,yy+12,x+7,yy+12),4)
for x in (72,160):
 for y in range(192,3072-8,16):
  if not road[y,x-3]:line((x+12,y+2,x+12,y+7),4)
 # glowing streetlamps set back from the roadway (avoid bridge and terrain collision)
 for y in range(200,3072-8,32):
  if y%96>=32:
   xx=x-3 if x==72 else x+26
   box(xx,y,2,3,0);d.point((xx,y-1),fill=6);d.point((xx+1,y-1),fill=15)
# Detailed bridge parapets and warm lights, outside the 16-pixel usable deck.
for y in bridge_rows:
 for x in range(96,160,8):
  line((x,y,x+7,y),5);line((x,y+23,x+7,y+23),5)
  d.point((x+2,y+1),fill=6);d.point((x+2,y+22),fill=6)
  if x%16==0:
   for dy in (27,29,33,38):
    if y+dy<river1:d.point((x+2,y+dy),fill=7 if dy<33 else 10)
# Champ de Mars: detailed formal garden, illuminated central promenade, permanent military emplacements.
paving(0,0,256,192,3);grass(48,8,160,176);paving(116,8,24,176,4)
for x in (48,184):
 paving(x,8,8,176,3)
 for y in range(16,177,24):tree(x+9 if x==48 else x-12,y);d.point((x+3,y),fill=6)
for x in (76,160):
 for y in (40,112):
  box(x,y,20,20,0);box(x+2,y+2,16,16,4);box(x+4,y+4,12,12,7);box(x+6,y+6,8,8,0);line((x+5,y+5,x+14,y+5),14)
# 8 infantry and 6 heavy vehicle patrols, all on the actual 24px road mask.
for j,y in enumerate((360,712,1048,1400,1752,2104,2544,2864)):
 x=84 if j%2==0 else 172;routes.append((x,y,0,1))
for y in (2016,1440,864):convoys.append((y+4,104,144))
assert len(centers)==15,len(centers)
for x,y in centers:assert not road[y-12:y+12,x-12:x+12].any()
for y,x0,x1 in convoys:
 for x in (x0,x1):assert road[y:y+16,x:x+31].all()
for x,y,_,_ in routes:
 assert road[y-8:y+24,x-8:x+8].all()
world=np.array(im);arr=world.reshape(384,8,32,8).transpose(0,2,1,3).copy();uniq,inv=np.unique(arr.reshape(-1,64),axis=0,return_inverse=True);print('exact tiles',len(uniq));assert len(uniq)<=1024,len(uniq)
idx=inv.reshape(384,32).astype(np.uint16);tiles=np.zeros((1024,8,8),np.uint8);tiles[:len(uniq)]=uniq.reshape(-1,8,8);recon=tiles[idx].transpose(0,2,1,3).reshape(3072,256);assert np.array_equal(recon,world)
encode=lambda t:bytes(sum(((int(t[y,x])>>k)&1)<<(7-x) for x in range(8)) for b in (0,2) for y in range(8) for k in (b,b+1))
b=b''.join(map(encode,tiles));(P/'tiles.bin').write_bytes(b[:16384]);(P/'tiles_extra.bin').write_bytes(b[16384:]);(P/'mapa_bat_logico.bin').write_bytes((idx+256+(pm.astype(np.uint16)<<12)).astype('<u2').tobytes());(P/'paleta_vce.bin').write_bytes(struct.pack('<16H',*(col(*c) for c in C)));(P/'francia_pal.bin').write_bytes(struct.pack('<16H',*(col(*c) for c in D)))
colors=np.stack([np.array(C)*255//7,np.array(C)*255//7,np.array(C)*255//7,np.array(D)*255//7]);out=colors[np.repeat(np.repeat(pm,8,0),8,1),recon];im=Image.fromarray(out.astype(np.uint8));im.save(P/'mapa_reconstruido.png');im.save(P/'mapa_maestro_francia.png')
data=bytearray();audit=[]
for i,(x,y,dx,dy) in enumerate(routes):
 for t in range(64):
  t=(t+i*8)&63;forward=t<32;dist=t//2 if forward else (64-t)//2;yy=y+dist;data.extend((x-8,yy&255,yy>>8,(not forward)*2+(t//8&1)))
 audit.append(dict(x=x,y=y,dx=dx,dy=dy,length=16,frames=64))
(P/'ground_routes.bin').write_bytes(data);(P/'ground_routes.json').write_text(json.dumps(audit,indent=2));(P/'turrets.json').write_text(json.dumps(centers));(P/'convoys.json').write_text(json.dumps(convoys));np.save(P/'road_mask.npy',road);(P/'francia_stats.json').write_text(json.dumps(dict(used=len(uniq),approximate_cells=0,bridges=7,patrols=8,turrets=15),indent=2))
preview=Image.new('RGB',(6*256,512));
for i in range(6):preview.paste(im.crop((0,(5-i)*512,256,(6-i)*512)),(i*256,0))
preview.save(P/'francia_recorrido.png')
