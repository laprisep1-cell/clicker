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
SEED=int(sys.argv[1]) if len(sys.argv)>1 else 1  # use the episode number
m=music.track(D,SEED);vo,vsr=sf.read('vo.wav');m=m*music.duck(vo,vsr,len(m))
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
def mix():
  from scipy.signal import fftconvolve
  bed=m*.34+x[:N]*.26;out=[]
  for ch in(0,1):
    r=np.random.default_rng(20+ch);tt=np.arange(int(.9*sr))/sr;ir=r.normal(size=len(tt))*np.exp(-tt*7);ir[:int(.012*sr)]=0;ir/=np.sqrt((ir**2).sum());out.append(bed+.16*fftconvolve(bed,ir)[:N])
  sf.write("bed.wav",np.stack(out,1),sr)
