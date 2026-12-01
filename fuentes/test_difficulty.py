"""Verify difficulty menu and exact 50% / 70% gating in emitted HuC6280 machine code.
Diagnostic runs with invulnerable cockpit: not a video/timing emulator."""
from pathlib import Path
import json,sys,struct,collections
P=Path(__file__).resolve().parent
exec((P/'test_revision3.py').read_text().split('# midboss, actual')[0])
# Menu: choose FÁCIL with a right edge; holding does not repeat; left toggles back.
c=ns['boot']();ns['title'](c);assert c.ram[0xf0d]==0
normal=c.vram[18*64+6:18*64+26];ns['title'](c,0xfd);assert c.ram[0xf0d]==1
easy=c.vram[18*64+6:18*64+26];assert normal!=easy and normal[0]==0x3526 and easy[-1]==0x3526,(normal,easy)
ns['title'](c,0xfd);assert c.ram[0xf0d]==1
ns['title'](c);ns['title'](c,0xf7);assert c.ram[0xf0d]==0
ns['title'](c);ns['title'](c,0xfd);ns['title'](c);c.pad=0xf7;c.pc=S[0]['title_pad'];c.run(S[0]['frame'],limit=1000000);assert c.ram[0xf0d]==1
for i in range(4):
 c.ram[0x291]=2;c.ram[0x2ae]=1;c.pc=S[i]['death_update'];c.run(S[i+1]['frame'],limit=1000000);assert c.ram[0xf0d]==1
print('Menu, held direction, RUN and difficulty persistence across all phases: OK',flush=True)
# Existing secret selector works while easy is selected.
c=ns['boot']();ns['title'](c);ns['title'](c,0xfd);ns['title'](c)
for _ in range(2):ns['title'](c,0xfb);ns['title'](c)
ns['title'](c,pad=0xf7);assert c.ram[0xf03]==1 and c.ram[0xf0a]==1 and c.ram[0xf0d]==1
ns['title'](c);ns['title'](c,0xf7);ns['title'](c);c.pad=0xf7;c.pc=S[0]['title_pad'];c.run(S[4]['frame'],limit=1000000);assert c.mpr[7]==84 and c.ram[0xf0d]==1
print('Easy + secret selector + invincibility: OK',flush=True)

def monitored(i,mode):
 c=stage(i);c.ram[0xf0d]=mode;c.ram[0xf0e]=0;c.ram[0xf0f]=0;c.ram[0xf0a]=1;c.pad=c.directions=255
 log=[];old=c.w
 def write(a,v):
  if 0x2380<=a<0x2390 and v in (1,128):log.append((a,v))
  old(a,v)
 c.w=write;return c,log

def compare(a,b,rate=5):
 assert [p for p,v in a]==[p for p,v in b],(len(a),len(b))
 assert all(v==1 for p,v in a)
 assert all(v==(1 if (j+1)*rate//10 > j*rate//10 else 128) for j,(p,v) in enumerate(b))
 return len(a),sum(v==1 for p,v in b)

# Direct gate, renderer and collision tests in each stage, including the ghost's actual trajectory.
for i in range(5):
 c,log=monitored(i,1);c.ram[0xf0a]=0;c.ram[0x32]=0;c.ram[0x22]=112;c.ram[0x23]=176
 c.x=0;call(c,i,'difficulty_bullet');assert c.ram[0x380]==128
 c.ram[0x340]=121;c.ram[0x360]=182;c.ram[0x3a0]=0;c.ram[0x3c0]=2
 c.pc=S[i]['frame'];c.run(S[i]['raster'],limit=1000000)
 assert c.vram[0x7004:0x7006]==[0,0],c.vram[0x7004:0x7008]
 c.mpr[2]=112+i;c.x=0;call(c,i,'hostile_loop');assert c.ram[0x360]==184 and c.ram[0x380]==128 and c.ram[0x31]==3
 c.x=0;call(c,i,'difficulty_bullet');assert c.ram[0x380]==1
 c.ram[0x360]=182;c.x=0;call(c,i,'hostile_loop');assert c.ram[0x31]==2 and c.ram[0x380]==0
 print('Phase',i+1,'ghost invisible, moves, cannot hit; live bullet damages normally',flush=True)

# Representative natural gameplay window around heavy appearances, matched camera/input.
# Full runs may be invoked with `python test_difficulty.py full`.
for i in range(5):
 a,la=monitored(i,0);b,lb=monitored(i,1)
 frames=3500 if 'full' in sys.argv else 420
 if frames<1000:
  # first heavy spawn threshold plus normal waves, preserving identical initial state
  start=([9,9,9,10,10][i]+1)*256-12
  for c in (a,b):c.ram[0x20:0x22]=struct.pack('<H',start)
 for _ in range(frames):
  for c in (a,b):c.ram[0x32]=255;frame(c,i)
  assert a.ram[0x298]==b.ram[0x298]
  if a.ram[0x298]:
   if 'full' in sys.argv and i==4 and a.ram[0x2b4]==1:
    for c in (a,b):
     warning(c,i);c.ram[0x2a0:0x2a4]=bytes(4);call(c,i,'boss_update')
     for _ in range(180):call(c,i,'boss_update')
     assert c.ram[0x298]==0 and c.ram[0x2b4]==2
    continue
   break
  assert a.ram[0x40:0xa0]==b.ram[0x40:0xa0]
  assert a.ram[0x340:0x380]==b.ram[0x340:0x380]
  assert [bool(x) for x in a.ram[0x380:0x390]]==[bool(x) for x in b.ram[0x380:0x390]]
 n,m=compare(la,lb);assert n>0 and m==n//2
 print('Phase',i+1,'natural update emissions NORMAL/EASY',n,m,flush=True)
# Boss fire calls: actual pattern emitter, including both Barcelona forms.
for i in range(5):
 for form in ([1,3] if i==4 else [0]):
  a,la=monitored(i,0);b,lb=monitored(i,1)
  for c in (a,b):
   c.ram[0x298]=3;c.ram[0x29a]=36;c.ram[0x2a0:0x2a4]=bytes([32]*4);c.ram[0x2b2]=0 if form==1 else 32;c.ram[0x2b4]=form;c.ram[0x32]=255
   if i>=3:c.mpr[3]=i*21+20
  for k in range(12):
   for c in (a,b):
    c.ram[0x380:0x390]=bytes(16);c.ram[0x29b]=k;c.ram[0x2ab]=k
    if form==1:
     c.ram[0x299]=31 if k%2==0 else 7
     call(c,i,'mid_alive')
    else:call(c,i,'boss_fire')
  n,m=compare(la,lb,7);assert n>0 and m==n*7//10
  print('Boss',i+1,'form',form,'NORMAL/EASY emissions',n,m,flush=True)
