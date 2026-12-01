"""Build Greece, native 8x8 4bpp tilemap from RC6 terrain + authored architecture.
World runs bottom to top. The immutable source is mediterraneo_base/.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np, struct,json
from scipy.ndimage import distance_transform_edt
from collections import Counter
P=Path(__file__).parent; B=P/'mediterraneo_base'
raw=(B/'tiles.bin').read_bytes()+(B/'tiles_extra.bin').read_bytes()
base=np.array([[[sum(((raw[i+(k//2)*16+y*2+k%2]>>(7-x))&1)<<k for k in range(4)) for x in range(8)] for y in range(8)] for i in range(0,len(raw),32)],np.uint8)
oldbat=np.frombuffer((B/'mapa_bat_logico.bin').read_bytes(),dtype='<u2').reshape(384,32)-256
old=base[oldbat].transpose(0,2,1,3).reshape(3072,256)
pal=np.frombuffer((B/'paleta_vce.bin').read_bytes(),dtype='<u2'); rgb=lambda p:np.array([((int(v)>>3&7)*255//7,(int(v)>>6&7)*255//7,(int(v)&7)*255//7) for v in p],np.uint8)
# Exact sea tiles from the existing stage. Repeat in world coordinates, not separate panels.
sea=old[0:240]; world=np.tile(sea,(13,1))[:3072].copy(); pm=np.zeros((384,32),np.uint8)
Y,X=np.indices(world.shape)
# Select native fully inland texture patterns: no water, gray road or architecture.
nonland=[1,4,6,9,11,12,15]
valid=np.flatnonzero(~np.isin(base,nonland).any(axis=(1,2)))
green=np.isin(base,[5,8,13]).sum(axis=(1,2));warm=np.isin(base,[0,2,3,7,10]).sum(axis=(1,2))
veg=valid[(green[valid]>=48)&(green[valid]<64)];stone=valid[(warm[valid]>=40)&(warm[valid]<64)]
assert len(veg)>8 and len(stone)>8,(len(veg),len(stone))
# Whole 8x8 patterns sourced directly from Mediterranean. Spatial clusters, not stripes.
coarse=((X//24*11+Y//24*7+(X//24)*(Y//24)*5)%11)<4
variant=(X//8*73+Y//8*97+(X//8)*(Y//8)*13)%23
texture=np.where(coarse,base[veg[variant%len(veg)],Y%8,X%8],base[stone[variant%len(stone)],Y%8,X%8])
# Keep a complete east coast module, including native roads and emplacement graphics.
world[872:1440]=old[872:1440]
centers=[(233,932),(233,1093),(233,1303)]
routes=[(247,1130,0,1)]
# Distinct islands: hand-plotted contours, no slicing of unrelated pictures.
# Coordinates are global in world space. Texture is phase-locked to 8-pixel grid.
# The coastline gets turquoise shallows, pale sand and angular exposed rock.
def island(points):
 mask=Image.new('1',(256,3072));ImageDraw.Draw(mask).polygon(points,fill=1);m=np.asarray(mask,dtype=bool); din=distance_transform_edt(m); dout=distance_transform_edt(~m)
 shore=(dout>0)&(dout<=5);world[shore]=np.where(dout[shore]<=2,4,6)
 # restrained surface textures reuse real source terrain patterns where possible
 sand=m&(din<=4); rock=m&(din>4)&(din<=10);land=m&(din>10)
 h=(X%8*13+Y%8*7+(X%8)*(Y%8)*3)%17
 world[sand]=np.where(h[sand]<3,2,0)
 world[rock]=np.where(h[rock]<4,7,np.where(h[rock]<9,3,np.where(h[rock]<13,2,0)))
 # Break the land into native vegetation patches and warm rocky ground.
 g=((X//16*7+Y//16*11+X//16*Y//16)%9)<3
 world[land]=texture[land]
 # Sloping rock faces follow the shore, with the south/east edge in shadow.
 gy,gx=np.gradient(din);shaded=(gx<-.15)|(gy<-.2)
 world[rock & shaded]=np.where(h[rock & shaded]<4,10,np.where(h[rock & shaded]<10,7,3))
 world[rock & ~shaded]=np.where(h[rock & ~shaded]<4,7,np.where(h[rock & ~shaded]<10,2,0))
 return m
# New shore contours: islands begin/end within open sea gaps.
for pts in [
 [(43,269),(73,253),(116,259),(143,282),(150,313),(137,345),(153,375),(146,414),(119,447),(90,467),(56,453),(31,427),(20,392),(30,353),(19,323),(28,293)],
 [(191,520),(224,510),(244,535),(253,570),(244,615),(253,657),(238,697),(207,719),(173,702),(161,668),(172,627),(155,592),(165,550)],
 [(15,1530),(55,1517),(92,1533),(108,1563),(96,1600),(112,1631),(105,1676),(81,1703),(45,1706),(18,1684),(0,1649),(0,1570)],
 [(170,1730),(208,1714),(241,1742),(255,1785),(245,1834),(255,1872),(233,1907),(195,1925),(165,1906),(146,1878),(155,1836),(143,1794)],
 [(86,1950),(112,1939),(141,1951),(151,1980),(134,2013),(102,2026),(79,2005),(73,1976)],
 [(20,2171),(47,2152),(85,2157),(116,2180),(133,2223),(118,2263),(128,2304),(111,2348),(76,2378),(37,2365),(10,2331),(0,2282),(0,2204)],
 [(191,2396),(223,2378),(249,2400),(255,2436),(246,2470),(255,2510),(246,2548),(216,2580),(179,2571),(155,2543),(149,2506),(163,2468),(151,2431),(168,2407)],
 [(70,2500),(91,2486),(112,2494),(121,2520),(103,2547),(76,2542),(62,2523)],
 [(25,2600),(53,2588),(79,2600),(85,2630),(65,2650),(35,2644),(19,2624)],
 [(179,327),(194,318),(212,332),(207,354),(188,365),(175,349)],
 [(54,565),(70,553),(88,565),(93,585),(78,598),(57,589)],
 [(122,1761),(133,1747),(144,1762),(137,1780),(121,1783)],
 ]: island(pts)
# Reuse native road colors and native octagonal emplacements. All roads authored on solid ground.
def road(points):
 global world
 im=Image.fromarray(world,'P');d=ImageDraw.Draw(im);d.line(points,fill=7,width=15,joint='curve');d.line(points,fill=14,width=12,joint='curve');d.line(points,fill=1,width=9,joint='curve');world=np.array(im)
def pad(x,y):
 global world
 # Native approved platform, extracted from RC6 as a complete object, no fixed cannon.
 # Copy the octagon only; preserve the new ground outside it.
 sx,sy=22,299;src=old[sy-12:sy+13,sx-12:sx+13];im=Image.new('1',(25,25));ImageDraw.Draw(im).polygon([(7,0),(17,0),(24,7),(24,17),(17,24),(7,24),(0,17),(0,7)],fill=1);m=np.asarray(im,dtype=bool);dst=world[y-12:y+13,x-12:x+13];dst[m]=src[m];centers.append((x,y))
# Place roads and pads well within each island. y spacing limits active SAT slots.
for points in [[(52,300),(52,339),(65,362),(65,418)],[(201,551),(201,585),(211,609),(211,678)],[(40,1551),(40,1602),(55,1625),(55,1682)],[(202,1757),(202,1800),(189,1827),(189,1891)],[(38,2184),(38,2230),(53,2257),(53,2339)],[(205,2412),(205,2452),(193,2479),(193,2546)]]:road(points)
for p in [(52,300),(65,418),(201,551),(211,678),(40,1551),(55,1682),(202,1757),(189,1891),(38,2184),(53,2339),(205,2412),(193,2546)]:pad(*p)
# 8 patrol routes, the feet and centers remain on the 9-pixel road core.
routes.extend([(52,316,0,1),(65,385,0,1),(201,565,0,1),(211,631,0,1),(40,1571,0,1),(202,1774,0,1),(53,2305,0,1)])
centers.sort(key=lambda t:t[1]);routes.sort(key=lambda t:t[1]);assert len(centers)==15 and len(routes)==8
# New native architecture palette 3: road/stone, white walls, deep blue roof, shadow.
col=lambda r,g,b:(g<<6)|(r<<3)|b
greek=[int(pal[0]),col(5,5,5),col(7,7,7),col(6,6,6),col(1,4,7),col(4,4,2),col(0,2,5),col(0,1,3),col(2,3,2),col(0,3,4),col(3,3,3),col(0,2,6),col(0,2,4),col(0,2,1),col(1,1,1),col(0,1,2)]
# Architecture is tile-aligned on a stone courtyard. Draw at native pixel resolution.
def plaza(x,y,w,h,kind):
 assert x%8==y%8==w%8==h%8==0
 im=Image.new('P',(w,h),1);d=ImageDraw.Draw(im)
 # paving and cast shadows, restrained pattern
 for j in range(0,h,8):
  d.line((0,j,w-1,j),fill=10)
  for i in range((j//8%2)*4,w,8):d.line((i,j,i,min(j+7,h-1)),fill=10)
 def house(a,b,ww=13,hh=12):
  d.rectangle((a+2,b+3,a+ww+2,b+hh+2),fill=10)
  d.rectangle((a,b+3,a+ww-1,b+hh),fill=3);d.rectangle((a,b+3,a+ww-1,b+hh-3),fill=2)
  d.polygon([(a-1,b+4),(a+ww//2,b),(a+ww,b+4),(a+ww,b+6),(a-1,b+6)],fill=6)
  d.polygon([(a-1,b+4),(a+ww//2,b),(a+ww,b+4),(a+ww//2,b+3)],fill=4)
  d.line((a+1,b+7,a+ww-2,b+7),fill=3);d.rectangle((a+ww//2-1,b+hh-3,a+ww//2+1,b+hh),fill=7)
  d.point((a+2,b+9),fill=6);d.point((a+ww-3,b+9),fill=6)
 if kind=='village':
  for a,b in [(3,3),(20,3),(3,21),(20,21),(3,39),(20,39)]:
   if a+16<w and b+15<h:house(a,b)
  # small blue-domed chapel in southern square
  if h>=56:
   a=w//2-5;b=h-16;d.rectangle((a,b+5,a+10,b+12),fill=2);d.ellipse((a-1,b,a+11,b+8),fill=4);d.arc((a-1,b,a+11,b+8),180,300,fill=3);d.rectangle((a+4,b+8,a+6,b+12),fill=7);d.line((a+5,b-3,a+5,b+1),fill=2)
 elif kind=='temple':
  # Long peripteral temple, roof ridge, marble columns, tiered stylobate.
  a,b=6,7;z=w-7;t=h-8
  d.rectangle((a+3,b+4,z+3,t+4),fill=10);d.rectangle((a,b,z,t),fill=3);d.rectangle((a+2,b+2,z-2,t-2),outline=2,width=2)
  d.rectangle((a+6,b+7,z-6,t-7),fill=10)
  for yy in range(b+8,t-6,7):
   for xx in (a+5,z-7):d.rectangle((xx,yy,xx+2,yy+3),fill=2);d.point((xx+2,yy+3),fill=1)
  d.rectangle((a+10,b+9,z-10,t-10),fill=3);d.polygon([(a+10,b+9),((a+z)//2,b+6),(z-10,b+9),(z-10,t-10),((a+z)//2,t-7),(a+10,t-10)],fill=2)
  d.line(((a+z)//2,b+7,(a+z)//2,t-8),fill=1);d.line((a+12,b+10,a+12,t-11),fill=3)
  for xx in range(a+7,z-5,6):d.rectangle((xx,b+3,xx+2,b+5),fill=2);d.rectangle((xx,t-5,xx+2,t-3),fill=2)
 elif kind=='ruins':
  for a,b in [(5,6),(15,6),(25,6),(5,18),(25,18),(5,30),(15,30),(25,30)]:
   if a+4<w and b+6<h:d.rectangle((a+1,b+2,a+5,b+6),fill=10);d.rectangle((a,b,a+3,b+4),fill=2);d.point((a+3,b+4),fill=3)
  d.rectangle((12,13,22,25),outline=3,width=2);d.line((13,20,20,16),fill=10,width=2)
 else: raise ValueError(kind)
 world[y:y+h,x:x+w]=np.asarray(im);pm[y//8:(y+h)//8,x//8:(x+w)//8]=3
# Towns and sacred zone fit within land, away from roads and turret pads.
plaza(80,304,48,80,'temple');plaza(176,584,24,40,'ruins')
plaza(16,1624,24,40,'village');plaza(216,1800,24,56,'village')
plaza(64,2200,40,64,'village');plaza(160,2496,24,40,'village')
# Small ferry landing, east side of the starting village island. Connected to coast,
# no decorative boat split across module boundaries. Palette 0 native harbor colors.
im=Image.fromarray(world,'P');d=ImageDraw.Draw(im)
d.rectangle((113,2256,150,2266),fill=15);d.rectangle((110,2252,149,2262),fill=1);d.line((110,2252,149,2252),fill=0);d.line((110,2262,149,2262),fill=3)
for xx in (125,135,145):d.rectangle((xx,2263,xx+2,2267),fill=7)
# Moored white ferry with shadow and small bridge.
d.polygon([(139,2271),(154,2271),(158,2275),(158,2281),(139,2281),(136,2276)],fill=15);d.polygon([(139,2269),(153,2269),(156,2273),(156,2278),(139,2278),(136,2273)],fill=1);d.rectangle((141,2270,150,2275),fill=0);d.line((142,2271,149,2271),fill=9);d.point((152,2274),fill=2)
world=np.array(im)
# Additional small courtyard on the north of the reused right coast: no alteration to native patrols.
# Quantize exact patterns; preserve authored architecture and road/pad pixels. If needed, match
# only natural coastline texture to similar shapes (never structures or walkable surfaces).
arr=world.reshape(384,8,32,8).transpose(0,2,1,3).copy(); flat=arr.reshape(-1,64)
uniq,inv,counts=np.unique(flat,axis=0,return_inverse=True,return_counts=True); inv=inv.reshape(384,32)
base_lookup={t.tobytes():i for i,t in enumerate(base)}; original={i for i,t in enumerate(uniq) if t.tobytes() in base_lookup}
protected=set(original)|set(np.unique(inv[pm==3]))
# Keep all new roads/stone and platform patterns exactly, as well as native shore module.
protected|=set(np.unique(inv[np.any(arr==1,axis=(2,3))]))
print('exact',len(uniq),'reused',len(original),'protected',len(protected))
assert len(protected)<=1024
selected=set(protected)
for i in sorted(range(len(uniq)),key=lambda i:(counts[i],-i),reverse=True):
 if len(selected)>=1024:break
 selected.add(i)
# Prefer identical native pattern IDs in the working bank wherever possible.
# For other patterns reuse free slots; no duplicate pattern in the packed set.
slots={i:base_lookup[uniq[i].tobytes()] for i in selected if i in original};free=iter(sorted(set(range(1024))-set(slots.values())))
for i in sorted(selected):
 if i not in slots:slots[i]=next(free)
ids=np.array(sorted(selected));candidates=uniq[ids];lut=((rgb(pal).astype(int)[:,None,:]-rgb(pal).astype(int)[None,:,:])**2).sum(2)
for i,t in enumerate(uniq):
 if i in slots:continue
 # Protect sea silhouette and preserve shallow-water edge class as closely as possible.
 seaidx=[4,6,9,11,12]; mismatch=(np.isin(candidates,seaidx)!=np.isin(t,seaidx)).sum(1)
 cost=lut[candidates,t].sum(1)+mismatch*100000
 slots[i]=slots[int(ids[cost.argmin()])]
indices=np.array([slots[i] for i in range(len(uniq))],np.uint16)[inv];tiles=base.copy()
for i in selected:tiles[slots[i]]=uniq[i].reshape(8,8)
# Assert every reused pattern remains bit-exact and every architectural tile is exact.
assert np.array_equal(tiles[indices[pm==3]],arr[pm==3]); assert np.array_equal(tiles[indices[109:180]],arr[109:180])
for x,y in centers:assert max(sum(y<=b<y+200 for _,b in centers) for _,y in centers)<=4
recon=tiles[indices].transpose(0,2,1,3).reshape(3072,256)
for x,y in centers:assert recon[y,x]==1,(x,y,recon[y,x])
for x,y,dx,dy in routes:
 for j in range(17):assert recon[y+dy*j,x+dx*j]==recon[y+dy*j+3,x+dx*j]==1,(x,y,j)
# all seams are ocean at both ends, because modules end in full open water.
for y in (240,808,872,1440,1504,2072,2136,2704):assert np.all(np.isin(recon[y-8:y+8],[9,11,12])),y
encode=lambda t:bytes(sum(((int(t[y,x])>>k)&1)<<(7-x) for x in range(8)) for b in (0,2) for y in range(8) for k in (b,b+1))
b=b''.join(map(encode,tiles));(P/'tiles.bin').write_bytes(b[:16384]);(P/'tiles_extra.bin').write_bytes(b[16384:]);(P/'mapa_bat_logico.bin').write_bytes((indices+256+(pm.astype(np.uint16)<<12)).astype('<u2').tobytes());(P/'grecia_pal.bin').write_bytes(struct.pack('<16H',*greek))
# Reconstruct directly from packed indices, using the actual per-cell palette.
colors=np.stack([rgb(pal),rgb(pal),rgb(pal),rgb(greek)]);pp=np.repeat(np.repeat(pm,8,0),8,1);out=colors[pp,recon];im=Image.fromarray(out);im.save(P/'mapa_reconstruido.png');im.save(P/'mapa_maestro_grecia.png')
# Native route encoding, same logic as RC6.
data=bytearray();audit=[]
for i,(x,y,dx,dy) in enumerate(routes):
 for t in range(64):
  t=(t+i*8)&63;forward=t<32;distance=t//2 if forward else (64-t)//2;direction=(0 if dy else 2)+(not forward);frame=(t//8)&1;xx=x+dx*distance-8;yy=y+dy*distance;data.extend((xx,yy&255,yy>>8,direction*2+frame))
 audit.append(dict(x=x,y=y,dx=dx,dy=dy,length=16,frames=64))
(P/'ground_routes.bin').write_bytes(data);(P/'ground_routes.json').write_text(json.dumps(audit,indent=2));(P/'turrets.json').write_text(json.dumps(centers))
used=set(indices.ravel());reused=len({i for i in used if np.array_equal(tiles[i],base[i])});cells=int(np.isin(indices,[i for i in used if np.array_equal(tiles[i],base[i])]).sum());stats=dict(world=[256,3072],used=len(used),reused_patterns=reused,new_patterns=len(used)-reused,reused_cells=cells,total_cells=12288,source_exact_patterns=len(uniq),approximate_natural_cells=int(np.count_nonzero(np.any(arr!=tiles[indices],axis=(2,3)))),turrets=15,patrols=8)
(P/'grecia_stats.json').write_text(json.dumps(stats,indent=2));print(stats)
# Atlas of the actual map in travel order, native size, no mockup.
preview=Image.new('RGB',(6*256,512));
for i in range(6):preview.paste(im.crop((0,(5-i)*512,256,(6-i)*512)),(i*256,0))
preview.save(P/'grecia_recorrido.png')
