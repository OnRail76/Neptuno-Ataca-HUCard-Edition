"""Natural-scroll functional regression, with invincibility, no player fire.
Only midboss completion is forced; separate test_revision3.py exercises the actual fight.
No cycle timing or hardware video emulation."""
from pathlib import Path
import json,sys,collections,struct
P=Path(__file__).resolve().parent
exec((P/'test_revision3.py').read_text().split('# midboss, actual')[0])
metrics=[]
for i in list(map(int,sys.argv[1:])) or range(5):
 c=stage(i);c.ram[0xf0a]=1;c.pad=c.directions=255
 counts=collections.Counter(); peak_air=peak_b=peak_line=over_lines=0; frames=0; salvos=collections.Counter(); old=[0]*16; shots=0; previous_heavy=[0]*12; cleared=False
 while frames<3500:
  # Inspect exact SAT shadow produced for state from prior frame.
  ea=c.ram[0x60:0x6c];mode=c.ram[0x80:0x8c];age=c.ram[0x90:0x9c]
  c.pc=S[i]['frame'];c.run(S[i]['raster'],limit=1000000);sat=[c.vram[0x7000+j*4:0x7004+j*4] for j in range(64)]
  assert c.vreg[0]==0x7100
  if c.ram[0x298]==0:
   for j,(a,m,t) in enumerate(zip(ea,mode,age)):
    if not a:continue
    y,x,pat,attr=sat[26+j]
    if m&0x40:
     assert pat in (720,724) and attr==0x180,(i,j,sat[26+j]);assert x==c.ram[0x40+j]+24
    elif m&0x20:assert pat in (710,712) and attr==0x82,(i,j,sat[26+j])
   # Visible line cell demand, diagnostic only (VDC has timing-specific behavior).
   line=[0]*224
   for y,x,p,a in sat:
    y=(y&1023)-64;x=(x&1023)-32
    width=32 if a&0x100 else 16; height={0:16,1:32,2:64,3:64}[(a>>12)&3]
    if x>=256 or x+width<=0:continue
    for z in range(max(y,0),min(y+height,224)):line[z]+=width//16
   peak_line=max(peak_line,max(line));over_lines+=sum(v>16 for v in line)
  c.run(S[i]['frame'],limit=1000000);frames+=1
  if c.ram[0x298]:
   if i==4 and not cleared and c.ram[0x2b4]==1:
    warning(c,4);c.ram[0x2a0:0x2a4]=bytes(4);call(c,4,'boss_update')
    for _ in range(180):call(c,4,'boss_update')
    assert c.ram[0x298]==0 and c.ram[0x2b4]==2
    cleared=True;continue
   if i==4 and c.ram[0x2b4]==2 and c.ram[0x298]==6:break
   assert c.ram[0x298]==1,(i,frames,c.ram[0x298]);break
  ea=c.ram[0x60:0x6c];mode=c.ram[0x80:0x8c];age=c.ram[0x90:0x9c];ha=c.ram[0x380:0x390]
  for a,m,t in zip(ea,mode,age):
   if a and t==1: counts['heavy' if m&0x40 else 'insect' if m&0x20 else 'wedge' if m&0x80 else 'interceptor']+=1
  for j,(a,m,t) in enumerate(zip(ea,mode,age)):
   if a and m&0x40 and c.ram[0x490+j] and c.ram[0x490+j]!=previous_heavy[j]:
    # after same-frame bullet update, identify all newborn fan members by origin and trajectory.
    bx=c.ram[0x40+j];by=c.ram[0x50+j]+8
    fan=[]
    for k in range(16):
     if ha[k] and not old[k]:
      hd=c.ram[0x3a0+k];vd=c.ram[0x3c0+k];xx=c.ram[0x340+k];yy=c.ram[0x360+k]
      if xx==bx+{0:0,1:1,2:-1}.get(hd,99) and yy==by+vd:fan.append((hd,vd))
    assert len(fan) in (3,5),(i,j,t,fan);salvos[len(fan)]+=1
  previous_heavy=list(c.ram[0x490:0x49c])
  peak_air=max(peak_air,sum(bool(v) for v in ea));peak_b=max(peak_b,sum(bool(v) for v in ha));shots+=sum(bool(v) and not prev for v,prev in zip(ha,old));old=list(map(bool,ha))
 assert counts['heavy']==i+2,(i,counts);assert counts['insect']>0;assert sum(salvos[k] for k in (3,5))>0,(i,salvos)
 v=dict(stage=i+1,frames=frames,**counts,salvos=dict(salvos),hostile_new_slots=shots,peak_air=peak_air,peak_bullets=peak_b,peak_visible_cells_per_line=peak_line,lines_over_16_total=over_lines);print(v,flush=True);metrics.append(v)
(P/('air_stats'+'_'.join(sys.argv[1:])+'.json')).write_text(json.dumps(metrics,indent=2))
