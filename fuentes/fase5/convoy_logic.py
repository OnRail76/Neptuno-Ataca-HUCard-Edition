# Ground-bound patrols. World top Y equals actual asphalt top, 24px HUD offset.
# Camera advances one pixel/frame. Local X triangle advances one pixel/4 frames.
# Both slots use separate lanes within the same 16px-wide deck; no wrap or traversal.
label('convoy_position')
for i,(road,x0,x1) in enumerate(convoys):
 lda(road&255);e(0x38);zp(0xe5,CY);zp(0x85,GTMP);lda(road>>8);zp(0xe5,CY+1);far(0xd0,f'convoy_try{i}')
 zp(0xa5,GTMP);e(0xc9,185);far(0xb0,f'convoy_try{i}')
 ax(0xbd,0x2280);e(0xc9,i);br(0xf0,f'convoy_hp{i}');lda(i);ax(0x9d,0x2280);lda(4);ax(0x9d,GHP);label(f'convoy_hp{i}');ax(0xbd,GHP);far(0xf0,'convoy_none')
 zp(0xa5,GTMP);e(0x18,0x69,24);ax(0x9d,GY)
 zp(0xa5,GTMP);e(0x29,127,0x4a,0x4a);e(0xc9,16);br(0x90,f'patrol_right{i}');e(0x49,31);zp(0x85,GTMP);lda(1);jump(0x4c,f'patrol_dir{i}');label(f'patrol_right{i}');zp(0x85,GTMP);lda(0);label(f'patrol_dir{i}');ax(0x9d,0x227a)
 zp(0xa5,GTMP);e(0xe0,G);br(0xf0,f'patrol_first{i}');e(0x18,0x69,x1);jump(0x4c,f'patrol_x{i}');label(f'patrol_first{i}');e(0x18,0x69,x0);label(f'patrol_x{i}');ax(0x9d,GX)
 lda(1);ax(0x9d,GV);e(0x60);label(f'convoy_try{i}')
label('convoy_none');e(0x60)
# direction stored independently from soldier aim; mirror hardware H-flip.
label('draw_convoys');e(0xa2,G);label('convoy_draw_loop');ax(0xbd,GV);br(0xf0,'convoy_hide')
for a,delta in ((GY,64),(GX,32)):
 ax(0xbd,a);e(0x18,0x69,delta);sta(2);lda(0);e(0x69,0);sta(3)
jump(0x4c,'convoy_attr');label('convoy_hide');hidden();label('convoy_attr');zp(0xa5,CLOCK);e(0x29,16);br(0xf0,'convoy_tread0');lda(ids['tank1']&255);jump(0x4c,'convoy_pat');label('convoy_tread0');lda(ids['tank0']&255);label('convoy_pat');sta(2);lda(ids['tank0']>>8);sta(3);e(0x13,0x80);ax(0xbd,0x227a);e(0x0a,0x0a,0x0a);sta(3);e(0xe8,0xe0,G_TOTAL);br(0xd0,'convoy_draw_loop');e(0x60)
