from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np, struct,json
from scipy.ndimage import distance_transform_edt, gaussian_filter
P=Path(__file__).parent; B=P/'mediterraneo_base'
raw=(B/'tiles.bin').read_bytes()+(B/'tiles_extra.bin').read_bytes()
base=np.array([[[sum(((raw[i+(k//2)*16+y*2+k%2]>>(7-x))&1)<<k for k in range(4)) for x in range(8)] for y in range(8)] for i in range(0,len(raw),32)],np.uint8)
col=lambda r,g,b:(g<<6)|(r<<3)|b
pal=[col(7,6,4),col(5,5,5),col(7,6,5),col(5,4,3),col(2,5,5),col(4,4,2),col(1,4,5),col(4,3,2),col(2,3,2),col(0,3,5),col(2,2,2),col(0,2,5),col(0,2,4),col(0,2,1),col(1,1,1),col(0,1,3)]
greek=pal.copy()
for i,c in {4:(7,7,7),6:(6,6,6),9:(1,4,7),11:(0,2,6),12:(3,4,5),15:(1,2,3)}.items():greek[i]=col(*c)
rgb=lambda p:np.array([((int(v)>>3&7)*255//7,(int(v)>>6&7)*255//7,(int(v)&7)*255//7) for v in p],np.uint8)
# Entirely new landforms; all islands close on every side.
polys=[[(5,2615),(30,2584),(77,2574),(107,2593),(125,2625),(151,2655),(142,2690),(136,2740),(111,2778),(77,2795),(42,2785),(21,2753),(9,2705)],[(156,2547),(183,2525),(224,2535),(245,2573),(233,2611),(208,2626),(174,2614),(150,2582)],[(86,2190),(117,2150),(162,2130),(209,2145),(237,2184),(246,2227),(226,2258),(243,2297),(230,2341),(195,2372),(147,2368),(124,2335),(83,2321),(64,2279),(74,2241)],[(12,2020),(41,1994),(70,2005),(85,2037),(73,2078),(45,2098),(18,2076)],[(13,1660),(34,1620),(80,1605),(120,1621),(151,1654),(159,1695),(161,1735),(165,1780),(154,1838),(112,1864),(65,1858),(26,1829),(12,1780),(21,1731)],[(185,1774),(211,1752),(241,1770),(249,1801),(228,1835),(196,1824)],[(93,1291),(124,1255),(179,1244),(219,1265),(240,1305),(228,1345),(246,1387),(234,1440),(200,1475),(156,1487),(120,1461),(90,1430),(72,1385),(82,1342)],[(13,1165),(36,1140),(72,1148),(87,1180),(72,1212),(38,1223),(17,1203)],[(3,750),(35,713),(92,697),(133,715),(162,753),(157,797),(176,834),(159,885),(135,927),(85,945),(42,931),(18,894),(8,842)],[(190,810),(213,785),(242,801),(246,837),(226,865),(197,853)],[(65,395),(96,365),(129,375),(154,410),(145,453),(117,474),(82,462),(57,431)],[(186,482),(211,462),(236,482),(242,509),(225,530),(195,523)],[(161,2884),(185,2864),(226,2874),(241,2911),(233,2946),(184,2953),(162,2929)],[(18,188),(37,160),(69,165),(85,195),(68,218),(40,223),(19,210)]]
mask=Image.new('1',(257,3073));d=ImageDraw.Draw(mask)
for poly in polys:d.polygon([(max(14,min(241,x)),y) for x,y in poly],fill=1)
m=np.asarray(mask,dtype=bool);dist=distance_transform_edt(m)-distance_transform_edt(~m)
D=dist[::8,::8];q=np.where(D<-10,-3,np.where(D<-3,-1,np.where(D<3,0,np.where(D<10,1,3))))
yy,xx=np.indices((8,8));u=(xx+.5)/8;v=(yy+.5)/8;noise=(xx*11+yy*7+xx*yy*3)%19
seaids=np.flatnonzero(np.isin(base,[9,11,12]).all(axis=(1,2)));assert len(seaids)
world=np.empty((3072,256),np.uint8);pm=np.zeros((384,32),np.uint8);field=np.empty_like(world,dtype=float)
rng=np.random.default_rng(2026)
terrain=gaussian_filter(rng.normal(size=(384,32)),2.0); terrain=(terrain-terrain.mean())/terrain.std()
# Original terrain patterns: retain native pixel detail, recolour with the Aegean palette.
landids=np.flatnonzero(np.isin(base,[0,2,3,5,7,8,10,13,14]).all(axis=(1,2)))
green=np.isin(base,[5,8,13]).sum(axis=(1,2));warm=np.isin(base,[0,2,3,7,10]).sum(axis=(1,2))
variety=np.array([len(np.unique(t)) for t in base]);
rockids=landids[(warm[landids]>=40)&(variety[landids]>=4)]
vegids=landids[(green[landids]>=40)&(variety[landids]>=4)]
mixids=landids[(green[landids]>=18)&(warm[landids]>=15)&(variety[landids]>=4)]
print('source textures',len(rockids),len(vegids),len(mixids))
# Cohesive material clusters; fixed small vocabulary rather than noise per tile.
rockids=rockids[::max(1,len(rockids)//16)][:16];vegids=vegids[::max(1,len(vegids)//16)][:16];mixids=mixids[::max(1,len(mixids)//12)][:12]
assert len(rockids) and len(vegids) and len(mixids)
# Pixel-scale broken diagonal strata, fine glints and dark crevices.
# 8-pixel periodic diagonal fracture, not checkerboard grain.
strata=(xx+np.array([0,1,1,3,4,4,6,7])[yy]+(xx//4)*(yy//4))%8
fleck=(xx*13+yy*7+xx*yy*3)%23
oldbat=np.frombuffer((B/'mapa_bat_logico.bin').read_bytes(),dtype='<u2').reshape(384,32)-256
patches=[[],[],[]]
for py in range(383):
 for px in range(31):
  ids=oldbat[py:py+2,px:px+2];t=base[ids]
  if not np.isin(t,[0,2,3,5,7,8,10,13,14]).all():continue
  g=np.isin(t,[5,8,13]).sum();w=np.isin(t,[0,2,3,7,10]).sum()
  k=0 if g<45 else 1 if g<130 else 2
  if len(np.unique(t))>=5:patches[k].append(ids.copy())
print('coherent ground patches',list(map(len,patches)))
patches=[np.asarray(z[::max(1,len(z)//12)][:12]) for z in patches]
assert all(len(z) for z in patches)
# Select once for each 16x16 block to preserve actual source pixel relationships.
patchmap=np.empty((192,16,2,2),np.uint16)
for py in range(192):
 for px in range(16):
  ridge=terrain[py*2:py*2+2,px*2:px*2+2].mean();pool=patches[0 if ridge<-.55 else 1 if ridge<.15 else 2];patchmap[py,px]=pool[int(rng.integers(len(pool)))]
for ty in range(384):
 for tx in range(32):
  a,b=q[ty,tx:tx+2];c,e=q[ty+1,tx:tx+2];f=(1-v)*((1-u)*a+u*b)+v*((1-u)*c+u*e);field[ty*8:ty*8+8,tx*8:tx*8+8]=f
  if a==b==c==e==-3:t=base[seaids[int(rng.integers(len(seaids)))]]
  elif a==b==c==e==3:
   t=base[patchmap[ty//2,tx//2,ty%2,tx%2]]
  else:
   # Same corner field on neighbouring cells: no seams. Directional relief and fractured cliffs.
   gx=(b-a+e-c)/2;gy=(c-a+e-b)/2;shade=(gx+gy)<0
   # Fractures follow the local shoreline; opposite faces catch different light.
   ribs=strata if gx*gy>=0 else strata[:,::-1]
   rr=f+((ribs-3.5)*.08)
   rock=np.where(ribs<2,10,np.where(ribs<4,7,np.where(ribs<6,3,2))) if shade else np.where(ribs<1,10,np.where(ribs<3,7,np.where(ribs<5,3,np.where(ribs<7,2,0))))
   inland=np.where(fleck<2,8,np.where(fleck<5,7,np.where(fleck<11,3,2)))
   t=np.where(rr<-2.25,np.where(fleck<3,9,12),np.where(rr<-1.55,np.where(fleck<2,6,9),np.where(rr<-.65,np.where(fleck<2,4,6),np.where(rr<-.05,np.where(fleck<2,2,4),np.where(rr<.38,np.where(fleck<2,3,0),np.where(rr<1.65,rock,inland)))))).astype(np.uint8)
  world[ty*8:ty*8+8,tx*8:tx*8+8]=t
land=field>1.6
im=Image.fromarray(world,'P');d=ImageDraw.Draw(im);centers=[]
def road(points):
 d.line(points,fill=10,width=14,joint='curve');d.line(points,fill=0,width=12,joint='curve');d.line(points,fill=7,width=10,joint='curve');d.line(points,fill=1,width=8,joint='curve')
def pad(x,y):
 assert land[y-11:y+12,x-11:x+12].all(),('pad coast',x,y)
 d.polygon([(x-7,y-11),(x+7,y-11),(x+11,y-7),(x+11,y+7),(x+7,y+11),(x-7,y+11),(x-11,y+7),(x-11,y-7)],fill=7)
 d.polygon([(x-6,y-9),(x+6,y-9),(x+9,y-6),(x+9,y+6),(x+6,y+9),(x-6,y+9),(x-9,y+6),(x-9,y-6)],fill=1);d.line((x-6,y-8,x+6,y-8),fill=2);d.line((x-6,y+8,x+6,y+8),fill=10);d.line((x-9,y-5,x-9,y+5),fill=2);d.line((x+9,y-5,x+9,y+5),fill=10);d.point((x-6,y-6),fill=3);d.point((x+6,y+6),fill=3);centers.append((x,y))
for pts in [[(48,2620),(42,2638),(42,2687),(54,2700),(54,2750)],[(207,2192),(207,2247),(190,2264),(190,2335)],[(42,1654),(42,1731),(52,1741),(52,1818)],[(205,1290),(205,1350),(193,1362),(193,1436)],[(48,754),(42,769),(42,817),(52,831),(52,894)]]:road(pts)
for p in [(48,2620),(54,2750),(198,2570),(207,2192),(190,2335),(44,2046),(42,1654),(52,1818),(218,1798),(205,1290),(193,1436),(45,1180),(48,754),(52,894),(218,825)]:pad(*p)
routes=[(42,2645,0,1),(54,2710,0,1),(207,2211,0,1),(190,2290,0,1),(42,1680,0,1),(52,1760,0,1),(205,1310,0,1),(42,776,0,1)]
def region(x,y,w,h,fn):
 assert land[y:y+h,x:x+w].all(),('art coast',x,y,w,h)
 fn(x,y,w,h)
 for ty in range(y//8,(y+h+7)//8):
  for tx in range(x//8,(x+w+7)//8):
   assert land[ty*8:ty*8+8,tx*8:tx*8+8].all(),('pal coast',tx,ty)
   pm[ty,tx]=3
def column(x,y,h=15,broken=False):
 d.polygon([(x+3,y+3),(x+7,y+3),(x+15,y+h+7),(x+9,y+h+8),(x+1,y+h)],fill=10)
 d.rectangle((x-1,y+h-3,x+6,y+h+1),fill=12);d.line((x-1,y+h-3,x+5,y+h-3),fill=4)
 d.rectangle((x,y+2,x+4,y+h-4),fill=6);d.line((x,y+2,x,y+h-4),fill=4);d.line((x+2,y+2,x+2,y+h-4),fill=4);d.line((x+4,y+2,x+4,y+h-4),fill=12);d.line((x+1,y+4,x+1,y+h-5),fill=2);d.line((x+3,y+4,x+3,y+h-5),fill=3)
 if broken:d.polygon([(x-1,y+2),(x,y),(x+2,y+2),(x+4,y),(x+5,y+3)],fill=4)
 else:d.rectangle((x-1,y,x+5,y+2),fill=4);d.line((x-1,y+2,x+5,y+2),fill=12)
def ruins(x,y,w,h):
 d.rectangle((x+3,y+5,x+w-5,y+h-5),fill=7);d.rectangle((x+1,y+2,x+w-8,y+h-8),fill=6);d.rectangle((x+4,y+5,x+w-11,y+h-11),fill=3)
 for j in range(y+8,y+h-12,8):d.line((x+6,j,x+w-13,j),fill=2)
 for i in range(x+6,x+w-13,12):d.line((i,y+6,i,y+h-13),fill=7)
 for j in range(y+9,y+h-22,18):
  column(x+8,j,14);column(x+w-24,j,14,broken=(j//18)%3==0)
 # Fallen masonry scattered across the ruined floor.
 for a,b in [(x+25,y+22),(x+w-33,y+36),(x+31,y+h-32)]:
  d.polygon([(a,b),(a+5,b-2),(a+9,b+1),(a+6,b+4)],fill=10);d.line((a,b,a+5,b-2,a+9,b+1),fill=4)
 d.rectangle((x+22,y+h//2-5,x+w-29,y+h//2+7),fill=10);d.rectangle((x+20,y+h//2-8,x+w-32,y+h//2+4),fill=4);d.line((x+20,y+h//2+4,x+w-32,y+h//2+4),fill=12)
 for i,j in [(x+22,y+12),(x+w-34,y+h-24)]:d.polygon([(i,j),(i+8,j+3),(i+6,j+7),(i-2,j+4)],fill=6);d.line((i,j,i+8,j+3),fill=4)
def temple(x,y,w,h):
 d.polygon([(x+8,y+12),(x+w-9,y+12),(x+w-1,y+h-8),(x+17,y+h-2)],fill=10)
 d.rectangle((x+3,y+4,x+w-12,y+h-10),fill=12);d.rectangle((x+4,y+3,x+w-14,y+h-12),fill=4);d.rectangle((x+7,y+7,x+w-17,y+h-15),fill=6)
 # Engraved joints on the marble stylobate, with side-face shadows.
 for j in range(y+12,y+h-18,8):
  d.line((x+4,j,x+7,j),fill=7);d.line((x+w-17,j,x+w-14,j),fill=12)
 l=x+10;r=x+w-20;mid=(l+r)//2;front=y+h-33
 d.rectangle((l,front-3,r,front+12),fill=15)
 d.polygon([(l,y+11),(mid,y+6),(r,y+11),(r,front),(mid,front-8),(l,front)],fill=3)
 d.polygon([(l,y+11),(mid,y+6),(mid,front-8),(l,front)],fill=2)
 for j in range(y+14,front-4,4):
  d.line((l+2,j,mid-1,j-4),fill=3);d.line((mid+1,j-4,r-2,j),fill=7)
  for i in range(l+4,mid-1,5):d.point((i,j-((i-l)*4)//max(1,mid-l)),fill=6)
  for i in range(mid+3,r-1,5):d.point((i,j-4+((i-mid)*4)//max(1,r-mid)),fill=3)
 d.line((mid,y+7,mid,front-9),fill=4)
 d.line((mid+1,y+8,mid+1,front-9),fill=7)
 for i in range(l+2,r-2,9):column(i,front+3,17)
 d.polygon([(l-2,front+3),(mid,front-9),(r+2,front+3)],fill=4);d.polygon([(l+4,front+1),(mid,front-5),(r-4,front+1)],fill=12);d.line((l-2,front+4,r+2,front+4),fill=6,width=2)
 for j in range(y+h-13,y+h-5,3):
  d.line((x+5,j,x+w-12,j),fill=4);d.line((x+5,j+1,x+w-12,j+1),fill=7)
  for i in range(x+8,x+w-13,8):d.point((i,j+2),fill=12)
def village(x,y,w,h):
 for row in range((h-8)//18):
  for co in range((w-6)//17):
   a=x+3+co*17+(row%2)*2;b=y+3+row*18
   d.rectangle((a+2,b+4,a+14,b+15),fill=10);d.rectangle((a,b+4,a+11,b+12),fill=4);d.rectangle((a+9,b+5,a+11,b+12),fill=6);d.rectangle((a+1,b+1,a+10,b+6),fill=9);d.line((a+1,b+1,a+10,b+1),fill=4);d.line((a+1,b+6,a+10,b+6),fill=11);d.rectangle((a+4,b+9,a+6,b+12),fill=15);d.point((a+2,b+8),fill=11);d.point((a+8,b+8),fill=11);d.line((a+2,b+3,a+9,b+3),fill=6);d.line((a,b+13,a+11,b+13),fill=12);d.point((a+11,b+11),fill=3)
 a=x+w//2-7;b=y+h-20;d.rectangle((a+3,b+6,a+15,b+16),fill=10);d.rectangle((a,b+5,a+12,b+14),fill=4);d.ellipse((a-1,b,a+13,b+9),fill=11);d.ellipse((a,b,a+10,b+7),fill=9);d.arc((a,b,a+10,b+7),180,290,fill=4);d.rectangle((a+5,b+10,a+7,b+14),fill=15);d.line((a+6,b-3,a+6,b),fill=4)
def relic(x,y,w,h):
 d.rectangle((x+1,y+2,x+w-5,y+h-5),fill=7);d.rectangle((x+2,y+2,x+w-8,y+h-8),fill=6);d.rectangle((x+4,y+4,x+w-10,y+h-10),fill=3)
 column(x+6,y+5,14);column(x+19,y+8,11,True);d.polygon([(x+7,y+h-12),(x+18,y+h-8),(x+16,y+h-4),(x+5,y+h-8)],fill=4)
def theatre(x,y,w,h):
 d.ellipse((x+5,y+6,x+w-3,y+h-5),fill=10)
 for i in range(0,15,4):
  d.pieslice((x+i+1,y+i+2,x+w-i-6,y+h-i-8),180,360,fill=6);d.arc((x+i+1,y+i+2,x+w-i-6,y+h-i-8),180,360,fill=4,width=2)
 d.ellipse((x+w//2-12,y+h//2-8,x+w//2+10,y+h//2+7),fill=3,outline=2);d.rectangle((x+12,y+h//2+9,x+w-16,y+h//2+17),fill=6);d.line((x+12,y+h//2+9,x+w-16,y+h//2+9),fill=4)
 for i in range(x+14,x+w-20,9):column(i,y+h//2+10,9)
for args,fn in [((64,2640,48,64),village),((104,2184,72,88),temple),((64,1664,72,112),ruins),((112,1304,64,96),theatre),((64,768,80,112),temple),((88,400,40,40),relic),((176,2896,48,32),relic)]:region(*args,fn)
world=np.array(im);centers.sort(key=lambda t:t[1]);routes.sort(key=lambda t:t[1]);assert len(centers)==15 and len(routes)==8
arr=world.reshape(384,8,32,8).transpose(0,2,1,3).copy();uniq,inv,counts=np.unique(arr.reshape(-1,64),axis=0,return_inverse=True,return_counts=True);inv=inv.reshape(384,32)
print('exact patterns',len(uniq));assert len(uniq)<=1024,len(uniq)
base_lookup={t.tobytes():i for i,t in enumerate(base)};slots={i:base_lookup[t.tobytes()] for i,t in enumerate(uniq) if t.tobytes() in base_lookup};free=iter(sorted(set(range(1024))-set(slots.values())))
for i in range(len(uniq)):
 if i not in slots:slots[i]=next(free)
indices=np.array([slots[i] for i in range(len(uniq))],np.uint16)[inv];tiles=base.copy()
for i,t in enumerate(uniq):tiles[slots[i]]=t.reshape(8,8)
recon=tiles[indices].transpose(0,2,1,3).reshape(3072,256);assert np.array_equal(recon,world)
assert max(sum(y<=b<y+200 for _,b in centers) for _,y in centers)<=4
for x,y in centers:assert recon[y,x]==1,(x,y,recon[y,x])
for x,y,dx,dy in routes:
 for j in range(17):assert recon[y+dy*j,x+dx*j]==recon[y+dy*j+3,x+dx*j]==1,(x,y,j)
encode=lambda t:bytes(sum(((int(t[y,x])>>k)&1)<<(7-x) for x in range(8)) for b in (0,2) for y in range(8) for k in (b,b+1))
b=b''.join(map(encode,tiles));(P/'tiles.bin').write_bytes(b[:16384]);(P/'tiles_extra.bin').write_bytes(b[16384:]);(P/'mapa_bat_logico.bin').write_bytes((indices+256+(pm.astype(np.uint16)<<12)).astype('<u2').tobytes());(P/'grecia_pal.bin').write_bytes(struct.pack('<16H',*greek));(P/'paleta_vce.bin').write_bytes(struct.pack('<16H',*pal))
colors=np.stack([rgb(pal),rgb(pal),rgb(pal),rgb(greek)]);pp=np.repeat(np.repeat(pm,8,0),8,1);out=colors[pp,recon];im=Image.fromarray(out);im.save(P/'mapa_reconstruido.png');im.save(P/'mapa_maestro_grecia.png')
data=bytearray();audit=[]
for i,(x,y,dx,dy) in enumerate(routes):
 for t in range(64):
  t=(t+i*8)&63;forward=t<32;distance=t//2 if forward else (64-t)//2;direction=(0 if dy else 2)+(not forward);frame=(t//8)&1;xx=x+dx*distance-8;yy=y+dy*distance;data.extend((xx,yy&255,yy>>8,direction*2+frame))
 audit.append(dict(x=x,y=y,dx=dx,dy=dy,length=16,frames=64))
(P/'ground_routes.bin').write_bytes(data);(P/'ground_routes.json').write_text(json.dumps(audit,indent=2));(P/'turrets.json').write_text(json.dumps(centers))
used=set(indices.ravel());reused=len({i for i in used if np.array_equal(tiles[i],base[i])});cells=int(np.isin(indices,[i for i in used if np.array_equal(tiles[i],base[i])]).sum());stats=dict(world=[256,3072],used=len(used),reused_patterns=reused,new_patterns=len(used)-reused,reused_cells=cells,total_cells=12288,source_exact_patterns=len(uniq),approximate_natural_cells=0,turrets=15,patrols=8,architecture_complexes=7)
(P/'grecia_stats.json').write_text(json.dumps(stats,indent=2));print(stats)
preview=Image.new('RGB',(6*256,512));
for i in range(6):preview.paste(im.crop((0,(5-i)*512,256,(6-i)*512)),(i*256,0))
preview.save(P/'grecia_recorrido.png')
