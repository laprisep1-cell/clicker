# usage: voice.py  -> vo.wav + timing.json. caption=spoken_words lets captions differ from speech
import json,re,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
# Start a line with {style pause}: the style is how it is acted, the pause is seconds of silence BEFORE it.
#   mad   furious, rough and loud: the main style of this channel     norm  trying to stay calm
#   dry   flat and slow, for the punchline before he snaps             big   fake excitement     fast  rattling off a list
# Words in CAPITALS are shown big and shouted by the captions. Active words turn red on mad lines.
VOICE="am_fenrir"
STYLE=dict(mad=(1.24,0),norm=(1.2,0),fast=(1.36,.4),big=(1.16,1.1),dry=(1.0,-.9))  # speed, pitch in semitones
S=[["This guy came first in the Olympic marathon.","{dry .3} In a car.","{mad .22} In a fucking CAR!"],
["His name is Fred. It's 1904=nineteen_oh_four, it's ninety degrees, and Fred is running.","{dry .3} For now."],
["At mile nine, Fred gets a cramp. So he stops.","{mad .15} And gets in a fucking CAR!"],
["And he WAVES. At the other runners.","{mad .2} The people who are actually fucking RUNNING!"],
["Then the car breaks down.","{dry .35} Good.","{norm .12} So Fred gets out, and jogs into the stadium."],
["{big} And the crowd goes fucking NUTS! They think he won!","{mad .32} He skipped like TEN fucking miles!"],
["They find out, and they ban him for life.","{dry .3} Fair."],
["But a year later, they let him back in. And he wins the Boston Marathon.","{mad .42} On FOOT! So he could fucking run the WHOLE TIME!"]]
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
T[0]["start"]=0;out.append(np.zeros(int(1.15*sr)));t+=1.15  # room for the theme's closing stomp-stomp;T[-1]["end"]=t
sf.write("vo.wav",np.concatenate(out),sr);json.dump(T,open("timing.json","w"))
for x in T:print(round(x["start"],2),round(x["end"],2)," ".join(w[0] for w in x["words"]))
