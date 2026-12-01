"""TANQUE MAESTRO: native 96x96, four weapon ports, six hardware sprites."""
from pathlib import Path
from PIL import Image,ImageDraw
import struct
P=Path(__file__).parent
C=[(0,0,0),(1,1,0),(2,2,1),(3,3,2),(5,5,3),(7,7,5),(2,3,1),(3,4,2),(5,6,3),(4,2,1),(7,5,2),(3,0,0),(7,0,0),(7,3,0),(7,7,4),(2,2,2)]
a=Image.new('P',(96,96));d=ImageDraw.Draw(a)
R=lambda b,c:d.rectangle(b,fill=c)
L=lambda p,c,w=1:d.line(p,fill=c,width=w)
Q=lambda p,c:d.polygon(p,fill=c)
E=lambda b,c:d.ellipse(b,fill=c)
# Two heavy caterpillar assemblies and chamfered hull.
for x in (4,72):
 Q([(x+3,4),(x+16,4),(x+20,10),(x+20,82),(x+15,90),(x+3,90),(x,84),(x,10)],1)
 R((x+3,10,x+17,83),15);R((x+5,9,x+15,84),2)
 for y in range(10,84,6):
  R((x+2,y,x+18,y+3),3);L((x+3,y,x+16,y),4);L((x+2,y+3,x+18,y+3),1);L((x+8,y+1,x+8,y+2),15)
 for y in (16,77):E((x+5,y-4,x+14,y+5),1);E((x+7,y-2,x+12,y+3),4);d.point((x+8,y-1),fill=5)
Q([(27,6),(68,6),(80,20),(85,70),(70,86),(26,86),(11,70),(16,20)],1)
Q([(28,9),(67,9),(77,22),(82,68),(68,83),(28,83),(14,68),(19,22)],3)
Q([(28,9),(67,9),(77,22),(66,28),(30,28),(19,22)],4);L([(19,22),(28,9),(67,9),(77,22)],5)
Q([(14,68),(27,64),(69,64),(82,68),(68,83),(28,83)],2);L((28,81,68,81),4)
# Rear engine housing, armor seams, louvres and rivets.
for x in (27,56):
 R((x,14,x+12,31),1);R((x+1,15,x+11,30),7);L((x+1,15,x+10,15),8)
 for y in range(18,30,3):L((x+3,y,x+9,y),2);d.point((x+3,y-1),fill=4)
for x in (24,70):
 L((x,34,x,67),2);L((x+1,34,x+1,67),4)
 for y in range(36,67,8):d.point((x+2,y),fill=5)
# Massive central fixed turret, layered bevel and red sensor.
Q([(36,25),(59,25),(69,35),(69,56),(59,68),(36,68),(27,56),(27,35)],1)
Q([(37,28),(58,28),(66,36),(66,55),(58,65),(37,65),(30,55),(30,36)],4)
Q([(37,29),(58,29),(64,37),(59,43),(36,43),(32,37)],8);L([(32,37),(37,29),(58,29),(64,37)],5)
Q([(35,45),(60,45),(63,55),(57,63),(38,63),(32,55)],6)
R((41,41,54,47),1);R((42,42,53,46),11);L((43,43,52,43),12);d.point((46,43),fill=14)
# Main cannon projects toward player; decorative muzzle LED.
Q([(42,48),(54,48),(57,77),(55,92),(41,92),(39,77)],1)
R((42,50,53,87),3);R((43,51,47,85),4);L((43,51,43,85),5);R((48,52,53,85),6)
R((39,76,56,86),1);R((40,77,55,85),4);L((41,77,54,77),5);R((42,81,53,84),2)
R((41,88,54,94),1);R((43,89,52,92),11);L((44,89,51,89),12);d.point((47,89),fill=14)
# Four weapon modules exactly centered on existing collision/firing coordinates.
for x,y in ((16,45),(36,61),(60,61),(79,45)):
 Q([(x-7,y-8),(x+6,y-8),(x+8,y-4),(x+8,y+7),(x-7,y+7),(x-9,y+3)],1)
 R((x-6,y-6,x+6,y+5),3);L((x-6,y-6,x+5,y-6),5);L((x-6,y-5,x-6,y+4),4)
 E((x-4,y-4,x+4,y+4),2);E((x-3,y-3,x+3,y+3),11);E((x-2,y-2,x+2,y+2),12);d.point((x-1,y-1),fill=14)
 L((x-5,y+5,x+5,y+5),9)
# Hull recognition stripes and side service vents.
for x in (30,60):
 for y in (73,76):L((x,y,x+5,y),7);d.point((x,y),fill=5)
for x in (23,65):
 R((x,34,x+7,36),9);L((x,34,x+7,34),10)
a.putpalette([v*255//7 for c in C for v in c]+[0]*720)
a.save(P/'tanque_maestro_indexado.png',transparency=0);a.convert('RGB').resize((384,384),Image.Resampling.NEAREST).save(P/'tanque_maestro_nativo.png')
raw=bytearray()
for yy,h in ((0,64),(64,32)):
 for xx in (0,32,64):
  for y in range(yy,yy+h,16):
   for x in range(xx,xx+32,16):
    for p in range(4):
     for j in range(16):raw+=struct.pack('<H',sum(((a.getpixel((x+i,y+j))>>p)&1)<<(15-i) for i in range(16)))
assert len(raw)==4608
base=bytearray((P/'rc_art.bin').read_bytes());base[:4608]=raw
pal=b''.join(struct.pack('<H',(g<<6)|(r<<3)|b) for r,g,b in C);base[0x1900:0x1920]=pal
(P/'tanque_maestro_palette.bin').write_bytes(pal);(P/'rc_art.bin').write_bytes(base)
