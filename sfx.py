# Sound helpers. add(x, sound(), time, volume); A(scene,'word') is the time a word is spoken. Finish with mix().
import numpy as np,soundfile as sf,json,random
from kit import T,wt
sr=48000;D=T[-1]["end"];N=int(D*sr);m=np.zeros(N+sr*2);x=np.zeros(N+sr*2);rng=np.random.default_rng(1)
def add(b,s,t,g=1):
  i=int(t*sr)
  if 0<=i<N:b[i:i+len(s)]+=s[:len(b)-i]*g
def pluck(f,d=.5):
  t=np.arange(int(d*sr))/sr;return sum(np.sin(6.2832*f*k*t)*np.exp(-t*(6+4*k))/k**1.4 for k in range(1,7))*np.minimum(1,t*400)
def lp(n,k):return np.convolve(n,np.ones(k)/k,"same")
def splat(p=1):
  t=np.arange(int(.22*sr))/sr;return lp(rng.normal(size=len(t)),18)*np.exp(-t*26)*2.2+np.sin(6.2832*(95*p*t-130*t*t))*np.exp(-t*22)*.9
def pop():
  t=np.arange(int(.1*sr))/sr;return np.sin(6.2832*(380*t+2600*t*t))*np.exp(-t*38)*.6
def whoosh():
  t=np.arange(int(.34*sr))/sr;return lp(rng.normal(size=len(t)),9)*np.sin(np.pi*t/.34)**2*.7
def thud():
  t=np.arange(int(.4*sr))/sr;return np.sin(6.2832*(70*t+18*np.exp(-t*30)/6))*np.exp(-t*11)*1.3+lp(rng.normal(size=len(t)),30)*np.exp(-t*30)
import sys,music
vo,vsr=sf.read('vo.wav');_d=music.duck(vo,vsr,N)
_mad=np.zeros(N)  # the theme turns angry while the narrator is mad
for _s in T:
  for _w in _s["words"]:
    if _w[3:]==["mad"]:_mad[int(max(0,_w[1]-.05)*sr):int((_w[2]+.12)*sr)]=1
_mad=np.convolve(_mad[::48],np.ones(120)/120,"same");_mad=np.interp(np.arange(N),np.arange(len(_mad))*48,_mad)
m=(music.track(D)+.75*music.rage(D)*_mad)*_d
A=lambda s,w,n=0,o=0:T[s]["start"]+(wt(s,w,n) if w else 0)+o
def bark():
  t=np.arange(int(.16*sr))/sr;return np.sign(np.sin(6.2832*(420*t-700*t*t)))*np.exp(-t*20)*np.minimum(1,t*300)*.35+lp(rng.normal(size=len(t)),6)*np.exp(-t*26)*.7
def horn():
  t=np.arange(int(.2*sr))/sr;return sum(np.sign(np.sin(6.2832*f*t)) for f in(330,415))*.16*np.minimum(1,(.2-t)*40)
def cheer(d):
  t=np.arange(int(d*sr))/sr;return lp(rng.normal(size=len(t)),7)*(.6+.4*np.sin(t*21))*np.minimum(1,t*4)*np.minimum(1,(d-t)*5)*1.1
def ding():
  t=np.arange(int(.7*sr))/sr;return sum(np.sin(6.2832*f*t)*g for f,g in((1320,1),(2640,.5),(3960,.25),(1980,.4)))*np.exp(-t*6)*.4
def riser(d=.5):
  t=np.arange(int(d*sr))/sr;return lp(rng.normal(size=len(t)),5)*(t/d)**2*.9+np.sin(6.2832*(200*t+500*t*t/d))*(t/d)**2*.2
def trombone():
  "sad wah-wah, for one big failure"
  o=[]
  for j,(f,d) in enumerate(((233,.26),(220,.26),(208,.26),(196,.7))):
    t=np.arange(int(d*sr))/sr;p=6.2832*f*t+(.25*np.sin(6.2832*6*t) if j==3 else 0);w=.55+.45*np.sin(6.2832*(1/d)*t-1.57);o.append(sum(np.sin(k*p)/k**(1.1+1.2*(1-w.mean())) for k in range(1,8))*w*np.minimum(1,t*60)*np.minimum(1,(d-t)*25))
  return np.concatenate(o)*.5
def scratch():
  "record scratch: use together with a comic pause"
  t=np.arange(int(.32*sr))/sr;n=rng.normal(size=len(t));f=900+2600*np.abs(np.sin(6.2832*3.1*t));return (lp(n,3)-lp(n,14))*(.4+.6*np.sin(np.cumsum(f)/sr*.8)**2)*np.exp(-t*5)*1.4
def boing():
  t=np.arange(int(.5*sr))/sr;return np.sin(6.2832*(170*t+16*np.sin(6.2832*11*t)*np.exp(-t*5)))*np.exp(-t*7)*.8
def plop():
  t=np.arange(int(.14*sr))/sr;return np.sin(6.2832*(520*t-1500*t*t))*np.exp(-t*30)*.8
def crickets(d=.8):
  t=np.arange(int(d*sr))/sr;return np.sin(6.2832*4300*t)*(np.sin(6.2832*28*t)>0)*((t*2.6)%1<.45)*.10
def mix():
  from scipy.signal import fftconvolve
  g=np.ones(N)  # the music drops out during every comic pause, so the joke lands in silence
  for s in T:
    for a,b in s.get("beats",[]):
      if b-a>=.28:g[int(max(0,a-.02)*sr):int(b*sr)]=.05
  g=np.convolve(g,np.ones(960)/960,"same");bed=m*.30*g+x[:N]*.24;out=[]
  for ch in(0,1):
    r=np.random.default_rng(20+ch);tt=np.arange(int(.9*sr))/sr;ir=r.normal(size=len(tt))*np.exp(-tt*7);ir[:int(.012*sr)]=0;ir/=np.sqrt((ir**2).sum());out.append(bed+.16*fftconvolve(bed,ir)[:N])
  sf.write("bed.wav",np.stack(out,1),sr)
