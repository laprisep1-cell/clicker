# Original, royalty-free score made in code. track(seconds, seed) -> mono array at 48 kHz. Seed changes key, tempo and tune.
import numpy as np,random
sr=48000
def track(D,seed=1):
  R=random.Random(seed);rng=np.random.default_rng(seed);N=int(D*sr);m=np.zeros(N+sr*3)
  bpm=R.choice([104,110,116,122]);b=60/bpm/2;root=R.choice([43,45,46,48]);f=lambda n:440*2**((n-69)/12)
  prog=R.choice([[0,0,8,7],[0,5,8,7],[0,3,5,7],[0,8,5,7]]);sc=[0,2,3,5,7,8,11,12]
  def add(s,t,g):
    i=int(t*sr)
    if 0<=i<N:m[i:i+len(s)]+=s[:len(m)-i]*g
  T=lambda d:np.arange(int(d*sr))/sr
  def piz(n,d=.45):t=T(d);return sum(np.sin(6.2832*f(n)*k*t)*np.exp(-t*(7+4*k))/k**1.3 for k in range(1,8))*np.minimum(1,t*500)
  def clar(n,d):
    t=T(d);p=6.2832*f(n)*t+.05*np.sin(6.2832*5.2*t);return (np.sin(p)+.42*np.sin(3*p)+.18*np.sin(5*p))*np.minimum(1,t*45)*np.minimum(1,(d-t)*22)
  def tuba(n,d=.34):t=T(d);p=6.2832*f(n)*t;return (np.sin(p)+.5*np.sin(2*p)+.25*np.sin(3*p)+.1*np.sin(4*p))*np.minimum(1,t*70)*np.exp(-t*4.5)*np.minimum(1,(d-t)*40)
  def noise(d,k,hp):t=T(d);n=rng.normal(size=len(t));return (n-np.convolve(n,np.ones(hp)/hp,"same"))*np.exp(-t*k)
  t=T(.16);kick=np.sin(6.2832*(48*t+11*(1-np.exp(-t*38))/3.8))*np.exp(-t*20)
  tune=[[R.choice(sc) if R.random()<(.85 if s%2==0 else .45) else None for s in range(8)] for _ in range(2)]
  form=[0,1,0,1,None,None,0,1];k=0
  while k*b<D-1.6:
    bar=k//8;s=k%8;t0=k*b+(.16*b if s%2 else 0);c=root+prog[bar%4];third=4 if prog[bar%4] in(7,8,3) else 3
    if s in(0,4):add(tuba(c if s==0 else c-5),t0,.95);add(kick,t0,.8)
    if s in(2,6):
      for n in(12,12+third,19):add(piz(c+n,.3),t0,.33)
      add(noise(.1,34,5),t0,.2)
    if s%2:add(noise(.05,85,3),t0,.09)
    q=form[bar%8]
    if q is not None and bar>0:
      n=tune[q][s]
      if n is not None:
        if s%4==0:n=min((0,third,7,12),key=lambda z:abs(z+prog[bar%4]-n))+prog[bar%4]
        add(clar(root+24+n,b*.85),t0,.24);add(piz(root+36+n,.3),t0,.16)
    elif bar>0 and s in(0,3,6):add(piz(root+24+sc[(s+bar)%8],.5),t0,.45)
    k+=1
  for i,n in enumerate((0,7,12)):add(piz(root+n+12,1.2),D-1.25+i*.03,.6)
  m=m[:N]
  for d,g in((.11,.16),(.19,.1)):z=int(d*sr);m[z:]+=m[:-z]*g
  return np.tanh(m/abs(m).max()*1.7)/np.tanh(1.7)
def duck(vo,vsr,N,depth=.42):
  e=np.convolve(np.abs(np.interp(np.arange(N)/sr,np.arange(len(vo))/vsr,vo))[::48],np.ones(220)/220,"same");g=1-(1-depth)*np.clip(e/.05,0,1)
  return np.interp(np.arange(N),np.arange(len(g))*48,g)
