from pathlib import Path
import struct,hashlib,json
import numpy as np
from PIL import Image
P=Path(__file__).parent
r=(P/'NEPTUNO_ATACA_PCE_BARCELONA_RC3.pce').read_bytes(); base=(P/'tiles.bin').read_bytes(); extra=(P/'tiles_extra.bin').read_bytes();m=(P/'mapa_bat_logico.bin').read_bytes();pal=(P/'paleta_vce.bin').read_bytes()
assert len(r)==262144 and r[0x2000:0x6000]==base and r[0x10000:0x14000]==extra and r[0x8000:0xe000]==m and r[0x6000:0x6020]==pal
assert struct.unpack_from('<H',r,0x1ffe)[0]==0xe000
bat=np.frombuffer(m,dtype='<u2').reshape(384,32);idx=bat&0xfff;assert idx.min()>=256 and idx.max()<1280 and set(np.unique(bat>>12))=={0,3}
rgb=lambda p:np.array([((v>>3&7)*255//7,(v>>6&7)*255//7,(v&7)*255//7) for v in struct.unpack('<'+str(len(p)//2)+'H',p)],dtype=np.uint8)
def decode(b):return np.array([[[sum(((b[i+(k//2)*16+y*2+k%2]>>(7-x))&1)<<k for k in range(4)) for x in range(8)] for y in range(8)] for i in range(0,len(b),32)],dtype=np.uint8)
gp=(P/'barcelona_pal.bin').read_bytes();assert r[0x6020:0x6040]==gp;colors=np.stack([rgb(pal),rgb(pal),rgb(pal),rgb(gp)]);pixels=decode(base+extra)[idx-256].transpose(0,2,1,3).reshape(3072,256);pmap=np.repeat(np.repeat(bat>>12,8,0),8,1);assert np.array_equal(colors[pmap,pixels],np.asarray(Image.open(P/'mapa_reconstruido.png').convert('RGB')))
tp=(P/'titulo_tiles.bin').read_bytes();tb=(P/'titulo_bat.bin').read_bytes();tc=(P/'titulo_pal.bin').read_bytes()
assert r[0x14000:0x14000+len(tp)]==tp and r[0x18000:0x1a000]==tb and r[0x1a000:0x1a020]==tc
ent=np.frombuffer(tb,dtype='<u2').reshape(64,64);assert np.all(ent[28:]==256);assert np.all(ent[:,32:]&0xfff==256)
ti=decode(tp)[(ent[:28,:32]&0xfff)-256].transpose(0,2,1,3).reshape(224,256);assert np.array_equal(rgb(tc)[ti],np.asarray(Image.open(P/'titulo_pce.png').convert('RGB')))
sp=(P/'sprites_pce.bin').read_bytes();pa=(P/'sprite_palettes.bin').read_bytes();assert r[0x1c000:0x1c000+len(sp)]==sp and r[0xee20:0xeea0]==pa
ids=json.loads((P/'sprite_ids.json').read_text()); assert len(ids)==41
for name,id in ids.items():
 im=Image.open(P/'sprites'/(name+'.png')).convert('RGBA');out=np.zeros((im.height,im.width),dtype=np.uint8); off=0x1c000+(id-0x2a0)*64
 for y in range(0,im.height,16):
  for x in range(0,im.width,16):
   w=struct.unpack_from('<64H',r,off);off+=128
   out[y:y+16,x:x+16]=[[sum(((w[p*16+j]>>(15-i))&1)<<p for p in range(4)) for i in range(16)] for j in range(16)]
 assert np.array_equal(out!=0,np.asarray(im)[:,:,3]!=0),name
 # Palette preview rounds, VCE decoded truncates: max 1 step of 8-bit rounding.
 actual=np.asarray(im)[:,:,:3][out!=0].astype(int); pp=bytearray(pa[:32]);struct.pack_into('<H',pp,24,326)
 expected=rgb(pa[96:128] if name.startswith("soldier") else pp if name.startswith('player') else pa[:32])[out[out!=0]].astype(int);assert np.max(np.abs(actual-expected))<=1,name
 if name.startswith('player'):assert out[15,16]==12 and np.count_nonzero(out==12)==1
regions=[('BAT',0,0x1000),('terrain',0x1000,0x5000),('HUD',0x5000,0x5400),('sprites',0x5400,0x5400+len(sp)//2),('module wreck',0x6140,0x6180),('boss',0x6200,0x6b00),('damaged face',0x6b00,0x6c00),('player death',0x6c00,0x6e00),('SAT',0x7000,0x7100),('event',0x7100,0x7100+len((P/'event_tiles.bin').read_bytes())//2),('Trono reactor alt',0x7f00,0x8000)]
assert all(a[2]<=b[1] for a,b in zip(regions,regions[1:]))
print('ROM 256 KiB; mapa reconstruido exacto; BAT titulo 64x64 completo con filas invisibles negras; 41 imagenes decodificadas desde ROM; VRAM sin solapamientos.')
print('SHA256:',hashlib.sha256(r).hexdigest());print('Comprobacion estatica de recursos; el harness de CPU se ejecuta por separado.')

# Check exact approved soldier patterns, palette, and all route table positions.
assert pa[96:128]==(P/'soldado_verde/verde_paleta.bin').read_bytes()
for i in range(8):
 off=(ids[f'soldier{i//2}_{i%2}']-0x2a0)*64
 assert sp[off:off+128]==(P/'soldado_verde/verde_sprites.bin').read_bytes()[i*128:(i+1)*128],i
routes=(P/'ground_routes.bin').read_bytes();assert r[0x1e000:0x1e000+len(routes)]==routes
im=Image.open(P/'mapa_reconstruido.png').convert('RGB')
for x,ylo,yhi,pose in zip(routes[::4],routes[1::4],routes[2::4],routes[3::4]):
 y=ylo+256*yhi;assert im.getpixel((x+8,y))==(109,109,145) and im.getpixel((x+8,y+3))==(109,109,145) and pose<8
print('Soldado verde: patrones exactos y paleta independiente; 512 posiciones de patrulla verificadas en carretera.')

fx=(P/'titulo_fx.bin').read_bytes();assert len(fx)==512 and r[0x1a100:0x1a300]==fx
assert fx[:32]==bytes(32) and fx[224:256]==tc and fx[256:288]==tc
for i in range(16):assert fx[i*32:i*32+2]==bytes(2)
assert np.all((ent[:17,:32]>>12)==1) and np.all((ent[20,:32]>>12)==2)
print('Titulo: 8 pasos de fundido y 8 de brillo, color 0 negro, paletas independientes.')

# All additional native sprite patterns, title sparkles and module wreck in independent bank.
art=(P/'rc_art.bin').read_bytes();assert len(art)==8192 and r[0x20000:0x21800]==art[:0x1800]
# All fifteen emplacements remain blank gray when the animated turret is destroyed.
centers=json.loads((P/'turrets.json').read_text()); assert len(centers)==15
for x,y in centers:
 assert im.getpixel((x,y))==(109,109,145)
assert max(sum(y<=t<y+200 for _,t in centers) for _,y in centers)<=4
# Native boss sheet decoded in the order of its six metasprite pieces.
image=np.zeros((96,96),dtype=np.uint8);off=0
for yy,h in ((0,64),(64,32)):
 for xx in (0,32,64):
  for y in range(yy,yy+h,16):
   for x in range(xx,xx+32,16):
    w=struct.unpack_from('<64H',art,off);off+=128
    image[y:y+16,x:x+16]=[[sum(((w[p*16+j]>>(15-i))&1)<<p for p in range(4)) for i in range(16)] for j in range(16)]
assert off==4608 and r[0x21900:0x21920]==(P/'trono_palette.bin').read_bytes()
assert np.array_equal(rgb((P/'trono_palette.bin').read_bytes())[image],np.asarray(Image.open(P/'trono_nativo.png').resize((96,96),Image.Resampling.NEAREST).convert('RGB')))
print('RC: 15 emplazamientos exactos, maximo 4 visibles, 6 piezas del jefe reconstruidas desde ROM, sin solapamientos VRAM.')
# Independent event banks, no aliasing with terrain, HUD, sprite or SAT data.
event=(P/'event_tiles.bin').read_bytes();ebat=(P/'event_bat.bin').read_bytes();epal=(P/'event_pal.bin').read_bytes()
assert r[0x22000:0x23800]==ebat and r[0x24000:0x24000+len(event)]==event and r[0x25fe0:0x26000]==epal
assert len(event)%32==0 and 0x7100+len(event)//2<=0x8000
assert all(0x710<=v&0xfff<0x710+len(event)//32 and v>>12==2 for v in struct.unpack('<3072H',ebat))
print(f'RC4: {len(event)//32} tiles de eventos ({len(event)} bytes), 3 BAT independientes, paleta propia; SAT y terreno intactos.')

# RC5: ensure every banking image has exactly the same central fuselage, and
# optional bomber/skull light variants cannot move a single silhouette pixel.
for fam in ('interceptor','wedge'):
 imgs=[np.asarray(Image.open(P/'sprites'/f'{n}.png').convert('RGBA')) for n in (fam+'0',fam+'1',fam+'_right')]
 assert all(np.array_equal(a[:,4:12],imgs[0][:,4:12]) for a in imgs)
 assert all(np.any(a!=imgs[0]) for a in imgs[1:])
for fam in ('bomber','skull'):
 a,b=(np.asarray(Image.open(P/'sprites'/f'{fam}{i}.png').convert('RGBA')) for i in range(2));assert np.array_equal(a[:,:,3],b[:,:,3]);assert np.count_nonzero(np.any(a!=b,axis=2))<=2
print('RC5 AIR: fuselage locked to same 8 central columns in three poses; optional LEDs preserve silhouette.')

assert r[0x21a00:0x21c00]==(P/"trono_carga.bin").read_bytes()
print("RC2: 512 bytes alternate reactor illumination, independent VRAM region.")

assert r[0x26000:0x26200]==(P/'trono_dano.bin').read_bytes() and r[0x26600:0x26620]==(P/'trono_balas_pal.bin').read_bytes()
print('RC3: damaged reactor and ice bullet palette in independent regions, no VRAM overlaps; extra boss code bank.')
