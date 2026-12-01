"""Compare NORMAL to the unmodified V1.2 ROM and symbols (from its project ZIP)."""
from pathlib import Path
import sys,zipfile,json,struct
P=Path(__file__).resolve().parent
exec((P/'test_revision3.py').read_text().split('# midboss, actual')[0])
with zipfile.ZipFile(sys.argv[1]) as z:
 prefix=next(n[:-len('campaign_symbols.json')] for n in z.namelist() if n.endswith('/campaign_symbols.json'))
 oldrom=z.read(prefix+'NEPTUNO_ATACA_PCE_V1.2.pce');oldm=json.loads(z.read(prefix+'campaign_symbols.json'))
oldS=[x['symbols'] for x in oldm['stages']];oldH=oldm['helper'];g=CPU.r.__globals__;newrom=g['ROM']
def oldstage(i):
 c=CPU();c.run(oldS[0]['title_frame'],limit=1000000)
 if i==0:
  c.pc=oldS[0]['title_pad'];c.run(oldS[0]['title_frame'],limit=1000000);c.pad=0xf7;c.pc=oldS[0]['title_pad'];c.run(oldS[0]['frame'],limit=1000000)
 else:
  c.ram[0xf09]=i;c.ram[0xf05]=3;c.ram[0xf0a]=1;c.mpr[2]=105;c.pc=oldH['dispatch'];c.run(oldS[i]['frame'],limit=1000000)
 return c
for i in range(5):
 g['ROM']=oldrom;a=oldstage(i);g['ROM']=newrom;b=stage(i)
 for c in (a,b):c.pad=c.directions=255;c.ram[0xf0a]=1;c.ram[0x20:0x22]=struct.pack('<H',([9,9,9,10,10][i]+1)*256-12)
 for f in range(420):
  # identical input, including a few direction changes and firing
  for c,rom,sym in [(a,oldrom,oldS),(b,newrom,S)]:
   g['ROM']=rom;c.ram[0x32]=255;c.pad=0xfe if f%45<20 else 255;c.directions=0xfd if f%120<20 else 0xf7 if f%120<40 else 255
   c.pc=sym[i]['frame'];c.run(sym[i]['raster'],limit=1000000);c.run(sym[i]['frame'],limit=1000000)
  assert a.ram[:0x600]==b.ram[:0x600],(i,f,[(hex(j),x,y) for j,(x,y) in enumerate(zip(a.ram[:0x600],b.ram[:0x600])) if x!=y][:10])
  assert a.vram[:0x5000]==b.vram[:0x5000] and a.vram[0x5400:]==b.vram[0x5400:] and a.vce==b.vce,(i,f)
 print('Phase',i+1,': 420 frames NORMAL vs V1.2 identical gameplay RAM, map/SAT/VRAM and palettes',flush=True)
g['ROM']=newrom
assert oldrom[106*8192:112*8192]==newrom[106*8192:112*8192]
assert oldrom[105*8192+0x800:106*8192]==newrom[105*8192+0x800:106*8192]
print('Final and PSG banks identical',flush=True)
