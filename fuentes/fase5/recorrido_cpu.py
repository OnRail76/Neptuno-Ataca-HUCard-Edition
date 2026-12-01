"""Full scroll with actual emitted code, no input, forced invulnerability for measurement."""
from smoke_cpu import CPU,L,P,struct,normal_frame
import numpy as np,json
q=CPU();q.run(L['title_frame']);q.pad=0xf7;q.run(L['frame']);q.pad=0xff
road=np.load(P/'road_mask.npy'); groups=json.loads((P/'convoys.json').read_text()); centers=json.loads((P/'turrets.json').read_text())
counts={'air_entries':0,'max_air':0,'max_hostiles':0,'max_ground_tanks':0,'tank_positions':0,'turret_positions':0,'soldier_positions':0}; seen=set()
for frame in range(2872):
 q.ram[0x32]=255 # diagnostic protection only, not a game change
 q.run(L['raster']);assert q.vreg[0]==0x7100,(frame,q.vreg[0]);q.run(L['frame'])
 cam=int.from_bytes(q.ram[0x20:0x22],'little')
 active=[i for i in range(10) if q.ram[0x60+i]]
 counts['air_entries']+=sum(q.ram[0x90+i]==1 for i in active);counts['max_air']=max(counts['max_air'],len(active));counts['max_hostiles']=max(counts['max_hostiles'],sum(bool(v) for v in q.ram[0x380:0x390]))
 tanks=0
 for i in range(10):
  if not q.ram[0x240+i]:continue
  x=q.ram[0x210+i]; y=cam+q.ram[0x220+i]-24
  assert road[y:y+16,x:x+16].all(),(frame,i,x,y)
  if i>=8:
   tanks+=1;counts['tank_positions']+=1;seen.add((q.ram[0x280+i],i))
  else:counts['soldier_positions']+=1
 counts['max_ground_tanks']=max(counts['max_ground_tanks'],tanks)
 for i,(x,y) in enumerate(centers):
  if q.ram[0x430+i]:
   assert q.ram[0x410+i]==x-8 and q.ram[0x420+i]==y-cam+16,(frame,i)
   counts['turret_positions']+=1
assert cam==0 and q.ram[0x298]==6
assert len(seen)==2*len(groups)
counts['tank_units']=len(seen);counts['frames']=2872
(P/'recorrido_stats.json').write_text(json.dumps(counts,indent=2));print('FULL SCROLL:',counts)
