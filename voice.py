# usage: voice.py  -> vo.wav + timing.json. caption=spoken_words lets captions differ from speech
import json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
S=[["This Olympic champion won on rat poison."],
["St=Saint Louis, 1904=nineteen_oh_four.","Ninety degrees. Dusty roads. Almost no water."],
["Fred Lorz quits after nine miles, and gets a lift in a car."],
["Then he jogs into the stadium. The crowd cheers.","He's disqualified."],
["And the winner, Thomas Hicks?","His trainers fed him strychnine, brandy, and egg whites."],
["By the end, he was hallucinating.","They helped carry him over the line."],
["He still got the gold medal."]]
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
out=[];t=0.12;sr=24000;out.append(np.zeros(int(t*sr)));T=[]
for sc in S:
  s0=t;ws=[]
  for line in sc:
    toks=[(w.split("=")+[w])[:2] if "=" in w else (w,w) for w in line.split()]
    toks=[(c+("" if c[-1:] in",." or s[-1] not in",.?" else s[-1]) if c!=s else c,s.replace("_"," ")) for c,s in toks]
    a,_=k.create(" ".join(s for _,s in toks),voice="am_michael",speed=1.28,lang="en-us")
    a=np.asarray(a).squeeze();nz=np.where(np.abs(a)>.01)[0];a=a[max(0,nz[0]-300):nz[-1]+1200]
    d=len(a)/sr
    L=[max(2,len(k.tokenizer.phonemize(s,"en-us")))+(4 if s[-1] in",." and s!=toks[-1][1] else 0) for _,s in toks]
    c=t
    for (cw,_),l in zip(toks,L):
      dd=(d-.05)*l/sum(L);ws.append([cw,round(c,3),round(c+dd,3)]);c+=dd
    gap=.06 if line is not sc[-1] else .09
    out+=[a,np.zeros(int(gap*sr))];t+=d+gap
  T.append(dict(start=s0,end=t,words=ws))
T[0]["start"]=0;out.append(np.zeros(int(.55*sr)));t+=.55;T[-1]["end"]=t
sf.write("vo.wav",np.concatenate(out),sr);json.dump(T,open("timing.json","w"))
for x in T:print(round(x["start"],2),round(x["end"],2)," ".join(w[0] for w in x["words"]))
