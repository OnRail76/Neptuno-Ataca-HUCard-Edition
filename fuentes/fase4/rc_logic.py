# Additional Greece gameplay and title routines. Included by build.py.
ENDTIME=0x22ae; PICKUP=0x22af
# approved warning sampled from the original sound sequence, channel zero only
warning=frames[396:436]; assert len(warning)==40
for i,v in enumerate(warning):
 v=v[0] or {}; period=v.get('period',0);bank5[0x1c00+i]=period&255;bank5[0x1c40+i]=period>>8;bank5[0x1c80+i]=(128|v.get('volume',0)) if v else 0
# Original approved rising pickup chime, stored separately from laser envelope.
for i in range(12):
 v=frames[348+i][0] or {};period=v.get('period',0);bank5[0x1b00+i]=period&255;bank5[0x1b10+i]=period>>8;bank5[0x1b20+i]=0x80|v.get('volume',0)
# LFSR shared by sparkles and destruction, nonzero seed on title.
label('rand');load(RNG);e(0x4a);br(0x90,'rand_store');e(0x49,0xb8);label('rand_store');sta(RNG);e(0x60)
label('title_spark');reg(0,0x7000);e(3,2);zp(0xa5,TICK);e(0x29,15);br(0xd0,'spark_hold');jump(0x20,'rand');label('spark_hold');load(RNG);e(0x29,15,0xaa);zp(0xa5,TICK);e(0x29,15,0xc9,9);br(0xb0,'spark_hidden');ax(0xbd,0xde50);e(0x18,0x69,64);sta(2);stz(3);ax(0xbd,0xde40);e(0x18,0x69,32);sta(2);stz(3);jump(0x4c,'spark_pattern');label('spark_hidden');hidden();label('spark_pattern');zp(0xa5,TICK);e(0x29,15,0xc9,3);br(0x90,'spark_small');e(0xc9,6);br(0x90,'spark_big');lda(0x5c);jump(0x4c,'spark_write');label('spark_big');lda(0x5a);jump(0x4c,'spark_write');label('spark_small');lda(0x58);label('spark_write');sta(2);lda(3);sta(3);e(0x13,0x80,0x23,0);stz(0x800);zp(0xa5,TICK);e(0x29,15,0xc9,5);br(0xb0,'spark_silent');e(0x0a,0x0a,0x49,0x1f,0x18,0x69,42);sta(0x802);stz(0x803);lda(0x84);sta(0x804);e(0x60);label('spark_silent');stz(0x804);e(0x60)
# A = shot offset; DIRECTION = signed horizontal movement. No wrap on spawn.
label('new_shot');e(0x18);zp(0x65,CX);sta(SAVE);e(0xa2,0);label('new_shot_find');zp(0xb5,SA);br(0xf0,'new_shot_slot');e(0xe8,0xe0,S);br(0xd0,'new_shot_find');e(0x60);label('new_shot_slot');load(WEAPON);e(0xc9,2);br(0xd0,'new_yellow');lda(2);jump(0x4c,'new_shot_type');label('new_yellow');lda(1);label('new_shot_type');zp(0x95,SA);load(SAVE);zp(0x95,SX);zp(0xa5,PY);zp(0x95,SY);load(DIRECTION);ax(0x9d,SD);e(0x60)
# Separate award cadence: power every 6 kills until max; repair only below 3 lives,
# after 24 kills since last offer, at most 2 repair offers per phase. Saturate counter.
REPAIRS=0x22b0
label('award');e(0xda,0x5a,0xf8,0x18);load(SCOREBCD);e(0x69,0x25);sta(SCOREBCD);load(SCOREBCD+1);e(0x69,0);sta(SCOREBCD+1);load(SCOREBCD+2);e(0x69,0);sta(SCOREBCD+2);e(0xd8);load(BSTATE);br(0xd0,'award_done');load(DROP);e(0xc9,24);br(0xb0,'award_counted');ax(0xee,DROP);label('award_counted');load(ITEM);br(0xd0,'award_done');load(WEAPON);e(0xc9,2);br(0xb0,'award_repair');load(DROP);e(0xc9,6);br(0x90,'award_done');stz(ITYPE);jump(0x4c,'award_spawn');label('award_repair');zp(0xa5,LIVES);e(0xc9,3);br(0xb0,'award_done');load(REPAIRS);e(0xc9,2);br(0xb0,'award_done');load(DROP);e(0xc9,24);br(0x90,'award_done');ax(0xee,REPAIRS);lda(1);sta(ITYPE);label('award_spawn');stz(DROP);lda(1);sta(ITEM);load(KILLX);sta(IX);load(KILLY);sta(IY);label('award_done');e(0x7a,0xfa,0x60)
label('item_update');load(ITEM);br(0xf0,'item_return');ax(0xee,IY);load(IY);e(0xc9,216);br(0xb0,'item_remove');load(DEAD);br(0xd0,'item_return');load(OVER);br(0xd0,'item_return');zp(0xa5,CX);e(0x18,0x69,8,0x38);ax(0xed,IX);e(0x18,0x69,13,0xc9,26);br(0xb0,'item_return');zp(0xa5,PY);e(0x18,0x69,8,0x38);ax(0xed,IY);e(0x18,0x69,13,0xc9,26);br(0xb0,'item_return');load(ITYPE);br(0xd0,'item_life');load(WEAPON);e(0xc9,2);br(0xb0,'item_remove');ax(0xee,WEAPON);jump(0x4c,'item_sound');label('item_life');zp(0xa5,LIVES);e(0xc9,3);br(0xb0,'item_remove');zp(0xe6,LIVES);label('item_sound');lda(12);sta(PICKUP);label('item_remove');stz(ITEM);label('item_return');e(0x60)
label('draw_item');load(ITEM);br(0xf0,'item_hide');pos(IY,64);pos(IX,32);jump(0x4c,'item_attr');label('item_hide');hidden();label('item_attr');load(ITYPE);e(0x0a,0x0a,0x18,0x69,ids['power0']&255);zp(0x85,TEMP);zp(0xa5,CLOCK);e(0x29,8);br(0xf0,'item_frame');zp(0xe6,TEMP);zp(0xe6,TEMP);label('item_frame');zp(0xa5,TEMP);sta(2);lda(ids['power0']>>8);sta(3);e(0x13,0x80,0x23,0,0x60)
# Allocate an existing normal explosion effect at KILLX,KILLY.
label('alloc_fx');e(0xda,0xa2,0);label('fx_find_rc');zp(0xb5,FA);br(0xf0,'fx_found_rc');e(0xe8,0xe0,N);br(0xd0,'fx_find_rc');e(0xfa,0x60);label('fx_found_rc');lda(18);zp(0x95,FA);load(KILLX);zp(0x95,FX);load(KILLY);zp(0x95,FY);e(0xfa,0x60)
# Player death: 30 frames of no control, dedicated large explosion, then 120 protected frames.
label('hurt');load(0x2f0a);br(0xd0,'hurt_done');load(DEAD);br(0xd0,'hurt_done');load(OVER);br(0xd0,'hurt_done');zp(0xa5,CX);zp(0x85,DEATHX);zp(0xa5,PY);zp(0x85,DEATHY);lda(19);zp(0x85,AT3);lda(30);sta(DEAD);lda(255);zp(0x85,INV);zp(0xa5,DEATHY);e(0x18,0x69,8);sta(KILLY);zp(0xa5,DEATHX);sta(KILLX);jump(0x20,'alloc_fx');zp(0xa5,DEATHX);e(0x18,0x69,16);sta(KILLX);jump(0x20,'alloc_fx');zp(0xa5,LIVES);br(0xf0,'hurt_done');zp(0xc6,LIVES);label('hurt_done');e(0x60)
label('death_update');load(OVER);br(0xf0,'death_check');ax(0xce,ENDTIME);br(0xd0,'death_return');mapbank(105,4);e(0x4c);word(0x4200);label('death_check');load(DEAD);br(0xf0,'death_return');ax(0xce,DEAD);br(0xd0,'death_fx');zp(0xa5,LIVES);br(0xf0,'death_gameover');lda(112);zp(0x85,CX);lda(176);zp(0x85,PY);lda(121);zp(0x85,INV);zp(0x64,POSE);# clear bullets only on reappearance
e(0xa2,B-1);label('respawn_clear');zp(0x74,HA);e(0xca);br(0x10,'respawn_clear');e(0x60)
label('death_fx');load(DEAD);e(0xc9,15);br(0xd0,'death_return');lda(8);zp(0x85,AT2);e(0x60)
label('death_gameover');lda(1);sta(OVER);lda(180);sta(ENDTIME);label('death_return');e(0x60)
# Turrets: immutable world positions, 4 HP, cardinal barrel orientation. Screen Y from CY.
label('turret_update');e(0xa2,0);label('turret_loop');lda(0);ax(0x9d,TV);load(BSTATE);far(0xd0,'turret_next');ax(0xbd,TURRET_BASE);far(0xf0,'turret_next');ax(0xbd,0xde10);e(0x38);zp(0xe5,CY);zp(0x85,GTMP);ax(0xbd,0xde20);zp(0xe5,CY+1);far(0xd0,'turret_next');zp(0xa5,GTMP);e(0xc9,8);far(0x90,'turret_next');e(0xc9,193);far(0xb0,'turret_next');e(0x18,0x69,16);ax(0x9d,TY);ax(0xbd,0xde00);ax(0x9d,TX);lda(1);ax(0x9d,TV)
# horizontal and vertical difference, plus direction, choose larger for barrel
zp(0xa5,CX);e(0x18,0x69,8);ax(0xdd,TX);br(0x90,'tleft');e(0x38);ax(0xfd,TX);zp(0x85,GDX);lda(3);zp(0x85,GDIR);lda(1);jump(0x4c,'tdx');label('tleft');zp(0x85,GTMP);ax(0xbd,TX);e(0x38);zp(0xe5,GTMP);zp(0x85,GDX);lda(1);zp(0x85,GDIR);lda(2);label('tdx');zp(0x85,TARGET)
zp(0xa5,PY);e(0x18,0x69,8);ax(0xdd,TY);br(0x90,'tup');e(0x38);ax(0xfd,TY);zp(0x85,GDY);lda(2);zp(0x85,GTMP);lda(2);jump(0x4c,'tdy');label('tup');zp(0x85,GTMP);ax(0xbd,TY);e(0x38);zp(0xe5,GTMP);zp(0x85,GDY);zp(0x64,GTMP);lda(254);label('tdy');zp(0x85,COUNT);zp(0xa5,GDX);zp(0xc5,GDY);br(0xb0,'tface');zp(0xa5,GTMP);zp(0x85,GDIR);label('tface');zp(0xa5,GDIR);ax(0x9d,TD)
# Hit by actual player projectiles. Once destroyed, the clean empty platform remains.
e(0xa0,0);label('turret_hit');ay(0xb9,SA);br(0xf0,'turret_hit_next')
for a,b in ((TX,SX),(TY,SY)):
 ax(0xbd,a);e(0x38);ay(0xf9,b);e(0x18,0x69,10,0xc9,20);br(0xb0,'turret_hit_next')
lda(0);ay(0x99,SA);ax(0xde,TURRET_BASE);br(0xd0,'turret_fire');lda(0);ax(0x9d,TV);ax(0xbd,TX);sta(KILLX);ax(0xbd,TY);sta(KILLY);jump(0x20,'award');jump(0x20,'alloc_fx');lda(8);zp(0x85,AT2);jump(0x4c,'turret_next')
label('turret_hit_next');e(0xc8,0xc0,S);br(0xd0,'turret_hit')
# Staggered firing across the 15 positions. One eligible turret each frame.
label('turret_fire');e(0x8a,0x0a,0x0a,0x18);zp(0x65,CLOCK);e(0x29,31,0xc9,16);far(0xd0,'turret_next');zp(0xa5,GDX);e(0xc9,8);br(0xb0,'turret_h_ok');zp(0x64,TARGET);label('turret_h_ok');zp(0xa5,GDY);e(0xc9,8);br(0xb0,'turret_v_ok');zp(0x64,COUNT);label('turret_v_ok');zp(0xa5,TARGET);zp(0x05,COUNT);far(0xf0,'turret_next');e(0x8a,0xa8);sta(SAVE);e(0xa2,0);label('turret_bfind');zp(0xb5,HA);br(0xf0,'turret_bslot');e(0xe8,0xe0,B);br(0xd0,'turret_bfind');jump(0x4c,'turret_restore');label('turret_bslot');jump(0x20,'difficulty_bullet');ax(0xb9,TX);zp(0x95,HX);ax(0xb9,TY);zp(0x95,HY);zp(0xa5,TARGET);zp(0x95,HD);zp(0xa5,COUNT);ax(0x9d,HVD);lda(7);zp(0x85,AT1);label('turret_restore');ax(0xae,SAVE)
label('turret_next');e(0xe8,0xe0,15);far(0xd0,'turret_loop');e(0x60)
# Render up to four visible turret emplacements. Four slots always written.
label('draw_turrets');stz(TCOUNT);e(0xa2,0);label('turret_draw_loop');ax(0xbd,TV);br(0xf0,'turret_draw_next');ax(0xbd,TY);e(0x18,0x69,64);sta(2);lda(0);e(0x69,0);sta(3);ax(0xbd,TX);e(0x18,0x69,32);sta(2);lda(0);e(0x69,0);sta(3);ax(0xbd,TD);e(0xa8);ax(0xb9,0xde30);sta(2);ax(0xb9,0xde34);sta(3);e(0x13,0x80,0x23,0);ax(0xee,TCOUNT);load(TCOUNT);e(0xc9,4);br(0xb0,'turret_draw_done');label('turret_draw_next');e(0xe8,0xe0,15);br(0xd0,'turret_draw_loop');label('turret_draw_fill');load(TCOUNT);e(0xc9,4);br(0xb0,'turret_draw_done');hidden();e(0x13,0,0x23,0,0x13,0,0x23,0);ax(0xee,TCOUNT);jump(0x4c,'turret_draw_fill');label('turret_draw_done');e(0x60)
label('warning_sound');load(BSTATE);e(0xc9,1);br(0xf0,'warning_sound_active');load(PICKUP);br(0xf0,'warning_sound_done');lda(12);e(0x38);ax(0xed,PICKUP);e(0xaa);stz(0x800);ax(0xbd,0xdb00);sta(0x802);ax(0xbd,0xdb10);sta(0x803);ax(0xbd,0xdb20);sta(0x804);ax(0xce,PICKUP);e(0x60);label('warning_sound_active');lda(120);e(0x38);ax(0xed,BTIME);label('warn_mod');e(0xc9,40);br(0x90,'warn_index');e(0xe9,40);jump(0x4c,'warn_mod');label('warn_index');e(0xaa);stz(0x800);ax(0xbd,0xdc00);sta(0x802);ax(0xbd,0xdc40);sta(0x803);ax(0xbd,0xdc80);sta(0x804);label('warning_sound_done');e(0x60)
# Boss controller: warning 120f, approach 24f, active, destruction 180f, stage clear.
label('boss_update');load(OVER);far(0xd0,'boss_ret');load(BSTATE);far(0xf0,'boss_start_check');e(0xc9,1);far(0xf0,'boss_warning');e(0xc9,2);far(0xf0,'boss_approach');e(0xc9,3);far(0xf0,'boss_combat');e(0xc9,4);far(0xf0,'boss_destruction');e(0x60)
label('boss_start_check');load(DEAD);far(0xd0,'boss_ret');zp(0xa5,CY);zp(0x05,CY+1);far(0xd0,'boss_ret');lda(1);sta(BSTATE);lda(120);sta(BTIME);lda(24);sta(BOSSY);stz(ITEM);e(0xa2,N-1);label('boss_clear_air');zp(0x74,EA);e(0xca);br(0x10,'boss_clear_air');e(0xa2,B-1);label('boss_clear_bullets');zp(0x74,HA);e(0xca);br(0x10,'boss_clear_bullets');e(0x60)
label('boss_warning');ax(0xce,BTIME);br(0xd0,'warning_flash');lda(2);sta(BSTATE);lda(24);sta(BTIME);e(0x60)
label('warning_flash');e(0x60)
label('boss_approach');load(BTIME);e(0x29,1);br(0xd0,'boss_approach_next');ax(0xee,BOSSY);label('boss_approach_next');ax(0xce,BTIME);br(0xd0,'boss_ret');lda(3);sta(BSTATE);stz(BTIME);stz(0x2f0f);label('boss_ret');e(0x60)
# Four independent module HPs. Hit windows separated across hull, lower modules slightly staggered.
for i,(x,y) in enumerate([(92,65),(114,57),(126,57),(148,65)]): bank5[0x1e70+i]=x;bank5[0x1e74+i]=y
MOUTHHP=0x22b2; BEAM=0x22b3
label('boss_combat');jump(0x20,'mouth_hit');e(0xa2,0);label('boss_module');ax(0xbd,BHP);far(0xf0,'boss_module_next');e(0xa0,0);label('boss_hit_loop');ay(0xb9,SA);br(0xf0,'boss_hit_next');ax(0xbd,0xde70);e(0x38);ay(0xf9,SX);e(0x18,0x69,10,0xc9,20);br(0xb0,'boss_hit_next');ax(0xbd,0xde74);e(0x18);ax(0x6d,BOSSY);e(0x38);ay(0xf9,SY);e(0x18,0x69,15,0xc9,30);br(0xb0,'boss_hit_next');lda(0);ay(0x99,SA);ax(0xde,BHP);br(0xd0,'boss_hit_next');ax(0xbd,0xde70);sta(KILLX);ax(0xbd,0xde74);e(0x18);ax(0x6d,BOSSY);sta(KILLY);jump(0x20,'alloc_fx');jump(0x20,'award');lda(8);zp(0x85,AT2);jump(0x4c,'boss_module_next');label('boss_hit_next');e(0xc8,0xc0,S);br(0xd0,'boss_hit_loop');label('boss_module_next');e(0xe8,0xe0,4);far(0xd0,'boss_module')
load(BHP)
for i in range(1,4):ax(0x0d,BHP+i)
ax(0x0d,MOUTHHP)
br(0xd0,'boss_alive');stz(BEAM);lda(4);sta(BSTATE);lda(180);sta(BTIME);e(0xa2,B-1);label('boss_dead_clear');zp(0x74,HA);e(0xca);br(0x10,'boss_dead_clear');e(0x60)
label('boss_alive');jump(0x20,'beam_update');ax(0xee,BTIME);load(BTIME);e(0x29,15);br(0xd0,'boss_spiral_tick');load(BTIME);e(0x29,16);br(0xf0,'boss_fire_tick');load(BHP);e(0x18);ax(0x6d,BHP+1);ax(0x6d,BHP+2);ax(0x6d,BHP+3);e(0xc9,81);br(0xb0,'boss_spiral_tick');label('boss_fire_tick');jump(0x20,'boss_fire');label('boss_spiral_tick');load(BTIME);e(0x29,15,0xc9,8);br(0xd0,'boss_body');load(BANGLE);e(0x29,1);br(0xf0,'eiffel_left');lda(7);jump(0x4c,'eiffel_set');label('eiffel_left');lda(0);label('eiffel_set');sta(DIRECTION);lda(2);sta(TCOUNT);jump(0x20,'boss_spawn_pattern');ax(0xee,BANGLE)
# RC6: row hull envelope from the actual native sprite, including the 1px core margin.
import numpy as np
boss_mask=np.zeros((96,96),dtype=bool); offset=0
for yy,h in ((0,64),(64,32)):
 for xx in (0,32,64):
  for y in range(yy,yy+h,16):
   for x in range(xx,xx+32,16):
    planes=struct.unpack_from('<64H',rc_art,offset);offset+=128
    boss_mask[y:y+16,x:x+16]=[[any((planes[p*16+j]>>(15-i))&1 for p in range(4)) for i in range(16)] for j in range(16)]
for i in range(98):
 y=i-1; xs=np.where(boss_mask[max(0,y-1):min(96,y+2)].any(axis=0))[0]
 bank5[0x1d00+i]=int(xs.min())+79 if len(xs) else 255
 bank5[0x1d62+i]=int(xs.max())+82 if len(xs) else 0
label('boss_body');zp(0xa5,INV);far(0xd0,'boss_ret');zp(0xa5,PY);e(0x18,0x69,16,0x38);ax(0xed,BOSSY);e(0xc9,98);far(0xb0,'boss_ret');e(0xaa);zp(0xa5,CX);e(0x18,0x69,16);ax(0xdd,0xdd00);far(0x90,'boss_ret');ax(0xdd,0xdd62);far(0xb0,'boss_ret');jump(0x20,'hurt');e(0x60)
# Burst variants: aimed fan, broad fan, eight-way radial, sweep. Spiral added separately.
# Eiffel: uneven downward sweeps, fast eye salvos, then a mouth spread.
label('boss_fire');ax(0xee,BMAX);load(BMAX);e(0x29,3);br(0xf0,'boss_mouth');e(0xc9,2);br(0xf0,'boss_sweep');zp(0xa5,CX);e(0xc9,112);br(0x90,'boss_aimleft');lda(0);jump(0x4c,'boss_aimset');label('boss_aimleft');lda(7);label('boss_aimset');sta(DIRECTION);lda(2);sta(TCOUNT);jump(0x4c,'boss_fire_go');label('boss_sweep');load(BANGLE);e(0x29,1);br(0xf0,'boss_sweep_left');lda(6);jump(0x4c,'boss_sweep_set');label('boss_sweep_left');lda(0);label('boss_sweep_set');sta(DIRECTION);lda(3);sta(TCOUNT);jump(0x4c,'boss_fire_go');label('boss_mouth');load(MOUTHHP);br(0xf0,'boss_mouth_disabled');load(BEAM);br(0xd0,'boss_mouth_return');lda(48);sta(BEAM);lda(7);zp(0x85,AT1);label('boss_mouth_return');e(0x60)
label('boss_mouth_disabled');lda(6);sta(DIRECTION);lda(3);sta(TCOUNT);label('boss_fire_go');lda(7);zp(0x85,AT1);jump(0x20,'boss_spawn_pattern');e(0x60)
# Independent mouth hit zone, checked before eyes; actual shot origin +8 is its center.
label('mouth_hit');load(MOUTHHP);br(0xf0,'mouth_hit_done');e(0xa0,0);label('mouth_hit_loop');ay(0xb9,SA);br(0xf0,'mouth_hit_next');ay(0xb9,SX);e(0x38,0xe9,114,0xc9,13);br(0xb0,'mouth_hit_next');ay(0xb9,SY);e(0x38);ax(0xed,BOSSY);e(0x38,0xe9,65,0xc9,11);br(0xb0,'mouth_hit_next');lda(0);ay(0x99,SA);ax(0xce,MOUTHHP);br(0xd0,'mouth_hit_next');stz(BEAM);lda(120);sta(KILLX);load(BOSSY);e(0x18,0x69,69);sta(KILLY);jump(0x20,'alloc_fx');jump(0x20,'award');lda(8);zp(0x85,AT2);e(0x60)
label('mouth_hit_next');e(0xc8,0xc0,S);br(0xd0,'mouth_hit_loop');label('mouth_hit_done');e(0x60)
# Timer 48..25 charge, 24..1 live. Damage is 3x3 cockpit vs 6px beam core.
label('beam_update');load(BEAM);br(0xf0,'beam_done');e(0xc9,25);br(0xb0,'beam_tick');e(0x29,7);br(0xd0,'beam_coll');lda(7);zp(0x85,AT1);label('beam_coll');zp(0xa5,INV);br(0xd0,'beam_tick');zp(0xa5,CX);e(0x18,0x69,16,0x38,0xe9,124,0xc9,8);br(0xb0,'beam_tick');zp(0xa5,PY);e(0x18,0x69,16,0x38);ax(0xed,BOSSY);e(0xc9,78);br(0x90,'beam_tick');jump(0x20,'hurt');label('beam_tick');ax(0xce,BEAM);label('beam_done');e(0x60)
label('boss_spawn_pattern');load(TCOUNT);br(0xf0,'boss_pattern_done');load(BHP);ax(0x0d,BHP+1);ax(0x0d,BHP+2);ax(0x0d,BHP+3);br(0xf0,'boss_pattern_done');e(0xa2,0);label('boss_bfind');zp(0xb5,HA);br(0xf0,'boss_bslot');e(0xe8,0xe0,B);br(0xd0,'boss_bfind');e(0x60);label('boss_bslot');jump(0x20,'difficulty_boss');load(DIRECTION);e(0x29,7,0xa8);ax(0xb9,0xde60);zp(0x95,HD);ax(0xb9,0xde68);ax(0x9d,HVD);# choose alternating points across lower hull; actual pattern paths radiate from center
load(BMAX);e(0x29,3,0xa8);label('rodas_port_find');ax(0xb9,BHP);br(0xd0,'rodas_port_alive');e(0xc8,0xc0,4);br(0x90,'rodas_port_find');e(0xa0,0);jump(0x4c,'rodas_port_find');label('rodas_port_alive');ax(0xb9,0xde70);zp(0x95,HX);ax(0xb9,0xde74);label('eiffel_shot_y');e(0x18);ax(0x6d,BOSSY);zp(0x95,HY);ax(0xee,DIRECTION);ax(0xce,TCOUNT);jump(0x4c,'boss_spawn_pattern');label('boss_pattern_done');e(0x60)
# 45 explosions, one every four frames, overlapping effects. Final heavy PSG hit.
label('boss_destruction');ax(0xce,BTIME);br(0xd0,'boss_destroy_tick');lda(19);zp(0x85,AT3);lda(5);sta(BSTATE);lda(2);sta(OVER);lda(180);sta(ENDTIME);e(0x60)
label('boss_destroy_tick');load(BTIME);e(0x29,3);br(0xd0,'boss_destroy_done');jump(0x20,'rand');e(0x29,127,0xc9,96);br(0x90,'rodas_blast_x');e(0x29,63);label('rodas_blast_x');e(0x18,0x69,80);sta(KILLX);jump(0x20,'rand');e(0x29,63,0x18);ax(0x6d,BOSSY);sta(KILLY);jump(0x20,'alloc_fx');lda(8);zp(0x85,AT2);label('boss_destroy_done');e(0x60)
# Six aligned sprite chunks, plus four overlays for destroyed modules and two blank entries.
label('draw_boss')
load(BSTATE);e(0xc9,3);br(0xd0,'beam_hidden');load(BEAM);br(0xf0,'beam_hidden');e(0xc9,25);br(0xb0,'beam_hidden')
for off in (78,142):
 pos(BOSSY,64+off);e(0x13,144,0x23,0,0x13,0x70,0x23,3,0x13,0x85,0x23,0x21)
jump(0x4c,'beam_drawn');label('beam_hidden');e(0xa2,2);label('beam_hide_loop');e(0x13,0xff,0x23,3,0x13,0xff,0x23,3,0x13,0,0x23,0,0x13,0,0x23,0,0xca);br(0xd0,'beam_hide_loop');label('beam_drawn')
e(0xa2,0);label('boss_wreck_loop');ax(0xbd,BHP);br(0xd0,'boss_wreck_hide');ax(0xbd,0xde74);e(0x18);ax(0x6d,BOSSY);e(0x18,0x69,64);sta(2);lda(0);e(0x69,0);sta(3);ax(0xbd,0xde70);e(0x18,0x69,32);sta(2);stz(3);jump(0x4c,'boss_wreck_attr');label('boss_wreck_hide');hidden();label('boss_wreck_attr');e(0x13,0x0a,0x23,3,0x13,0x80,0x23,0,0xe8,0xe0,4);br(0xd0,'boss_wreck_loop')
# hide boss only on last frame, render metal hull in its entirety on active frames
for i,(xx,yy,pat,attr) in enumerate([(80,0,0x310,0x21),(112,0,0x320,0x21),(144,0,0x330,0x21),(80,64,0x340,0x11),(112,64,0x348,0x11),(144,64,0x350,0x11)]):
 pos(BOSSY,64+yy);e(0x13,(xx+32)&255,0x23,(xx+32)>>8)
 if i==4:
  # Mouth destroyed, open (charging/firing), or original neutral face.
  load(MOUTHHP);br(0xd0,'face_alive');lda(0x58);jump(0x4c,'face_pattern');label('face_alive');load(BEAM);br(0xf0,'face_idle');lda(0xf8);jump(0x4c,'face_pattern');label('face_idle');lda(0x48);label('face_pattern');sta(2);e(0x23,3)
 else:e(0x13,pat&255,0x23,pat>>8)
 e(0x13,0x85,0x23,attr)
e(0x60)
