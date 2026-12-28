# usage: voice.py  -> vo.wav + timing.json. caption=spoken_words lets captions differ from speech
import json,re,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
# Start a line with {style pause}: the style is how it is acted, the pause is seconds of silence BEFORE it.
#   norm  friendly, a little amused      fast  rushed, for rattling off a list
#   big   excited, for fake enthusiasm    dry   flat and slow, for the punchline
VOICE="am_fenrir"
STYLE=dict(norm=(1.17,0),fast=(1.36,.4),big=(1.16,1.1),dry=(1.0,-.9))  # speed, pitch in semitones
S=[["This man won Olympic gold.","{dry .32} On rat poison.","{norm .25} And he wasn't even the worst cheater that day."],
["It's 1904=nineteen_oh_four. The Olympic marathon. Ninety degrees outside.","{dry .3} Lovely day for a run."],
["{big} First into the stadium, Fred Lorz! The crowd loves him!","{dry .42} Small problem. He took a car."],
["He cramped up at mile nine, so he just got a ride.","{dry .25} Honestly? Relatable."],
["So now it's all up to Thomas Hicks. He is falling apart.","{norm .1} But his trainers have a plan."],
["{dry .3} Rat poison.","{fast .12} With brandy. And egg whites.","{dry .35} So, breakfast."],
["Now he's seeing things. They have to help him over the finish line."],
["{big} And they give him the gold medal!","{norm .15} And the guy with the car? Next year, he won the Boston Marathon.","{dry .42} On foot, this time."]]
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
out=[];t=0.12;sr=24000;out.append(np.zeros(int(t*sr)));T=[]
for sc in S:
  s0=t;ws=[];beats=[];line1=None
  for li,line in enumerate(sc):
    g=re.match(r"\{(\w+) ?([\d.]*)\} *(.*)",line);st,ps,line=(g[1],float(g[2] or 0),g[3]) if g else ("norm",0,line);sp,semi=STYLE[st];rt=2**(semi/12)
    if ps:beats.append([round(t,3),round(t+ps,3)]);out.append(np.zeros(int(ps*sr)));t+=ps
    toks=[(w.split("=")+[w])[:2] if "=" in w else (w,w) for w in line.split()]
    toks=[(c+("" if c[-1:] in",.!?" or s[-1] not in",.?!" else s[-1]) if c!=s else c,s.replace("_"," ")) for c,s in toks]
    a,_=k.create(" ".join(s for _,s in toks),voice=VOICE,speed=sp/rt,lang="en-us")
    a=np.asarray(a).squeeze();a=np.interp(np.arange(0,len(a)-1,rt),np.arange(len(a)),a);nz=np.where(np.abs(a)>.01)[0];a=a[max(0,nz[0]-300):nz[-1]+1200]
    d=len(a)/sr
    L=[max(2,len(k.tokenizer.phonemize(s,"en-us")))+(4 if s[-1] in",." and s!=toks[-1][1] else 0) for _,s in toks]
    c=t
    for (cw,_),l in zip(toks,L):
      dd=(d-.05)*l/sum(L);ws.append([cw,round(c,3),round(c+dd,3)]);c+=dd
    line1=line1 or round(t+d,3)
    gap=.07 if li<len(sc)-1 else .12
    out+=[a,np.zeros(int(gap*sr))];t+=d+gap
  T.append(dict(start=s0,end=t,words=ws,beats=beats,line1=line1))
T[0]["start"]=0;out.append(np.zeros(int(.7*sr)));t+=.7;T[-1]["end"]=t
sf.write("vo.wav",np.concatenate(out),sr);json.dump(T,open("timing.json","w"))
for x in T:print(round(x["start"],2),round(x["end"],2)," ".join(w[0] for w in x["words"]))
