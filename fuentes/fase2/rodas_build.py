"""RODAS II: native 96x96 4bpp pixel art, adapted from the SMS circular silhouette.
Six native metasprite chunks; custom VCE palette 5. No terrain VRAM consumed.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import struct
P=Path(__file__).parent
# black transparent, dark outline, dark steel, mid steel, light steel, white,
# navy, royal blue, icy blue, bronze, gold, red shadow, red, orange, hot white, graphite
C=[(0,0,0),(1,0,1),(1,1,2),(3,3,4),(5,5,6),(7,7,7),(0,1,3),(1,2,6),(2,5,7),(3,2,0),(7,5,1),(3,0,0),(7,0,0),(7,3,0),(7,6,3),(2,2,2)]
a=Image.new('P',(96,96));d=ImageDraw.Draw(a)
def poly(p,c):d.polygon(p,fill=c)
def line(p,c,w=1):d.line(p,fill=c,width=w)
def rect(b,c):d.rectangle(b,fill=c)
def ellipse(b,c):d.ellipse(b,fill=c)
# rear propulsion towers, split collar and octagonal armor
poly([(36,4),(43,4),(46,14),(50,14),(53,4),(60,4),(63,21),(33,21)],1)
for x in (37,53):
 rect((x,6,x+6,21),3);line([(x+1,7),(x+1,19)],5,2);rect((x+4,8,x+5,16),6)
poly([(25,14),(37,10),(59,10),(71,14),(85,28),(90,38),(90,61),(77,75),(62,86),(34,86),(19,75),(6,61),(6,38),(11,28)],1)
poly([(26,16),(38,12),(58,12),(70,16),(83,29),(87,40),(87,59),(75,73),(61,83),(35,83),(21,73),(9,59),(9,40),(13,29)],3)
poly([(27,17),(39,13),(57,13),(69,17),(82,30),(74,33),(62,25),(34,25),(22,33),(14,30)],4)
line([(14,29),(27,17),(39,13),(57,13),(69,17),(82,29)],5)
poly([(10,53),(22,62),(35,76),(61,76),(74,62),(86,53),(85,61),(74,73),(60,82),(36,82),(22,73),(11,61)],2)
# exterior segmented armored wings (left, then reflect)
left=Image.new('P',(96,96));ld=ImageDraw.Draw(left)
ld.polygon([(3,38),(9,34),(18,34),(26,26),(35,30),(37,44),(33,59),(24,68),(12,64),(9,56),(2,55),(0,48),(0,42)],fill=1)
ld.polygon([(2,41),(11,37),(19,37),(27,29),(33,32),(35,44),(30,58),(23,65),(14,62),(11,54),(3,53)],fill=3)
ld.polygon([(3,41),(12,37),(20,37),(27,30),(32,32),(28,37),(22,41),(11,43)],fill=4)
ld.line([(3,41),(12,37),(20,37),(27,30)],fill=5)
ld.polygon([(6,48),(17,48),(20,52),(16,57),(11,53),(3,53)],fill=2)
ld.rectangle((2,44,12,46),fill=6);ld.line((3,44,11,44),fill=8)
ld.polygon([(15,26),(27,16),(34,17),(35,23),(24,32),(19,31)],fill=1)
ld.polygon([(17,26),(27,18),(33,18),(33,22),(24,29),(20,29)],fill=7)
ld.line([(18,26),(27,19),(32,19)],fill=8);ld.line([(20,30),(25,30),(34,23)],fill=10)
ld.polygon([(16,66),(25,76),(34,81),(35,75),(28,69),(21,63)],fill=1)
ld.polygon([(19,66),(26,74),(33,79),(33,75),(24,66)],fill=7);ld.line([(20,68),(27,75),(32,78)],fill=10)
# side weapon block; concentric port on left
ld.rectangle((10,34,21,59),fill=1);ld.rectangle((12,35,19,57),fill=4);ld.line((12,36,12,56),fill=5);ld.rectangle((15,38,19,55),fill=2)
ld.rectangle((8,43,23,52),fill=1);ld.rectangle((9,44,22,50),fill=3);ld.line((10,44,21,44),fill=5)
ld.ellipse((13,42,19,48),fill=11);ld.ellipse((14,43,18,47),fill=12);ld.point((16,44),fill=14)
# lateral small gold conductor
ld.line((9,57,15,57),fill=9);ld.line((10,56,14,56),fill=10)
mask=left.point(lambda x:255 if x else 0,'1');a.paste(left,(0,0),mask)
right=left.transpose(Image.Transpose.FLIP_LEFT_RIGHT);a.paste(right,(0,0),right.point(lambda x:255 if x else 0,'1'))
d=ImageDraw.Draw(a)
# concentric central octagonal reactor collar
poly([(36,22),(59,22),(73,35),(73,60),(59,74),(36,74),(22,60),(22,35)],1)
poly([(37,24),(58,24),(71,36),(71,59),(58,72),(37,72),(24,59),(24,36)],4)
poly([(38,26),(57,26),(68,37),(68,58),(57,69),(38,69),(27,58),(27,37)],2)
line([(25,36),(37,24),(58,24),(70,36)],5,2);line([(25,60),(37,71),(58,71),(70,59)],3,2)
poly([(40,30),(55,30),(65,40),(65,55),(55,65),(40,65),(30,55),(30,40)],6)
poly([(41,32),(54,32),(63,41),(63,54),(54,63),(41,63),(32,54),(32,41)],3)
line([(33,41),(41,33),(54,33),(62,41)],5);line([(33,54),(41,62),(54,62),(62,54)],7)
ellipse((35,35,60,60),1);ellipse((38,38,57,57),11);ellipse((41,41,54,54),12);ellipse((43,43,52,52),13);ellipse((45,44,50,50),14);d.point((47,45),fill=5)
# Two lower independent cannon modules: center coordinates x40,56 y57.
for cx in (36,60):
 poly([(cx-8,53),(cx-4,49),(cx+4,49),(cx+8,53),(cx+8,68),(cx+4,73),(cx-4,73),(cx-8,68)],1)
 poly([(cx-6,54),(cx-3,51),(cx+3,51),(cx+6,54),(cx+6,66),(cx+3,70),(cx-3,70),(cx-6,66)],3)
 line([(cx-5,54),(cx-2,52),(cx+3,52),(cx+5,54)],5);rect((cx-3,59,cx+3,67),2);rect((cx-2,60,cx+2,65),11);rect((cx-1,61,cx+1,64),12);d.point((cx,61),fill=14)
# aft central keel / heat sink
poly([(40,73),(55,73),(57,83),(53,91),(42,91),(38,83)],1)
rect((42,75,53,86),3);line((43,76,43,85),5);rect((46,78,50,88),6);line((47,79,47,87),8);line((45,90,51,90),10)
# rivets and gold bands at exact native scale
for x,y in [(27,37),(68,37),(27,58),(68,58),(39,17),(56,17),(39,78),(56,78),(12,40),(83,40),(16,60),(79,60)]:d.point((x,y),fill=5)
for x in (30,64):rect((x,19,x+1,24),9);d.point((x,19),fill=10)
# Fine-scale mechanical engraving, not randomized noise: panel seams, exposed
# cooling fins, fasteners, metallic highlights and blue/gold conduits.
for cx in (16,79):
 for yy in (36,38,53,55):
  d.line((cx-2,yy,cx+2,yy),fill=2)
  d.point((cx-2,yy),fill=5)
 for yy in (40,51):
  d.point((cx-4,yy),fill=10);d.point((cx+4,yy),fill=4)
for cx in (36,60):
 for yy in (55,57,68):
  d.line((cx-5,yy,cx-3,yy),fill=2);d.line((cx+3,yy,cx+5,yy),fill=2)
  d.point((cx-5,yy),fill=4)
 d.point((cx-2,53),fill=5);d.point((cx+2,53),fill=4)
for yy in (16,19,21):
 d.line((42,yy,53,yy),fill=3);d.point((43,yy),fill=5);d.point((52,yy),fill=2)
# Highlight the upper face of the octagonal ring and inset engraved seams.
for x,y in [(31,29),(34,27),(61,27),(64,29),(25,40),(25,45),(70,40),(70,45),(29,65),(32,68),(63,68),(66,65)]:
 d.point((x,y),fill=5);d.point((x,y+1),fill=2)
for x,y in [(20,23),(24,20),(71,20),(75,23),(21,70),(25,74),(70,74),(74,70)]:
 if a.getpixel((x,y)) in (7,8,10):d.point((x,y),fill=5)
for y in (78,81,84):
 d.line((44,y,45,y),fill=2);d.line((51,y,52,y),fill=2)
# Starboard weapon casing and hull seams are mirrored; highlights are still
# predominantly from above, as on the Mediterranean artwork.
for x in (4,91):
 d.point((x,43),fill=5);d.point((x,50),fill=4)
# canonical native art (RGB preview and RGBA source, same indexes used by ROM)
a.putpalette([v*255//7 for c in C for v in c]+[0]*720)
a.save(P/'rodas_indexado.png',transparency=0);a.convert('RGB').resize((384,384),Image.Resampling.NEAREST).save(P/'rodas_nativo.png')
raw=bytearray()
for yy,h in ((0,64),(64,32)):
 for xx in (0,32,64):
  for y in range(yy,yy+h,16):
   for x in range(xx,xx+32,16):
    for p in range(4):
     for j in range(16):raw+=struct.pack('<H',sum(((a.getpixel((x+i,y+j))>>p)&1)<<(15-i) for i in range(16)))
assert len(raw)==4608
# Keep title sparkle, wreck overlay and player death patterns exactly as approved in RC6.
base=(P/'rc_art.bin').read_bytes(); data=bytearray(base); data[:4608]=raw
pal=b''.join(struct.pack('<H',(g<<6)|(r<<3)|b) for r,g,b in C);data[0x1900:0x1920]=pal
(P/'rodas_palette.bin').write_bytes(pal);(P/'rc_art.bin').write_bytes(data)
