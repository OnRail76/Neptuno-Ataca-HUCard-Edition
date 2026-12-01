from pathlib import Path
import struct,json
import numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).parent
# Centers of the existing octagonal emplacements, world coordinates, not screen coordinates.
centers=[(22,299),(233,299),(28,408),(233,461),(233,671),(233,932),(233,1093),(233,1303),(22,1564),(28,1672),(22,2196),(233,2196),(28,2304),(233,2358),(233,2567)]
# Preserve approved map outside the old gun centers. Deduplicate new tiles, reusing spare patterns.
pal=np.frombuffer((P/'paleta_vce.bin').read_bytes(),dtype='<u2'); rgb=np.array([((v>>3&7)*255//7,(v>>6&7)*255//7,(v&7)*255//7) for v in pal],np.uint8)
raw=(P/'tiles.bin').read_bytes()+(P/'tiles_extra.bin').read_bytes(); tiles=np.array([[[sum(((raw[i+(k//2)*16+y*2+k%2]>>(7-x))&1)<<k for k in range(4)) for x in range(8)] for y in range(8)] for i in range(0,len(raw),32)],np.uint8)
bat=np.frombuffer((P/'mapa_bat_logico.bin').read_bytes(),dtype='<u2').copy().reshape(384,32)-256
world=tiles[bat].transpose(0,2,1,3).reshape(3072,256).copy(); old=world.copy(); gray=int(np.argmin(((rgb.astype(int)-182)**2).sum(1)))
# The turret sprite is 16x16; erase the former static turret with the platform's gray.
for x,y in centers: world[y-7:y+8,x-8:x+9]=gray
new=world.reshape(384,8,32,8).transpose(0,2,1,3).copy(); changed=np.any(new!=tiles[bat],axis=(2,3)); used=set(bat[~changed].ravel().tolist()); free=[i for i in range(1024) if i not in used]; lookup={t.tobytes():i for i,t in enumerate(tiles) if i in used}; additional=[]
for y,x in zip(*np.where(changed)):
 t=new[y,x]; key=t.tobytes()
 if key not in lookup:
  if free: i=free.pop(); tiles[i]=t
  else: i=1024+len(additional);additional.append(t.copy())
  lookup[key]=i
 bat[y,x]=lookup[key]
# Additional exact patterns live in the gap after HUD glyphs, at tile $528. No terrain approximation.
assert len(additional)<=24,len(additional)
bat[bat>=1024]+=0x528-0x100-1024
# planar background encoding
encode=lambda t:bytes(sum(((int(t[y,x])>>k)&1)<<(7-x) for x in range(8)) for base in (0,2) for y in range(8) for k in (base,base+1))
b=b''.join(map(encode,tiles));(P/'tiles.bin').write_bytes(b[:16384]);(P/'tiles_extra.bin').write_bytes(b[16384:]);(P/'turret_tiles.bin').write_bytes(b''.join(map(encode,additional)));(P/'mapa_bat_logico.bin').write_bytes((bat+256).astype('<u2').tobytes());Image.fromarray(rgb[world]).save(P/'mapa_reconstruido.png');(P/'turrets.json').write_text(json.dumps(centers))
# Boss from the previously approved sheet, re-quantized to the existing native sprite palette.
sp=np.frombuffer((P/'sprite_palettes.bin').read_bytes(),dtype='<u2')[:16]; srgb=np.array([((v>>3&7)*255//7,(v>>6&7)*255//7,(v&7)*255//7) for v in sp],np.uint8)
ref=Image.open(P/'boss_reference.png').convert('RGB'); a=np.asarray(ref.crop((46,570,308,785)).resize((94,78),Image.Resampling.BOX),int); mask=a.max(2)>42; idx=((a[:,:,None,:]-srgb[None,None,1:,:].astype(int))**2).sum(3).argmin(2)+1;idx[~mask]=0
boss=np.zeros((96,96),np.uint8);boss[:78,1:95]=idx
# SAT pattern layout for 3 upper 32x64 pieces followed by 3 lower 32x32 pieces.
def sprite(a):return b''.join(struct.pack('<H',sum(((int(a[y,x])>>k)&1)<<(15-x) for x in range(16))) for k in range(4) for y in range(16))
def blocks(a):return b''.join(sprite(a[y:y+16,x:x+16]) for y in range(0,a.shape[0],16) for x in range(0,a.shape[1],16))
bank=bytearray(8192);off=0
for y,h in ((0,64),(64,32)):
 for x in (0,32,64): b=blocks(boss[y:y+h,x:x+32]);bank[off:off+len(b)]=b;off+=len(b)
assert off==4608
# Three sparkle animation frames; 16x16 sprites. white core, cyan tips.
for i,r in enumerate((2,6,3)):
 a=Image.new('P',(16,16));d=ImageDraw.Draw(a);d.line((8-r,8,8+r,8),fill=4);d.line((8,8-r,8,8+r),fill=4);d.line((8-r+1,8,8+r-1,8),fill=3);d.line((8,8-r+1,8,8+r-1),fill=3);d.point((8,8),fill=3)
 if i==1:
  for x,y in ((5,5),(11,5),(5,11),(11,11)):d.point((x,y),fill=3)
 bank[4608+i*128:4608+(i+1)*128]=sprite(np.asarray(a))
# Wrecked module overlay, opaque dark center over destroyed cannon.
a=Image.new('P',(16,16));d=ImageDraw.Draw(a);d.polygon([(3,2),(12,1),(15,5),(13,12),(8,15),(2,12),(1,5)],fill=8);d.polygon([(5,3),(10,3),(13,7),(10,13),(5,12),(3,7)],fill=1);d.line((4,4,8,7,5,11),fill=10,width=2);d.point((10,6),fill=11);bank[4992:5120]=sprite(np.asarray(a))
# 32x32 heavy player explosion (same palette), two frames.
for i in range(2):
 a=Image.new('P',(32,32));d=ImageDraw.Draw(a)
 for x,y,r in [(16,16,12),(9,9,6),(23,10,6),(8,23,6),(23,23,7),(16,5,4),(27,16,4)]:
  r=r if i else max(3,r-2);d.ellipse((x-r,y-r,x+r,y+r),fill=2);d.ellipse((x-r+2,y-r+2,x+r-2,y+r-2),fill=11);d.ellipse((x-r//2,y-r//2,x+r//2,y+r//2),fill=5)
 d.ellipse((11,11,21,21),fill=3);b=blocks(np.asarray(a));o=5120+i*512;bank[o:o+512]=b
(P/'rc_art.bin').write_bytes(bank); out=srgb[boss]; im=Image.fromarray(out);im.resize((384,384),Image.Resampling.NEAREST).save(P/'acorazado_nativo.png'); print('additional terrain tiles',len(additional),'changed positions',changed.sum(),'boss bank',len(bank))
