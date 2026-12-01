from pathlib import Path
import json,struct
P=Path(__file__).resolve().parent
ns={}; s=(P/'fase1'/'smoke_cpu.py').read_text().split('# Boot title')[0];s=s.replace("P=Path(__file__).parent",f'P=Path({str(P)!r})').replace("ROM=(P/'NEPTUNO_ATACA_PCE_FASE1_RC6.pce').read_bytes(); L=json.loads((P/'symbols.json').read_text())","ROM=(P/'NEPTUNO_ATACA_PCE_V1.2.1.pce').read_bytes(); L=json.loads((P/'campaign_symbols.json').read_text())['stages'][0]['symbols']").replace('return 0xff if self.port&1 else self.pad','return self.directions if self.port&1 else self.pad').replace('self.pad=0xff;','self.pad=0xff;self.directions=0xff;')
exec(s,ns);CPU=ns['CPU']; M=json.loads((P/'campaign_symbols.json').read_text());S=[x['symbols'] for x in M['stages']];H=M['helper']
def boot():
 c=CPU();c.run(S[0]['title_frame'],limit=1000000);return c
def title(c,dir=255,pad=255):
 c.directions=dir;c.pad=pad;c.pc=S[0]['title_pad'];c.run(S[0]['title_frame'],limit=1000000)
c=boot();title(c);c.pad=0xf7;c.pc=S[0]['title_pad'];c.run(S[0]['frame'],limit=1000000);assert c.mpr[7]==0 and c.ram[0x31]==3 and c.ram[0xf0a]==0
print('Boot + ordinary RUN, phase 1:',c.mpr,flush=True)
for i in range(5):
 assert c.mpr[7]==21*i,(i,c.mpr)
 c.pad=c.directions=255;c.pc=S[i]['frame'];c.run(S[i]['raster'],limit=1000000);assert c.vreg[0]==0x7100,(i,hex(c.vreg[0]));c.run(S[i]['frame'],limit=1000000)
 # Actual stage-specific BAT data initial row, exact tile payload in VRAM.
 raw=(P/f'fase{i+1}'/'tiles.bin').read_bytes();assert bytes().join(struct.pack('<H',x) for x in c.vram[0x1000:0x3000])==raw
 if i<4:
  c.ram[0x31]=2;c.ram[0x2a8:0x2ab]=bytes([0x25,0x12,0x01]);c.ram[0x291]=2;c.ram[0x2ae]=1;c.pc=S[i]['death_update'];c.run(S[i+1]['frame'],limit=1000000);assert c.ram[0x31]==2 and c.ram[0x2a8:0x2ab]==bytes([0x25,0x12,0x01]),(i,c.ram[0x31],c.ram[0x2a8:0x2ab]);print('Transition',i+1,'->',i+2,'score + lives preserved',flush=True)
 else:
  c.ram[0x291]=2;c.ram[0x2ae]=1;c.pc=S[i]['death_update'];c.run(H['end_release'],limit=1000000);assert c.vreg[5]==0x88 and c.vreg[7]==0 and c.vreg[8]==0;assert bytes().join(struct.pack('<H',x) for x in c.vram[0x1000:0x4800])==(P/'final_tiles.bin').read_bytes();assert bytes().join(struct.pack('<H',x) for x in c.vram[:4096])==(P/'final_bat.bin').read_bytes();assert bytes().join(struct.pack('<H',x) for x in c.vce[:256])==(P/'final_pal.bin').read_bytes();print('Ending exact tile/BAT/palette transfer verified',flush=True)
  c.run(H['end_wait']);c.pad=0xf7;c.run(S[0]['title_frame'],limit=1000000);assert c.mpr[7]==0 and c.ram[0xf0a]==0;print('Ending RUN -> title',flush=True)
# cheat menu, both directions, selected Barcelona
c=boot();title(c);title(c,0xfb);title(c);title(c,0xfb);title(c);title(c,pad=0xf7);assert c.ram[0xf03]==1 and c.ram[0xf0a]==1
assert c.vram[22*64+6]==0x3514,hex(c.vram[22*64+6]);title(c);title(c,0xf7);title(c);assert c.ram[0xf04]==4;c.pc=S[0]['title_pad'];c.pad=0xf7;c.run(S[4]['frame'],limit=1000000);assert c.mpr[7]==84 and c.ram[0x31]==3;c.pc=S[4]['hurt'];c.stack=[];c.run();assert c.ram[0x31]==3 and c.ram[0x290]==0;print('Down Down RUN -> secret selector, left wraps to phase 5, invincibility: OK',flush=True)
# normal death returns title from other phases
c.ram[0xf0a]=0;c.ram[0x291]=1;c.ram[0x2ae]=1;c.pc=S[4]['death_update'];c.run(S[0]['title_frame'],limit=1000000);assert c.mpr[7]==0;print('Game over -> title',flush=True)
