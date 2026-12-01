"""Audition render from traced PSG registers, approximate oscillator/noise model.
No claim of cycle-accurate sound or emulated hardware output.
"""
from pathlib import Path
import json, numpy as np, wave
P=Path(__file__).parent
trace=json.loads((P/'music_trace.json').read_text());sr=44100; size=sr//60
rng=np.random.default_rng(2026)
def render(frames):
 phase=np.zeros(6);out=[]
 for frame in frames:
  mix=np.zeros((size,2));
  for ch,q in enumerate(frame):
   vol=q['control']&31
   if not q['control']&128 or vol==0:continue
   amp=10**((vol-31)*1.5/20)
   if q['noise']&128:
    # Approximation: stepped, deterministic noise. hardware LFSR & analog path differ.
    freq=1000+((q['noise']&31)*230);ph=phase[ch]+np.arange(size)*freq/sr;n=int(np.ceil(ph[-1]))+1;vals=rng.choice([-1.,1.],n+1);v=vals[ph.astype(int)];phase[ch]=(ph[-1]+freq/sr)%1
   elif q['wave'] and q['period']:
    wav=np.array(q['wave'][:32],float);wav=(wav-15.5)/15.5;freq=3579545/(32*q['period']);ph=phase[ch]+np.arange(size)*freq/sr;v=wav[(ph*32).astype(int)%32];phase[ch]=(ph[-1]+freq/sr)%1
   else:continue
   pan=q['pan'];mix[:,0]+=v*amp*((pan>>4)&15)/15;mix[:,1]+=v*amp*(pan&15)/15
  out.append(mix)
 return np.concatenate(out)
parts=[render(x) for x in trace];maxamp=max(np.max(np.abs(x)) for x in parts);scale=.85/maxamp
for i,p in enumerate(parts):
 with wave.open(str(P/f'musica_{i+1:02}.wav'),'wb') as w:w.setparams((2,2,sr,0,'NONE','not compressed'));w.writeframes((p*scale*32767).astype('<i2').tobytes())
# sampler 12 seconds each, with 0.3-second breaks; avoid abrupt clipping at segment boundaries
sampler=[]
for p in parts:
 p=p[:12*sr].copy();p[-2205:]*=np.linspace(1,0,2205)[:,None];sampler.extend([p,np.zeros((int(.3*sr),2))])
with wave.open(str(P/'muestra_psg.wav'),'wb') as w:w.setparams((2,2,sr,0,'NONE','not compressed'));w.writeframes((np.concatenate(sampler)*scale*32767).astype('<i2').tobytes())
