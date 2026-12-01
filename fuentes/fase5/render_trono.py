"""Reconstruct two actual SAT/VRAM states from the functional CPU harness, not a raster emulator."""
from pathlib import Path
import numpy as np, struct
from PIL import Image
P=Path(__file__).parent
# Import only the instruction interpreter, not the top-level regression suite.
ns={'__file__':str(P/'smoke_cpu.py')};exec((P/'smoke_cpu.py').read_text().split('\nc=CPU();')[0],ns)
CPU,L=ns['CPU'],ns['L'];c=CPU();c.run(L['title_frame']);c.pad=0xf7;c.run(L['frame']);c.pad=0xff
c.ram[0x20:0x22]=b'\0\0'
for row in range(28):
 c.ram[0x28]=row;c.ram[0x2d]=0;c.call('uploadrow')
c.ram[0x298]=3;c.ram[0x29a]=36;c.ram[0x2a0:0x2a4]=bytes([40]*4)
assert c.vram[0x7f00:0x8000]==list(struct.unpack('<256H',(P/'trono_carga.bin').read_bytes()))
def render(name,timer,hp):
 c.ram[0x2b3]=timer;c.ram[0x2b2]=hp;c.ram[0x32]=0;c.pc=L['frame'];c.run(L['raster'])
 v=c.vram; rgb=np.array([((i>>3&7)*255//7,(i>>6&7)*255//7,(i&7)*255//7) for i in c.vce],dtype='uint8');canvas=np.zeros((224,256,3),dtype='uint8')
 for y in range(224):
  by=y if y<24 else y-24; bx=32 if y<24 else 0
  for x in range(256):
   ent=v[(by//8)*64+bx+x//8];p=(ent&0xfff)*16;bit=7-x%8;w=v[p+by%8];w2=v[p+8+by%8];idx=((w>>bit)&1)|(((w>>(bit+8))&1)<<1)|(((w2>>bit)&1)<<2)|(((w2>>(bit+8))&1)<<3);canvas[y,x]=rgb[((ent>>12)*16+idx) if idx else 0]
 entries=[v[0x7000+i*4:0x7004+i*4] for i in range(64)]
 for sy,sx,pat,at in entries[::-1]:
  if not sy:continue
  y0=(sy&1023)-64;x0=(sx&1023)-32;w=32 if at&0x100 else 16;h={0:16,1:32,2:64,3:64}[(at>>12)&3];pattern=(pat&0x7fe)>>1
  if h==32:pattern &= ~2
  if h==64:pattern &= ~6
  if w==32:pattern &= ~1
  for ty in range(0,h,16):
   for tx in range(0,w,16):
    ptr=(pattern+(ty//16)*2+tx//16)*64;planes=v[ptr:ptr+64]
    for y in range(16):
     for x in range(16):
      yy=y0+ty+y;xx=x0+tx+x
      if 24<=yy<224 and 0<=xx<256:
       i=sum(((planes[p*16+y]>>(15-x))&1)<<p for p in range(4))
       if i:canvas[yy,xx]=rgb[256+(at&15)*16+i]
 target=next(e for e in entries if e[0]==36+64+64 and e[1]==112+32)
 assert target[2]==(0x358 if not hp else 0x3f8 if timer else 0x348),target
 im=Image.fromarray(canvas);im.save(P/f'trono_pantalla_{name}_256x224.png');im.resize((768,672),Image.Resampling.NEAREST).save(P/f'trono_pantalla_{name}.png')
 return canvas
idle=render('reposo',0,32)
# Actual volley, advance through frame routine to see the moving projectiles.
c.ram[0x2ab]=1;c.call('boss_fire');c.ram[0x32]=255;c.pc=L['frame']
for j in range(18):
 c.run(L['raster']);c.run(L['frame'])
attack=render('ataque',12,32)
c.ram[0x380:0x390]=bytes(16)
damaged=render('dano',0,0)
assert np.any(idle!=attack) and np.any(damaged!=idle)
print('Trono SAT: idle, crossing volley and damaged core reconstructed from executed code.')
