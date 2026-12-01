from pathlib import Path
import struct, hashlib
from PIL import Image, ImageDraw, ImageFont
P=Path(__file__).parent
W=lambda n:struct.pack('<H',n)
# Minimal direct HuC6280 machine-code emitter. Logical code at E000, bank 0.
c=bytearray(); labels={}; fixes=[]; code_base=0xe000
def e(*v):c.extend(v)
def word(v):c.extend(W(v))
def label(n):labels[n]=code_base+len(c)
def jump(op,n):e(op);fixes.append((len(c),n,'abs'));word(0)
def br(op,n):e(op);fixes.append((len(c),n,'rel'));e(0)
def lda(v):e(0xa9,v)
def zp(op,v):
 if v>=0x2000:
  e({0xa5:0xad,0x85:0x8d,0x64:0x9c,0xa6:0xae,0xa4:0xac,0x84:0x8c,0xe6:0xee,0xc6:0xce,0x05:0x0d,0x45:0x4d,0xc5:0xcd,0xe5:0xed,0xb5:0xbd,0x95:0x9d,0x74:0x9e,0xd6:0xde,0xf6:0xfe}[op]);word(v)
 else:e(op,v)
def sta(a):e(0x8d);word(a)
def load(a):e(0xad);word(a)
def stz(a):e(0x9c);word(a)
def reg(r,v):e(3,r,0x13,v&255,0x23,v>>8)
def mapbank(bank,mask):lda(bank+84 if bank<21 else bank);e(0x53,mask)
def tia(src,dst,n):e(0xe3);word(src);word(dst);word(n)
def tii(src,dst,n):e(0x73);word(src);word(dst);word(n)
def vram(addr,src,n):reg(0,addr);e(3,2);tia(src,2,n)
def pal(addr,src,n):lda(addr&255);sta(0x402);lda(addr>>8);sta(0x403);tia(src,0x404,n)
# Bank 4: map; bank 5: HUD glyphs, SAT patterns and lookup tables.
# Camera, player, bullet and scratch use direct page at physical F8.
CY=0x20; CX=0x22; PY=0x23; BX=0x24; BY=0x25; ACTIVE=0x26; PAD=0x27; ROW=0x28; PTR=0x29; TEMP=0x2b; COUNT=0x2c; RH=0x2d; TICK=0x2e; SCORE=0x30; LIVES=0x31; INV=0x32; COOL=0x33; WAVE=0x34; EBX=0x35; EBY=0x36; EBA=0x37; EX=0x40; EY=0x50; EA=0x60; HP=0x70; MODE=0x80; AGE=0x90; FX=0xa0; FY=0xb0; FA=0xc0; HX=0xd0; HY=0xd8; HA=0xe0; HD=0xe8; SX=0x10; SY=0x14; SA=0x18; ORD=0x38; CLOCK=0x39; FIRECOOL=0x3a; TARGET=0x3b; PHASE=0x3c; N=12; B=16; S=9
SX=0x2300; SY=0x2310; SA=0x2320; SD=0x2330; HX=0x2340; HY=0x2360; HA=0x2380; HD=0x23a0
# HUD horizontal: the original SMS metallic framing, amber labels and red ship icons.
font=ImageFont.load_default(); chars=list(dict.fromkeys(' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789:-'))
def tile_bytes(im):
 out=bytearray()
 for planes in [(0,1),(2,3)]:
  for y in range(8):
   for b in planes:out.append(sum(((im.getpixel((x,y))>>b)&1)<<(7-x) for x in range(8)))
 return out
hud_images=[]
def add_tile(im):
 hud_images.append(im);return len(hud_images)-1
def blank_tile():
 im=Image.new('P',(8,8),1);d=ImageDraw.Draw(im);d.line((0,7,7,7),fill=3);return im
# Hand-authored 5x7 bitmap glyphs (no scaling or antialiasing).
font_rows={
'A':'0E11111F111111','B':'1E11111E11111E','C':'0F10101010100F','D':'1E11111111111E','E':'1F10101E10101F','F':'1F10101E101010','G':'0F10101711110F','H':'1111111F111111','I':'0E04040404040E','J':'0702020212120C','K':'11121418141211','L':'1010101010101F','M':'111B1515111111','N':'11191513111111','O':'0E11111111110E','P':'1E11111E101010','Q':'0E11111115120D','R':'1E11111E141211','S':'0F10100E01011E','T':'1F040404040404','U':'1111111111110E','V':'11111111110A04','W':'11111115151B11','X':'11110A040A1111','Y':'11110A04040404','Z':'1F01020408101F',
'0':'0E11131519110E','1':'040C040404040E','2':'0E11010204081F','3':'1E01010601011E','4':'02060A121F0202','5':'1F10101E01011E','6':'0E10101E11110E','7':'1F010204080808','8':'0E11110E11110E','9':'0E11110F01010E',':':'00040400040400','-':'0000001F000000',' ':'00000000000000'}
for ch in chars:
 im=blank_tile()
 for yy,v in enumerate(bytes.fromhex(font_rows[ch])):
  for xx in range(5):
   if v&(16>>xx):im.putpixel((xx+1,yy),4 if ch.isdigit() else 2)
 add_tile(im)
# Metallic separators; full-height edge, top row cap, bottom row corner.
for typ in ('edge','top','bottom'):
 im=blank_tile();d=ImageDraw.Draw(im)
 if typ=='edge':d.line((2,0,2,7),fill=5);d.line((3,0,3,7),fill=6);d.line((4,0,4,7),fill=3)
 elif typ=='top':d.line((0,0,7,0),fill=5);d.line((0,1,7,1),fill=6)
 else:d.line((0,6,7,6),fill=6);d.line((0,7,7,7),fill=5)
 globals()['HUD_'+typ.upper()]=add_tile(im)
for alive in (False,True):
 im=blank_tile();d=ImageDraw.Draw(im)
 d.polygon([(3,0),(4,0),(4,2),(7,5),(7,6),(4,5),(3,6),(2,5),(0,6),(0,5),(3,2)],fill=7 if alive else 3)
 d.line((3,1,3,4),fill=4 if alive else 6)
 if alive:d.point((2,6),fill=2);d.point((4,6),fill=2)
 globals()['HUD_LIFE_ON' if alive else 'HUD_LIFE_OFF']=add_tile(im)
# Three rows; bottom row is decorative only.
hud_rows=[[chars.index(' ')]*32 for _ in range(3)]
for j in (0,8,17,25,31):
 for y in (0,1):hud_rows[y][j]=HUD_EDGE
for y,x,txt in ((0,1,'NEPTUNO'),(1,2,'ATACA'),(0,10,'PUNTOS'),(1,10,'000000'),(0,19,'VIDAS'),(0,27,'FASE'),(1,28,'05')):
 hud_rows[y][x:x+len(txt)]=[chars.index(ch) for ch in txt]
for j in (20,21,22):hud_rows[1][j]=HUD_LIFE_ON
im=blank_tile();d=ImageDraw.Draw(im)
for yy in range(1,5):
 for xx in range(8):
  if (xx+yy)%8<3:im.putpixel((xx,yy),2)
d.line((0,6,7,6),fill=6);d.line((0,7,7,7),fill=5);HUD_HAZ=add_tile(im)
hud_rows[2]=[HUD_HAZ]*3+[HUD_BOTTOM]*26+[HUD_HAZ]*3
hud=b''.join(tile_bytes(im) for im in hud_images);assert len(hud)<=2048
# Native art generated from approved references.
import json
ids=json.loads((P/'sprite_ids.json').read_text()); sprites=(P/'sprites_pce.bin').read_bytes(); sp=(P/'sprite_palettes.bin').read_bytes()
assert len(sprites)<=0x1c00 and len(sp)==128
ice=list(struct.unpack('<16H',sp[:32]));ice[2]=0x0c7;ice[11]=0x157;ice[5]=0x1ef;ice[3]=0x1ff;ice_palette=b''.join(W(v) for v in ice);(P/'trono_balas_pal.bin').write_bytes(ice_palette)
def col(r,g,b):return (g<<6)|(r<<3)|b
hp=[0,col(1,1,1),col(7,5,1),col(2,2,2),col(7,7,6),col(5,5,5),col(3,3,3),col(7,0,0)]+[0]*8
exec((P/"event_fonts.py").read_text(),globals())
terrain_zero=struct.unpack_from('<H',(P/'paleta_vce.bin').read_bytes())[0]
bank5=bytearray(8192);bank5[:len(hud)]=hud;bank5[0xe00:0xe20]=b''.join(W(v) for v in hp);bank5[0xe20:0xea0]=sp
(P/'hud_layout.json').write_text(json.dumps({'rows':hud_rows,'chars':chars,'life_on':HUD_LIFE_ON,'life_off':HUD_LIFE_OFF,'bottom':HUD_BOTTOM},indent=2))
# PSG control tables, extracted from the approved approximation.
audio=json.loads((P/'secuencia_psg.json').read_text()); frames=audio['frames']
# shot at frame 12, enemy at 192, small boom at 240, heavy player boom at 273.
# table fields are period-low, period-high, channel control, noise control.
audio_specs=[('laser',0,12,6,0),('enemy',1,192,7,0),('boom',2,240,8,0),('noise',4,240,8,1),('hurt_body',3,273,19,0),('hurt_noise',5,273,18,1)]
# Big boom example at 4.55 uses channels 2/4, copy envelope to independent channels 3/5.
audio_addrs={}; off=0x1200
for name,ch,start,dur,noise in audio_specs:
 source_ch=2 if name=='hurt_body' else 4 if name=='hurt_noise' else ch
 states=[frames[start+i][source_ch] for i in range(dur)]
 audio_addrs[name]=[]
 for field in range(4):
  vals=[0]
  for v in reversed(states):
   v=v or {}; period=v.get('period',0)
   vals.append([period&255,period>>8,(0x80|v.get('volume',0)) if v else 0,(0x80|v.get('noise',0)) if noise and v else 0][field])
  audio_addrs[name].append(0xc000+off);bank5[off:off+len(vals)]=bytes(vals);off+=len(vals)
assert off<0x2000
# Map row pointers and BAT row addresses (64 columns x 64 rows).
for i in range(96):bank5[0xb00+i]= (0xa000+i*64)&255;bank5[0xb60+i]=(0xa000+i*64)>>8;bank5[0xbc0+i]=(i%64*64)&255;bank5[0xc20+i]=(i%64*64)>>8
# Ground actor data in bank 15 (MPR4); fixed routes, independent of air pool.
routes=(P/'ground_routes.bin').read_bytes(); G=len(routes)//256; G_TOTAL=G+2; AIR=10
assert len(routes)%256==0 and 1<=G<=12
GHP=0x2200; GX=0x2210; GY=0x2220; GP=0x2230; GV=0x2240; HVD=0x23c0; GAIM=0x2260; GAT=0x2270
GTMP=0xf7; GDIR=0xf8; GDX=0xf9; GDY=0xfa; GSHOOT=0xfb
# Table includes both low and high byte because soldier pattern IDs cross $0300.
for i in range(8):
 v=ids[f'soldier{i//2}_{i%2}'];bank5[0x1f00+i]=v&255;bank5[0x1f08+i]=v>>8
bank5[0x1f30:0x1f40]=bytes([0,4,3,1,6,5,2,7,3,6,4,5,1,3,2,5])
# Patrol schedule: actual bridge asphalt top Y, leftmost X for each tank.
convoys=json.loads((P/"convoys.json").read_text())
# Tables are in boss bank code; per-slot HP stays dead until the next group.
def ax(op,a):e(op);word(a)
# Per-actor actual previous X, plus pose code 0=center,1=left,2=right.
AIR_PREVX=0x2460; AIR_POSE=0x2470
# Tables within unused bank5 space; index = family*3 + pose.
air_patterns=[ids[k] for k in ('interceptor0','interceptor1','interceptor_right','wedge0','wedge1','wedge_right')]
for i,v in enumerate(air_patterns):bank5[0x1f20+i]=v&255;bank5[0x1f28+i]=v>>8
DEAD=0x2290; OVER=0x2291; WEAPON=0x2292; ITEM=0x2293; IX=0x2294; IY=0x2295; ITYPE=0x2296; DROP=0x2297; BSTATE=0x2298; BTIME=0x2299; BOSSY=0x229a; BANGLE=0x229b; BHP=0x22a0; RNG=0x22a4; TCOUNT=0x22a5; SAVE=0x22a6; DIRECTION=0x22a7; SCOREBCD=0x22a8; BMAX=0x22ab; KILLX=0x22ac; KILLY=0x22ad; TURRET_BASE=0x2400; TX=0x2410; TY=0x2420; TV=0x2430; TD=0x2440
rc_art=(P/'rc_art.bin').read_bytes();tt=(P/'turret_tiles.bin').read_bytes(); assert len(rc_art)==8192 and len(tt)<=768
centers=json.loads((P/'turrets.json').read_text()); assert len(centers)==15
# data in bank 7, free region after audio envelopes
for i,(x,y) in enumerate(centers):bank5[0x1e00+i]=x-8;bank5[0x1e10+i]=y&255;bank5[0x1e20+i]=y>>8
for i in range(4):v=ids[f'turret{i}_0'];bank5[0x1e30+i]=v&255;bank5[0x1e34+i]=v>>8
# Title sparkle locations: choose bright pixels on letters/trident, not blank areas.
from PIL import Image
imtitle=Image.open(P/'titulo_pce.png').convert('RGB'); candidates=[(55,70),(89,73),(132,69),(176,70),(205,66),(79,96),(115,98),(155,96),(184,96),(182,20),(191,30),(148,24),(49,86),(211,88),(104,54),(166,50)]
for i,(x,y) in enumerate(candidates):
 pts=[(xx,yy) for yy in range(y-5,y+6) for xx in range(x-5,x+6) if max(imtitle.getpixel((xx,yy)))>=218 and sum(imtitle.getpixel((xx,yy)))>320]
 if pts:x,y=min(pts,key=lambda a:(a[0]-x)**2+(a[1]-y)**2)
 bank5[0x1e40+i]=x-8;bank5[0x1e50+i]=y-8
# ring/spiral directions: down, down-right, right, up-right, up, up-left, left, down-left
bank5[0x1e60:0x1e68]=bytes([0,1,1,1,0,2,2,2]);bank5[0x1e68:0x1e70]=bytes([2,1,0,255,254,255,0,1])
def far(op,n):
 inv={0xf0:0xd0,0xd0:0xf0,0x90:0xb0,0xb0:0x90,0x10:0x30,0x30:0x10}[op];e(inv,3);jump(0x4c,n)
def ay(op,z):e(op);word(z if z>=0x2000 else 0x2000+z)
# E000 reset
label('reset');e(0x78,0xd8,0xd4);mapbank(0xff,1);mapbank(0xf8,2);e(0xa2,0xff,0x9a);mapbank(1,4);mapbank(2,8);mapbank(3,16);mapbank(4,32);mapbank(7,64)
stz(0xc01);lda(7);sta(0x1402);stz(0x400);reg(5,0);reg(9,0x50);reg(10,0x0202);reg(11,0x041f);reg(12,0x0f02);reg(13,0x00df);reg(14,3);reg(15,0);reg(6,64+24)
jump(0x4c,'stage_init')
# Title: exclusive use of background VRAM; load original art from ROM banks 10–12.
title_tiles=(P/'titulo_tiles.bin').read_bytes();title_bat=(P/'titulo_bat.bin').read_bytes();title_pal=(P/'titulo_pal.bin').read_bytes();title_fx=(P/'titulo_fx.bin').read_bytes();assert len(title_fx)==512
assert 0<len(title_tiles)<=0x4000 and len(title_tiles)%32==0 and len(title_bat)==8192 and len(title_pal)==32
for off in range(0,len(title_tiles),8192):
 mapbank(10+off//8192,16);vram(0x1000+off//2,0x8000,min(8192,len(title_tiles)-off))
mapbank(12,16);vram(0,0x8000,len(title_bat));mapbank(13,16);pal(0,0x8000,32);pal(16,0x8100,32);pal(32,0x8000,32)
# VCE sprite palette 0 color 0 is the overscan border. Explicitly black.
lda(0);sta(0x402);lda(1);sta(0x403);stz(0x404);stz(0x405)
# Actual sprite sparkles, title-only SAT. Blank all entries; use auto SATB DMA.
mapbank(16,16);vram(0x6b00,0x9200,384);mapbank(13,16);pal(256,0xce20,32);reg(0,0x7000);e(3,2,0xa2,0);label('title_clear_sat');e(0x13,0,0x23,0,0xca);br(0xd0,'title_clear_sat');reg(19,0x7000);reg(15,0x10)
lda(255);sta(0x801);stz(0x800);lda(0x40);sta(0x804);stz(0x804);lda(0x88);sta(0x805)
for sample in audio['waveforms']['spark']:lda(sample);sta(0x806)
reg(7,0);reg(8,0);zp(0x64,TICK);zp(0x64,COUNT);lda(0x5d);sta(RNG);reg(5,0x00c8)
# Poll VBlank, read RUN (active-low bit 3, buttons nibble). Blink every 32 frames.
label('title_frame');load(0);e(0x29,0x20);br(0xf0,'title_frame')
zp(0xe6,TICK);jump(0x20,'title_effect');jump(0x20,'title_spark');zp(0xa5,TICK);e(0x29,31);br(0xd0,'title_pad')
lda(33);sta(0x402);stz(0x403);zp(0xa5,TICK);e(0x29,32);br(0xd0,'title_dark');lda(255);sta(0x404);lda(1);sta(0x405);jump(0x4c,'title_pad');label('title_dark');stz(0x404);stz(0x405)
label('title_pad');lda(1);sta(0x1000);lda(3);sta(0x1000);e(0xea,0xea);lda(1);sta(0x1000);e(0xea,0xea,0xea,0xea);stz(0x1000);e(0xea,0xea,0xea,0xea);load(0x1000);e(0x29,8);br(0xd0,'title_frame')
label('stage_init')
# On RUN, blank display before loading the unchanged game VRAM.
stz(0x800);stz(0x804);reg(5,0);mapbank(3,16)
# tile patterns 16KiB at VRAM word 1000, palette in bank 3 at 8000.
vram(0x1000,0x4000,0x4000);pal(0,0x8000,32);pal(48,0x8020,32);pal(16,0xce00,32);pal(256,0xce20,128);pal(320,0xce20,32)
mapbank(8,16);vram(0x3000,0x8000,8192);mapbank(9,16);vram(0x4000,0x8000,8192);mapbank(3,16);vram(0x5000,0xc000,len(hud));mapbank(14,16);vram(0x5400,0x8000,len(sprites));mapbank(16,16);vram(0x6200,0x8000,4608);vram(0x6140,0x9380,128);vram(0x6c00,0x9400,1024);pal(336,0x9900,32);vram(0x7f00,0x9a00,512);mapbank(19,16);vram(0x6b00,0x8000,512);pal(352,0x8600,32)
if tt:vram(0x5280,0x9800,len(tt))
mapbank(18,16);vram(0x7100,0x8000,len(event_art));pal(32,0x9fe0,32)
mapbank(3,16)
# fill circular rows 32..95 (world starts at bottom).
lda(1);zp(0x85,RH);lda(64);zp(0x85,ROW);label('initrows');jump(0x20,'uploadrow');zp(0xe6,ROW);zp(0xa5,ROW);e(0xc9,128);br(0xd0,'initrows')
# HUD in right half of BAT (BXR=256).
for y,row in enumerate(hud_rows):
 reg(0,y*64+32);e(3,2)
 for idx in row:v=0x1500+idx;e(0x13,v&255,0x23,v>>8)
# clear SAT shadow at VRAM word 7000 (all sprites off-screen)
reg(0,0x7000);e(3,2);e(0xa2,0);label('clrsat');e(0x13,0,0x23,0,0xca);br(0xd0,'clrsat')
lda(2872&255);zp(0x85,CY);lda(2872>>8);zp(0x85,CY+1);lda(112);zp(0x85,CX);lda(176);zp(0x85,PY);e(0xa2,0xbf);label('clearvars');e(0x74,0x30,0xca,0xe0,0xff);br(0xd0,'clearvars');lda(3);zp(0x85,LIVES);zp(0x64,ACTIVE);e(0xa2,11);label('clearshots');e(0x74,0x10,0xca);br(0x10,'clearshots');lda(0);zp(0x85,TICK);reg(19,0x7000);reg(15,0x10);reg(7,256);reg(8,0);reg(5,0x00cc)
# Init ground HP and direction timers; MPR4 no longer needed for other gameplay data.
# Initialize additional WRAM (do not change original direct-page state).
e(0xa2,0);label('rc_clear');lda(0)
for a in (0x2290,0x2300,0x2400):
 if a==0x2290: continue
 ax(0x9d,a)
e(0xe8);br(0xd0,'rc_clear');e(0xa2,0x2f);label('rc_clear_state');lda(0);ax(0x9d,0x2290);e(0xca);br(0x10,'rc_clear_state');lda(0xa7);sta(RNG);e(0xa2,14);label('turret_init');lda(4);ax(0x9d,TURRET_BASE);e(0xca);br(0x10,'turret_init');lda(40)
for i in range(4):sta(BHP+i)
lda(32);sta(0x22b2);mapbank(20,8);tii(0xdd00,0x2500,196);tii(0xde70,0x25d0,8);mapbank(15,16);e(0xa2,G_TOTAL-1);label('ground_init');lda(2);ax(0x9d,GHP);lda(0);ax(0x9d,GAT);ax(0x9d,GP);ax(0x9d,GV);e(0xca);br(0x10,'ground_init');lda(255);sta(0x2288);sta(0x2289)
# PSG initialisation: reset waveform pointer (DDA on/off), then upload 32 samples.
AT0=0xf0;AT1=0xf1;AT2=0xf2;AT3=0xf3;POSE=0xf4;DEATHX=0xf5;DEATHY=0xf6
for z in (AT0,AT1,AT2,AT3,POSE):zp(0x64,z)
lda(255);sta(0x801)
for ch,w in enumerate(('laser','spark','body','body','body','body')):
 lda(ch);sta(0x800);lda(0x40);sta(0x804);stz(0x804);lda(255);sta(0x805)
 if ch>=4:stz(0x807)
 for sample in audio['waveforms'][w]:lda(sample);sta(0x806)
mapbank(105,4);e(0x20);word(0x4800) # music init
# Poll VDC status (CPU IRQ disabled); bit 5 VBlank, bit 2 raster.
load(0x2f05);zp(0x85,LIVES)
load(0x2f06);sta(SCOREBCD+0)
load(0x2f07);sta(SCOREBCD+1)
load(0x2f08);sta(SCOREBCD+2)
label('frame');load(0);e(0x29,0x20);br(0xf0,'frame');load(OVER);e(0xc9,1);far(0xf0,'event_over');e(0xc9,2);br(0xd0,'event_check_warn');load(0x22ae);e(0xc9,156);far(0x90,'event_clear');label('event_check_warn');load(BSTATE);e(0xc9,1);far(0xf0,'event_warning');load(0x22b1);br(0xf0,'event_normal');stz(0x22b1);stz(0x402);stz(0x403);lda(terrain_zero&255);sta(0x404);lda(terrain_zero>>8);sta(0x405);reg(5,0xcc);label('event_normal');reg(7,256);reg(8,0)
# RC6: LED brightness changes only in the player palette, never in the terrain or other sprites.
lda(76);sta(0x402);lda(1);sta(0x403);zp(0xa5,CLOCK);e(0x29,16);br(0xf0,'led_dim');lda(255);sta(0x404);lda(1);sta(0x405);jump(0x4c,'led_done');label('led_dim');lda(70);sta(0x404);lda(1);sta(0x405);label('led_done')
# Live score and three red ship silhouettes, as in the original SMS HUD.
reg(0,64+32+20);e(3,2)
for i in range(1,4):
 zp(0xa5,LIVES);e(0xc9,i);br(0x90,f'life_off{i}');lda(HUD_LIFE_ON);jump(0x4c,f'life_put{i}');label(f'life_off{i}');lda(HUD_LIFE_OFF);label(f'life_put{i}');sta(2);lda(0x15);sta(3)
reg(0,64+32+10);e(3,2)
for a in (SCOREBCD+2,SCOREBCD+1,SCOREBCD):
 load(a);e(0x4a,0x4a,0x4a,0x4a,0x18,0x69,chars.index('0'));sta(2);lda(0x15);sta(3);load(a);e(0x29,15,0x18,0x69,chars.index('0'));sta(2);lda(0x15);sta(3)
# SAT entry 0 32x32 sprite. Entry 1 16x16 bullet. Write into VRAM shadow.
reg(0,0x7000);e(3,2)
def pos(z,offset):zp(0xa5,z);e(0x18,0x69,offset);sta(2);lda(0);e(0x69,0);sta(3)
load(DEAD);br(0xd0,'player_hidden');load(OVER);br(0xd0,'player_hidden');zp(0xa5,INV);e(0x29,4);br(0xd0,'player_hidden');pos(PY,64);pos(CX,32);jump(0x4c,'player_attr');label('player_hidden');e(0x13,0,0x23,0,0x13,0,0x23,0);label('player_attr');zp(0xa5,POSE);e(0x18,0x69,ids['player']&255);sta(2);lda(2);sta(3);e(0x13,0x84,0x23,0x11) # pattern word 5400/32=2a0; width32, height32, priority
# Indexed SAT writers, priority: player, shots, enemies, hostile bullets, effects.
def ipos(z,offset):zp(0xb5,z);e(0x18,0x69,offset);sta(2);lda(0);e(0x69,0);sta(3)
def hidden():e(0x13,0,0x23,0,0x13,0,0x23,0)
def drawpool(name,n,active,xx,yy,pattern,fx=False,anim=False):
 e(0xa2,0);label(name);zp(0xb5,active);br(0xf0,name+'_hide');
 if fx:zp(0xd6,active)
 ipos(yy,64);ipos(xx,32);jump(0x4c,name+'_attr');label(name+'_hide');hidden();label(name+'_attr');
 if anim:
  ax(0xbd,AIR_POSE);zp(0x85,GTMP);zp(0xb5,MODE);e(0x29,0x80);br(0xf0,name+'_normal');lda(3);jump(0x4c,name+'_pose');label(name+'_normal');lda(0);label(name+'_pose');e(0x18,0x65,GTMP,0xa8);ax(0xb9,0xdf20);sta(2);ax(0xb9,0xdf28);sta(3)
 elif fx:
  zp(0xb5,active);e(0xc9,12);br(0xb0,name+'_f0');e(0xc9,6);br(0xb0,name+'_f1');lda((pattern+4)&255);jump(0x4c,name+'_write');label(name+'_f1');lda((pattern+2)&255);jump(0x4c,name+'_write');label(name+'_f0');lda(pattern&255);label(name+'_write');sta(2);lda(pattern>>8);sta(3)
 elif name=='draw_shots':
  zp(0xb5,SA);e(0xc9,2);br(0xd0,name+'_yellow');e(0x13,ids['shot_blue']&255,0x23,ids['shot_blue']>>8);jump(0x4c,name+'_patdone');label(name+'_yellow');e(0x13,pattern&255,0x23,pattern>>8);label(name+'_patdone')
 else:e(0x13,pattern&255,0x23,pattern>>8)
 if anim:
  zp(0xb5,MODE);e(0x29,3,0xc9,3);br(0xd0,name+'_pal');lda(0);label(name+'_pal');e(0x09,0x80);sta(2);stz(3)
 elif name=='draw_hostiles':
  load(BSTATE);e(0xc9,3);br(0xd0,'ice_normal');load(0x22b4);e(0xc9,1);br(0xf0,'ice_normal');lda(0x86);jump(0x4c,'ice_attr');label('ice_normal');lda(0x80);label('ice_attr');sta(2);stz(3)
 else:e(0x13,0x80,0x23,0)
 e(0xe8,0xe0,n);far(0xd0,name)
drawpool('draw_hostiles',B,HA,HX,HY,ids['enemy_shot'])
drawpool('draw_shots',S,SA,SX,SY,ids['shot'])
load(BSTATE);e(0xc9,2);br(0x90,'draw_regular');e(0xc9,5);br(0xb0,'draw_regular');jump(0x20,'draw_boss');jump(0x4c,'actors_drawn');label('draw_regular');drawpool('draw_actors',AIR,EA,EX,EY,ids['interceptor0'],anim=True);jump(0x20,'draw_convoys');label('actors_drawn')
# Ground SAT entries (same 16x16 footprint, dedicated palette 3).
e(0xa2,0);label('draw_ground');ax(0xbd,GV);br(0xf0,'ground_hide')
for a,delta in ((GY,64),(GX,32)):
 ax(0xbd,a);e(0x18,0x69,delta);sta(2);lda(0);e(0x69,0);sta(3)
jump(0x4c,'ground_attr');label('ground_hide');hidden();label('ground_attr');ax(0xbd,GP);e(0xa8);ax(0xb9,0xdf00);sta(2);ax(0xb9,0xdf08);sta(3);e(0x13,0x83,0x23,0);e(0xe8,0xe0,G);br(0xd0,'draw_ground')
drawpool('draw_fx',N,FA,FX,FY,ids['explosion0'],fx=True)
jump(0x20,'draw_turrets');jump(0x20,'draw_item')
# Player explosion: separate SAT entry, fixed world-screen point, same shared frames.
load(DEAD);br(0xd0,'death_player');load(BSTATE);e(0xc9,5);br(0xd0,'death_hide');load(0x22ae);e(0xc9,156);br(0x90,'death_hide');pos(BOSSY,96);e(0x13,144,0x23,0);jump(0x4c,'death_attr');label('death_player');pos(DEATHY,64);pos(DEATHX,32);jump(0x4c,'death_attr');label('death_hide');hidden();label('death_attr');load(DEAD);e(0xc9,15);br(0xb0,'death_frame0');e(0x13,0x68,0x23,3);jump(0x4c,'death_write');label('death_frame0');e(0x13,0x60,0x23,3);label('death_write');e(0x13,0x80,0x23,0x11)

# wait for raster, set game scroll. VDC BYR reload timing requires emulator verification.
label('raster');load(0);e(0x29,4);br(0xf0,'raster');reg(7,0);e(3,8);zp(0xa5,CY);sta(2);zp(0xa5,CY+1);e(0x29,1);sta(3);# game update follows after split
# camera decrements one pixel per frame, stops at top. Upload newly exposed row only.
load(0x22b4);e(0xc9,1);br(0xf0,'camera_done');zp(0xa5,CY);zp(0x05,CY+1);br(0xf0,'camera_done');zp(0xa5,CY);br(0xd0,'dec_low');zp(0xc6,CY+1);label('dec_low');zp(0xc6,CY);zp(0xa5,CY);e(0x29,7,0xc9,7);br(0xd0,'camera_done');# Calculate world row as camera_y >> 3.
zp(0xa5,CY+1);e(0x4a,0x4a,0x4a);zp(0x85,RH);zp(0xa5,CY+1);e(0x0a,0x0a,0x0a,0x0a,0x0a);zp(0x85,TEMP);zp(0xa5,CY);e(0x4a,0x4a,0x4a);zp(0x05,TEMP);zp(0x85,ROW);jump(0x20,'uploadrow')
label('camera_done');jump(0x20,'death_update');jump(0x20,'boss_update')
# pad: clear, select direction, read active-low. Button I in low nibble.
lda(1);sta(0x1000);lda(3);sta(0x1000);e(0xea,0xea);lda(1);sta(0x1000);e(0xea,0xea,0xea,0xea);load(0x1000);zp(0x85,PAD);stz(0x1000);e(0xea,0xea,0xea,0xea);load(0x1000);zp(0x85,TEMP)
load(DEAD);far(0xd0,'skip_control');load(OVER);far(0xd0,'skip_control')
for i,coord,op,limit in [(0,PY,0xc6,24),(1,CX,0xe6,224),(2,PY,0xe6,192),(3,CX,0xc6,0)]:
 n='move'+str(i);zp(0xa5,PAD);e(0x29,1<<i);br(0xd0,n);zp(0xa5,coord);e(0xc9,limit);br(0xf0,n);zp(op,coord);zp(op,coord);label(n)
zp(0x64,POSE);zp(0xa5,PAD);e(0x29,8);br(0xd0,'pose_right');lda(16);zp(0x85,POSE);jump(0x4c,'pose_done');label('pose_right');zp(0xa5,PAD);e(0x29,2);br(0xd0,'pose_done');lda(8);zp(0x85,POSE);label('pose_done');jump(0x4c,'control_done');label('skip_control');lda(255);zp(0x85,TEMP);label('control_done')
# Fixed pools; 4 player beams, 12 enemies and 8 enemy projectiles.
def near(a,b,lim,fail,idx=False,yidx=False):
 zp(0xb5 if idx else 0xa5,a);e(0x38)
 if yidx:ay(0xf9,b)
 else:zp(0xe5,b)
 e(0x18,0x69,lim,0xc9,lim*2);far(0xb0,fail)
zp(0xe6,CLOCK);e(0xa2,0);label('shot_update');zp(0xb5,SA);br(0xf0,'shot_next');zp(0xb5,SY);e(0xc9,32);br(0x90,'shot_remove');zp(0xb5,SA);e(0xc9,2);br(0xd0,'shot_speed5');zp(0xb5,SY);e(0x38,0xe9,7);jump(0x4c,'shot_store_y');label('shot_speed5');zp(0xb5,SY);e(0x38,0xe9,5);label('shot_store_y');zp(0x95,SY);zp(0xb5,SX);e(0x18);ax(0x7d,SD);zp(0x95,SX);e(0xc9,244);br(0x90,'shot_next');label('shot_remove');zp(0x74,SA);label('shot_next');e(0xe8,0xe0,S);br(0xd0,'shot_update')
zp(0xa5,FIRECOOL);br(0xf0,'fire_check');zp(0xc6,FIRECOOL);jump(0x4c,'shotdone');label('fire_check');zp(0xa5,TEMP);e(0x29,1);far(0xd0,'shotdone');lda(6);zp(0x85,AT0);lda(7);zp(0x85,FIRECOOL);load(WEAPON);br(0xf0,'fire_single');e(0xc9,1);br(0xf0,'fire_double');lda(0);sta(DIRECTION);lda(8);jump(0x20,'new_shot');lda(255);sta(DIRECTION);lda(1);jump(0x20,'new_shot');lda(1);sta(DIRECTION);lda(15);jump(0x20,'new_shot');jump(0x4c,'shotdone');label('fire_double');stz(DIRECTION);lda(3);jump(0x20,'new_shot');lda(13);jump(0x20,'new_shot');jump(0x4c,'shotdone');label('fire_single');stz(DIRECTION);lda(8);jump(0x20,'new_shot');label('shotdone')
# Wave scenes: 6 entries, staggered, 96 frame cadence. 4 families of formation.
# Spawn schedule 0,8,16,24,32,40; no spawns during remaining 56 frames.
load(BSTATE);far(0xd0,'spawn_done');load(OVER);far(0xd0,'spawn_done');zp(0xa5,TICK);e(0xc9,48);far(0xb0,'spawn_done');e(0x29,7);far(0xd0,'spawn_done');e(0xa2,0);label('spawn_loop');zp(0xb5,EA);br(0xf0,'spawn_slot');e(0xe8,0xe0,AIR);br(0xd0,'spawn_loop');jump(0x4c,'spawn_done');label('spawn_slot');lda(0);ax(0x9d,AIR_POSE);lda(1);zp(0x95,EA);zp(0x95,HP);zp(0x74,AGE);lda(24);zp(0x95,EY);zp(0xa5,WAVE);e(0x29,15,0xa8);ax(0xb9,0xdf30);zp(0x95,MODE);e(0xa8);# store mode in Y
# serpent: entry at x=24 or 216; block: span width; rain: pseudo-random columns; pinza: alternating edges.
e(0xc0,0);br(0xf0,'snake_from_left');e(0xc0,4);br(0xf0,'snake_from_right');e(0xc0,1);br(0xf0,'spawn_block');e(0xc0,5);br(0xf0,'spawn_block');e(0xc0,6);br(0xf0,'spawn_block');e(0xc0,2);br(0xf0,'spawn_rain');e(0xc0,7);br(0xf0,'spawn_bonus');zp(0xa5,ORD);e(0x29,1);br(0xf0,'pin_left');lda(232);jump(0x4c,'spawn_x');label('pin_left');lda(8);jump(0x4c,'spawn_x');label('snake_from_left');lda(24);jump(0x4c,'spawn_x');label('snake_from_right');lda(216);jump(0x4c,'spawn_x');label('spawn_block');zp(0xa5,ORD);e(0x0a,0x0a,0x0a,0x0a,0x0a,0x18,0x69,32);jump(0x4c,'spawn_x');label('spawn_rain');zp(0xa5,CLOCK);e(0x0a);zp(0x45,WAVE);e(0x29,0x7f,0x18,0x69,48);jump(0x4c,'spawn_x');label('spawn_bonus');lda(0x87);zp(0x95,MODE);lda(16);label('spawn_x');zp(0x95,EX);# hit points follow the source families; rain and bonus are light.
zp(0xb5,MODE);e(0x29,7,0xc9,2);br(0xf0,'hp_light');e(0xc9,7);br(0xf0,'hp_light');e(0xc9,1);br(0xf0,'hp_heavy');e(0xc9,6);br(0xf0,'hp_heavy');lda(2);jump(0x4c,'hp_set');label('hp_heavy');lda(3);jump(0x4c,'hp_set');label('hp_light');lda(1);label('hp_set');zp(0x95,HP);zp(0xe6,ORD)
label('spawn_done');zp(0xe6,TICK);zp(0xa5,WAVE);e(0xc9,8);br(0x90,'wave_early');e(0xc9,24);br(0x90,'wave_middle');lda(64);jump(0x4c,'wave_limit');label('wave_middle');lda(72);jump(0x4c,'wave_limit');label('wave_early');lda(80);label('wave_limit');zp(0xc5,TICK);br(0x90,'wave_advance');br(0xd0,'wave_clock_done');label('wave_advance');zp(0x64,TICK);zp(0x64,ORD);zp(0xe6,WAVE);label('wave_clock_done')
# Actor updates. Individual age drives motion rather than global clock.
e(0xa2,0);label('actor_loop');zp(0xb5,EA);far(0xf0,'actor_next');zp(0xf6,AGE);zp(0xf6,EY);zp(0xb5,EY);e(0xc9,222);br(0x90,'actor_move');zp(0x74,EA);jump(0x4c,'actor_next');label('actor_move');zp(0xb5,EX);ax(0x9d,AIR_PREVX);zp(0xb5,MODE);e(0x29,7);br(0xf0,'snake_motion');e(0xc9,4);br(0xf0,'snake_motion');e(0xc9,1);br(0xf0,'block_motion');e(0xc9,2);br(0xf0,'rain_motion');e(0xc9,5);far(0xf0,'kamikaze_motion');e(0xc9,6);far(0xf0,'sniper_motion');e(0xc9,7);far(0xf0,'bonus_motion');jump(0x4c,'pin_motion');label('rain_motion');zp(0xf6,EY);jump(0x4c,'actor_coll')
label('snake_motion');zp(0xb5,AGE);e(0x29,0x40);br(0xf0,'snake_first');zp(0xb5,MODE);e(0x29,7);br(0xf0,'move_left');jump(0x4c,'move_right');label('snake_first');zp(0xb5,MODE);e(0x29,7);br(0xf0,'move_right');jump(0x4c,'move_left')
label('block_motion');zp(0xa5,CLOCK);e(0x29,0x20);br(0xf0,'move_right');jump(0x4c,'move_left');label('pin_motion');zp(0xb5,AGE);e(0xc9,50);br(0xb0,'pin_exit');zp(0xb5,EX);e(0xc9,128);br(0x90,'pin_right');zp(0xd6,EX);jump(0x4c,'move_left');label('pin_right');zp(0xf6,EX);jump(0x4c,'move_right');label('pin_exit');zp(0xf6,EY);jump(0x4c,'actor_coll');label('move_left');zp(0xb5,EX);e(0xc9,5);far(0x90,'actor_coll');zp(0xd6,EX);jump(0x4c,'actor_coll');label('move_right');zp(0xb5,EX);e(0xc9,234);far(0xb0,'actor_coll');zp(0xf6,EX)
jump(0x4c,'actor_coll');label('kamikaze_motion');zp(0xb5,AGE);e(0xc9,24);far(0x90,'actor_coll');e(0xc9,36);br(0xb0,'kamikaze_go');zp(0xd6,EY);jump(0x4c,'actor_coll');label('kamikaze_go');br(0xd0,'kamikaze_locked');zp(0xa5,CX);e(0x18,0x69,8);ax(0x9d,0x2450);label('kamikaze_locked');zp(0xf6,EY);zp(0xf6,EY);zp(0xb5,EX);ax(0xdd,0x2450);far(0xf0,'actor_coll');far(0x90,'move_right');jump(0x4c,'move_left')
label('sniper_motion');zp(0xb5,AGE);e(0xc9,50);far(0x90,'actor_coll');e(0xc9,82);br(0xb0,'sniper_retreat');zp(0xd6,EY);jump(0x4c,'actor_coll');label('sniper_retreat');zp(0xb5,EY);e(0xc9,26);br(0xb0,'sniper_rise');zp(0x74,EA);jump(0x4c,'actor_next');label('sniper_rise');zp(0xd6,EY);zp(0xd6,EY);zp(0xd6,EY);jump(0x4c,'actor_coll')
label('bonus_motion');zp(0xb5,EX);e(0xc9,234);br(0x90,'bonus_advance');zp(0x74,EA);jump(0x4c,'actor_next');label('bonus_advance');zp(0xf6,EX);zp(0xf6,EX);zp(0xf6,EX);jump(0x4c,'actor_coll');label('actor_coll');zp(0xb5,EX);ax(0xdd,AIR_PREVX);br(0xf0,'air_center');br(0x90,'air_left');lda(2);jump(0x4c,'air_pose_store');label('air_left');lda(1);jump(0x4c,'air_pose_store');label('air_center');lda(0);label('air_pose_store');ax(0x9d,AIR_POSE);e(0xa0,0);label('player_shot_coll');ay(0xb9,SA);br(0xf0,'next_ps');near(EX,SX,11,'next_ps',True,True);near(EY,SY,11,'next_ps',True,True);lda(0);ay(0x99,SA);zp(0xd6,HP);far(0xd0,'actor_next');zp(0x74,EA);zp(0xe6,SCORE);lda(8);zp(0x85,AT2);lda(18);zp(0x95,FA);zp(0xb5,EX);zp(0x95,FX);zp(0xb5,EY);zp(0x95,FY);sta(KILLY);zp(0xb5,EX);sta(KILLX);jump(0x20,'award');jump(0x4c,'actor_next');label('next_ps');e(0xc8,0xc0,S);br(0xf0,'body_coll');jump(0x4c,'player_shot_coll')
label('body_coll');zp(0xa5,INV);far(0xd0,'actor_next');zp(0xa5,CX);e(0x18,0x69,9);zp(0x85,TEMP);near(EX,TEMP,9,'actor_next',True);zp(0xa5,PY);e(0x18,0x69,8);zp(0x85,TEMP);near(EY,TEMP,9,'actor_next',True);jump(0x20,'hurt');label('actor_next');e(0xe8,0xe0,N);br(0xf0,'actors_done');jump(0x4c,'actor_loop');label('actors_done')
# Enemy bullets: 8-slot pool, fixed horizontal direction on spawn, vertical speed 2.
e(0xa2,0);label('hostile_loop');zp(0xb5,HA);far(0xf0,'hostile_next');zp(0xb5,HY);e(0x18);ax(0x7d,HVD);zp(0x95,HY);e(0xc9,24);br(0x90,'hostile_offscreen');e(0xc9,222);br(0x90,'hostile_move');label('hostile_offscreen');zp(0x74,HA);jump(0x4c,'hostile_next');label('hostile_move');zp(0xb5,HD);br(0xf0,'hostile_hit');e(0xc9,1);br(0xf0,'hostile_right');zp(0xb5,HX);br(0xf0,'hostile_kill');zp(0xd6,HX);jump(0x4c,'hostile_hit');label('hostile_right');zp(0xb5,HX);e(0xc9,239);br(0xb0,'hostile_kill');zp(0xf6,HX);jump(0x4c,'hostile_hit');label('hostile_kill');zp(0x74,HA);jump(0x4c,'hostile_next');label('hostile_hit');zp(0xa5,INV);far(0xd0,'hostile_next');zp(0xa5,CX);e(0x18,0x69,9);zp(0x85,TEMP);near(HX,TEMP,2,'hostile_next',True);zp(0xa5,PY);e(0x18,0x69,8);zp(0x85,TEMP);near(HY,TEMP,2,'hostile_next',True);zp(0x74,HA);jump(0x20,'hurt');label('hostile_next');e(0xe8,0xe0,B);br(0xf0,'hostile_done');jump(0x4c,'hostile_loop');label('hostile_done')
# Fire from rotating actor slot every 12 frames; avoid projectiles spawned near player.
load(BSTATE);far(0xd0,'enemy_done');zp(0xa5,WAVE);e(0xc9,8);br(0x90,'fire_early');zp(0xa5,CLOCK);e(0x29,7);jump(0x4c,'fire_gate');label('fire_early');zp(0xa5,CLOCK);e(0x29,15);label('fire_gate');far(0xd0,'enemy_done');e(0xa2,0);label('find_bullet');zp(0xb5,HA);br(0xf0,'bullet_slot');e(0xe8,0xe0,B);br(0xd0,'find_bullet');jump(0x4c,'enemy_done');label('bullet_slot');zp(0xa4,PHASE);lda(N);zp(0x85,COUNT);label('find_shooter');ay(0xb9,EA);br(0xf0,'next_shooter');ay(0xb9,MODE);e(0x29,0x80);br(0xd0,'next_shooter');ay(0xb9,EY);e(0xc9,128);br(0x90,'shooter_found');label('next_shooter');e(0xc8,0xc0,N);br(0x90,'shooter_wrap');e(0xa0,0);label('shooter_wrap');zp(0xc6,COUNT);br(0xd0,'find_shooter');jump(0x4c,'enemy_done');label('shooter_found');lda(2);ax(0x9d,HVD);lda(7);zp(0x85,AT1);lda(1);zp(0x95,HA);ay(0xb9,EX);zp(0x95,HX);ay(0xb9,EY);zp(0x95,HY);zp(0xb5,HX);e(0x38);zp(0xe5,CX);e(0x18,0x69,12,0xc9,24);br(0x90,'hostile_straight');zp(0xb5,HX);zp(0xc5,CX);br(0x90,'hostile_aim_right');lda(2);jump(0x4c,'hostile_dir');label('hostile_aim_right');lda(1);jump(0x4c,'hostile_dir');label('hostile_straight');lda(0);label('hostile_dir');zp(0x95,HD);e(0xc8,0xc0,N);br(0x90,'phase_ok');e(0xa0,0);label('phase_ok');zp(0x84,PHASE);label('enemy_done');load(DEAD);br(0xd0,'inv_done');zp(0xa5,INV);br(0xf0,'inv_done');zp(0xc6,INV);label('inv_done')
jump(0x20,'ground_update');jump(0x20,'turret_update');jump(0x20,'item_update')
# PSG tick, independent channels for laser, hostile, and explosion body/noise.
# Called before SAT/raster; no blocking delay, no DDA playback.
for name,ch,timer,noise in [('laser',0,AT0,False),('enemy',1,AT1,False),('boom',2,AT2,False),('noise',4,AT2,True),('hurt_body',3,AT3,False),('hurt_noise',5,AT3,True)]:
 lda(ch);sta(0x800);zp(0xa6,timer)
 if ch>=2:br(0xf0,'music_free_'+name)
 if name=='hurt_noise':e(0xe0,19);br(0x90,'hurt_noise_in');e(0xa2,18);label('hurt_noise_in')
 for k,regaddr in [(0,0x802),(1,0x803),(2,0x804)]+([(3,0x807)] if noise else []):
  e(0xbd);word(audio_addrs[name][k]);sta(regaddr)
 if ch>=2:label('music_free_'+name)
jump(0x20,'warning_sound');e(0x20);word(0x4900)
for t in (AT0,AT1,AT2,AT3):
 zp(0xa5,t);br(0xf0,'audio_end_'+str(t));zp(0xc6,t);label('audio_end_'+str(t))
jump(0x4c,'frame')
# Upload row with direct page pointer, alternating VDC data ports.
label('uploadrow');zp(0xa5,ROW);e(0x0a);zp(0xa5,RH);e(0x2a,0x29,3,0x18,0x69,88,0x53,0x20)
# bank = 4 + ((row>>7)&3); pointer = A000+(row&127)*64; BAT row=(row&63)*64
# low byte from low 2 bits
zp(0xa5,ROW);e(0x29,3,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a);zp(0x85,PTR);e(3,0);sta(2)
zp(0xa5,ROW);e(0x29,0x3f,0x4a,0x4a);sta(3);zp(0xa5,ROW);e(0x29,0x7f,0x4a,0x4a,0x09,0xa0);zp(0x85,PTR+1)
e(3,2,0xa0,0);label('copyrow');e(0xb1,PTR);sta(2);e(0xc8,0xb1,PTR);sta(3);e(0xc8,0xc0,64);br(0xd0,'copyrow');e(0x60)
# Ground actors: exact world routes, camera-relative placement; no wrap or water movement.
label('ground_update');zp(0x64,GSHOOT);e(0xa2,0);label('ground_loop');lda(0);ax(0x9d,GV);load(BSTATE);far(0xd0,'ground_next');e(0xe0,G);br(0x90,'ground_soldier');jump(0x20,'convoy_position');ax(0xbd,GV);far(0xf0,'ground_next');jump(0x4c,'ground_coll');label('ground_soldier');ax(0xbd,GHP);far(0xf0,'ground_next');
# Pointer $8000 + actor*256, Y=(CLOCK&63)*4. World coordinate subtraction uses 16 bits.
zp(0x64,PTR);e(0x8a,0x18,0x69,0x80);zp(0x85,PTR+1);zp(0xa5,CLOCK);e(0x29,63,0x0a,0x0a,0xa8);e(0xb1,PTR);ax(0x9d,GX);e(0xc8,0xb1,PTR,0x38);zp(0xe5,CY);zp(0x85,GTMP);e(0xc8,0xb1,PTR);zp(0xe5,CY+1);far(0xd0,'ground_next');zp(0xa5,GTMP);e(0xc9,8);far(0x90,'ground_next');e(0xc9,193);far(0xb0,'ground_next');e(0x18,0x69,16);ax(0x9d,GY);e(0xc8,0xb1,PTR);ax(0x9d,GP);lda(1);ax(0x9d,GV)
# Retain aim direction briefly after firing (walking frame still alternates).
ax(0xbd,GAT);br(0xf0,'ground_coll');ax(0xde,GAT);ax(0xbd,GP);e(0x29,1,0x18);ax(0x7d,GAIM);ax(0x9d,GP)
label('ground_coll');e(0xa0,0);label('ground_hit_loop');ay(0xb9,SA);br(0xf0,'ground_hit_next')
for a,b in ((GX,SX),(GY,SY)):
 ax(0xbd,a);e(0x38);ay(0xf9,b);e(0x18,0x69,8,0xc9,16);br(0xb0,'ground_hit_next')
lda(0);ay(0x99,SA);ax(0xde,GHP);far(0xd0,'ground_fire');lda(0);ax(0x9d,GV);zp(0xe6,SCORE);lda(8);zp(0x85,AT2)
# Allocate one explosion in existing free effect pool. Preserve soldier X in GTMP.
e(0x8a);zp(0x85,GTMP);e(0xa8,0xa2,0);label('ground_fx_search');zp(0xb5,FA);br(0xf0,'ground_fx_slot');e(0xe8,0xe0,N);br(0xd0,'ground_fx_search');jump(0x4c,'ground_fx_done');label('ground_fx_slot');lda(18);zp(0x95,FA);ax(0xb9,GX);zp(0x95,FX);ax(0xb9,GY);zp(0x95,FY);label('ground_fx_done');zp(0xa6,GTMP);ax(0xbd,GX);sta(KILLX);ax(0xbd,GY);sta(KILLY);jump(0x20,'award');jump(0x4c,'ground_next')
label('ground_hit_next');e(0xc8,0xc0,S);br(0xd0,'ground_hit_loop')
# Fire at most one ground projectile each 32 frames, independent cadence from air (frame 8).
label('ground_fire');zp(0xa5,GSHOOT);far(0xd0,'ground_next');e(0xe0,G);br(0x90,'soldier_fire_gate');zp(0xa5,CLOCK);e(0x29,63,0xc9,8);far(0xd0,'ground_next');jump(0x4c,'ground_aim');label('soldier_fire_gate');zp(0xa5,CLOCK);e(0x29,31,0xc9,8);far(0xd0,'ground_next');label('ground_aim')
# direction toward player: compute unsigned magnitude and sign separately, avoid wrap on wide screen.
# Top-left actor position vs player center expressed in same 16x16 convention.
zp(0xa5,CX);e(0x18,0x69,8);ax(0xdd,GX);br(0x90,'g_left');e(0x38);ax(0xfd,GX);zp(0x85,GDX);lda(2);zp(0x85,GDIR);lda(1);jump(0x4c,'g_dx');label('g_left');zp(0x85,GTMP);ax(0xbd,GX);e(0x38);zp(0xe5,GTMP);zp(0x85,GDX);lda(3);zp(0x85,GDIR);lda(2);label('g_dx');zp(0x85,TARGET)
zp(0xa5,PY);e(0x18,0x69,8);ax(0xdd,GY);br(0x90,'g_up');e(0x38);ax(0xfd,GY);zp(0x85,GDY);lda(0);zp(0x85,GTMP);lda(2);jump(0x4c,'g_dy');label('g_up');zp(0x85,GTMP);ax(0xbd,GY);e(0x38);zp(0xe5,GTMP);zp(0x85,GDY);lda(1);zp(0x85,GTMP);lda(254);label('g_dy');zp(0x85,COUNT)
# Pick cardinal direction to display according to dominant axis. Aim uses both axes if outside deadzone.
zp(0xa5,GDX);zp(0xc5,GDY);br(0xb0,'g_face');zp(0xa5,GTMP);zp(0x85,GDIR);label('g_face');zp(0xa5,GDX);e(0xc9,10);br(0xb0,'g_h_ok');zp(0x64,TARGET);label('g_h_ok');zp(0xa5,GDY);e(0xc9,10);br(0xb0,'g_v_ok');zp(0x64,COUNT);label('g_v_ok');zp(0xa5,TARGET);zp(0x05,COUNT);far(0xf0,'ground_next')
# Search hostile projectile pool. X saved in GTMP, Y = soldier index.
e(0x8a,0xa8);zp(0x85,GTMP);e(0xa2,0);label('g_bullet_find');zp(0xb5,HA);br(0xf0,'g_bullet_slot');e(0xe8,0xe0,B);br(0xd0,'g_bullet_find');jump(0x4c,'g_fire_restore');label('g_bullet_slot');lda(1);zp(0x95,HA);zp(0x85,GSHOOT);lda(7);zp(0x85,AT1);ax(0xb9,GX);zp(0x95,HX);ax(0xb9,GY);zp(0x95,HY);zp(0xa5,TARGET);zp(0x95,HD);zp(0xa5,COUNT);ax(0x9d,HVD);zp(0xa5,GDIR);e(0x0a);ax(0x99,GAIM);ax(0x99,GP);lda(8);ax(0x99,GAT);label('g_fire_restore');zp(0xa6,GTMP)
label('ground_next');e(0xe8,0xe0,G_TOTAL);far(0xd0,'ground_loop');e(0x60)
# Extended RC gameplay routines (source is executed in this assembler's namespace).
rc_source=(P/'rc_logic.py').read_text(); rc_prefix,rc_boss=rc_source.split('# Boss controller:',1)
exec(rc_prefix,globals())
# MPR3 is free after the initial terrain transfer. Keep boss code in a dedicated bank.
main_code,main_fixes=c,fixes
c=bytearray();fixes=[];code_base=0x6000
exec('# Boss controller:'+rc_boss,globals());exec((P/'convoy_logic.py').read_text(),globals())
boss_code,boss_fixes=c,fixes
c,fixes=main_code,main_fixes;code_base=0xe000
exec((P/'event_logic.py').read_text(),globals())
# Title animation runs only in VBlank. COUNT saturates at 8 after the fade.
label('title_effect');zp(0xa5,COUNT);e(0xc9,8);br(0xb0,'title_pulse');zp(0xa5,TICK);e(0x29,3);br(0xd0,'title_fx_done');zp(0xa5,COUNT);e(0x0a,0x0a,0x0a,0x0a,0x0a,0xaa);zp(0xe6,COUNT);lda(16);sta(0x402);stz(0x403);e(0xa0,16);label('title_fade_loop');ax(0xbd,0x8100);sta(0x404);e(0xe8);ax(0xbd,0x8100);sta(0x405);e(0xe8,0x88);br(0xd0,'title_fade_loop');e(0x60)
label('title_pulse');zp(0xa5,TICK);e(0x29,7);br(0xd0,'title_fx_done');zp(0xa5,TICK);e(0x29,0x38,0x0a,0x0a,0xaa);lda(16);sta(0x402);stz(0x403);e(0xa0,16);label('title_pulse_loop');ax(0xbd,0x8200);sta(0x404);e(0xe8);ax(0xbd,0x8200);sta(0x405);e(0xe8,0x88);br(0xd0,'title_pulse_loop');label('title_fx_done');e(0x60)
label('irq');load(0);e(0x40)
for block,refs,baseaddr in ((c,fixes,0xe000),(boss_code,boss_fixes,0x6000)):
 for p,n,t in refs:
  a=labels[n]
  if t=='abs':block[p:p+2]=W(a)
  else:
   v=a-(baseaddr+p+1);assert -128<=v<=127,(n,v);block[p]=v&255
assert len(c)<0x1ff6 and len(boss_code)<=8192
rom=bytearray(262144);rom[:len(c)]=c
for i in range(4):rom[0x1ff6+i*2:0x1ff8+i*2]=W(labels['irq'])
rom[0x1ffe:0x2000]=W(labels['reset']);rom[0x2000:0x6000]=(P/'tiles.bin').read_bytes();rom[0x6000:0x6020]=(P/'paleta_vce.bin').read_bytes();rom[0x6020:0x6040]=(P/'barcelona_pal.bin').read_bytes();rom[0x8000:0xe000]=(P/'mapa_bat_logico.bin').read_bytes();rom[0xe000:0x10000]=bank5;rom[0x10000:0x14000]=(P/'tiles_extra.bin').read_bytes()
rom[0x14000:0x14000+len(title_tiles)]=title_tiles;rom[0x18000:0x18000+len(title_bat)]=title_bat;rom[0x1a000:0x1a020]=title_pal;rom[0x1a100:0x1a300]=title_fx;rom[0x1c000:0x1c000+len(sprites)]=sprites;rom[0x1e000:0x1e000+len(routes)]=routes
rom[0x20000:0x22000]=rc_art;rom[0x21800:0x21800+len(tt)]=tt
rom[0x26000:0x26200]=(P/'trono_dano.bin').read_bytes();rom[0x26800:0x27a00]=rodas_art;rom[0x27a00:0x27a20]=rodas_pal;rom[0x27a20:0x27ae4]=rodas_hull;rom[0x27ae4:0x27aec]=bytes([88,108,132,151,37,53,53,37]);rom[0x26600:0x26620]=ice_palette;rom[0x28000:0x28000+len(boss_code)]=boss_code
rom[0x22000:0x23800]=b''.join(event_pages);rom[0x24000:0x24000+len(event_art)]=event_art;rom[0x25fe0:0x26000]=b''.join(W(v) for v in event_palette)
assert rom[0x1c000:0x1c000+len(sprites)]==sprites
assert bank5[0xe00:0xe20]==b''.join(W(v) for v in hp)
assert rom[0xe000+0xe20:0xe000+0xea0]==sp
(P/'symbols.json').write_text(json.dumps(labels,indent=2));out=P/'NEPTUNO_ATACA_PCE_BARCELONA_RC3.pce';out.write_bytes(rom);print(len(rom),hashlib.sha256(rom).hexdigest(),len(c),labels)
