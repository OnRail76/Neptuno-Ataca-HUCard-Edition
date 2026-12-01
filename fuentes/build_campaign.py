from pathlib import Path
import subprocess, json, struct
from PIL import Image
import numpy as np
from sklearn.cluster import KMeans
P=Path(__file__).resolve().parent
names=['FASE1_RC6','GRECIA_RC1','SIRIA_RC3','FRANCIA_RC5','BARCELONA_RC3']
W=lambda n:struct.pack('<H',n)
rom=bytearray(1048576); manifests=[]
for i,n in enumerate(names):
 d=P/f'fase{i+1}'; off=i*21
 q=subprocess.run(['python','build.py'],cwd=d,capture_output=True,text=True)
 if q.returncode: raise RuntimeError(q.stderr)
 raw=(d/f'NEPTUNO_ATACA_PCE_{n}.pce').read_bytes(); assert not any(raw[21*8192:]);rom[off*8192:(off+21)*8192]=raw[:21*8192]
 air=(d/'air_bank.bin').read_bytes();rom[(112+i)*8192:(112+i)*8192+len(air)]=air
 sym=json.loads((d/'symbols.json').read_text());manifests.append({'fase':i+1,'base':off,'symbols':sym,'source':n});print(n,'compiled',flush=True)
# Retain the approved final artwork byte for byte.
pat=(P/'final_tiles.bin').read_bytes();bat=(P/'final_bat.bin').read_bytes();pal=(P/'final_pal.bin').read_bytes()
rom[106*8192:106*8192+len(pat)]=pat;rom[110*8192:111*8192]=bat;rom[111*8192:111*8192+len(pal)]=pal
# Reuse source emitter, but helper executes in logical $4000, bank 105.
ns={};exec((P/'fase1'/'build.py').read_text().split('# Bank 4:')[0].replace('P=Path(__file__).parent','P=Path(".")').replace('0xe000+len(c)','0x4000+len(c)'),ns);ns['code_base']=0x4000
ns['chars']=list(dict.fromkeys(' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789:-'));ns['acute']=len(ns['chars'])+6
exec("def far(op,n):\n e({0xf0:0xd0,0xd0:0xf0}[op],3);jump(0x4c,n)",ns)
exec('''
# shared RAM: previous raw nibbles, down count, menu, phase, lives, score, current, cheat
label('title_input');lda(1);sta(0x1000);lda(3);sta(0x1000);e(0xea,0xea);lda(1);sta(0x1000);e(0xea,0xea,0xea,0xea);load(0x1000);e(0x29,15);sta(0x2f0b);stz(0x1000);e(0xea,0xea,0xea,0xea);load(0x1000);e(0x29,15);sta(0x2f0c)
# active-low directions, press edges; latch last values after each poll
load(0x2f0b);e(0x29,4);br(0xd0,'down_done');load(0x2f01);e(0x29,4);br(0xf0,'down_done');load(0x2f02);e(0xc9,2);br(0xb0,'down_done');e(0xee);word(0x2f02)
label('down_done');load(0x2f03);br(0xd0,'secret_nav');jump(0x20,'difficulty_input');jump(0x4c,'run_check');label('secret_nav');load(0x2f0b);e(0x29,2);br(0xd0,'left_check');load(0x2f01);e(0x29,2);br(0xf0,'left_check');e(0xee);word(0x2f04);load(0x2f04);e(0xc9,5);br(0x90,'left_check');stz(0x2f04)
label('left_check');load(0x2f0b);e(0x29,8);br(0xd0,'menu_draw');load(0x2f01);e(0x29,8);br(0xf0,'menu_draw');load(0x2f04);br(0xd0,'left_dec');lda(5);sta(0x2f04);label('left_dec');e(0xce);word(0x2f04)
label('menu_draw');jump(0x20,'draw_menu')
label('run_check');load(0x2f0b);sta(0x2f01);load(0x2f0c);e(0x29,8);br(0xf0,'run_low');lda(1);sta(0x2f00);jump(0x4c,'no_run')
label('run_low');load(0x2f00);br(0xf0,'no_run');stz(0x2f00);load(0x2f03);br(0xd0,'menu_start');load(0x2f02);e(0xc9,2);br(0x90,'ordinary');lda(1);sta(0x2f03);sta(0x2f0a);jump(0x20,'draw_menu');jump(0x4c,'no_run')
label('menu_start');load(0x2f04);br(0xf0,'ordinary');sta(0x2f09);jump(0x4c,'dispatch');label('ordinary');lda(1);e(0x60);label('no_run');lda(0);e(0x60)
label('draw_menu');reg(0,22*64+6);e(3,2)
for ch in 'TRUCO ACTIVO FASE 0':
 idx=chars.index(ch);e(0x13,idx,0x23,0x35)
load(0x2f04);e(0x18,0x69,chars.index('1'));sta(2);lda(0x35);sta(3);e(0x60)
assert len(c)<0x200
while len(c)<0x200:e(0)
label('transition');load(0x2291);e(0xc9,2);br(0xd0,'back_title');load(0x2f09);e(0xc9,4);far(0xf0,'ending');load(0x2031);sta(0x2f05)
for j in range(3):load(0x22a8+j);sta(0x2f06+j)
e(0xee);word(0x2f09);jump(0x4c,'dispatch');label('back_title');stz(0x2f09)
label('dispatch');load(0x2f09);e(0xaa);e(0xbd);word(0x4300);e(0x53,0x80);e(0x4c);word(0xe000)
while len(c)<0x300:e(0)
e(0,21,42,63,84)
label('ending');reg(5,0);reg(15,0);reg(7,0);reg(8,0)
for ch in range(6):lda(ch);sta(0x800);stz(0x804)
for j in range(4):mapbank(106+j,16);vram(0x1000+j*4096,0x8000,min(8192,28672-j*8192))
mapbank(110,16);vram(0,0x8000,8192);mapbank(111,16);pal(0,0x8000,512);reg(5,0x88)
label('end_release');load(0);e(0x29,32);br(0xf0,'end_release');jump(0x20,'end_pad');e(0x29,8);br(0xf0,'end_release');label('end_wait');load(0);e(0x29,32);br(0xf0,'end_wait');jump(0x20,'end_pad');e(0x29,8);br(0xd0,'end_wait');jump(0x4c,'back_title')
label('end_pad');lda(1);sta(0x1000);lda(3);sta(0x1000);e(0xea,0xea);lda(1);sta(0x1000);e(0xea,0xea,0xea,0xea);stz(0x1000);e(0xea,0xea,0xea,0xea);load(0x1000);e(0x60)
# Left/right both toggle on press edge. Secret phase selector retains its own navigation.
label('difficulty_input');load(0x2f0b);e(0x29,10,0xc9,10);br(0xf0,'difficulty_draw');load(0x2f01);e(0x29,10,0xc9,10);br(0xd0,'difficulty_draw');load(0x2f0d);e(0x49,1);sta(0x2f0d)
label('difficulty_draw');reg(0,18*64+6);e(3,2);load(0x2f0d);br(0xd0,'difficulty_easy_label')
for ch in '- NORMAL -   FÁCIL  ':
 idx=acute if ch=='Á' else chars.index(ch);e(0x13,idx,0x23,0x35)
e(0x60);label('difficulty_easy_label')
for ch in '  NORMAL   - FÁCIL -':
 idx=acute if ch=='Á' else chars.index(ch);e(0x13,idx,0x23,0x35)
e(0x60)

''',ns)


c=ns['c'];labels=ns['labels'];fixes=ns['fixes']
for p,n,t in fixes:
 a=labels[n]
 if t=='abs':c[p:p+2]=W(a)
 else:
  v=a-(0x4000+p+1);assert -128<=v<=127,(n,v);c[p]=v&255
assert len(c)<8192;rom[105*8192:105*8192+len(c)]=c
from music_psg import install_music
install_music(rom)
(P/'campaign_symbols.json').write_text(json.dumps({'stages':manifests,'helper':labels},indent=2));(P/'NEPTUNO_ATACA_PCE_V1.2.1.pce').write_bytes(rom);print('ROM',len(rom), 'helper',len(c),flush=True)
