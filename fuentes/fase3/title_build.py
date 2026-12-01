from pathlib import Path
from PIL import Image,ImageDraw
import struct
P=Path(__file__).parent
W=lambda n:struct.pack('<H',n)
source=Image.open(P/'titulo_sms.png').convert('RGB')
assert source.size==(256,192)
colors=[(0,0,0),(255,255,255)]+sorted(set(source.getdata())-{(0,0,0),(255,255,255)})
assert len(colors)==16
idx={v:i for i,v in enumerate(colors)}
im=Image.new('P',(256,224),0); im.putpalette([x for rgb in colors for x in rgb]+[0]*720)
# Preserve original logo and copyright; center 192-line original in 224-line screen.
im.paste(Image.frombytes('P',source.size,bytes(idx[v] for v in source.getdata())),(0,16))
d=ImageDraw.Draw(im);d.rectangle((0,144,255,176),fill=0)
# Pixel font, 5x7, 1 pixel spacing, aligned within one BAT row.
glyphs={
'P':['11110','10001','10001','11110','10000','10000','10000'],
'U':['10001','10001','10001','10001','10001','10001','01110'],
'S':['01111','10000','10000','01110','00001','00001','11110'],
'H':['10001','10001','10001','11111','10001','10001','10001'],
'R':['11110','10001','10001','11110','10100','10010','10001'],
'N':['10001','11001','11001','10101','10011','10011','10001'],
'B':['11110','10001','10001','11110','10001','10001','11110'],
'T':['11111','00100','00100','00100','00100','00100','00100'],
'O':['01110','10001','10001','10001','10001','10001','01110'],
' ':['00000']*7}
msg='PUSH RUN BUTTON'; x0=(256-(len(msg)*6-1))//2
for i,ch in enumerate(msg):
 for y,row in enumerate(glyphs[ch]):
  for x,b in enumerate(row):
   if b=='1':im.putpixel((x0+i*6+x,160+y),1)
# Native VDC planar background tiles, exact reuse.
def tile_bytes(t):
 return bytes(sum(((t.getpixel((x,y))>>b)&1)<<(7-x) for x in range(8)) for planes in [(0,1),(2,3)] for y in range(8) for b in planes)
blank=bytes(32); patterns=[blank]; lookup={blank:0}; bat=bytearray()
for row in range(64):
 for x in range(64):
  t=tile_bytes(im.crop((x*8,row*8,x*8+8,row*8+8))) if x<32 and row<28 else blank
  if t not in lookup:lookup[t]=len(patterns);patterns.append(t)
  bat+=W(0x100+lookup[t]+(0x2000 if row==20 else 0x1000 if row<17 and x<32 else 0))
# Convert RGB to VCE: GGG RRR BBB. Separate palette 2 controls blinking text only.
words=[(round(g*7/255)<<6)|(round(r*7/255)<<3)|round(b*7/255) for r,g,b in colors]
assert words[0]==0 and words[1]==511
rgb=[c for v in words for c in ((v>>3&7)*255//7,(v>>6&7)*255//7,(v&7)*255//7)]
im.putpalette(rgb+[0]*720); im.convert('RGB').save(P/'titulo_pce.png')
patterns=b''.join(patterns);assert len(patterns)<=16384
(P/'titulo_tiles.bin').write_bytes(patterns);(P/'titulo_bat.bin').write_bytes(bat);(P/'titulo_pal.bin').write_bytes(b''.join(W(v) for v in words))
print('Title patterns:',len(patterns)//32,'bytes:',len(patterns),'BAT:',len(bat))

# Eight fade steps followed by eight restrained blue/cyan pulse steps.
def encode_palette(values):
 return b''.join(W(v) for v in values)
def channels(v):return ((v>>3)&7,(v>>6)&7,v&7)
def color(r,g,b):return (g<<6)|(r<<3)|b
fade=b''.join(encode_palette([color(*(round(c*k/7) for c in channels(v))) for v in words]) for k in range(8))
pulse=bytearray()
for delta in (0,-1,-1,0,1,1,0,0):
 vals=list(words)
 for i in (3,4,5,8,9,12):
  r,g,b=channels(words[i]);vals[i]=color(r,max(0,min(7,g+delta)) if g else 0,max(0,min(7,b+delta)))
 pulse+=encode_palette(vals)
assert len(fade)==len(pulse)==256
(P/'titulo_fx.bin').write_bytes(fade+pulse)
