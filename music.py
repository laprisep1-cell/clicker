# THE CHANNEL THEME. Original, made in code, royalty-free. It is the SAME song in every video: do not change it.
#   track(seconds) -> the theme     rage(seconds) -> the angry layer, faded in by sfx.py while the narrator is mad
# The hook: "da da - DUM da - da da-da dum ... STOMP STOMP"
import numpy as np
sr=48000;BPM=126;B=60/BPM/2;ROOT=50  # eighth notes, D minor
f=lambda n:440*2**((n-69)/12)
_=None
# scale steps in semitones above D; one list per bar of eight eighth notes
HOOK=[[7,7,_,8,7,_,3,_],[5,3,0,_,'S',_,'S',_],[7,7,_,8,7,_,3,_],[5,3,-1,_,'S','S','S',_]]
LIFT=[[0,_,3,5,_,6,7,_],[_,8,7,_,'S',_,'S',_],[12,_,10,8,_,7,5,_],[3,2,0,_,'S','S','S',_]]
FORM=[HOOK,HOOK,LIFT,HOOK]
CHORD=[[0,0,0,0],[0,0,-4,-5],[5,0,-4,-5],[0,0,-4,-5]]  # bass note per bar
T=lambda d:np.arange(int(d*sr))/sr
def _env(t,d,a=.006,r=.03):return np.minimum(1,t/a)*np.clip((d-t)/r,0,1)
def _whistle(n,d,rng):
  t=T(d);v=1+.006*np.sin(6.2832*5.5*t)*np.minimum(1,t*6)-.045*np.exp(-t*45);p=6.2832*np.cumsum(f(n)*v)/sr
  br=rng.normal(size=len(t));br=br-np.convolve(br,np.ones(12)/12,"same");return (np.sin(p)+.10*np.sin(2*p)+.035*br)*_env(t,d,.018,.05)
def _pluck(n,d=.32):t=T(d);return sum(np.sin(6.2832*f(n)*k*t)*np.exp(-t*(8+5*k))/k**1.2 for k in range(1,8))*np.minimum(1,t*600)
def _tuba(n,d):t=T(d);p=6.2832*f(n)*t;return np.tanh(1.5*(np.sin(p)+.55*np.sin(2*p)+.3*np.sin(3*p)+.12*np.sin(5*p)))*np.exp(-t*3.2)*_env(t,d,.012,.04)
def _brass(n,d):
  t=T(d);b=1-np.exp(-t*28);return sum(np.sin(6.2832*f(n)*k*t*(1+.0008*k))*b**(.6*k)/k**.9 for k in range(1,12))*_env(t,d,.012,.05)*np.exp(-t*2)
def _stomp(rng):
  t=T(.42);n=rng.normal(size=len(t));n=np.convolve(n,np.ones(40)/40,"same");return np.sin(6.2832*(52*t+9*(1-np.exp(-t*34))/3))*np.exp(-t*12)*1.25+n*np.exp(-t*20)*2.6
def _clap(rng):
  t=T(.26);n=rng.normal(size=len(t));n=np.convolve(n-np.convolve(n,np.ones(10)/10,"same"),np.ones(2)/2,"same");e=sum(np.where(t>o,np.exp(-(t-o)*k),0) for o,k in((0,190),(.011,190),(.023,190),(.034,24)));return n*e*.55
def _hat(rng):t=T(.045);n=rng.normal(size=len(t));return (n-np.convolve(n,np.ones(4)/4,"same"))*np.exp(-t*95)
def _grid(D):
  bars=[(b,c) for sec,ch in zip(FORM,CHORD) for b,c in zip(sec,ch)];k=0
  while k*8*B<D:
    yield k,k*8*B,*bars[k%16],(k//4)%4;k+=1
def track(D,seed=0):
  rng=np.random.default_rng(3);N=int(D*sr);m=np.zeros(N+sr*3)
  def add(s,t,g):
    i=int(t*sr)
    if 0<=i<N:m[i:i+len(s)]+=s[:len(m)-i]*g
  end=D-1.0  # leaves room for the closing sting
  for k,t0,bar,c,sec in _grid(D):
    last=next((i for i in range(7,-1,-1) if bar[i] is not _),0)
    for s,n in enumerate(bar):
      t=t0+s*B
      if t>=end:continue
      if s in(0,3,6) and 'S' not in(bar[s],):add(_tuba(ROOT-12+c+(0 if s!=6 else -5 if c==0 else 0),B*1.5),t,.62)
      if s%2:add(_hat(rng),t,.10)
      if s in(2,6) and n!='S':
        for q in(12,15 if c not in(-4,-5,5) else 16 if c!=5 else 15,19):add(_pluck(ROOT+c+q,.2),t,.16)
      if s==0:add(_stomp(rng),t,.42)
      if n=='S':add(_stomp(rng),t,1.0);add(_clap(rng),t,.75)
      elif n is not _:
        L=1
        while s+L<8 and bar[s+L] is _ and L<2:L+=1
        add(_whistle(ROOT+24+n,B*L*.94,rng),t,.40);add(_pluck(ROOT+12+n,.4),t,.34)
        if sec in(2,3):add(_brass(ROOT+n,B*L*.8),t,.075)
  # closing sting: da-dum, STOMP STOMP, always on the very last beat
  for o,n in((-1.0,3),(-.88,-1),(-.76,0)):add(_whistle(ROOT+24+n,.11 if o<-.8 else .3,rng),D+o,.42);add(_pluck(ROOT+12+n,.4),D+o,.4);add(_brass(ROOT+n,.12 if o<-.8 else .34),D+o,.10)
  for o in(-.42,-.20):add(_stomp(rng),D+o,1.1);add(_clap(rng),D+o,.8)
  m=m[:N];return np.tanh(m/1.55*1.5)/np.tanh(1.5)
def rage(D):
  "distorted bass and hard drums that follow the same tune"
  rng=np.random.default_rng(5);N=int(D*sr);m=np.zeros(N+sr*2);end=D-1.0
  for k,t0,bar,c,sec in _grid(D):
    for s in range(8):
      t=t0+s*B;i=int(t*sr)
      if t>=end:continue
      d=B*.9;u=T(d);p=f(ROOT-12+c)*u;x=np.tanh(4.5*(2*(p%1)-1)+2*np.sin(6.2832*p*2));x=np.convolve(x,np.ones(9)/9,"same")*_env(u,d,.004,.03);m[i:i+len(x)]+=x*.30
      if s in(0,3,4):x=_stomp(rng);m[i:i+len(x)]+=x*.8
      if s in(2,6):x=_clap(rng);m[i:i+len(x)]+=x*.95
  m=m[:N];return np.tanh(m*1.2)
def duck(vo,vsr,N,depth=.40):
  e=np.convolve(np.abs(np.interp(np.arange(N)/sr,np.arange(len(vo))/vsr,vo))[::48],np.ones(220)/220,"same");g=1-(1-depth)*np.clip(e/.05,0,1)
  return np.interp(np.arange(N),np.arange(len(g))*48,g)
