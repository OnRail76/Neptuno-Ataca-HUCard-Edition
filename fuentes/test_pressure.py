from pathlib import Path
import json,sys
P=Path(__file__).parent
exec((P/'test_revision3.py').read_text().split('# midboss, actual')[0])
metrics=[]
for i in (list(map(int,sys.argv[1:])) or range(5)):
 c=stage(i);c.ram[0xf0a]=1;c.pad=c.directions=255
 air=shots=frames=peak=peakb=0;totalair=totalb=0;old=[False]*16
 while frames<3000:
  frame(c,i);frames+=1
  if c.ram[0x298]:break
  ea=c.ram[0x60:0x6c];age=c.ram[0x90:0x9c];ha=c.ram[0x380:0x390]
  air+=sum(bool(a) and t==1 for a,t in zip(ea,age));peak=max(peak,sum(bool(v) for v in ea));peakb=max(peakb,sum(bool(v) for v in ha));totalair+=sum(bool(v) for v in ea);totalb+=sum(bool(v) for v in ha)
  shots+=sum(bool(v) and not prev for v,prev in zip(ha,old));old=list(map(bool,ha))
 assert c.ram[0x298] in (1,6),(i,frames,c.ram[0x298]);v=dict(stage=i+1,frames=frames,air_entries=air,hostile_new_slots=shots,peak_air=peak,peak_bullets=peakb,mean_air=round(totalair/frames,2),mean_bullets=round(totalb/frames,2));print(v,flush=True);metrics.append(v)
(P/('pressure_stats'+'_'.join(sys.argv[1:])+'.json')).write_text(json.dumps(metrics,indent=2))
