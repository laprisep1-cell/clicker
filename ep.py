from kit import *
TRACK=(.80,.46,.34)
# ---- quiet backdrops: simple shapes, always drawn through soft() ----
def stadium(c):
  cloudless(c);rect(c,-60,640,1200,340,(.42,.47,.60))
  for r in range(3):
    for i in range(14):ell(c,-30+i*88+(r%2)*44,720+r*88,34,40,((.72,.62,.60),(.62,.68,.74),(.78,.74,.62))[(i+r)%3])
  rect(c,-60,975,1200,46,WH);rect(c,-60,1020,1200,1000,TRACK)
  for y in(1300,1560,1820):line(c,[(-60,y),(1140,y)],WH,12)
def country(c):
  cloudless(c,(1,.80,.50),(1,.92,.72));ell(c,800,470,150,150,(1,.86,.45))
  curve(c,[(-60,1010),(200,880),(420,900),(640,1000),(820,900),(1000,880),(1140,960),(1140,1300),(1140,1400),(1140,1400),(-60,1400),(-60,1400),(-60,1400)],GR2)
  curve(c,[(-60,1090),(300,1030),(700,1120),(1140,1060),(1140,1300),(1140,1400),(1140,1400),(-60,1400),(-60,1400),(-60,1400)],GR);rect(c,-60,1190,1200,800,TAN)
def lane(c,t,v):  # moving country road
  cloudless(c);w=700
  o=t*v*.25%w
  for i in range(-1,4):curve(c,[(i*w-o,1150),(i*w-o+180,930),(i*w-o+520,930),(i*w-o+w,1150)],GR2)
  o=t*v*.6%w
  for i in range(-1,4):
    pine(c,i*w-o+160,1140,1.5);pine(c,i*w-o+520,1150,1.1)
  rect(c,-60,1140,1300,60,GR);rect(c,-60,1190,1300,800,TAN)
def wall(c):rect(c,-60,-60,1200,1260,(.55,.72,.80));rect(c,-60,1190,1200,800,(.62,.50,.42))
def medal(c,x,y,s=1,rot=0):
  c.save();c.translate(x,y);c.rotate(rot);c.scale(s,s);ell(c,0,0,64,64,GOLD,INK,8);ell(c,0,0,46,46,(1,.86,.36),INK,4);text(c,"1",0,2,62,INK,deep=0);c.restore()
def ribbon(c,x0,y0,x1,y1):line(c,[(x0-20,y0),(x1,y1)],INK,24);line(c,[(x0-20,y0),(x1,y1)],PINK,13);line(c,[(x0+44,y0),(x1,y1)],INK,24);line(c,[(x0+44,y0),(x1,y1)],PINK,13)
def egg(c,x,y,s):
  c.save();c.translate(x,y);c.scale(s,s);curve(c,[(-46,120),(-30,96),(-14,70),(-14,50),(14,50),(14,70),(30,96),(46,120)],LB);ell(c,0,-40,74,98,WH);curve(c,[(-84,-14),(-84,40),(-50,62),(0,62),(50,62),(84,40),(84,-14)],LB);bez(c,[(-40,-70),(-36,-96),(-20,-114),(-6,-118)],(.82,.88,.95),9);c.restore()
def hicks(c,x,y,s,t,**k):runner(c,x,y,s,t,WH,None,k.pop("num","20"),k.pop("sp",6),k.pop("mood",2),True,**k)
def lorz(c,x,y,s,t,**k):runner(c,x,y,s,t,PINK,None,k.pop("num","31"),k.pop("sp",9),k.pop("mood",0),**k)
def trainer(c,x,y,s,t,**k):runner(c,x,y,s,t,NAVY,INK,None,k.pop("sp",0),k.pop("mood",0),True,pants=INK,**k)

def smoke(c,x,y,t,n=6):
  for i in range(n):
    p=(t*.6+i/n)%1;c.new_path();c.arc(x+40*math.sin(i*2+p*3),y-300*p,26+60*p,0,7);c.set_source_rgba(.42,.44,.50,.75*(1-p));c.fill()
def fredcar(c,x,y,s,t,**k):bust(c,x-62*s,y-222*s,1.0*s,PINK,"31",t,**k);car(c,x,y,s,t)
def puffed(c,x,y,s,t):runner(c,x,y,s,t,WH,None,"12",10,1,True)

def s0(c,t):  # HOOK: a runner with a race number, sitting in a car, waving. One shot, no cut.
  p=wt(0,"car")-.05;soft(c,lambda k:lane(k,t,480),None);u=wt(0,"car",1)-.1
  puffed(c,170-90*cl(t/5),960,.95,t);hit(t,u+.1,15,0);fredcar(c,570,1150,1.26,t)
  text(c,"HE CAME FIRST",520,250,170,WH,st=26,maxw=880);text(c,"IN A CAR",520,440,200,PINK,st=28,sc=back((t-p)/.2))
def s1(c,t):
  soft(c,country,"country");lorz(c,440,880,1.5,t*.8,sp=8);tag(c,"FRED",520,340,210,WH,INK,back((t-wt(1,"fred"))/.22))
def s2(c,t):
  q=wt(2,"cramp")-.1;g=wt(2,"car")-.15;soft(c,country,"country");lorz(c,390,880,1.5,t if t<q else q,sp=9 if t<q else 0,mood=0 if t<q else 1)
  if q<t<g:text(c,"OW",520,340,300,PINK,st=34,sc=back((t-q)/.2))
  if t>=g:hit(t,g+.25,15,0);car(c,1500-770*eo((t-g)/.3),1190,.95,0);text(c,"NOPE",520,340,280,YEL,st=34,sc=back((t-g-.1)/.2))
def s3(c,t):
  soft(c,lambda k:lane(k,t,520),None);r=wt(3,"people")-.2;fredcar(c,480,1160,1.25,t)
  if t>r:puffed(c,1180-620*cl((t-r)/2.2),960,1.05,t);hit(t,wt(3,"running"),14,0)
def s4(c,t):
  b=wt(4,"breaks")-.1;o=wt(4,"gets")-.15;soft(c,country,"country")
  if t<o:
    k=t if t<b else 0;fredcar(c,520,1160,1.25,k,mad=t>b)
    if t>b:smoke(c,860,1060,t);hit(t,b,12,0)
  else:
    c.save();c.translate(-520*cl((t-o)/2.4),0);car(c,420,1180,.95,0);smoke(c,690,1100,t);c.restore();lorz(c,560,880,1.45,t,sp=9)
def s5(c,t):
  k=wt(5,"skipped")-.12;soft(c,stadium,"stadium");lorz(c,480,880,1.55,t,sp=9)
  if t<k:
    R=random.Random(8)
    for i in range(14):y=(R.uniform(0,1300)+t*R.uniform(220,340))%1300;c.save();c.translate(R.uniform(60,1020),y);c.rotate(t*4+i);rect(c,-13,-8,26,16,(PINK,YEL,LB)[i%3],None);c.restore()
    text(c,"WINNER!",520,340,260,YEL,st=32,sc=back((t-.15)/.25))
  else:hit(t,k+.1,15,0);text(c,"SKIPPED",520,270,190,WH,st=28,sc=back((t-k)/.2));text(c,"10 MILES",520,460,210,PINK,st=30,sc=back((t-k-.1)/.2))
def s6(c,t):
  b=wt(6,"ban")-.1;soft(c,wall,"wall");spot(c,470,860,700,.6);lorz(c,430,850,2.0,.3,sp=0,mood=1)
  if t>b:hit(t,b+.12,12,0);tag(c,"BANNED",520,370,230,PINK,WH,1+.8*(1-eo((t-b)/.16)),-.06)
def s7(c,t):
  b=wt(7,"boston");f=wt(7,"foot")-.12;soft(c,lambda k:lane(k,t,420),None);lorz(c,480,880,1.6,t,sp=10)
  if t<f:tag(c,"BOSTON, 1905",520,340,150,WH,INK,back((t-b)/.22))
  else:hit(t,f+.12,14,0);text(c,"ON FOOT",520,340,270,YEL,st=34,sc=back((t-f)/.18))
run([s0,s1,s2,s3,s4,s5,s6,s7],whip=[3],nocap=[0])
