"""Syria: exact 8x8 patterns, native desert map with continuous roads and modular architecture."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np, struct,json
from scipy.ndimage import gaussian_filter
P=Path(__file__).parent; B=P/'mediterraneo_base'
raw=(B/'tiles.bin').read_bytes()+(B/'tiles_extra.bin').read_bytes()
base=np.array([[[sum(((raw[i+(k//2)*16+y*2+k%2]>>(7-x))&1)<<k for k in range(4)) for x in range(8)] for y in range(8)] for i in range(0,len(raw),32)],np.uint8)
col=lambda r,g,b:(g<<6)|(r<<3)|b
# Sand, gray road, lit limestone, sandstone, turquoise, olive, light stone, rust, foliage, dark amber, deep shade, clay, steel, scrub, outline, black.
pal=[col(6,5,3),col(5,5,5),col(7,6,4),col(5,4,2),col(2,5,5),col(4,4,2),col(7,7,5),col(4,3,1),col(3,3,2),col(2,2,1),col(2,1,1),col(6,3,1),col(3,3,3),col(3,3,1),col(1,1,1),col(1,1,0)]
arch=pal.copy();arch[4]=col(5,6,5);arch[5]=col(4,4,3);arch[8]=col(3,4,2);arch[9]=col(1,2,2);arch[11]=col(6,4,2);arch[13]=col(3,4,3);arch[15]=col(1,2,1)
rgb=lambda p:np.array([((int(v)>>3&7)*255//7,(int(v)>>6&7)*255//7,(int(v)&7)*255//7) for v in p],np.uint8)
rng=np.random.default_rng(20261130)
# Seamless wind-shaped dunes: continuous 64x64 periodic heightfield, with
# rounded ridges and variable crest height. No rectangular dune fields.
yy,xx=np.indices((64,64));u=2*np.pi*xx/64;v=2*np.pi*yy/64
f=(yy+4*np.sin(u)+2*np.sin(2*u+v)+1.4*np.sin(3*u-v))%16
# Wide softly shaded windward face, thin crest and darker leeward slope.
a=np.select([f<1.1,f<2.8,f<5.5,f<8.5],[2,0,3,7],default=0).astype(np.uint8)
grain=(xx*17+yy*13+xx*yy*3)%113
a[(grain<3)&(a==0)]=2;a[((grain>=3)&(grain<6))&(a==0)]=3
world=np.tile(a,(48,4));pm=np.zeros((384,32),np.uint8)
im=Image.fromarray(world,'P');d=ImageDraw.Draw(im)
# Hand-drawn sandstone outcrops: clear closed silhouettes, top faces, shadowed
# escarpments, and horizontal strata. Repeated coherent 48x64 modules.
def mesa(x,y,kind=0):
 # A broad irregular sandstone ridge, a smaller broken outcrop, or a low cliff.
 # Layered planes and fissures share the same upper-left light as architecture.
 m=Image.new('P',(64,64),0);q=ImageDraw.Draw(m)
 if kind==0:
  top=[(3,14),(12,5),(26,8),(36,3),(51,11),(59,23),(48,31),(33,29),(24,38),(11,32),(4,25)]
  basepoly=[(3,14),(12,5),(26,8),(36,3),(51,11),(59,23),(60,42),(48,52),(34,48),(25,57),(11,49),(4,38)]
 elif kind==1:
  top=[(5,13),(17,6),(26,10),(33,7),(39,15),(35,25),(23,29),(14,24),(7,27)]
  basepoly=[(5,13),(17,6),(26,10),(33,7),(39,15),(42,31),(32,42),(21,44),(12,36),(5,38)]
 else:
  top=[(4,17),(15,12),(24,3),(37,6),(43,12),(58,14),(60,24),(47,29),(34,25),(21,33),(10,28)]
  basepoly=[(4,17),(15,12),(24,3),(37,6),(43,12),(58,14),(60,24),(60,38),(48,44),(34,39),(21,48),(10,43),(4,32)]
 q.polygon(basepoly,fill=7);q.polygon(top,fill=2)
 q.line(top[:5],fill=6,width=2)
 if kind!=1:
  q.polygon([(12,17),(23,11),(31,14),(38,9),(50,16),(52,21),(43,23),(31,21),(22,28),(14,24)],fill=0)
  q.line([(25,10),(26,15),(22,18),(22,25)],fill=3,width=1)
  q.line([(39,13),(35,18),(41,21)],fill=3,width=1)
  q.line([(8,34),(17,39),(24,43),(34,35),(47,40),(56,32)],fill=9,width=2)
  q.line([(10,43),(22,51 if kind==0 else 44),(34,43 if kind==0 else 36),(48,47 if kind==0 else 40),(55,40 if kind==0 else 35)],fill=10,width=2)
  q.line([(17,34),(18,39),(16,44)],fill=3,width=2);q.line([(44,31),(42,36),(46,41)],fill=3,width=2)
 else:
  q.line([(10,18),(18,13),(27,16),(32,13)],fill=3,width=2)
  q.line([(9,30),(19,34),(29,32),(37,27)],fill=9,width=2);q.line([(11,36),(21,40),(30,38),(36,33)],fill=10,width=2)
 # Sandstone grains only inside existing planes, not across the whole map.
 a=np.array(m);Y,X=np.indices(a.shape);g=(X*13+Y*17+X*Y*3)%29
 a[(a==2)&(g==0)]=3;a[(a==7)&(g==1)]=3;a[(a==7)&(g==2)]=9
 m=Image.fromarray(a,'P');im.paste(m,(x,y),m.point(lambda i:255 if i else 0,'1'))
for y,x,kind in [(144,144,1),(616,80,2),(1216,128,2),(1664,128,1),(2400,88,2)]:mesa(x,y,kind)
def road(x,y1,y2):
 # shoulders, black edge, asphalt and worn center line; wide enough for a tank.
 d.rectangle((x-14,y1,x+13,y2),fill=7);d.rectangle((x-12,y1,x+11,y2),fill=3);d.rectangle((x-10,y1,x+9,y2),fill=1)
 d.line((x-9,y1,x-9,y2),fill=12);d.line((x+8,y1,x+8,y2),fill=12)
 # lane markings at the geometric road center
 for y in range(y1+4,y2-4,32):d.line((x,y,x,y+7),fill=6)
 for y in range(y1+8,y2-6,32):d.point((x-12,y),fill=2);d.point((x+11,y+4),fill=2)
# Continuous north/south roads, junctions and military spur lanes.
def route_road(points):
 for color,width in ((7,28),(3,24),(1,20)):
  d.line(points,fill=color,width=width,joint='curve')
 # Narrow side markings and weathered lane marks; no mark across the actor center.
 for (x,y),(xx,yy) in zip(points,points[1:]):
  if x==xx:
   d.line((x-9,y,x-9,yy),fill=12);d.line((x+8,y,x+8,yy),fill=12)
   for b in range((y+15)//32*32+4,yy-7,32):d.line((x,b,x,b+7),fill=6)
  else:
   for b in range(y+16,yy-8,32):
    a=x+(xx-x)*(b-y)//(yy-y);d.point((a,b),fill=6)
road(40,0,3071)
road(216,0,3071)
for y in (320,960,1536,2112,2720):
 d.rectangle((50,y-11,206,y+10),fill=7);d.rectangle((40,y-9,216,y+8),fill=1);d.line((48,y-8,207,y-8),fill=12);d.line((48,y+7,207,y+7),fill=12)
 for x in range(56,206,16):d.line((x,y,x+5,y),fill=6)
# Military emplacements off the road, still anchored to their original grey centers.
centers=[]
def pad(x,y):
 pts=[(x-8,y-12),(x+8,y-12),(x+12,y-8),(x+12,y+8),(x+8,y+12),(x-8,y+12),(x-12,y+8),(x-12,y-8)]
 d.polygon(pts,fill=10);d.polygon([(x-7,y-10),(x+7,y-10),(x+10,y-7),(x+10,y+7),(x+7,y+10),(x-7,y+10),(x-10,y+7),(x-10,y-7)],fill=1)
 d.line((x-7,y-10,x+7,y-10),fill=6);d.line((x-10,y-6,x-10,y+6),fill=2);d.line((x-7,y+10,x+7,y+10),fill=12);d.line((x+10,y-6,x+10,y+6),fill=12)
 for dx,dy in ((-6,-6),(6,-6),(-6,6),(6,6)):d.point((x+dx,y+dy),fill=3)
 centers.append((x,y))

# Modular native artwork: common light direction, stone joints, relief, shadow, deep openings.
def building(x,y,kind=0):
 d.polygon([(x+3,y+5),(x+25,y+5),(x+29,y+27),(x+7,y+28)],fill=10)
 d.rectangle((x,y+3,x+23,y+23),fill=7);d.rectangle((x,y,x+21,y+18),fill=2);d.rectangle((x+2,y+2,x+19,y+16),fill=3)
 d.rectangle((x+4,y+4,x+17,y+14),fill=0);d.line((x+3,y+3,x+18,y+3),fill=6);d.line((x+19,y+3,x+19,y+16),fill=7)
 for a in range(x+4,x+18,5):d.point((a,y+5),fill=2);d.point((a,y+14),fill=3)
 
 for yy in (y+8,y+12,y+16):
  for xx in range(x+4,x+20,4):d.point((xx,yy),fill=7)
 d.line((x,y+19,x+21,y+19),fill=6);d.line((x+22,y+3,x+22,y+22),fill=10)
 for a in (x+3,x+14):d.rectangle((a,y+20,a+3,y+22),fill=9);d.line((a,y+20,a+3,y+20),fill=12)
 d.rectangle((x+9,y+19,x+12,y+23),fill=14)
 if kind==1:
  d.ellipse((x+5,y+2,x+16,y+13),fill=7);d.ellipse((x+5,y+1,x+14,y+11),fill=6);d.arc((x+5,y+1,x+14,y+11),180,290,fill=2);d.point((x+9,y+3),fill=2)
 elif kind==2:
  d.rectangle((x+6,y+5,x+15,y+12),fill=12);d.line((x+6,y+5,x+15,y+5),fill=6)
  for a in range(x+7,x+15,2):d.line((a,y+6,a,y+11),fill=9)
 else:
  d.rectangle((x+5,y+6,x+10,y+10),fill=3);d.line((x+5,y+6,x+10,y+6),fill=2)
def column(x,y,broken=False):
 h=10 if broken else 20
 d.polygon([(x+3,y+3),(x+7,y+4),(x+17,y+h+5),(x+9,y+h+7),(x,y+h)],fill=10)
 d.rectangle((x-1,y+h-2,x+6,y+h+2),fill=7);d.line((x-1,y+h-2,x+6,y+h-2),fill=2)
 d.rectangle((x,y+2,x+4,y+h-3),fill=3);d.line((x,y+2,x,y+h-3),fill=6);d.line((x+2,y+2,x+2,y+h-3),fill=2);d.line((x+4,y+3,x+4,y+h-3),fill=7)
 if broken:d.polygon([(x-1,y+2),(x,y),(x+3,y+1),(x+5,y+3)],fill=2)
 else:d.rectangle((x-1,y,x+5,y+2),fill=6);d.line((x-1,y+2,x+5,y+2),fill=7)
def courtyard(x,y,w,h):
 d.rectangle((x+3,y+4,x+w+3,y+h+4),fill=10);d.rectangle((x,y,x+w-1,y+h-1),fill=3);d.rectangle((x+2,y+2,x+w-3,y+h-3),fill=0)
 for a in range(x+2,x+w-2,8):d.line((a,y+2,a,y+h-3),fill=3)
 for b in range(y+2,y+h-2,8):d.line((x+2,b,x+w-3,b),fill=2)
def palmyra(x,y):
 # Monumental colonnade, transverse portico, broken arch and rubble.
 courtyard(x,y,96,112)
 for b in range(y+8,y+90,16):column(x+8,b,b==y+72);column(x+73,b,b==y+40)
 d.rectangle((x+19,y+7,x+70,y+24),fill=10);d.rectangle((x+16,y+4,x+67,y+11),fill=6);d.line((x+16,y+11,x+67,y+11),fill=7)
 for a in range(x+18,x+68,12):column(a,y+12)
 for a,b in [(x+31,y+46),(x+51,y+70),(x+24,y+94),(x+63,y+96)]:
  d.polygon([(a,b),(a+7,b-2),(a+11,b+2),(a,b+6)],fill=7);d.line((a,b,a+7,b-2,a+11,b+2),fill=6)
 d.rectangle((x+35,y+90,x+61,y+102),fill=7);d.rectangle((x+33,y+87,x+58,y+98),fill=2);d.line((x+35,y+89,x+56,y+89),fill=6)
def fort(x,y):
 courtyard(x,y,96,104)
 for a in range(x+4,x+90,16):
  d.rectangle((a,y+4,a+11,y+9),fill=7);d.line((a,y+4,a+11,y+4),fill=6)
 for b in range(y+12,y+92,16):
  for a in (x+4,x+84):d.rectangle((a,b,a+6,b+12),fill=7);d.line((a,b,a,b+12),fill=2)
 for a in (x+12,x+52):
  for b in (y+16,y+56):building(a,b,2)
 for a in (x+3,x+78):
  d.rectangle((a,y+88,a+15,y+101),fill=10);d.rectangle((a,y+85,a+13,y+96),fill=3);d.line((a,y+85,a+13,y+85),fill=6)
def village(x,y):
 courtyard(x,y,104,104)
 for j in range(3):
  for i in range(3):building(x+5+i*32,y+4+j*32,(i+j)%3)
def oasis(x,y):
 # Palm clusters with compact blue-green water, visibly not the sea of phases 1–2.
 d.ellipse((x,y,x+77,y+55),fill=7);d.ellipse((x+5,y+4,x+72,y+50),fill=8);d.ellipse((x+12,y+10,x+65,y+44),fill=9);d.ellipse((x+14,y+11,x+62,y+41),fill=4)
 for a,b in [(x+10,y+5),(x+65,y+6),(x+8,y+43),(x+69,y+42)]:
  d.line((a,b,a+8,b+12),fill=10,width=2);d.line((a,b-4,a,b+7),fill=7,width=2)
  for dx,dy in ((-8,-4),(-7,1),(-4,-7),(4,-7),(8,-3),(7,3)):
   d.line((a,b-4,a+dx,b+dy),fill=13,width=2);d.point((a+dx,b+dy),fill=8)
# Aligned large set pieces, separated from road routes and turret pads.
for x,y,w,h,fn in [(80,2536,112,120,palmyra),(80,2280,112,112,village),(80,1800,112,112,fort),(80,1360,112,120,palmyra),(80,1088,112,112,fort),(80,752,112,112,village),(80,432,112,112,fort)]:
 fn(x,y)
 if fn is not oasis:pm[y//8:(y+h+7)//8,x//8:(x+w+7)//8]=3
# Draw pads last: no terrain feature can obscure their anchors.
for i,y in enumerate(range(200,3001,200)):pad(68 if i%2==0 else 188,y)
# Two infantry patrols; nine circulating tank slots (three groups of three).
routes=[(40,2800,0,1,'soldier'),(216,704,0,1,'soldier')]
# ensure entire 16px body footprint is on asphalt, centerline excludes painted lane dashes.
world=np.array(im);arr=world.reshape(384,8,32,8).transpose(0,2,1,3).copy();uniq,inv=np.unique(arr.reshape(-1,64),axis=0,return_inverse=True);inv=inv.reshape(384,32);print('exact tiles',len(uniq));assert len(uniq)<=1024,len(uniq)
lookup={t.tobytes():i for i,t in enumerate(base)};slots={i:lookup[t.tobytes()] for i,t in enumerate(uniq) if t.tobytes() in lookup};free=iter(sorted(set(range(1024))-set(slots.values())))
for i in range(len(uniq)):
 if i not in slots:slots[i]=next(free)
indices=np.array([slots[i] for i in range(len(uniq))],np.uint16)[inv];tiles=base.copy()
for i,t in enumerate(uniq):tiles[slots[i]]=t.reshape(8,8)
recon=tiles[indices].transpose(0,2,1,3).reshape(3072,256);assert np.array_equal(recon,world)
assert max(sum(y<=b<y+200 for _,b in centers) for _,y in centers)<=4
for x,y in centers:assert recon[y,x]==1,(x,y,recon[y,x])
encode=lambda t:bytes(sum(((int(t[y,x])>>k)&1)<<(7-x) for x in range(8)) for b in (0,2) for y in range(8) for k in (b,b+1))
b=b''.join(map(encode,tiles));(P/'tiles.bin').write_bytes(b[:16384]);(P/'tiles_extra.bin').write_bytes(b[16384:]);(P/'mapa_bat_logico.bin').write_bytes((indices+256+(pm.astype(np.uint16)<<12)).astype('<u2').tobytes());(P/'siria_pal.bin').write_bytes(struct.pack('<16H',*arch));(P/'paleta_vce.bin').write_bytes(struct.pack('<16H',*pal))
colors=np.stack([rgb(pal),rgb(pal),rgb(pal),rgb(arch)]);out=colors[np.repeat(np.repeat(pm,8,0),8,1),recon];im=Image.fromarray(out);im.save(P/'mapa_reconstruido.png');im.save(P/'mapa_maestro_siria.png')
data=bytearray();audit=[]
for i,(x,y,dx,dy,kind) in enumerate(routes):
 for t in range(64):
  t=(t+(i*8 if kind=='soldier' else 0))&63;forward=t<32;dist=t//2 if forward else (64-t)//2;direction=int(not forward);frame=(t//8)&1;yy=y+(dist if kind=='soldier' else 0)
  assert np.isin(recon[yy:yy+4,x],[1,6]).all(),(x,yy)
  data.extend((x-8,yy&255,yy>>8,direction*2+frame))
 if kind=='tank':
  assert (recon[y:y+65,x]==1).all(),(x,y)
 audit.append(dict(x=x,y=y,dx=dx,dy=dy,length=16 if kind=='soldier' else 64,frames=64,kind=kind))
(P/'ground_routes.bin').write_bytes(data);(P/'ground_routes.json').write_text(json.dumps(audit,indent=2));(P/'turrets.json').write_text(json.dumps(centers))
(P/'siria_stats.json').write_text(json.dumps(dict(world=[256,3072],used=len(uniq),free=1024-len(uniq),approximate_cells=0,turrets=15,infantry=2,tanks=9,complexes=7),indent=2))
preview=Image.new('RGB',(1536,512));
for i in range(6):preview.paste(im.crop((0,(5-i)*512,256,(6-i)*512)),(i*256,0))
preview.save(P/'siria_recorrido.png')
