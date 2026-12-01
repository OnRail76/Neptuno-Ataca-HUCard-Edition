from pathlib import Path
from PIL import Image
import struct,json
P=Path(__file__).parent
ids=json.loads((P/'sprite_ids.json').read_text()); raw=bytearray((P/'sprites_pce.bin').read_bytes()); pal=struct.unpack('<64H',(P/'sprite_palettes.bin').read_bytes()); colors=[((v>>3&7)*255//7,(v>>6&7)*255//7,(v&7)*255//7) for v in pal[:16]]
# source contains the approved Syria tread frames, planar 16x16, same sprite palette 0.
src=(P/'convoy_tank_source.bin').read_bytes(); assert len(src)==256
preview=Image.new('RGBA',(64,16))
for f in range(2):
 words=struct.unpack_from('<64H',src,f*128); a=Image.new('P',(16,16));a.putdata([sum(((words[p*16+y]>>(15-x))&1)<<p for p in range(4)) for y in range(16) for x in range(16)]);a=a.transpose(Image.Transpose.ROTATE_90);a.putpalette([v for t in colors for v in t]+[0]*720);a.info['transparency']=0
 rgba=a.convert('RGBA');rgba.save(P/'sprites'/f'tank{f}.png');preview.paste(rgba,(f*16,0));preview.paste(rgba.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(32+f*16,0));off=(ids[f'tank{f}']-0x2a0)*64
 raw[off:off+128]=b''.join(struct.pack('<H',sum(((a.getpixel((x,y))>>p)&1)<<(15-x) for x in range(16))) for p in range(4) for y in range(16))
(P/'sprites_pce.bin').write_bytes(raw);preview.resize((512,128),Image.Resampling.NEAREST).save(P/'tanques_francia_preview.png')
