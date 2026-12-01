# Full-screen events: right half BAT, world BAT untouched. CPU timing remains
# frame based; normal game resumes with original scroll and sprite settings.
EVENT=0x22b1
label('event_warning');lda(1);jump(0x20,'event_screen');load(BTIME);e(0x29,16);br(0xf0,'event_red');lda(0);jump(0x4c,'event_red_set');label('event_red');lda(56);label('event_red_set');zp(0x85,TEMP);lda(33);sta(0x402);stz(0x403);zp(0xa5,TEMP);sta(0x404);stz(0x405);jump(0x20,'warning_sound');jump(0x20,'boss_update');jump(0x4c,'frame')
label('event_over');lda(2);jump(0x20,'event_screen');# short descending PSG sting, silence for rest of event
load(ENDTIME);e(0xc9,148);br(0x90,'event_over_silent');e(0x49,255,0x0a);sta(0x802);lda(1);sta(0x803);lda(0x8c);sta(0x804);jump(0x4c,'event_over_tick');label('event_over_silent');stz(0x804);label('event_over_tick');jump(0x20,'death_update');jump(0x4c,'frame')
label('event_clear');lda(3);jump(0x20,'event_screen');jump(0x20,'death_update');jump(0x4c,'frame')
# A=event index 1..3. Copy only on entry with background disabled; 32 rows
# into right half of BAT at row 32..63. MPR4 returned to ground route bank.
label('event_screen');ax(0xcd,EVENT);far(0xf0,'event_ready');sta(EVENT);reg(5,0);load(EVENT);e(0xc9,1);br(0xd0,'event_no_swap');jump(0x20,'mid_swap');label('event_no_swap');stz(0x402);stz(0x403);stz(0x404);stz(0x405);# silence all channels, retain waveforms
for ch in range(6):lda(ch);sta(0x800);stz(0x804)
stz(0x800);mapbank(18,16);pal(32,0x9fe0,32);mapbank(17,16);load(EVENT);e(0x38,0xe9,1,0x0a,0x0a,0x0a,0x09,0x80);zp(0x85,PTR+1);zp(0x64,PTR);lda(32);zp(0x85,ROW)
label('event_row');zp(0xa5,ROW);e(0x29,3,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x09,32);e(3,0);sta(2);zp(0xa5,ROW);e(0x4a,0x4a);sta(3);e(3,2,0xa0,0);label('event_copy');e(0xb1,PTR);sta(2);e(0xc8,0xb1,PTR);sta(3);e(0xc8,0xc0,64);br(0xd0,'event_copy');zp(0xa5,PTR);e(0x18,0x69,64);zp(0x85,PTR);br(0x90,'event_ptr');zp(0xe6,PTR+1);label('event_ptr');zp(0xe6,ROW);zp(0xa5,ROW);e(0xc9,64);br(0xd0,'event_row');mapbank(15,16);reg(7,256);reg(8,256);reg(5,0x88);label('event_ready');e(0x60)
