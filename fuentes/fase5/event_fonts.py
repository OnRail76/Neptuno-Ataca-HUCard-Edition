# Executed by build.py after the HUD glyph dictionary and tile encoder exist.
# Original pixel font, two integer-scaled display sizes, native 9-bit colors.
font_rows.update({'Á':'04080E111F1111','É':'04081F101E101F','Í':'04080E0404040E','Ó':'04080E1111110E','Ú':'0408111111110E','Ñ':'0A151119151311','!':'04040404040004','.':'00000000000004','+':'0004041F040400','©':'0E11171117110E','?':'0E110204040004'})
fontchars='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789ÁÉÍÓÚÑ:!.-+©? '
# Draw actual authored bitmaps; no antialiasing and no external fonts.
def glyph(ch,scale):
 im=Image.new('P',(6*scale,8*scale),0);d=ImageDraw.Draw(im)
 for yy,v in enumerate(bytes.fromhex(font_rows[ch])):
  for xx in range(5):
   if v&(16>>xx):d.rectangle((xx*scale,yy*scale,xx*scale+scale-1,yy*scale+scale-1),fill=1)
 return im
# Three 256x256 event maps share one bank. Index 5 is opaque black; index 0 is the global VCE backdrop.
event_tiles=[];event_index={};event_pages=[]
event_palette=[0,col(7,0,0),col(3,0,0),col(7,7,6),col(7,3,0)]+[0]*11
rgb=lambda v:((v>>3&7)*255//7,(v>>6&7)*255//7,(v&7)*255//7)
def write_text(im,txt,y,s,ink=1,shadow=2):
 x=(im.width-len(txt)*6*s+s)//2
 for j,ch in enumerate(txt):
  g=glyph(ch,s);mask=Image.frombytes('L',g.size,bytes(255 if v else 0 for v in g.getdata()))
  im.paste(shadow,(x+j*6*s+1,y+1),mask);im.paste(ink,(x+j*6*s,y),mask)
def event_page(name,lines,frame=False):
 im=Image.new('P',(256,256),5);d=ImageDraw.Draw(im)
 if frame:
  d.rectangle((12,72,243,151),outline=2,width=1)
  for x in range(16,240,12):
   d.line((x,76,x+5,76),fill=1);d.line((x,147,x+5,147),fill=1)
 for txt,y,s,ink,shadow in lines:write_text(im,txt,y,s,ink,shadow)
 out=bytearray()
 for y in range(0,256,8):
  for x in range(0,256,8):
   b=bytes(tile_bytes(im.crop((x,y,x+8,y+8))))
   if b not in event_index:event_index[b]=len(event_tiles);event_tiles.append(b)
   out+=W(0x2710+event_index[b])
 event_pages.append(bytes(out))
 im.putpalette([c for v in event_palette for c in rgb(v)]+[0]*(768-48))
 im=im.crop((0,0,256,224)).convert('RGB');im.save(P/(name+'_nativo.png'));im.resize((768,672),Image.Resampling.NEAREST).save(P/(name+'_preview.png'))
event_page('warning',[('PELIGRO:',87,2,1,2),('JEFE ACERCÁNDOSE',116,2,1,2)],True)
event_page('game_over',[('GAME OVER',101,3,1,4)])
event_page('fase_completada',[('VICTORIA',88,2,3,2),('NEPTUNO DERROTADO',116,2,3,2)])
event_art=b''.join(event_tiles);assert len(event_art)<=0x1de0 and 0x7100+len(event_art)//2<=0x8000
# Font sheet: three actual sizes on integer pixel grid, with complete character set.
from PIL import ImageFont
sheet=Image.new('RGB',(768,402),(10,15,25));d=ImageDraw.Draw(sheet)
for i,(name,s,y) in enumerate([('HUD / 5 x 7',1,12),('AVISOS / 10 x 14',2,96),('EVENTOS / 15 x 21',3,218)]):
 d.text((12,y),name,fill=(240,200,100));cell=24 if s<3 else 32;cols=30 if s<3 else 23
 for j,ch in enumerate(fontchars):
  g=glyph(ch,s);m=Image.frombytes('L',g.size,bytes(255 if v else 0 for v in g.getdata()));m=m.resize((m.width*(2 if s==1 else 1),m.height*(2 if s==1 else 1)),Image.Resampling.NEAREST)
  sheet.paste((255,235,180) if s==1 else (255,50,45),(12+(j%cols)*cell,y+20+(j//cols)*32),m)
sheet.save(P/'fuentes_sheet.png')
(P/'fuentes_5x7.json').write_text(__import__('json').dumps(font_rows,ensure_ascii=False,indent=2))
(P/'event_tiles.bin').write_bytes(event_art);(P/'event_bat.bin').write_bytes(b''.join(event_pages));(P/'event_pal.bin').write_bytes(b''.join(W(v) for v in event_palette))
