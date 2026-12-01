"""Direct functional tests of the new actor code: SAT geometry, collision and salvo reservation."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'test_revision3.py').read_text().split('# midboss, actual')[0])
for i in range(5):
 c=stage(i);c.ram[0xf0a]=1;c.mpr[2]=112+i
 # Existing player body cannot collide; no scheduled spawn.
 c.ram[0x2e]=60;c.ram[0x60]=1;c.ram[0x40]=112;c.ram[0x50]=60;c.ram[0x80]=0x40;c.ram[0x90]=10;c.ram[0x70]=8+i
 for n in range(8+i):
  c.ram[0x2e]=60;c.ram[0x320:0x329]=bytes(9);c.ram[0x320]=1;c.ram[0x300]=127;c.ram[0x310]=c.ram[0x50]+1
  call(c,i,'air_update');assert c.ram[0x70]==7+i-n,(i,n,c.ram[0x70])
  assert bool(c.ram[0x60])==(n<7+i)
 assert c.ram[0x2a8:0x2ab]==bytes([0x25,0,0]);assert c.ram[0xc0]>0
 # Saturation must not overwrite live bullets, or mark fan as emitted if none fit.
 c.ram[0x60]=1;c.ram[0x70]=8+i;c.ram[0x40]=112;c.ram[0x50]=60;c.ram[0x80]=0x40;c.ram[0x90]=39;c.ram[0x490]=0;c.ram[0x380:0x390]=bytes([1]*16);c.ram[0x360:0x370]=bytes([70]*16);c.ram[0x3c0:0x3d0]=bytes([2]*16);c.ram[0x2e]=60
 call(c,i,'air_update');assert c.ram[0x490]==0
 c.ram[0x380:0x390]=bytes(16);c.ram[0x2e]=60
 call(c,i,'air_update');assert c.ram[0x490]==1;assert sum(bool(v) for v in c.ram[0x380:0x390])==(3 if i<2 else 5)
 c.ram[0x380:0x390]=bytes(16);c.ram[0x2e]=60
 call(c,i,'air_update');assert not any(c.ram[0x380:0x390]) # no repeated salvo in same window
 # Insect travels right and switches direction at its own age 32, no wrap.
 c.ram[0x60]=1;c.ram[0x70]=2;c.ram[0x40]=60;c.ram[0x50]=40;c.ram[0x80]=0x20;c.ram[0x90]=30;c.ram[0x2e]=60
 call(c,i,'air_update');assert c.ram[0x40]==62
 call(c,i,'air_update');assert c.ram[0x40]==60
 print(f'Phase {i+1}: heavy flank collision, HP and award; full pool retry, exact fan, no duplicates; insect reversal OK',flush=True)
