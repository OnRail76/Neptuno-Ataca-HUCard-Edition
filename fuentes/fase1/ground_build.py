from pathlib import Path
from PIL import Image,ImageDraw
import json,struct
P=Path(__file__).parent
# x,y = world-space center of infantry. No procedural placement at runtime.
ROUTES=[(8,445,0,1),(32,470,1,0),(247,1130,0,1),(8,1700,0,1),(35,1734,1,0),(8,2340,0,1),(35,2366,1,0),(247,2400,0,1)]
im=Image.open(P/'mapa_reconstruido.png').convert('RGB'); road=(182,182,182)
ids=json.loads((P/'sprite_ids.json').read_text()); data=bytearray(); audit=[]
for i,(x,y,dx,dy) in enumerate(ROUTES):
 for j in range(17):
  assert im.getpixel((x+dx*j,y+dy*j))==road,(i,j,'road')
  assert im.getpixel((x+dx*j,y+dy*j+3))==road,(i,j,'feet')
 for t in range(64):
  t=(t+i*8)&63; forward=t<32; distance=t//2 if forward else (64-t)//2
  direction=(0 if dy else 2)+(not forward); frame=(t//8)&1
  xx=x+dx*distance-8; yy=y+dy*distance
  data.extend((xx,yy&255,yy>>8,direction*2+frame))
 audit.append({'x':x,'y':y,'dx':dx,'dy':dy,'length':16,'frames':64})
(P/'ground_routes.bin').write_bytes(data);(P/'ground_routes.json').write_text(json.dumps(audit,indent=2))
print('Validated ground route centers:',len(ROUTES)*17,'ROM bytes',len(data))
