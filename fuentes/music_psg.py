"""Original FutureDark-inspired PSG arrangements. 6-frame sixteenths at ~150 BPM.
No MP3 playback; two permanently dedicated effect channels and four shared voices.
Lead and bass remain audible through normal explosions; ch3 and ch5 are reserved for these voices except on player death.
"""
from pathlib import Path
import math, struct, json
P=Path(__file__).resolve().parent
STEPS=192
# 12 bars; root MIDI, chord quality. G minor/F colors reflect the reference's bass pulse.
PROGRESSIONS=[
 [(43,0),(43,0),(41,1),(41,1),(39,1),(41,1),(43,0),(43,0),(39,1),(46,1),(41,1),(38,2)],
 [(45,0),(45,0),(41,1),(43,1),(45,0),(48,1),(41,1),(43,1),(45,0),(41,1),(43,1),(40,2)],
 [(40,0),(40,0),(41,1),(40,0),(43,1),(41,1),(40,0),(38,0),(40,0),(41,1),(43,1),(39,2)],
 [(42,0),(42,0),(38,1),(40,1),(42,0),(45,1),(38,1),(40,1),(42,0),(38,1),(40,1),(41,2)],
 [(43,0),(39,1),(46,1),(41,1),(43,0),(39,1),(41,1),(38,2),(43,0),(46,1),(39,1),(38,2)],
 [(43,0),(44,1),(43,0),(38,2),(43,0),(44,1),(41,0),(38,2),(43,0),(39,1),(44,1),(38,2)],
]
NAMES=['Mediterráneo','Grecia','Siria','Francia','Barcelona','Jefe (provisional)']
# Each melody consists of diatonic chord intervals or rests; sustained notes repeat.
MOTIFS=[
 [0,0,7,0,3,3,10,7,0,0,7,12,10,7,3,None],
 [7,7,10,12,14,14,12,10,7,None,3,7,10,10,7,None],
 [0,None,0,7,0,None,3,0,7,None,10,7,3,3,0,None],
 [12,12,10,7,None,7,3,3,10,10,7,3,7,None,0,None],
 [0,7,12,12,10,7,3,7,14,14,12,10,7,7,3,None],
 [0,12,0,7,3,10,3,7,0,12,15,12,10,7,3,None],
]
def arrangement(i):
 bass=[];arp=[];lead=[];drum=[]
 for b,(root,qual) in enumerate(PROGRESSIONS[i]):
  third=3 if qual==0 else 4; chord=[0,third,7,10 if qual==0 else 12]
  # pump eighths, syncopated octave accents, small fills at bar ends
  bo=[0,0,0,12,0,0,7,7,0,0,12,0,0,7,10 if qual==0 else 7,7]
  if i==2:bo=[0,0,0,0,7,0,0,0,0,0,0,12,0,0,7,0]
  if i==3:bo=[0,0,0,0,12,12,7,7,0,0,0,0,7,7,12,12]
  for s in range(16):
   bass.append(root+bo[s]-12 if root+bo[s]>50 else root+bo[s])
   a=[0,1,2,1,0,2,3,2,0,1,2,1,3,2,1,2][s] if i!=3 else [0,2,1,3][s%4]
   arp.append(root+24+chord[a] if (i!=2 or s%2==1) else 0)
   m=MOTIFS[i][s] if b%4!=3 else MOTIFS[i][(s+4)%16]
   if m==3 and qual!=0:m=4
   if m==10 and qual==1:m=9
   if m==10 and qual==2:m=10
   if b>=8 and m is not None and s in (2,3,6,7):m+=12
   lead.append(root+12+m if m is not None else 0)
   drum.append(1 if s in (0,8) or (s==10 and i in (0,2,4,5)) else 2 if s in (4,12) else 3 if s%2==0 or (b%4==3 and s>11) else 0)
 return [lead,arp,bass,drum]
TRACKS=[arrangement(i) for i in range(6)]
WAVE=[max(0,min(31,round(16+10*math.sin(2*math.pi*i/32)+4*math.sin(4*math.pi*i/32)+2*math.sin(6*math.pi*i/32)))) for i in range(32)]
PERIOD=[0]+[max(1,min(4095,round(3579545/(32*440*2**((n-69)/12))))) for n in range(1,128)]
VOL=[[15,14,12,11,10,8],[9,8,7,6,5,4],[16,15,14,13,12,10]]
KICK=[680,970,1350,1600,1900,2200]; KICKVOL=[18,16,13,10,7,4]; SNAREVOL=[14,11,8,6,3,0]; HATVOL=[8,5,3,1,0,0]

def install_music(rom):
 base=105*8192; code=bytearray(); labels={}; fixes=[]; origin=0x4800
 def e(*b):code.extend(b)
 def w(v):code.extend(struct.pack('<H',v))
 def l(n):labels[n]=origin+len(code)
 def a(n,v):e(n);w(v)
 def j(n,t):e(n);fixes.append((len(code),t,False));w(0)
 def br(n,t):e(n);fixes.append((len(code),t,True));e(0)
 def imm(v):e(0xa9,v)
 def pad(v):assert origin+len(code)<=v,(hex(origin+len(code)),hex(v));code.extend(bytes(v-origin-len(code)))
 def sta(v):a(0x8d,v)
 def ld(v):a(0xad,v)
 def stz(v):a(0x9c,v)
 # phase state reset, waveform upload. ch5 noise effects unaffected by waveform.
 for addr in [0x2f10,0x2f11]:stz(addr)
 imm(255);sta(0x2f12)
 imm(5);sta(0x800);imm(0x40);sta(0x804);stz(0x804);stz(0x807)
 for sample in WAVE:imm(sample);sta(0x806)
 # clear channels 2,3,5 balance remains as set by base game
 e(0x60);pad(0x4900)
 # frame: choose phase or boss music; reset phrase on entry. events bypass this hook.
 ld(0x2298);e(0xc9,2);br(0x90,'stage');imm(5);j(0x4c,'theme');l('stage');ld(0x2f09);l('theme');a(0xcd,0x2f12);br(0xf0,'same');sta(0x2f12);stz(0x2f10);stz(0x2f11);l('same')
 # choose current notes for each shared channel, only if FX inactive
 for v,ch,timer in [(0,3,0xf3),(1,2,0xf2),(2,5,0xf3),(3,4,0xf2)]:
  e(0xa5,timer);br(0xd0,f'skip{v}')
  imm(ch);sta(0x800)
  ld(0x2f12);e(0x0a,0x0a,0x18,0x69,v,0xaa);a(0xbd,0x4ac0);e(0x85,0xfc);a(0xbd,0x4ad8);e(0x85,0xfd);a(0xac,0x2f11);e(0xb1,0xfc);br(0xf0,f'rest{v}')
  if v<3:
   e(0xaa);a(0xbd,0x4b00);sta(0x802);a(0xbd,0x4b80);sta(0x803)
   if ch>=4:stz(0x807)
   a(0xae,0x2f10);a(0xbd,0x4af0+6*v);sta(0x804);j(0x4c,f'skip{v}')
  else:
   e(0xc9,1);br(0xd0,'notkick');stz(0x807);a(0xae,0x2f10);a(0xbd,0x4b00); # overwritten below by dedicated kick arrays
   # remove last lookup, correct addresses in data area 0x4a80
   del code[-3:];a(0xbd,0x4a80);sta(0x802);a(0xbd,0x4a86);sta(0x803);a(0xbd,0x4a8c);sta(0x804);j(0x4c,'skip3')
   l('notkick');e(0xc9,2);br(0xd0,'hat');imm(0x95);sta(0x807);a(0xae,0x2f10);a(0xbd,0x4a92);sta(0x804);j(0x4c,'skip3');l('hat');imm(0x9e);sta(0x807);a(0xae,0x2f10);a(0xbd,0x4a98);sta(0x804);j(0x4c,'skip3')
  l(f'rest{v}');stz(0x804)
  if ch>=4:stz(0x807)
  l(f'skip{v}')
 a(0xee,0x2f10);ld(0x2f10);e(0xc9,6);br(0x90,'done');stz(0x2f10);a(0xee,0x2f11);ld(0x2f11);e(0xc9,STEPS);br(0x90,'done');stz(0x2f11);l('done');e(0x60)
 # data tables
 pad(0x4a80);e(*[x&255 for x in KICK],*[x>>8 for x in KICK],*[0x80|x for x in KICKVOL],*[0x80|x for x in SNAREVOL],*[0x80|x for x in HATVOL]);pad(0x4ac0)
 ptrs=[0x4c00+i*STEPS for i in range(24)];e(*[x&255 for x in ptrs],*[x>>8 for x in ptrs]);pad(0x4af0)
 # 18 bytes overlaps 4b00 by 2: use separate final bass envelope at 4aa0.
 # Fix bass lookup operand from 4afc to 4aa0, then store other two at 4af0.
 e(*[0x80|x for vs in VOL[:2] for x in vs]);pad(0x4b00);e(*[x&255 for x in PERIOD],*[x>>8 for x in PERIOD]);pad(0x4c00)
 for song in TRACKS:
  for voice in song:e(*voice)
 assert origin+len(code)<=0x6000
 # patch bass envelope reference and write table in free slot
 needle=bytes([0xbd,0xfc,0x4a]);idx=code.index(needle);code[idx+1:idx+3]=struct.pack('<H',0x4aa0);code[0x4aa0-origin:0x4aa6-origin]=bytes(0x80|x for x in VOL[2])
 for pos,t,rel in fixes:
  v=labels[t]
  if rel:
   d=v-(origin+pos+1);assert -128<=d<=127,(t,d);code[pos]=d&255
  else:code[pos:pos+2]=struct.pack('<H',v)
 assert not any(rom[base+0x800:base+0x800+len(code)]);rom[base+0x800:base+0x800+len(code)]=code
 (P/'music_tracks.json').write_text(json.dumps({'bpm':150,'frames_per_step':6,'names':NAMES,'tracks':TRACKS,'lead_wave':WAVE},indent=2))
 print('Music driver + arrangements:',len(code),'bytes, six PSG voices shared with effects')
