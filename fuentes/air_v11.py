# Shared HuC6280 extension. MODE low 3 bits = original trajectory, bit 5 insect,
# bit 6 heavy, bit 7 wedge. EX is the 16px reference center for collision.
STAGE=int(P.name[-1]); AIR_LIMIT=globals().get('AIR',N)
HEAVIES={1:[9,3],2:[9,6,2],3:[9,7,4,2],4:[10,8,6,4,2],5:[10,8,6,4,2,1]}[STAGE]
# WRAM cleared by existing stage reset ($2400 page). One counter per phase.
HEAVY_COUNT=0x2480; HEAVY_LAST=0x2490
label('air_classify');lda(0);ax(0x9d,HEAVY_LAST);load(HEAVY_COUNT);e(0xa8)
for j,threshold in enumerate(HEAVIES):
 e(0xc0,j);br(0xd0,f'heavy_check_{j+1}');zp(0xa5,CY+1);e(0xc9,threshold+1);far(0xb0,'classify_small');lda([56,168,112][j%3]);zp(0x95,EX);lda(0x40);zp(0x95,MODE);lda(7+STAGE);zp(0x95,HP);ax(0xee,HEAVY_COUNT);e(0x60);label(f'heavy_check_{j+1}')
label('classify_small');zp(0xb5,MODE);e(0x29,7,0xc9,7);far(0xf0,'classify_done')
# A phase-specific fraction of formations becomes insect; same cadence, no extra slots.
zp(0xa5,WAVE);e(0x29,3);e(0xc9,{1:1,2:2,3:1,4:2,5:3}[STAGE]);br(0xb0,'classify_regular');
if STAGE>=4:
 zp(0xa5,ORD);e(0x29,3);br(0xf0,'classify_done')
jump(0x4c,'classify_insect');label('classify_regular');zp(0xb5,MODE);e(0x29,7,0xc9,1);br(0xf0,'classify_wedge');e(0xc9,3);br(0xf0,'classify_wedge');e(0xc9,6);br(0xd0,'classify_done');label('classify_wedge');
if STAGE>=4:
 zp(0xa5,ORD);e(0x29,3,0xc9,1);br(0xf0,'classify_done')
zp(0xb5,MODE);e(0x09,0x80);zp(0x95,MODE);e(0x60)
label('classify_insect');zp(0xb5,EX);e(0xc9,128);br(0x90,'insect_from_left');lda(0x24);jump(0x4c,'insect_set');label('insect_from_left');lda(0x20);label('insect_set');zp(0x95,MODE);lda(1 if STAGE<=2 else 2);zp(0x95,HP);label('classify_done');e(0x60)
# Insect: repeated 32-frame lateral sweeps, alternating descent rate, native blinking sprite.
label('insect_motion');zp(0xb5,AGE);e(0x29,1);br(0xd0,'insect_y');zp(0xf6,EY);label('insect_y');zp(0xb5,AGE);e(0x29,32);br(0xf0,'insect_first');zp(0xb5,MODE);e(0x29,4);br(0xf0,'insect_left');jump(0x4c,'insect_right');label('insect_first');zp(0xb5,MODE);e(0x29,4);br(0xf0,'insect_right');label('insect_left');zp(0xb5,EX);e(0xc9,7);far(0x90,'actor_coll');zp(0xd6,EX);zp(0xd6,EX);jump(0x4c,'actor_coll');label('insect_right');zp(0xb5,EX);e(0xc9,232);far(0xb0,'actor_coll');zp(0xf6,EX);zp(0xf6,EX);jump(0x4c,'actor_coll')
# Heavy: descend, hold at combat height, three independent salvo opportunities, then exit.
label('heavy_motion');zp(0xb5,AGE);e(0xc9,48);br(0x90,'heavy_fire_check');e(0xc9,113);br(0xb0,'heavy_exit');zp(0xd6,EY);jump(0x4c,'heavy_fire_check');label('heavy_exit');zp(0xf6,EY)
label('heavy_fire_check');zp(0xb5,AGE);e(0xc9,40);far(0x90,'actor_coll');e(0xc9,128);far(0xb0,'actor_coll');e(0x29,31,0xc9,8);far(0x90,'actor_coll');zp(0xb5,AGE);e(0x4a,0x4a,0x4a,0x4a,0x4a);ax(0xdd,HEAVY_LAST);far(0xf0,'actor_coll');label('heavy_salvo');jump(0x20,'heavy_fire');far(0xf0,'actor_coll');zp(0xb5,AGE);e(0x4a,0x4a,0x4a,0x4a,0x4a);ax(0x9d,HEAVY_LAST);jump(0x4c,'actor_coll')
# All-or-nothing fan: require enough free bullets; no overwrite, no partial fan.
label('heavy_fire');e(0xda,0x5a);e(0x8a,0xa8,0xa2,0);zp(0x64,COUNT);label('heavy_count_free');zp(0xb5,HA);br(0xd0,'heavy_count_next');zp(0xe6,COUNT);label('heavy_count_next');e(0xe8,0xe0,B);br(0xd0,'heavy_count_free');zp(0xa5,COUNT);e(0xc9,3);far(0x90,'heavy_fire_done')
# Always three if possible, wider five on advanced stages if pool allows.
if STAGE>=3:
 e(0xc9,5);br(0x90,'heavy_fan3');
 for direction,speed in [(2,1),(2,2),(0,3),(1,2),(1,1)]:
  lda(direction);zp(0x85,TARGET);lda(speed);zp(0x85,TEMP);jump(0x20,'heavy_shot')
 jump(0x4c,'heavy_sound');label('heavy_fan3')
for direction,speed in [(2,2),(0,3),(1,2)]:
 lda(direction);zp(0x85,TARGET);lda(speed);zp(0x85,TEMP);jump(0x20,'heavy_shot')
label('heavy_sound');lda(7);zp(0x85,AT1);e(0x7a,0xfa);lda(1);e(0x60);label('heavy_fire_done');e(0x7a,0xfa);lda(0);e(0x60)
label('heavy_shot');e(0xa2,0);label('heavy_shot_find');zp(0xb5,HA);br(0xf0,'heavy_shot_slot');e(0xe8,0xe0,B);br(0xd0,'heavy_shot_find');e(0x60);label('heavy_shot_slot');jump(0x20,'difficulty_bullet');ay(0xb9,EX);zp(0x95,HX);ay(0xb9,EY);e(0x18,0x69,8);zp(0x95,HY);zp(0xa5,TARGET);zp(0x95,HD);zp(0xa5,TEMP);ax(0x9d,HVD);e(0x60)
# Fixed SAT entry count. Insect uses two native frames; heavy uses width 32, height 16.
label('air_draw');e(0xa2,0);label('air_draw_loop');zp(0xb5,EA);br(0xf0,'air_draw_hide');ipos(EY,64);zp(0xb5,MODE);e(0x29,0x40);br(0xf0,'air_draw_small_x');ipos(EX,24);jump(0x4c,'air_draw_attr');label('air_draw_small_x');ipos(EX,32);jump(0x4c,'air_draw_attr');label('air_draw_hide');hidden();label('air_draw_attr');zp(0xb5,MODE);e(0x29,0x40);br(0xf0,'air_draw_not_heavy');zp(0xb5,AGE);e(0x29,8);br(0xf0,'heavy_art0');lda(ids['bomber1']&255);jump(0x4c,'heavy_art_write');label('heavy_art0');lda(ids['bomber0']&255);label('heavy_art_write');sta(2);lda(ids['bomber0']>>8);sta(3);e(0x13,0x80,0x23,1);jump(0x4c,'air_draw_next');label('air_draw_not_heavy');zp(0xb5,MODE);e(0x29,0x20);br(0xf0,'air_draw_normal');zp(0xb5,AGE);e(0x29,4);br(0xf0,'insect_art0');lda(ids['skull1']&255);jump(0x4c,'insect_art_write');label('insect_art0');lda(ids['skull0']&255);label('insect_art_write');sta(2);lda(ids['skull0']>>8);sta(3);e(0x13,0x82,0x23,0);jump(0x4c,'air_draw_next');label('air_draw_normal');ax(0xbd,AIR_POSE);zp(0x85,GTMP);zp(0xb5,MODE);e(0x29,0x80);br(0xf0,'air_draw_interceptor');lda(3);jump(0x4c,'air_draw_pose');label('air_draw_interceptor');lda(0);label('air_draw_pose');e(0x18,0x65,GTMP,0xa8);ax(0xb9,0xdf20);sta(2);ax(0xb9,0xdf28);sta(3);zp(0xb5,MODE);e(0x29,3,0xc9,3);br(0xd0,'air_draw_pal');lda(0);label('air_draw_pal');e(0x09,0x80);sta(2);stz(3);label('air_draw_next');e(0xe8,0xe0,AIR_LIMIT);far(0xd0,'air_draw_loop');e(0x60)
