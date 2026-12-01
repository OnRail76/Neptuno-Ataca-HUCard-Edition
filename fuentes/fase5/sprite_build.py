from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np, struct,json
P=Path(__file__).parent
# VCE palette (r,g,b 3-bit), index 0 transparent. All artwork decoded to native blocks.
C=[(0,0,0),(1,0,1),(7,0,0),(7,7,7),(0,6,7),(7,6,0),(1,2,7),(0,1,3),(3,3,4),(5,5,6),(4,0,0),(7,3,0),(5,1,6),(2,6,1),(1,3,0),(7,6,4)]
RGB=np.array(C,dtype=float)*255/7
im=Image.open(P/'referencia_sprites.png').convert('RGB'); atlas=Image.open(P/'referencia_atlas.png').convert('RGB')
def crop(src,box,size,canvas=None):
 a=src.crop(box).resize(size,Image.Resampling.BOX); v=np.asarray(a,dtype=float); mask=(v.max(2)>42)&(np.linalg.norm(v-np.array([4,5,19]),axis=2)>43)
 idx=((v[:,:,None,:]-RGB[None,None,1:,:])**2).sum(3).argmin(2)+1; idx[~mask]=0
 out=Image.fromarray(idx.astype('uint8'),'P');
 if canvas:
  q=Image.new('P',canvas);q.paste(out,((canvas[0]-size[0])//2,(canvas[1]-size[1])//2));out=q
 return out
def tilt(src,sgn):
 out=Image.new('P',(32,32)); a=np.asarray(src); center=16
 # modest asymmetric banking, preserve centered cockpit
 for y in range(32):
  for x in range(32):
   if a[y,x]:
    xx=round(center+(x-center)*(0.78 if (x-center)*sgn<0 else 1.0)+sgn*(y-16)*.08)
    if 0<=xx<32:out.putpixel((xx,y),int(a[y,x]))
 return out
ship=crop(im,(28,201,190,333),(26,26),(32,32)); left=tilt(ship,-1);right=tilt(ship,1)
# Fighters in latest approved sheet, two engine frames; all point down in gameplay.
inter=crop(im,(541,115,634,190),(16,16)); inter2=crop(im,(667,115,760,190),(16,16))
# source fighters' nose points down (red cockpit at upper center, point at bottom); no new family.
skull=crop(im,(534,250,633,329),(16,16));skull2=crop(im,(655,250,753,329),(16,16))
# Small craft and heavy bomber from previous approved atlas; the latter padded to hardware 32x16.
cu=crop(atlas,(205,540,274,610),(16,16));cu2=crop(atlas,(281,540,350,610),(16,16))
heavy=crop(atlas,(501,540,604,611),(24,16),(32,16));heavy2=crop(atlas,(611,540,716,611),(24,16),(32,16))
# Draw native 16px ground actors; rotation preserves base footprint, direction visible.
def turret(direction,fire):
 a=Image.new('P',(16,16));d=ImageDraw.Draw(a);d.ellipse((1,1,14,14),fill=1);d.ellipse((2,2,13,13),fill=8);d.arc((2,2,13,13),180,310,fill=9,width=2);d.ellipse((5,5,10,10),fill=7);d.rectangle((7,0,8,7),fill=9);d.line((7,0,7,5),fill=3);d.point((8,0),fill=5 if fire else 9);d.point((5,9),fill=2);d.point((10,9),fill=2);return a.rotate(direction*90)
def soldier(direction,frame):
 a=Image.new('P',(16,16));d=ImageDraw.Draw(a);d.ellipse((5,2,10,7),fill=1);d.ellipse((6,2,10,5),fill=13);d.line((6,3,9,3),fill=3);d.rectangle((5,6,10,10),fill=14);d.rectangle((6,6,9,7),fill=13);d.line((5,9,3+frame,13),fill=15,width=2);d.line((10,9,12-frame,13),fill=15,width=2);d.line((3+frame,13,5+frame,13),fill=1,width=2);d.line((10-frame,13,12-frame,13),fill=1,width=2);d.line((8,7,8,0),fill=1,width=2);d.line((8,1,8,6),fill=9);return a.rotate(direction*90)
def tank(frame):
 a=Image.new('P',(16,16));d=ImageDraw.Draw(a);d.rectangle((1,1,14,14),fill=1);d.rectangle((2,1,4,14),fill=8);d.rectangle((11,1,13,14),fill=8)
 for y in range(frame,15,3):d.line((2,y,4,y),fill=9);d.line((11,y,13,y),fill=9)
 d.rectangle((5,2,10,13),fill=14);d.rectangle((6,3,9,10),fill=13);d.ellipse((5,4,10,10),fill=1);d.ellipse((6,5,9,9),fill=13);d.rectangle((7,8,8,15),fill=5);return a
shot=Image.new('P',(16,16));d=ImageDraw.Draw(shot);d.rounded_rectangle((7,2,9,12),radius=1,fill=5);d.line((8,3,8,11),fill=3)
blue=shot.copy();blue=blue.point(lambda x:4 if x==5 else x)
ball=Image.new('P',(16,16));d=ImageDraw.Draw(ball);d.ellipse((4,4,11,11),fill=2);d.ellipse((5,5,10,10),fill=11);d.ellipse((6,6,9,9),fill=5);d.rectangle((7,7,8,8),fill=3)
def boom(frame):
 a=Image.new('P',(16,16));d=ImageDraw.Draw(a)
 if frame==0:d.polygon([(8,1),(10,5),(14,3),(12,7),(15,10),(10,10),(8,15),(6,11),(1,13),(4,8),(1,4),(6,5)],fill=2);d.ellipse((4,4,11,11),fill=5);d.ellipse((6,6,9,9),fill=3)
 if frame==1:
  for x,y in [(4,4),(8,3),(11,5),(12,9),(9,12),(4,11),(3,8),(8,8)]:d.ellipse((x-3,y-3,x+3,y+3),fill=2);d.ellipse((x-2,y-2,x+2,y+2),fill=11);d.point((x,y),fill=5)
  d.ellipse((5,5,10,10),fill=3)
 if frame==2:
  for x,y in [(2,3),(8,1),(13,4),(14,10),(10,14),(3,13),(1,8)]:d.ellipse((x-1,y-1,x+1,y+1),fill=2);d.point((x,y),fill=5)
 return a
def capsule(letter,frame):
 a=Image.new('P',(16,16));d=ImageDraw.Draw(a);d.rounded_rectangle((1,1,14,14),radius=3,fill=1,outline=3 if frame else 5);d.rectangle((4,4,11,11),fill=7);d.text((5,3),letter,fill=5 if letter=='P' else 4);return a
assets={'player':ship,'player_left':left,'player_right':right,'shot':shot,'interceptor0':inter,'interceptor1':inter2,'enemy_shot':ball,'explosion0':boom(0),'explosion1':boom(1),'explosion2':boom(2),'skull0':skull,'skull1':skull2,'wedge0':cu,'wedge1':cu2,'bomber0':heavy,'bomber1':heavy2,'tank0':tank(0),'tank1':tank(1),'power0':capsule('P',0),'power1':capsule('P',1),'repair0':capsule('+',0),'repair1':capsule('+',1),'shot_blue':blue}
# RC5: preserve the entire central fuselage, only compress an outer wing by one
# pixel in a banking pose. No animation clock selects these poses in flight.
def bank_air(src,direction):
 a=src.copy(); w,h=a.size; mid=w//2
 for y in range(h):
  # Keep central 8 pixels and the nose / engine anchored. Shorten only the far wing.
  if direction<0:
   for x in range(mid+4,w-1): a.putpixel((x,y),src.getpixel((x+1,y)))
   a.putpixel((w-1,y),0)
  else:
   for x in range(mid-5,0,-1): a.putpixel((x,y),src.getpixel((x-1,y)))
   a.putpixel((0,y),0)
 return a
# Update the two existing secondary slots; append the opposite banking pose
# after the ground bank to preserve the original IDs of all other sprites.
assets['interceptor1']=bank_air(assets['interceptor0'],-1)
assets['wedge1']=bank_air(assets['wedge0'],-1)
# Reserve future optional lights on fixed geometry; no recropped silhouettes.
def light_frame(src,coords):
 a=src.copy()
 for x,y in coords:
  if a.getpixel((x,y)):a.putpixel((x,y),5 if a.getpixel((x,y)) in (2,11,5) else 4)
 return a
assets['bomber1']=light_frame(assets['bomber0'],[(10,2),(21,2)])
assets['skull1']=light_frame(assets['skull0'],[(6,8),(9,8)])
for typ,fn in [('turret',turret),('soldier',soldier)]:
 for direction in range(4):
  for frame in range(2):assets[f'{typ}{direction}_{frame}']=fn(direction,frame)
# Approved 16x16 green soldier, with its independent native palette.
DIRECTIONS=('abajo','arriba','derecha','izquierda')
spal=(P/'soldado_verde/verde_paleta.bin').read_bytes()
assert len(spal)==32
sold_rgb=np.array([((v>>3&7)*255/7,(v>>6&7)*255/7,(v&7)*255/7) for v in struct.unpack('<16H',spal)])
for direction,name in enumerate(DIRECTIONS):
 for frame in range(2):
  src=Image.open(P/'soldado_verde'/f'verde_{name}_{frame}.png').convert('RGBA'); pixels=np.asarray(src)
  idx=((pixels[:,:,:3,None].transpose(0,1,3,2).astype(float)-sold_rgb[None,None,1:,:])**2).sum(3).argmin(2)+1
  idx[pixels[:,:,3]==0]=0
  assets[f'soldier{direction}_{frame}']=Image.fromarray(idx.astype('uint8'),'P')
# RC6: one dedicated palette index at the exact shared hitpoint.
for name in ('player','player_left','player_right'):
 assert assets[name].getpixel((16,15)) != 0
 assets[name].putpixel((16,15),12)
assets['interceptor_right']=bank_air(assets['interceptor0'],1)
assets['wedge_right']=bank_air(assets['wedge0'],1)
def sprite_bytes(a):return b''.join(struct.pack('<H',sum(((a.getpixel((x,y))>>b)&1)<<(15-x) for x in range(16))) for b in range(4) for y in range(16))
patterns=bytearray(); ids={}; out=P/'sprites';out.mkdir(exist_ok=True)
for name,a in assets.items():
 align=512 if a.size==(32,32) else 256 if a.width==32 else 128
 while len(patterns)%align:patterns+=bytes(128)
 ids[name]=0x2a0+len(patterns)//64
 for y in range(0,a.height,16):
  for x in range(0,a.width,16):patterns+=sprite_bytes(a.crop((x,y,x+16,y+16)))
 a.putpalette([round(x) for rgb in (sold_rgb if name.startswith('soldier') else np.array([((0,5,6) if i==12 else c) for i,c in enumerate(C)])*255/7 if name.startswith('player') else RGB) for x in rgb]+[0]*720);a.info['transparency']=0;a.convert('RGBA').save(out/(name+'.png'))
assert len(patterns)<=0x1c00 and 0x5400+len(patterns)//2<=0x7000
(P/'sprites_pce.bin').write_bytes(patterns);(P/'sprite_ids.json').write_text(json.dumps(ids,indent=2));(P/'sprite_palettes.bin').write_bytes(b''.join(struct.pack('<H',(g<<6)|(r<<3)|b) for palette in [C,[((7,0,1) if i==6 else (3,0,1) if i==7 else rgb) for i,rgb in enumerate(C)],[((5,1,6) if i==6 else (2,0,3) if i==7 else rgb) for i,rgb in enumerate(C)]] for r,g,b in palette)+spal)
# native-size sprites on dark sea, enlarged with nearest-neighbor for inspection
sheet=Image.new('RGB',(320,((len(assets)+7)//8)*44),(5,43,82));d=ImageDraw.Draw(sheet)
for i,(n,a) in enumerate(assets.items()):
 x=i%8*40;y=i//8*44; rgba=a.convert('RGBA');sheet.paste(rgba,(x+(40-a.width)//2,y),rgba);d.text((x,y+32),n[:7],fill='white')
sheet.resize((960,sheet.height*3),Image.Resampling.NEAREST).save(P/'sprites_preview.png')
print(ids,len(patterns))
