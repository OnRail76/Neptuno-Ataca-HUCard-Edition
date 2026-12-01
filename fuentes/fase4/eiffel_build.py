"""Convert approved artwork to actual 96x96 PCE sprites, 15 opaque VCE colors.
Only the lower central 32x32 SAT piece has an alternate expression."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,struct
P=Path(__file__).parent
C=[(0,0,0),(1,0,1),(1,1,2),(2,1,3),(3,2,4),(4,3,5),(5,4,6),(6,5,7),(7,6,6),(3,0,1),(5,0,1),(7,0,0),(7,3,1),(7,5,1),(7,7,5),(2,2,3)]
colors=np.array(C)*255//7
src=Image.open(P/'eiffel_referencia_aprobada.png').convert('RGB').resize((96,96),Image.Resampling.LANCZOS)
a=np.asarray(src,dtype=np.int32); dist=((a[:,:,None,:]-colors[None,None,1:,:])**2).sum(3); idx=(dist.argmin(2)+1).astype('uint8');idx[a.max(2)<22]=0
im=Image.fromarray(idx,'P');im.putpalette(colors.flatten().tolist()+[0]*720)
# Preserve exact silhouette and all armour; animate only the expression below the eyes.
# Mouth opens around the original lip line (y=76), never moves the jaw or wall.
attack=im.copy(); d=ImageDraw.Draw(attack)
d.polygon([(43,74),(46,73),(50,73),(53,74),(54,77),(51,80),(45,80),(42,77)],fill=1)
d.line([(43,74),(47,73),(51,73),(53,75)],fill=7)
d.line([(44,75),(52,75)],fill=8);d.point((46,76),fill=7);d.point((50,76),fill=7)
d.line([(45,79),(50,79)],fill=10);d.point((47,78),fill=13);d.point((48,78),fill=14)
# Dark, burnt mouth after destroying its independent emitter.
damaged=im.copy();d=ImageDraw.Draw(damaged)
d.polygon([(43,74),(47,73),(51,74),(53,76),(52,79),(45,80),(42,77)],fill=1)
d.line([(44,75),(46,74),(50,74),(52,76)],fill=3);d.point((46,78),fill=9);d.point((50,79),fill=2)
for face in (attack,damaged):
 face.paste(im,mask=Image.fromarray(((idx==0)*255).astype('uint8')))
 assert np.array_equal(np.array(im)==0,np.array(face)==0)
 assert np.array_equal(np.array(im)[:73],np.array(face)[:73])
 assert np.array_equal(np.array(im)[81:],np.array(face)[81:])
for name,img in [('eiffel',im),('eiffel_ataque',attack),('eiffel_dano',damaged)]:
 img.save(P/(name+'_indexado.png'),transparency=0);img.convert('RGB').resize((384,384),Image.Resampling.NEAREST).save(P/(name+'_nativo.png'))
def pack(img,x0,y0,w,h):
 raw=bytearray()
 for y in range(y0,y0+h,16):
  for x in range(x0,x0+w,16):
   for p in range(4):
    for j in range(16):raw+=struct.pack('<H',sum(((img.getpixel((x+i,y+j))>>p)&1)<<(15-i) for i in range(16)))
 return raw
raw=b''.join(pack(im,x,y,32,h) for y,h in ((0,64),(64,32)) for x in (0,32,64));assert len(raw)==4608
alt=pack(attack,32,64,32,32);assert len(alt)==512
pal=b''.join(struct.pack('<H',(g<<6)|(r<<3)|b) for r,g,b in C)
data=bytearray((P/'rc_art.bin').read_bytes());data[:4608]=raw;data[0x1900:0x1920]=pal;data[0x1a00:0x1c00]=alt
(P/'eiffel_palette.bin').write_bytes(pal);(P/'rc_art.bin').write_bytes(data);(P/'eiffel_ataque.bin').write_bytes(alt)

# Beam, hardware 32x64, two vertically joined sprites. Bright core x=5..10.
beam=Image.new('P',(32,64));beam.putpalette(im.getpalette());d=ImageDraw.Draw(beam)
for y in range(64):
 d.line((11+(y//4)%2,y,20-(y//4)%2,y),fill=10)
 d.line((13,y,18,y),fill=12)
 d.line((14,y,17,y),fill=13)
 d.line((15,y,16,y),fill=14)
 if y%8 in (2,3):d.point((10,y),fill=11);d.point((21,y),fill=11)
(P/'eiffel_rayo.bin').write_bytes(pack(beam,0,0,32,64))
(P/'eiffel_dano.bin').write_bytes(pack(damaged,32,64,32,32))
