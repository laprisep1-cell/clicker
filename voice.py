# usage: voice.py  -> vo.wav + timing.json. caption=spoken_words lets captions differ from speech
import json,re,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
# Start a line with {style pause}: the style is how it is acted, the pause is seconds of silence BEFORE it.
#   mad   furious, rough and loud: the main style of this channel     norm  trying to stay calm
#   dry   flat and slow, for the punchline before he snaps             big   fake excitement     fast  rattling off a list
# Words in CAPITALS are shown big and shouted by the captions. Active words turn red on mad lines.
VOICE="am_fenrir"
STYLE=dict(mad=(1.24,0),norm=(1.2,0),fast=(1.36,.4),big=(1.16,1.1),dry=(1.0,-.9))  # speed, pitch in semitones
S=[["This man won Olympic fucking gold.","{dry .3} On rat poison.","{mad .2} And he wasn't even the worst fucking cheater that day!"],
["It's 1904=nineteen_oh_four. The Olympic marathon. Ninety fucking degrees.","{mad .12} Who the fuck planned this?!"],
["{big} First into the stadium, Fred Lorz! The crowd loves him!","{mad .42} Bullshit! He took a fucking CAR!"],
["He cramped up at mile nine, so he just got a ride.","{mad .1} In a fucking MARATHON! The whole fucking point is the running!"],
["So now it's all up to Thomas Hicks. This poor guy is fucked.","{norm .1} But his trainers have a plan."],
["{dry .3} Rat poison.","{mad .3} RAT fucking POISON! With brandy! And egg whites!","{dry .35} What the fuck kind of breakfast is that?"],
["Now he's seeing shit that isn't there. They have to haul his ass over the finish line."],
["{mad} And they give him the fucking gold medal!","{norm .15} And the guy with the car? Next year, he won the Boston fucking Marathon.","{mad .42} On FOOT! So he COULD fucking run the whole fucking time!"]]
import pyworld as pw
def rage(a,sr=24000):
  "bigger pitch swings, a rough growl and a shouted edge"
  a=np.ascontiguousarray(a,dtype=np.float64);r0=np.sqrt((a**2).mean());f,t=pw.harvest(a,sr);sp=pw.cheaptrick(a,f,t,sr);ap=pw.d4c(a,f,t,sr);o=f>0;m=np.median(f[o])
  g=f.copy();g[o]=np.clip(m*(f[o]/m)**1.5*2**(1.6/12),70,420);y=pw.synthesize(g,sp,ap,sr);n=np.arange(len(y))/sr
  y=y*(1-.22*(.5+.5*np.sin(6.2832*72*n)));e=y-np.convolve(y,np.ones(9)/9,"same");y=y+1.1*e;y=np.tanh(y/np.abs(y).max()*3.2)
  return y*r0*1.3/np.sqrt((y**2).mean())
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
out=[];t=0.12;sr=24000;out.append(np.zeros(int(t*sr)));T=[]
for sc in S:
  s0=t;ws=[];beats=[];line1=None
  for li,line in enumerate(sc):
    g=re.match(r"\{(\w+) ?([\d.]*)\} *(.*)",line);st,ps,line=(g[1],float(g[2] or 0),g[3]) if g else ("norm",0,line);sp,semi=STYLE[st];rt=2**(semi/12)
    if ps:beats.append([round(t,3),round(t+ps,3)]);out.append(np.zeros(int(ps*sr)));t+=ps
    toks=[(w.split("=")+[w])[:2] if "=" in w else (w,w) for w in line.split()]
    toks=[(c+("" if c[-1:] in",.!?" or s[-1] not in",.?!" else s[-1]) if c!=s else c,s.replace("_"," ")) for c,s in toks]
    a,_=k.create(" ".join(s.lower() if s.isupper() and len(s)>2 else s for _,s in toks),voice=VOICE,speed=sp/rt,lang="en-us")
    a=np.asarray(a).squeeze();a=np.interp(np.arange(0,len(a)-1,rt),np.arange(len(a)),a);a=rage(a) if st=='mad' else a;nz=np.where(np.abs(a)>.01)[0];a=a[max(0,nz[0]-300):nz[-1]+1200]
    d=len(a)/sr
    L=[max(2,len(k.tokenizer.phonemize(s,"en-us")))+(4 if s[-1] in",." and s!=toks[-1][1] else 0) for _,s in toks]
    c=t
    for (cw,_),l in zip(toks,L):
      dd=(d-.05)*l/sum(L);ws.append([cw,round(c,3),round(c+dd,3),st]);c+=dd
    line1=line1 or round(t+d,3)
    gap=.07 if li<len(sc)-1 else .12
    out+=[a,np.zeros(int(gap*sr))];t+=d+gap
  T.append(dict(start=s0,end=t,words=ws,beats=beats,line1=line1))
T[0]["start"]=0;out.append(np.zeros(int(.7*sr)));t+=.7;T[-1]["end"]=t
sf.write("vo.wav",np.concatenate(out),sr);json.dump(T,open("timing.json","w"))
for x in T:print(round(x["start"],2),round(x["end"],2)," ".join(w[0] for w in x["words"]))
