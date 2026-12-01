"""Original native 96x96 sprite: ice crown, armoured throne and five emitters.
Packed in six VDC chunks, identical allocation to France. No changes to map."""
from pathlib import Path
from PIL import Image,ImageDraw
import struct, numpy as np
P=Path(__file__).parent
# index 0 transparent, cold metals, ice, red reactor, gold warning LEDs
C=[(0,0,0),(0,0,1),(1,1,2),(1,2,4),(1,3,5),(2,4,6),(3,5,7),(5,6,7),(7,7,7),(2,3,4),(3,4,5),(5,5,6),(4,0,1),(7,1,1),(7,5,1),(1,6,7)]
colors=np.array(C)*255//7
im=Image.new('P',(96,96),0);im.putpalette(colors.flatten().tolist()+[0]*720);d=ImageDraw.Draw(im)
def poly(p,c):d.polygon(p,fill=c)
def line(p,c,w=1):d.line(p,fill=c,width=w)
def rect(p,c):d.rectangle(p,fill=c)
# Ice buttresses: faceted prisms, lit top left, deep shadow right.
def spike(x,y,base,w):
 poly([(x,y),(x-w,base-7),(x-w+2,base),(x+w-2,base),(x+w,base-7)],1)
 poly([(x,y+3),(x-w+2,base-7),(x-2,base-1),(x,base-2)],5)
 poly([(x,y+3),(x,base-2),(x+w-2,base-7)],3)
 poly([(x,y+7),(x-3,base-9),(x-1,base-5),(x,base-10)],7)
 line([(x,y+3),(x-w+2,base-7)],8);line([(x+1,y+7),(x+w-2,base-7)],4)
 # crystalline fractures
 for t in (base-17,base-10):
  if t>y+8:line([(x-2,t),(x,t+2),(x+3,t-1)],6)
# Back crown, central long spire and side towers.
for x,y,b,w in [(12,30,61,7),(23,19,60,8),(34,11,59,8),(61,11,59,8),(72,19,60,8),(83,30,61,7),(48,2,61,11)]:spike(x,y,b,w)
# Arc of the throne, sculpted wings with cold structural ribs.
poly([(3,49),(12,42),(22,38),(33,40),(38,32),(48,26),(58,32),(63,40),(74,38),(84,42),(92,49),(95,63),(92,79),(85,85),(71,85),(64,92),(48,95),(31,92),(24,85),(10,85),(3,79),(0,63)],1)
poly([(4,51),(14,44),(23,41),(33,44),(42,34),(48,30),(55,34),(63,44),(73,41),(82,44),(91,51),(93,63),(90,77),(84,82),(70,82),(62,89),(48,92),(33,89),(25,82),(11,82),(5,77),(2,63)],3)
for side in (0,1):
 def xy(x,y):return (95-x if side else x,y)
 def p(points,c):poly([xy(x,y) for x,y in points],c)
 def l(points,c,w=1):line([xy(x,y) for x,y in points],c,w)
 p([(5,52),(15,45),(26,43),(35,50),(35,67),(28,75),(12,76),(5,69)],9)
 p([(5,52),(15,45),(26,43),(35,50),(29,54),(16,50),(9,57)],7)
 p([(5,70),(12,76),(28,75),(35,67),(33,76),(26,83),(11,83)],2)
 l([(6,55),(16,47),(26,46),(33,50)],8)
 for x in (9,17,25):
  l([(x,53),(x+2,55),(x+2,62)],11);l([(x+1,53),(x+3,55),(x+3,62)],2)
 for x in (8,13,18,23,28):
  l([(x,77),(x,80)],5)
 l([(5,73),(11,80),(26,80),(33,74)],6)
 # icy wing claw, integral to silhouette
 p([(2,54),(8,46),(17,42),(20,44),(10,50),(5,59),(1,65)],5)
 l([(2,54),(8,47),(17,43)],8)
 p([(10,81),(16,82),(14,94),(11,88)],4);l([(11,82),(12,90)],7)
 p([(23,82),(29,84),(25,94),(22,90)],4);l([(24,84),(25,90)],7)
# central crown faceplate, not human, ice armoured jewel
poly([(36,43),(42,37),(48,34),(54,37),(60,43),(65,60),(61,78),(55,88),(48,92),(40,88),(34,78),(30,60)],1)
poly([(38,44),(43,39),(48,37),(53,39),(58,44),(62,60),(59,76),(54,85),(48,89),(42,85),(36,76),(33,60)],10)
poly([(38,44),(43,39),(48,37),(53,39),(58,44),(54,46),(48,43),(42,46),(37,57),(33,60)],7)
line([(38,44),(43,40),(48,38),(53,40),(57,44)],8)
poly([(48,43),(57,52),(54,63),(48,69),(41,63),(39,52)],2)
poly([(48,45),(54,53),(52,61),(48,65),(43,61),(42,53)],6)
poly([(48,45),(48,64),(43,59),(42,53)],15)
line([(48,46),(44,53),(44,58)],8)
# steel trim below crown
line([(35,65),(39,69),(44,70)],11,2);line([(61,65),(57,69),(52,70)],11,2)
# Panel joints, layered metal, bolts and ice fractures around each armoured lobe.
for side in (0,1):
 def m(x,y):return (95-x if side else x,y)
 for pts,c in [([(8,58),(12,53),(22,49),(28,50)],6), ([(8,59),(12,54),(22,50),(28,51)],2), ([(7,73),(13,77),(24,77),(31,72)],2), ([(10,74),(15,76),(22,76),(26,74)],7), ([(19,45),(21,47),(24,47)],8), ([(7,58),(8,60),(8,66)],5), ([(28,56),(30,58),(31,64)],4), ([(12,82),(15,84),(20,84)],6)]:
  line([m(x,y) for x,y in pts],c)
 for x,y in [(9,55),(16,47),(26,47),(10,72),(20,76),(29,73),(31,53)]:
  d.point(m(x,y),fill=8);d.point(m(x,y+1),fill=2)
 for x,y in [(18,53),(21,53),(24,53),(27,53)]:
  d.point(m(x,y),fill=11);d.point(m(x,y+1),fill=2)
 # Deliberate, material-specific texture, not random noise.
 for x,y in [(13,72),(15,73),(18,72),(21,70),(26,68),(28,71),(12,51),(23,45)]:d.point(m(x,y),fill=6)
# Layered central mask below the icy gemstone, symmetrical seam and bolt detail.
line([(36,48),(40,43),(44,42)],6);line([(60,48),(56,43),(52,42)],6)
line([(36,49),(40,44),(44,43)],2);line([(60,49),(56,44),(52,43)],2)
for x,y in [(38,68),(58,68),(40,85),(56,85),(47,87),(49,87)]:d.point((x,y),fill=8)
# 4 emitter centres matching collision / muzzle coordinates, x relative to boss sprite.
ports=[(14,63),(34,64),(62,64),(82,63)]
def emitter(x,y,r=8):
 d.ellipse((x-r,y-r,x+r,y+r),fill=1);d.ellipse((x-r+1,y-r+1,x+r-1,y+r-1),fill=10)
 d.arc((x-r+1,y-r+1,x+r-1,y+r-1),180,290,fill=8,width=2);d.arc((x-r+1,y-r+1,x+r-1,y+r-1),0,100,fill=3,width=2)
 d.ellipse((x-r+3,y-r+3,x+r-3,y+r-3),fill=2)
 d.ellipse((x-3,y-3,x+3,y+3),fill=4);d.ellipse((x-2,y-2,x+2,y+2),fill=15);d.point((x-1,y-1),fill=8)
 for a,b in ((-r+2,0),(r-2,0),(0,-r+2),(0,r-2)):d.point((x+a,y+b),fill=7)
for x,y in ports:emitter(x,y,7 if x in (34,62) else 8)
# central red reactor and chin: fifth weak point, independent of side guns.
emitter(48,77,8);d.ellipse((44,73,52,81),fill=12);d.ellipse((45,74,51,80),fill=13);d.ellipse((46,75,50,79),fill=14);d.point((47,76),fill=8)
for x in (37,59):rect((x-1,83,x+1,84),14)
# tiny rivets and ice scoring on armour (only on occupied metal).
for x,y in [(8,66),(18,73),(25,70),(30,50),(13,51),(87,66),(77,73),(70,70),(65,50),(82,51),(43,85),(52,85),(40,47),(55,47)]:
 if im.getpixel((x,y)):d.point((x,y),fill=8)
attack=im.copy();a=ImageDraw.Draw(attack);a.ellipse((44,73,52,81),fill=13);a.ellipse((45,74,51,80),fill=14);a.ellipse((46,75,50,79),fill=8)
damage=im.copy();a=ImageDraw.Draw(damage);a.ellipse((43,72,53,82),fill=1);a.line((44,74,51,80),fill=3,width=2);a.line((51,73,46,81),fill=12);a.point((49,78),fill=13)
for name,img in [('trono',im),('trono_carga',attack),('trono_dano',damage)]:
 img.save(P/(name+'_indexado.png'),transparency=0);img.convert('RGB').resize((384,384),Image.Resampling.NEAREST).save(P/(name+'_nativo.png'))
def pack(img,x0,y0,w,h):
 raw=bytearray()
 for y in range(y0,y0+h,16):
  for x in range(x0,x0+w,16):
   for p in range(4):
    for j in range(16):raw+=struct.pack('<H',sum(((img.getpixel((x+i,y+j))>>p)&1)<<(15-i) for i in range(16)))
 return raw
raw=b''.join(pack(im,x,y,32,h) for y,h in ((0,64),(64,32)) for x in (0,32,64));assert len(raw)==4608
alt=pack(attack,32,64,32,32); damaged=pack(damage,32,64,32,32)
pal=b''.join(struct.pack('<H',(g<<6)|(r<<3)|b) for r,g,b in C)
data=bytearray((P/'rc_art.bin').read_bytes());data[:4608]=raw;data[0x1900:0x1920]=pal;data[0x1a00:0x1c00]=alt
(P/'trono_palette.bin').write_bytes(pal);(P/'rc_art.bin').write_bytes(data);(P/'trono_carga.bin').write_bytes(alt);(P/'trono_dano.bin').write_bytes(damaged)
