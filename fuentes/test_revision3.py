"""Functional tests of emitted HuC6280 ROM. Not a timing/video emulator."""
from pathlib import Path
import json,struct
import numpy as np
P=Path(__file__).resolve().parent
ns={'__file__':str(P/'test_campaign.py')};exec((P/'test_campaign.py').read_text().split('c=boot();title(c);')[0],ns)
CPU,S,H=ns['CPU'],ns['S'],ns['H']
def stage(i):
 c=ns['boot']();
 if i==0:
  ns['title'](c);c.pad=0xf7;c.pc=S[0]['title_pad'];c.run(S[0]['frame'],limit=1000000);return c
 c.ram[0xf09]=i;c.ram[0xf05]=3;c.ram[0xf0a]=1;c.mpr[2]=105;c.pc=H['dispatch'];c.run(S[i]['frame'],limit=1000000);return c
def call(c,i,n):c.stack=[];c.pc=S[i][n];c.run(limit=1000000)
def frame(c,i):
 c.pc=S[i]['frame'];c.run(S[i]['raster'],limit=1000000);assert c.vreg[0]==0x7100,(i,hex(c.vreg[0]));c.run(S[i]['frame'],limit=1000000)
def warning(c,i):
 for _ in range(120):c.pc=S[i]['frame'];c.run(S[i]['event_warning'],limit=1000000);c.run(S[i]['frame'],limit=1000000)
 assert c.ram[0x298]==2
 for _ in range(24):frame(c,i)
 assert c.ram[0x298]==3
# midboss, actual camera threshold, warning swap, paused camera and exact original art.
c=stage(4);c.ram[0x20:0x22]=struct.pack('<H',1437);frame(c,4);assert c.ram[0x298]==1 and c.ram[0x2b4]==1 and c.ram[0x2a0:0x2a4]==bytes([20]*4)
warning(c,4);assert int.from_bytes(c.ram[0x20:0x22],'little')==1436
assert bytes().join(struct.pack('<H',x) for x in c.vram[0x6200:0x6b00])==(P/'fase2'/'rc_art.bin').read_bytes()[:4608]
assert c.vce[336:352]==list(struct.unpack('<16H',(P/'fase2'/'rodas_palette.bin').read_bytes()))
assert c.ram[0x5d0:0x5d8]==bytes([88,108,132,151,37,53,53,37])
c.ram[0x299]=31;c.ram[0x380:0x390]=bytes(16);call(c,4,'boss_update');assert sum(bool(v) for v in c.ram[0x380:0x390])==8
print('RODAS II mid-stage: exact art/palette, frozen camera, radial 8-shot attack OK',flush=True)
for i,(x,y) in enumerate([(88,37),(108,53),(132,53),(151,37)]):
 for _ in range(20):
  c.ram[0x320:0x329]=bytes(9);c.ram[0x320]=1;c.ram[0x300]=x;c.ram[0x310]=c.ram[0x29a]+y;call(c,4,'boss_update')
 assert c.ram[0x2a0+i]==0,(i,c.ram[0x2a0:0x2a4])
assert c.ram[0x298]==4
for _ in range(180):call(c,4,'boss_update')
assert c.ram[0x298]==0 and c.ram[0x2b4]==2 and c.ram[0x291]==0
frame(c,4);assert int.from_bytes(c.ram[0x20:0x22],'little')==1435
# Final arrival, restore art, palette, original HP, bullet colors and original module data.
c.ram[0x20:0x22]=b'\1\0';frame(c,4);assert c.ram[0x298]==6
for _ in range(180):frame(c,4)
assert c.ram[0x298]==1;warning(c,4);assert c.ram[0x2b4]==3 and c.ram[0x2a0:0x2a4]==bytes([40]*4) and c.ram[0x2b2]==32
assert bytes().join(struct.pack('<H',x) for x in c.vram[0x6200:0x6b00])==(P/'fase5'/'rc_art.bin').read_bytes()[:4608]
assert c.ram[0x5d0:0x5d8]==bytes([86,106,134,154,55,56,56,55])
assert c.vce[336:352]==list(struct.unpack('<16H',(P/'fase5'/'trono_palette.bin').read_bytes()))
print('RODAS II: 80 diagnostic hits, destruction, camera resumes, final Trono reload and all five HPs OK',flush=True)
# France: exact SAT removal in next shadow frame; no beam patterns left in SAT.
f=stage(3);f.ram[0x298]=3;f.ram[0x29a]=36;f.ram[0x2b3]=24
f.pc=S[3]['frame'];f.run(S[3]['raster']);sat=[f.vram[0x7000+i*4:0x7004+i*4] for i in range(64)];assert sum(v[2]==0x370 for v in sat)==2
f.ram[0x2b3]=0;f.pc=S[3]['frame'];f.run(S[3]['raster']);sat=[f.vram[0x7000+i*4:0x7004+i*4] for i in range(64)];assert not any(v[2]==0x370 for v in sat);assert sat[26:28]==[[1023,1023,0,0]]*2,sat[26:28]
print('Eiffel: two beam entries fully cleared and displaced beyond display after attack',flush=True)
# France and Syria actual sprite geometry on authored BAT terrain, all turret centers.
for i in (2,3):
 c=stage(i);d=P/f'fase{i+1}';centers=json.loads((d/'turrets.json').read_text());count=0
 for j,(x,y) in enumerate(centers):
  cam=max(0,y-100);c.ram[0x20:0x22]=struct.pack('<H',cam);c.ram[0x380:0x390]=bytes(16);call(c,i,'turret_update')
  if c.ram[0x430+j]:
   assert c.ram[0x410+j]==x-8 and c.ram[0x420+j]==y-cam+16,(i,j)
   count+=1
 assert count==15,count
 print(f'Phase {i+1}: {count} turret world anchors checked against source map coordinates',flush=True)
# Distinct first 3 boss volleys, origin from surviving modules.
for i in range(3):
 c=stage(i);c.ram[0x298]=3;c.ram[0x29a]=36;c.ram[0x2a0:0x2a4]=bytes([32]*4);counts=[];vels=[]
 for j in (0,1):
  c.ram[0x2ab]=j;c.ram[0x380:0x390]=bytes(16);call(c,i,'boss_fire');entries=[(c.ram[0x340+k],c.ram[0x360+k],c.ram[0x3a0+k],c.ram[0x3c0+k]) for k in range(16) if c.ram[0x380+k]];counts.append(len(entries));vels.append(entries)
 assert counts==([3,2],[5,8],[2,3])[i],(i,counts)
 print('Boss',i+1,'volley counts',counts,'directions',vels,flush=True)
