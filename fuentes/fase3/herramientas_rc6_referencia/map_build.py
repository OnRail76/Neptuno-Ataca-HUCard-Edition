"""Compose intact shoreline modules from the approved artwork; never reverse rows.
All geometry is composed before indexing. Open-sea tiles are reused exactly.
"""
from pathlib import Path
import numpy as np, struct
from PIL import Image
from collections import Counter
from scipy.ndimage import label
P=Path(__file__).parent
pal=list(struct.unpack('<16H',(P/'paleta_vce.bin').read_bytes()))
rgb=np.array([((v>>3&7)*255//7,(v>>6&7)*255//7,(v&7)*255//7) for v in pal],dtype=np.int16)
a=np.array(Image.open(P/'referencia_16_colores.png').convert('RGB'),dtype=np.int16)
a=((a[:,:,None,:].astype(np.int32)-rgb[None,None,:,:])**2).sum(3).argmin(2).astype('uint8')[112:680]
# Three subdued repeatable water blocks; do not approximate shoreline tiles with water.
water=np.full((3,32,32),12,dtype=np.uint8)
for i,points in enumerate([[(3,6),(20,18),(9,27)],[(12,4),(2,19),(23,26)],[(21,7),(9,15),(3,28)]]):
 for x,y in points:
  for dx,dy in [(0,2),(1,1),(2,1),(3,0),(4,1),(5,2),(6,2)]:water[i,(y+dy)%32,(x+dx)%32]=9
  water[i,y%32,(x+3)%32]=11
W=np.concatenate([np.concatenate([water[(y*3+x*5+y//3)%3] for x in range(8)],axis=1) for y in range(96)],axis=0)
# Connected foreground objects; keep complete ships and port, omit whole components in variants.
fg=~np.isin(a,[9,11,12]); labs,n=label(fg); left=set(np.unique(labs[:,0]))-{0}; right=set(np.unique(labs[:,-1]))-{0}
counts=Counter(labs.ravel()); islands={i for i,c in counts.items() if i and c>80 and i not in left|right}
# Explicit complete-object selection, no cutting at midline.
boats={i for i in islands if np.where(labs==i)[0].min()>240}
def module(kind):
 out=a.copy(); keep=(left|right|islands) if kind=='full' else (left|{i for i in boats if np.where(labs==i)[1].mean()<128}) if kind=='left' else (right|{i for i in boats if np.where(labs==i)[1].mean()>=128}) if kind=='right' else (left|right|boats)
 # Replace unselected connected objects entirely, including nearby shadow fragments.
 out[fg & ~np.isin(labs,list(keep))]=12
 # First 48 rows are natural rocky coastline. Translate only each side, smoothly
 # tapering to open sea at the module entrance. No reversed or duplicated rows.
 for y in range(48):
  shift=round(52*(1-y/47)**1.35)
  line=np.full(256,12,dtype=np.uint8)
  if shift<128:
   line[:128-shift]=out[y,shift:128]
   line[128+shift:]=out[y,128:256-shift]
  out[y]=line
 # Last rows already contain no coast; use the shared water at both borders.
 out[:8]=12;out[-24:]=12
 return out
# World top -> bottom. Camera travels bottom -> top. Final open sea 240 px.
layout=[('sea',240),('full',568),('sea',64),('right',568),('sea',64),('left',568),('sea',64),('full_no_islands',568),('sea',368)]
assert sum(n for _,n in layout)==3072
world=W.copy(); protected=np.zeros((384,32),bool); geometric=np.zeros_like(protected); pos=0
for kind,h in layout:
 if kind!='sea':
  m=module(kind)
  for y in range(0,h,8):
   for x in range(0,256,8):
    t=m[y:y+8,x:x+8]; solid=~np.isin(t,[9,11,12]); yy=pos+y
    if solid.any():
     world[yy:yy+8,x:x+8]=t
     # Preserve complete boats, port and distinct structures, plus shoreline edges.
     original_y=y+112
     obj=((x<128 and 280<=original_y<400) or (64<=x<104 and 416<=original_y<472) or (144<=x<184 and 360<=original_y<416))
     protected[yy//8,x//8]=obj
     geometric[yy//8,x//8]=solid.any() and not solid.all()
 pos+=h
# Exact deduplication first; if over budget, reserve whole object patterns and all
# distinct water/land silhouettes, approximate only remaining texture.
source=world.reshape(384,8,32,8).transpose(0,2,1,3).copy()
flat=source.reshape(-1,64); uniq,inv,counts=np.unique(flat,axis=0,return_inverse=True,return_counts=True); inv=inv.reshape(384,32)
print('exact unique',len(uniq),'protected',len(np.unique(inv[protected])),'edge',len(np.unique(inv[geometric])))
LIMIT=1024
selected=set(np.unique(inv[protected]).tolist()); selected.update(np.unique(inv[~np.any(~np.isin(source,[9,11,12]),axis=(2,3))]).tolist())
edge_ids=set(np.unique(inv[geometric]).tolist())
# Prioritize repeated tiles and geometry; no arbitrary replacements inside protected objects.
for i in sorted(range(len(uniq)),key=lambda i:(i in edge_ids,counts[i]),reverse=True):
 if len(selected)>=LIMIT:break
 selected.add(i)
assert len(selected)<=LIMIT
ids=sorted(selected); tiles=uniq[ids]; lut=((rgb[:,None,:].astype('int32')-rgb[None,:,:])**2).sum(2)
# A mask penalty preserves coast shape when selecting a similar tile.
mask=~np.isin(tiles,[9,11,12]); lookup={i:j for j,i in enumerate(ids)}
for i,t in enumerate(uniq):
 if i in lookup:continue
 mismatch=(mask != (~np.isin(t,[9,11,12]))).sum(1)
 err=lut[tiles,t].sum(1)+mismatch*80000
 lookup[i]=int(err.argmin())
indices=np.array([lookup[i] for i in range(len(uniq))],dtype=np.uint16)[inv]
assert np.array_equal(tiles[indices[protected]],flat.reshape(384,32,64)[protected])
recon=tiles[indices].reshape(384,32,8,8).transpose(0,2,1,3).reshape(3072,256)
# Validate the actual join rows in the compiled map are open water at both sides.
pos=0
for kind,h in layout[:-1]:
 pos+=h
 assert np.all(np.isin(recon[pos-8:pos+8],[9,11,12])),pos
Image.fromarray(rgb[recon].astype('uint8')).save(P/'mapa_reconstruido.png')
Image.fromarray(rgb[world].astype('uint8')).save(P/'mapa_maestro_v004.png')
# Planar 4bpp native patterns.
def encode(t):
 t=t.reshape(8,8)
 return bytes(sum(((int(t[y,x])>>k)&1)<<(7-x) for x in range(8)) for base in (0,2) for y in range(8) for k in (base,base+1))
used=len(tiles); tiles=np.pad(tiles,((0,LIMIT-used),(0,0)),constant_values=12)
b=b''.join(encode(t) for t in tiles)
(P/'tiles.bin').write_bytes(b[:16384]);(P/'tiles_extra.bin').write_bytes(b[16384:]);(P/'mapa_bat_logico.bin').write_bytes((indices+256).astype('<u2').tobytes())
(P/'mapa_tramos.txt').write_text(f'3072x256; {len(uniq)} patrones exactos de origen; {used} patrones usados; {protected.sum()} posiciones de objetos protegidas. Uniones comprobadas: mar en 16 filas de píxeles alrededor de cada límite.\n'+str(layout)+'\n')
print('used',used,'layout',layout)
