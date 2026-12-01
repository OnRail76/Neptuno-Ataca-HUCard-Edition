"""Native 16x16 tank with fixed red turret LED, two tread frames, unchanged palette and sprite ids."""
from pathlib import Path
from PIL import Image,ImageDraw
import json,struct
P=Path(__file__).parent
pals=struct.unpack('<64H',(P/'sprite_palettes.bin').read_bytes());rgb=[((v>>3&7)*255//7,(v>>6&7)*255//7,(v&7)*255//7) for v in pals[:16]]
ids=json.loads((P/'sprite_ids.json').read_text());raw=bytearray((P/'sprites_pce.bin').read_bytes())
preview=Image.new('RGBA',(32,16))
for f in range(2):
 a=Image.new('P',(16,16));d=ImageDraw.Draw(a)
 for x in (1,11):
  d.rounded_rectangle((x,0,x+3,15),radius=1,fill=1);d.rectangle((x+1,1,x+2,14),fill=8)
  for y in range(2+f,14,3):d.line((x,y,x+3,y),fill=9);d.point((x+1,y+1),fill=1)
 d.polygon([(5,1),(10,1),(12,4),(12,12),(10,14),(5,14),(3,12),(3,4)],fill=1)
 d.polygon([(5,2),(10,2),(11,4),(11,11),(10,13),(5,13),(4,11),(4,4)],fill=14)
 d.line((5,2,10,2),fill=13);d.line((4,4,4,11),fill=13)
 d.rectangle((6,2,9,4),fill=8);d.line((6,3,9,3),fill=1)
 d.ellipse((4,5,11,12),fill=1);d.ellipse((5,5,10,11),fill=13);d.line((5,6,5,9),fill=9)
 d.rectangle((7,9,8,14),fill=8);d.point((7,12),fill=9)
 d.rectangle((6,7,9,9),fill=10);d.point((7,7),fill=2);d.point((8,7),fill=11)
 a.putpalette([c for trip in rgb for c in trip]+[0]*720);a.info['transparency']=0
 rgba=a.convert('RGBA');rgba.save(P/'sprites'/f'tank{f}.png');preview.paste(rgba,(f*16,0))
 b=b''.join(struct.pack('<H',sum(((a.getpixel((x,y))>>p)&1)<<(15-x) for x in range(16))) for p in range(4) for y in range(16))
 off=(ids[f'tank{f}']-0x2a0)*64;raw[off:off+128]=b
(P/'sprites_pce.bin').write_bytes(raw);preview.resize((256,128),Image.Resampling.NEAREST).save(P/'tanques_preview.png')
