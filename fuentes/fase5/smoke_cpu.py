"""Functional instruction harness for this ROM. Not a cycle-accurate PCE emulator.
Emulates the used HuC6280 instruction subset, MPR mapping, VRAM ports and pad.
Directly exercises emitted machine code; no video/raster/audio timing claims.
"""
from pathlib import Path
import json,struct
P=Path(__file__).parent
ROM=(P/'NEPTUNO_ATACA_PCE_BARCELONA_RC3.pce').read_bytes(); L=json.loads((P/'symbols.json').read_text())
class CPU:
 def __init__(self):
  self.mpr=[0]*8;self.ram=bytearray(8192);self.vram=[0]*32768;self.vreg=[0]*32;self.sel=0;self.a=self.x=self.y=0;self.c=self.z=self.n=self.d=0;self.pc=L['reset'];self.stack=[];self.pad=0xff;self.port=0;self.steps=0;self.vce=[0]*512;self.vceaddr=0
 def r(self,a):
  a&=65535;b=self.mpr[a>>13];o=a&8191
  if b==0xf8:return self.ram[o]
  if b==0xff:
   if o==0:return 0x24
   if o==0x1000:return 0xff if self.port&1 else self.pad
   return 0
  return ROM[(b*8192+o)%len(ROM)]
 def w(self,a,v):
  a&=65535;v&=255;b=self.mpr[a>>13];o=a&8191
  if b==0xf8:self.ram[o]=v
  elif b==0xff:
   if o==0:self.sel=v&31
   elif o in (2,3):
    if self.sel==2:
     p=self.vreg[0]&32767
     if o==2:self.vram[p]=(self.vram[p]&0xff00)|v
     else:self.vram[p]=(self.vram[p]&255)|(v<<8);self.vreg[0]=(self.vreg[0]+1)&65535
    elif o==2:self.vreg[self.sel]=(self.vreg[self.sel]&0xff00)|v
    else:self.vreg[self.sel]=(self.vreg[self.sel]&255)|(v<<8)
   elif o==0x402:self.vceaddr=(self.vceaddr&256)|v
   elif o==0x403:self.vceaddr=(self.vceaddr&255)|((v&1)<<8)
   elif o==0x404:self.vce[self.vceaddr]=(self.vce[self.vceaddr]&256)|v
   elif o==0x405:
    self.vce[self.vceaddr]=(self.vce[self.vceaddr]&255)|((v&1)<<8);self.vceaddr=(self.vceaddr+1)&511
   elif o==0x1000:self.port=v
 def f(self):v=self.r(self.pc);self.pc=(self.pc+1)&65535;return v
 def fw(self):a=self.f();return a|(self.f()<<8)
 def nz(self,v):v&=255;self.z=int(v==0);self.n=v>>7;return v
 def addr(self,m):
  if m=='z':return 0x2000+self.f()
  if m=='zx':return 0x2000+((self.f()+self.x)&255)
  if m=='a':return self.fw()
  if m=='ax':return (self.fw()+self.x)&65535
  if m=='ay':return (self.fw()+self.y)&65535
  if m=='iy':p=self.f();return (self.r(0x2000+p)+(self.r(0x2000+((p+1)&255))<<8)+self.y)&65535
  raise AssertionError(m)
 def run(self,stop=None,limit=200000):
  for _ in range(limit):
   if self.pc==stop:return
   old=self.pc;op=self.f();self.steps+=1
   if op in LOAD:
    reg,m=LOAD[op];v=self.f() if m=='i' else self.r(self.addr(m));setattr(self,reg,self.nz(v))
   elif op in STORE:
    reg,m=STORE[op];self.w(self.addr(m),getattr(self,reg) if reg else 0)
   elif op in ALU:
    f,m=ALU[op];v=self.f() if m=='i' else self.r(self.addr(m));a=self.a
    if f=='adc':
     if self.d:
      q=(a&15)+(v&15)+self.c;carry=q>9;q=q+6 if carry else q;hi=(a>>4)+(v>>4)+carry;self.c=int(hi>9);hi=hi+6 if self.c else hi;self.a=self.nz((hi<<4)|(q&15))
     else:q=a+v+self.c;self.c=int(q>255);self.a=self.nz(q)
    elif f=='sbc':q=a-v-(1-self.c);self.c=int(q>=0);self.a=self.nz(q)
    elif f=='cmp':self.c=int(a>=v);self.nz(a-v)
    elif f=='and':self.a=self.nz(a&v)
    elif f=='ora':self.a=self.nz(a|v)
    elif f=='eor':self.a=self.nz(a^v)
   elif op in MEM:
    delta,m=MEM[op];p=self.addr(m);self.w(p,self.nz(self.r(p)+delta))
   elif op in (0x03,0x13,0x23):self.w({3:0,19:2,35:3}[op],self.f())
   elif op==0x53:
    m=self.f()
    for i in range(8):
     if m&(1<<i):self.mpr[i]=self.a
   elif op in (0xe3,0x73):
    a,b,n=self.fw(),self.fw(),self.fw()
    for i in range(n or 65536):self.w(b+(i&1 if op==0xe3 else i),self.r(a+i))
   elif op in (0xf0,0xd0,0x90,0xb0,0x10,0x30,0x80):
    d=self.f();cond={0xf0:self.z,0xd0:not self.z,0x90:not self.c,0xb0:self.c,0x10:not self.n,0x30:self.n,0x80:True}[op]
    if cond:self.pc=(self.pc+(d if d<128 else d-256))&65535
   elif op==0x4c:self.pc=self.fw()
   elif op==0x20:a=self.fw();self.stack.append(self.pc);self.pc=a
   elif op==0x60:
    if not self.stack:return
    self.pc=self.stack.pop()
   elif op in (0xda,0x5a,0x48):self.stack.append({0xda:self.x,0x5a:self.y,0x48:self.a}[op])
   elif op in (0xfa,0x7a,0x68):setattr(self,{0xfa:'x',0x7a:'y',0x68:'a'}[op],self.nz(self.stack.pop()))
   elif op in (0x18,0x38):self.c=int(op==0x38)
   elif op in (0xd8,0xf8):self.d=int(op==0xf8)
   elif op in (0x0a,0x4a,0x2a):
    a=self.a;v=(a<<1) if op==0x0a else (a>>1) if op==0x4a else ((a<<1)|self.c);self.c=(a&1) if op==0x4a else (a>>7);self.a=self.nz(v)
   elif op in (0xe8,0xca,0xc8,0x88):r='x' if op in (0xe8,0xca) else 'y';setattr(self,r,self.nz(getattr(self,r)+(1 if op in (0xe8,0xc8) else -1)))
   elif op in (0xaa,0xa8,0x8a,0x98):dest,src={0xaa:('x','a'),0xa8:('y','a'),0x8a:('a','x'),0x98:('a','y')}[op];setattr(self,dest,self.nz(getattr(self,src)))
   elif op in (0xe0,0xc0):a=self.x if op==0xe0 else self.y;v=self.f();self.c=int(a>=v);self.nz(a-v)
   elif op in (0x78,0xd4,0x9a,0xea):pass
   else:raise AssertionError(f'Unsupported opcode {op:02x} at {old:04x}')
  raise AssertionError(f'Instruction budget exhausted at {self.pc:04x}, target {stop}')
 def call(self,n):self.stack=[];self.pc=L[n];self.run()
LOAD={};STORE={};ALU={};MEM={}
for reg,ops in [('a',[(0xa9,'i'),(0xa5,'z'),(0xad,'a'),(0xb5,'zx'),(0xbd,'ax'),(0xb9,'ay'),(0xb1,'iy')]),('x',[(0xa2,'i'),(0xa6,'z'),(0xae,'a')]),('y',[(0xa0,'i'),(0xa4,'z'),(0xac,'a')])]:
 for op,m in ops:LOAD[op]=(reg,m)
for reg,ops in [('a',[(0x85,'z'),(0x8d,'a'),(0x95,'zx'),(0x9d,'ax'),(0x99,'ay')]),('x',[(0x86,'z'),(0x8e,'a')]),('y',[(0x84,'z'),(0x8c,'a')]),(None,[(0x64,'z'),(0x74,'zx'),(0x9c,'a'),(0x9e,'ax')])]:
 for op,m in ops:STORE[op]=(reg,m)
for f,ops in [('adc',[(0x69,'i'),(0x65,'z'),(0x6d,'a'),(0x7d,'ax')]),('sbc',[(0xe9,'i'),(0xe5,'z'),(0xed,'a'),(0xfd,'ax'),(0xf9,'ay')]),('cmp',[(0xc9,'i'),(0xc5,'z'),(0xcd,'a'),(0xdd,'ax')]),('and',[(0x29,'i')]),('ora',[(0x09,'i'),(0x05,'z'),(0x0d,'a')]),('eor',[(0x49,'i'),(0x45,'z')])]:
 for op,m in ops:ALU[op]=(f,m)
for d,ops in [(1,[(0xe6,'z'),(0xf6,'zx'),(0xee,'a'),(0xfe,'ax')]),(-1,[(0xc6,'z'),(0xd6,'zx'),(0xce,'a'),(0xde,'ax')])]:
 for op,m in ops:MEM[op]=(d,m)
# Boot title, test visible sparkle, then RUN into game without modifying program code.
c=CPU();c.run(L['title_frame']);assert c.vreg[5]==0xc8
for i in range(18):
 c.pc=L['title_frame'];c.run(L['title_pad']);assert c.vreg[0]==0x7004
c.pad=0xf7;c.run(L['frame']);assert c.ram[0x31]==3 and c.ram[0x20]==56 and c.ram[0x21]==11
# Simulate a frame and check all 64 entries written exactly, no overrun of SAT.
c.pad=0xfe;c.pc=L['frame'];c.run(L['raster']);assert c.vreg[0]==0x7100,hex(c.vreg[0]);c.run(L['frame']);print('BOOT, title sparkle, RUN and full game frame: OK')
# Test death machine code + reappearance, count exactly 30 updates and 120 protected frames.
c.call('hurt');assert c.ram[0x290]==30 and c.ram[0x31]==2 and c.ram[0xf3]==19
for i in range(29):c.call('death_update');assert c.ram[0x290]==29-i and c.ram[0x32]==255
c.call('death_update');assert c.ram[0x290]==0 and c.ram[0x32]==121 and c.ram[0x22]==112 and c.ram[0x23]==176
# Full actual game updates, no incoming hits in this controlled test.
for i in range(120):
 c.pc=L['enemy_done'];c.run(L['frame']);assert c.ram[0x32]==120-i
c.pc=L['enemy_done'];c.run(L['frame']);assert c.ram[0x32]==0
print('DEATH: 30-frame pause, 120 protected frames after respawn: OK')
# Triple laser: actual new_shot emitter, one straight and two divergent blue shots.
c.ram[0x292]=2;c.ram[0x320:0x329]=bytes(9)
for d,o in [(0,8),(255,1),(1,15)]:c.ram[0x2a7]=d;c.a=o;c.call('new_shot')
assert list(c.ram[0x320:0x323])==[2,2,2] and list(c.ram[0x330:0x333])==[0,255,1]
print('WEAPON 3: three independent blue lasers, straight and spread: OK')
# Turret center follows camera; test the exact first center and its sprite origin.
tx,ty=json.loads((P/'turrets.json').read_text())[0];cam=ty-49;c.ram[0x20:0x22]=struct.pack('<H',cam);c.ram[0x298]=0;c.call('turret_update');assert c.ram[0x430]==1 and c.ram[0x410]==tx-8 and c.ram[0x420]==65,(c.ram[0x410],c.ram[0x420])
print('TURRET: exact world position and camera-relative sprite anchor: OK')
# RC2 reward distribution: no repair at full lives, 2 offers per phase, 24 kills apart.
q=CPU();q.run(L['title_frame']);q.pad=0xf7;q.run(L['frame'])
for level in (0,1):
 for _ in range(5):q.call('award');assert q.ram[0x293]==0
 q.call('award');assert q.ram[0x293]==1 and q.ram[0x296]==0
 q.ram[0x293]=0;q.ram[0x292]=level+1
for _ in range(100):q.call('award');assert q.ram[0x293]==0
assert q.ram[0x297]==24 and q.ram[0x2b0]==0
q.ram[0x31]=2;q.call('award');assert q.ram[0x293]==1 and q.ram[0x296]==1 and q.ram[0x2b0]==1
# Pick up the first life via real collision.
q.ram[0x294]=q.ram[0x22]+8;q.ram[0x295]=q.ram[0x23]+7;q.call('item_update');assert q.ram[0x31]==3 and q.ram[0x293]==0
q.ram[0x31]=1
for _ in range(23):q.call('award');assert q.ram[0x293]==0
q.call('award');assert q.ram[0x293]==1 and q.ram[0x2b0]==2
q.ram[0x293]=0
for _ in range(300):q.call('award');assert q.ram[0x293]==0
print('RC2 REWARDS: 2 weapon upgrades, no repairs at full life, 24 kills minimum between repair offers, 2 offers maximum per phase: OK')
# Verify actual HUD cells and absence of boss health writes.
h=json.loads((P/'hud_layout.json').read_text());q.ram[0x31]=2;q.ram[0x2a8:0x2ab]=bytes([0x75,0x12,0x00]);q.pc=L['frame'];q.run(L['raster'])
assert q.vram[116:119]==[0x1500+h['life_on']]*2+[0x1500+h['life_off']]
assert q.vram[106:112]==[0x1500+h['chars'].index(ch) for ch in '001275']
assert q.vram[160:192]==[0x1500+i for i in h['rows'][2]]
assert 'boss_bar' not in L
print('RC2 HUD: live score and life icons, no boss health routine: OK')
# Reconstruct HUD from the actual VRAM state, not from an artwork mockup.
from PIL import Image
pal=struct.unpack_from('<16H',ROM,0xee00)
colors=[((v>>3&7)*255//7,(v>>6&7)*255//7,(v&7)*255//7) for v in pal]
image=Image.new('RGB',(256,24))
for ty in range(3):
 for tx in range(32):
  idx=q.vram[ty*64+32+tx]&0xfff
  assert 0x500<=idx<0x540
  pattern=b''.join(struct.pack('<H',w) for w in q.vram[idx*16:idx*16+16])
  for y in range(8):
   for x in range(8):
    n=sum(((pattern[k//2*16+y*2+k%2]>>(7-x))&1)<<k for k in range(4))
    image.putpixel((tx*8+x,ty*8+y),colors[n])
image.save(P/'hud_nativo.png');image.resize((1024,96),Image.Resampling.NEAREST).save(P/'hud_preview.png')
# RC4: exercise actual frame dispatch and event pages. Verify native screen data
# in VRAM, that all left-half terrain/HUD cells survive, and return to gameplay.
evt=CPU();evt.run(L['title_frame']);evt.pad=0xf7;evt.run(L['frame']);evt.pad=0xff
orig=evt.vram[:4096];eventbat=(P/'event_bat.bin').read_bytes();eventgfx=(P/'event_tiles.bin').read_bytes()
assert b''.join(struct.pack('<H',w) for w in evt.vram[0x7100:0x7100+len(eventgfx)//2])==eventgfx

def check_event(index,name):
 words=struct.unpack_from('<1024H',eventbat,2048*(index-1));actual=[]
 for y in range(32,64):actual+=evt.vram[y*64+32:y*64+64]
 assert list(words)==actual
 assert evt.vreg[7]==256 and evt.vreg[8]==256 and evt.vreg[5]==0x88
 assert all(evt.vram[y*64:y*64+32]==orig[y*64:y*64+32] for y in range(64))
 assert evt.vram[160:192]==orig[160:192]
 assert evt.vce[0]==0 and evt.vce[37]==0
 palette=list(evt.vce[32:48]);palette[0]=evt.vce[0];palette[1]=56;rgb=[((v>>3&7)*255//7,(v>>6&7)*255//7,(v&7)*255//7) for v in palette]
 img=Image.new('RGB',(256,224))
 for ty in range(28):
  for tx in range(32):
   idx=actual[ty*32+tx]&0xfff;pattern=b''.join(struct.pack('<H',w) for w in evt.vram[idx*16:idx*16+16]);assert idx>=0x710
   for y in range(8):
    for x in range(8):
     n=sum(((pattern[k//2*16+y*2+k%2]>>(7-x))&1)<<k for k in range(4));img.putpixel((tx*8+x,ty*8+y),rgb[n])
 expected=Image.open(P/(name+'_nativo.png')).convert('RGB');assert img.tobytes()==expected.tobytes()
 img.resize((768,672),Image.Resampling.NEAREST).save(P/(name+'_preview.png'))
 assert len(set(img.getdata()))>2

# Death to GAME OVER from last life, then actual event dispatcher for 179 updates.
evt.ram[0x298]=0;evt.ram[0x31]=1;evt.call('hurt');assert evt.ram[0x31]==0
for _ in range(30):evt.call('death_update')
assert evt.ram[0x291]==1 and evt.ram[0x2ae]==180
for i in range(179):
 evt.pc=L['frame'];evt.run(L['event_over']);evt.run(L['frame'])
 if i==0:check_event(2,'game_over')
assert evt.ram[0x2ae]==1
evt.pc=L['frame'];evt.run(L['event_over']);evt.run(L['reset']);evt.run(L['title_frame']);assert evt.vreg[5]==0xc8
print('RC4 GAME OVER: last life, death pause, 180 updates, native screen, return to title: OK')
# Stage completion uses event page 3 after final explosion, never HUD.
evt.pad=0xf7;evt.run(L['frame']);evt.pad=0xff;orig=evt.vram[:4096];evt.ram[0x298]=5;evt.ram[0x291]=2;evt.ram[0x2ae]=155;evt.pc=L['frame'];evt.run(L['event_clear']);evt.run(L['frame']);check_event(3,'fase_completada')
print('RC4 STAGE CLEAR: dedicated page after final explosion, HUD unchanged: OK')

# Isolated actual actor update: both sides converge, then descend twice as fast until removed.
pin=CPU();pin.run(L['title_frame']);pin.pad=0xf7;pin.run(L['frame']);pin.pad=0xff
pin.ram[0x60:0x6c]=bytes(12);pin.ram[0x320:0x329]=bytes(9);pin.ram[0x32]=255
pin.ram[0x40:0x42]=bytes([8,232]);pin.ram[0x50:0x52]=bytes([24,24]);pin.ram[0x60:0x62]=bytes([1,1]);pin.ram[0x70:0x72]=bytes([2,2]);pin.ram[0x80:0x82]=bytes([3,3]);pin.ram[0x90:0x92]=bytes(2)
for i in range(125):
 old=list(pin.ram[0x50:0x52]);active=pin.ram[0x60];pin.pc=L['actor_loop'];pin.x=0;pin.run(L['actors_done'])
 if i==48:assert list(pin.ram[0x40:0x42])==[106,134]
 if i>=49 and active and pin.ram[0x60]:assert pin.ram[0x50]==old[0]+2 and pin.ram[0x51]==old[1]+2 and list(pin.ram[0x40:0x42])==[106,134]
assert pin.ram[0x60:0x62]==bytes(2)
print('RC4 PINZA: both sides converge and exit downwards, no lingering or wrap: OK')

# RC5: inspect actual SAT entries after movement updates, with age independent
# of the selected pattern. Actors 0..5: left/right/vertical/bonus/vertical/left.
air=CPU();air.run(L['title_frame']);air.pad=0xf7;air.run(L['frame']);air.pad=0xff
ids=json.loads((P/'sprite_ids.json').read_text());air.ram[0x60:0x6c]=bytes(12);air.ram[0x320:0x329]=bytes(9);air.ram[0x32]=255
air.ram[0x40:0x46]=bytes([180,30,90,16,130,200]);air.ram[0x50:0x56]=bytes([24]*6);air.ram[0x60:0x66]=bytes([1]*6);air.ram[0x70:0x76]=bytes([3]*6);air.ram[0x80:0x86]=bytes([4,0,2,0x87,6,3]);air.ram[0x90:0x96]=bytes(6)
pat=[ids[k] for k in ('interceptor0','interceptor1','interceptor_right','wedge0','wedge1','wedge_right')]
for i in range(90):
 prev=bytes(air.ram[0x40:0x4c]);air.pc=L['actor_loop'];air.x=0;air.run(L['actors_done'])
 # Render actual actor SAT writer at an isolated shadow address.
 air.vreg[0]=0x7000;air.sel=2;air.pc=L['draw_actors'];air.x=0;air.run(L['actors_drawn'])
 for j in range(6):
  if not air.ram[0x60+j]:continue
  x=air.ram[0x40+j];y=air.ram[0x50+j];pose=0 if x==prev[j] else 1 if x<prev[j] else 2
  assert air.ram[0x470+j]==pose
  assert air.vram[0x7000+j*4:0x7003+j*4]==[y+64,x+32,pat[pose+3*bool(air.ram[0x80+j]&128)]]
 # Rain and stationary snipers must keep identical pattern despite age bit 3 toggling.
 if i<49:
  assert air.vram[0x7000+2*4+2]==ids['interceptor0']
  assert air.vram[0x7000+4*4+2]==ids['interceptor0']
print('RC5 AIR: actual SAT coordinates and pose agree with X displacement, stable straight flight across 90 updates: OK')

# RC6: actual VCE writes and SAT attributes, followed by exhaustive projectile
# overlap tests around the 3x3 cockpit (white 2x2 projectile core).
hit=CPU();hit.run(L['title_frame']);hit.pad=0xf7;hit.run(L['frame']);hit.pad=0xff
basepal=hit.vce[256:272].copy(); otherpal=hit.vce[272:320].copy()
for clock,value in ((0,326),(16,511),(32,326),(48,511)):
 hit.ram[0x39]=clock;hit.ram[0x32]=0;hit.ram[0x290]=0;hit.ram[0x291]=0
 hit.pc=L['frame'];hit.run(L['raster'])
 assert hit.vce[332]==value and hit.vce[256:272]==basepal and hit.vce[272:320]==otherpal
 assert hit.vram[0x7003]==0x1184
for px,py in ((0,24),(112,100),(224,192)):
 for dx in range(3,15):
  for dy in range(2,14):
   hit.ram[0x22]=px;hit.ram[0x23]=py;hit.ram[0x31]=3;hit.ram[0x32]=0;hit.ram[0x290]=0
   hit.ram[0x380:0x390]=bytes(16);hit.ram[0x380]=1
   hit.ram[0x340]=px+dx;hit.ram[0x360]=py+dy;hit.ram[0x3a0]=0;hit.ram[0x3c0]=0
   hit.pc=L['hostile_loop'];hit.x=0;hit.run(L['hostile_done'])
   expect=7<=dx<=10 and 6<=dy<=9
   assert (hit.ram[0x31]==2)==expect,(px,py,dx,dy)
# A projectile crossing the LED during invulnerability cannot kill.
hit.ram[0x22]=112;hit.ram[0x23]=100;hit.ram[0x31]=3;hit.ram[0x32]=120;hit.ram[0x290]=0
hit.ram[0x380:0x390]=bytes(16);hit.ram[0x380]=1;hit.ram[0x340]=121;hit.ram[0x360]=108;hit.ram[0x3a0]=0;hit.ram[0x3c0]=0
hit.pc=L['hostile_loop'];hit.x=0;hit.run(L['hostile_done']);assert hit.ram[0x31]==3 and hit.ram[0x380]==1
print('RC6 LED: player palette 4 only, 326/511 pulse, SAT unchanged size; 432 projectile positions including screen edges, exact 3x3 vs 2x2 overlap, invulnerability: OK')
# Air body uses opponent 16x16 bounding box; player wings alone do not collide.
for dx,dy,expect in ((0,0,True),(-1,0,False),(17,0,True),(18,0,False),(0,-1,True),(0,-2,False),(0,16,True),(0,17,False)):
 hit.ram[0x22]=112;hit.ram[0x23]=100;hit.ram[0x31]=3;hit.ram[0x32]=0;hit.ram[0x290]=0
 hit.ram[0x60:0x6c]=bytes(12);hit.ram[0x60]=1;hit.ram[0x40]=112+dx;hit.ram[0x50]=100+dy
 hit.pc=L['body_coll'];hit.x=0;hit.run(L['actors_done']);assert (hit.ram[0x31]==2)==expect,(dx,dy)
# Barcelona native arrival: no temporary boss, all camera rows, palette and SAT.
g=CPU();g.run(L['title_frame']);g.pad=0xf7;g.run(L['frame']);g.pad=0xff
assert g.vce[48:64]==list(struct.unpack('<16H',(P/'barcelona_pal.bin').read_bytes()))
assert g.vram[124:126]==[0x1500+h['chars'].index(ch) for ch in '05']
bat=struct.unpack('<12288H',(P/'mapa_bat_logico.bin').read_bytes())
for row in range(384):
 g.ram[0x28]=row&255;g.ram[0x2d]=row>>8;g.call('uploadrow');assert g.vram[(row%64)*64:(row%64)*64+32]==list(bat[row*32:(row+1)*32]),row
assert g.vram[0x1000:0x5000]==list(struct.unpack('<16384H',(P/'tiles.bin').read_bytes()+(P/'tiles_extra.bin').read_bytes()))
# Full camera end path, through the actual frame routine.
z=CPU();z.run(L['title_frame']);z.pad=0xf7;z.run(L['frame']);z.pad=0xff;z.ram[0x20:0x22]=b'\1\0';z.ram[0x32]=255
# Put final map rows into circular BAT as they would be after the scroll.
for row in range(25):
 z.ram[0x28]=row;z.ram[0x2d]=0;z.call('uploadrow')
z.pc=L["frame"]
def normal_frame(cpu):
 cpu.run(L['raster']);cpu.run(L['frame'])
normal_frame(z);assert z.ram[0x298]==6 and z.ram[0x299]==180
assert z.ram[0x20:0x22]==bytes(2)
for i in range(179):
 normal_frame(z);assert z.ram[0x298]==6 and z.ram[0x291]==0
assert z.vreg[0]==0x7100
normal_frame(z);assert z.ram[0x298]==1 and z.ram[0x299]==120
for i in range(120):z.run(L['event_warning']);z.run(L['frame'])
assert z.ram[0x298]==2 and z.ram[0x29a]==24
for i in range(24):normal_frame(z)
assert z.ram[0x298]==3 and z.ram[0x29a]==36
assert z.ram[0x2a0:0x2a4]==bytes([40]*4) and z.ram[0x2b2]==32
# Exact launch patterns, distinct origins and velocity combinations.
ports=[(86,55),(106,56),(134,56),(154,55),(120,69)]
patterns=[[(0,0,3),(1,0,2),(2,0,2),(3,0,3),(4,0,4)],[(0,1,2),(1,1,3),(2,2,3),(3,2,2)],[(4,2,2),(4,2,3),(4,0,4),(4,1,3),(4,1,2)],[(0,2,3),(1,2,2),(2,1,2),(3,1,3),(4,0,3)]]
for j,pattern in enumerate(patterns):
 z.ram[0x380:0x390]=bytes(16);z.ram[0x2ab]=j;z.call('boss_fire');actual=[(z.ram[0x340+i],z.ram[0x360+i],z.ram[0x3a0+i],z.ram[0x3c0+i]) for i in range(16) if z.ram[0x380+i]]
 assert actual==[(ports[k][0],ports[k][1]+36,dx,dy) for k,dx,dy in pattern],(j,actual)
# Independently destroyed gun never fires; a dead core no longer fans.
z.ram[0x380:0x390]=bytes(16);z.ram[0x2a0]=0;z.ram[0x2ab]=0;z.call('boss_fire');assert 86 not in z.ram[0x340:0x340+4]
z.ram[0x2a0]=40;z.ram[0x380:0x390]=bytes(16);z.ram[0x2b2]=0;z.ram[0x2ab]=2;z.call('boss_fire');assert sum(bool(v) for v in z.ram[0x380:0x390])==4
z.ram[0x2b2]=32
# Complete combat through real frame loop for 256 frames, no player death in diagnostic only.
peak=0;z.pc=L["frame"]
for _ in range(256):
 z.ram[0x32]=255;normal_frame(z);assert z.vreg[0]==0x7100;peak=max(peak,sum(bool(v) for v in z.ram[0x380:0x390]))
assert 5<=peak<=16,peak
# Test the second attack cadence in the actual frame loop with all emitters damaged but alive.
z.ram[0x2a0:0x2a4]=bytes([12]*4);z.ram[0x2b2]=12;z.ram[0x380:0x390]=bytes(16);z.ram[0x299]=0;z.ram[0x2ab]=0
late_peak=0
for _ in range(256):
 z.ram[0x32]=255;normal_frame(z);assert z.vreg[0]==0x7100;late_peak=max(late_peak,sum(bool(v) for v in z.ram[0x380:0x390]))
assert z.ram[0x2ab]==16 and late_peak<=16,(z.ram[0x2ab],late_peak)
print(f'TRONO: late cadence 16 volleys in 256 frames, peak {late_peak}/16 hostile projectiles: OK')
z.ram[0x2a0:0x2a4]=bytes([40]*4);z.ram[0x2b2]=32
# Shoot each actual module with a diagnostic projectile (not invulnerability in delivered ROM).
z.ram[0x32]=255
for k,(x,y) in enumerate(ports):
 for _ in range(32 if k==4 else 40):
  z.ram[0x320:0x329]=bytes(9);z.ram[0x320]=1;z.ram[0x300]=x;z.ram[0x310]=36+y;z.call('boss_update')
 assert z.ram[0x2b2 if k==4 else 0x2a0+k]==0,k
assert z.ram[0x298]==4 and z.ram[0x299]==180 and not any(z.ram[0x380:0x390])
for _ in range(180):z.call('boss_update')
assert z.ram[0x298]==5 and z.ram[0x291]==2
z.pc=L["frame"]
for _ in range(25):normal_frame(z)
z.run(L['event_clear']);z.run(L['frame']);assert z.ram[0x2b1]==3 and z.vce[0]==0
print(f'TRONO: arrival, warning, four attack patterns, independent guns and core, {peak} peak bullets, 192 hits, destruction and victory: OK')
# Every tank patrol position is checked against the authored road mask, using actual HuC6280 output.
import numpy as np
road=np.load(P/'road_mask.npy');groups=json.loads((P/'convoys.json').read_text()); seen=set();positions=0
for cam in range(2872,-1,-1):
 g.ram[0x20:0x22]=struct.pack('<H',cam);g.ram[0x39]=(2872-cam)&255;g.ram[0x380:0x390]=bytes(16);g.call('ground_update')
 for i in (8,9):
  if not g.ram[0x240+i]:continue
  x=g.ram[0x210+i]; y=cam+g.ram[0x220+i]-24
  group=g.ram[0x280+i];assert group<len(groups);assert y==groups[group][0]
  assert 24<=g.ram[0x220+i]<=208 and road[y:y+16,x:x+16].all(),(cam,i,x,y)
  assert groups[group][i-7]<=x<=groups[group][i-7]+15
  seen.add((group,i));positions+=1
assert len(seen)==2*len(groups),(len(seen),seen)
print(f'BARCELONA: FASE 05, 384 BAT rows, 1024 pattern load, arrival, 180-frame hold, boss and victory, {len(seen)} tanks, {positions} exact asphalt positions: OK')
# Controlled kill: tank never reappears within same patrol group.
g2=CPU();g2.run(L['title_frame']);g2.pad=0xf7;g2.run(L['frame']);g2.pad=0xff
cy=groups[-1][0]-60;g2.ram[0x20:0x22]=struct.pack('<H',cy);g2.call('ground_update');assert g2.ram[0x248]==1
for n in range(4):
 g2.ram[0x320]=1;g2.ram[0x300]=g2.ram[0x218];g2.ram[0x310]=g2.ram[0x228];g2.call('ground_update')
assert g2.ram[0x208]==0 and g2.ram[0x248]==0
for n in range(10):g2.call('ground_update');assert g2.ram[0x248]==0
print('Tank destruction: four hits, no respawn in same patrol: OK')
# Wave progression in actual frame routine: 80/72/64 cadence, not just source constants.
w=CPU();w.run(L['title_frame']);w.pad=0xf7;w.run(L['frame']);w.pad=0xff
for phase,period in ((0,80),(8,72),(24,64)):
 w.ram[0x34]=phase;w.ram[0x2e]=period-1;w.pc=L['spawn_done'];w.run(L['wave_clock_done']);assert w.ram[0x34]==phase+1 and w.ram[0x2e]==0
print('Wave director: three progressively faster cadences (80/72/64), real code: OK')
