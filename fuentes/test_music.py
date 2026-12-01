from pathlib import Path
import json, struct
from music_psg import TRACKS, PERIOD, VOL, KICK, KICKVOL, SNAREVOL, HATVOL, WAVE, STEPS
P=Path(__file__).resolve().parent
s=(P/'test_campaign.py').read_text().split('c=boot();title(c);')[0];exec(s)
class TraceCPU(CPU):
 def __init__(self):
  super().__init__();self.channels=[dict(period=0,control=0,noise=0,pan=0,wave=[]) for _ in range(6)];self.channel=0;self.master=0;self.writes=[]
 def w(self,a,v):
  if 0x800<=a<=0x807 and self.mpr[0]==255:
   v&=255;self.writes.append((a,v))
   if a==0x800:self.channel=v%6
   elif a==0x801:self.master=v
   else:
    c=self.channels[self.channel]
    if a==0x802:c['period']=(c['period']&0xf00)|v
    if a==0x803:c['period']=(c['period']&255)|((v&15)<<8)
    if a==0x804:
     c['control']=v
     if v==0x40:c['wave']=[]
    if a==0x805:c['pan']=v
    if a==0x806 and not c['control']&0x80:c['wave'].append(v&31)
    if a==0x807:c['noise']=v
  super().w(a,v)
 def music_call(self,addr):
  self.pc=addr;self.stack=[];self.run(limit=5000)

c=TraceCPU();c.run(S[0]['title_frame'],limit=1000000);title(c);c.pad=0xf7;c.pc=S[0]['title_pad'];c.run(S[0]['frame'],limit=1000000);assert c.mpr[2]==105
assert c.channels[5]['wave']==WAVE
traces=[]
for theme in range(6):
 c.ram[0xf09]=min(4,theme);c.ram[0x298]=3 if theme==5 else 0;c.ram[0xf12]=255
 frames=[]
 for n in range(STEPS*6):
  c.music_call(0x4900); step,k=divmod(n,6)
  for v,ch in enumerate([3,2,5]):
   note=TRACKS[theme][v][step];q=c.channels[ch]
   if note:assert q['period']==PERIOD[note] and q['control']==(0x80|VOL[v][k]),(theme,n,ch,q,note)
   else:assert q['control']==0
  dr=TRACKS[theme][3][step];q=c.channels[4]
  if dr==1:assert q['period']==KICK[k] and q['control']==0x80|KICKVOL[k] and q['noise']==0
  elif dr==2:assert q['noise']==0x95 and q['control']==0x80|SNAREVOL[k]
  elif dr==3:assert q['noise']==0x9e and q['control']==0x80|HATVOL[k]
  else:assert q['control']==0
  frames.append([dict(q) for q in c.channels])
 assert c.ram[0xf10:0xf12]==bytes(2)
 traces.append(frames)
 print('Theme',theme+1,'all 1152 frames and loop verified')
# effect priority: driver must never write PSG registers for a channel occupied by an effect.
for timer,channels in [(0xf2,{2,4}),(0xf3,{3,5})]:
 c.ram[timer]=8;c.writes=[];c.music_call(0x4900);assert not any(a==0x800 and v in channels for a,v in c.writes);c.ram[timer]=0
print('FX priority and uninterrupted melody/bass during ordinary explosions verified')
# natural frame path verifies hook runs in all 5 stage banks, and music resumes after warning.
c=TraceCPU();c.run(S[0]['title_frame'],limit=1000000);title(c);c.pad=0xf7;c.pc=S[0]['title_pad'];c.run(S[0]['frame'],limit=1000000)
for i in range(5):
 c.pad=255;c.ram[0xf0a]=1;c.ram[0xf10]=0;c.ram[0xf11]=0;c.ram[0xf12]=255
 for f in range(20):
  c.pc=S[i]['frame'];c.run(S[i]['raster'],limit=1000000);c.run(S[i]['frame'],limit=1000000)
 assert c.ram[0xf12]==i and c.ram[0xf11]==3 and c.ram[0xf10]==2,(i,c.ram[0xf10:0xf13]);assert c.mpr[2]==105
 if i<4:
  c.ram[0x291]=2;c.ram[0x2ae]=1;c.pc=S[i]['death_update'];c.run(S[i+1]['frame'],limit=1000000)
print('Music called by 100 natural gameplay frames across all five stages')
(P/'music_trace.json').write_text(json.dumps(traces,separators=(',',':')))
