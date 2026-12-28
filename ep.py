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

def s0(c,t):  # HOOK: one big face, medal on, already drinking poison. No cut for five seconds.
  p=wt(0,"rat")-.05;soft(c,stadium,"stadium");spot(c,480,900,760)
  g=wt(0,"worst")-.5
  if t>g:car_x=-420+(t-g)*640;c.save();c.translate(car_x,1010);c.scale(.62,.62);bust(c,-70,-250,1.05,PINK,"31",t);car(c,0,0,1.12,t);c.restore()
  tip=.5+.5*math.sin(t*3.2);hicks(c,400,850,2.15,t*.5,sp=5,num=None,arms=1)
  ribbon(c,400,960,455,1130);medal(c,455,1165,1.05,.06*math.sin(t*4))
  sh=(385,955);el=(560,1080);h=(640,1000-16*tip);limb(c,[sh,el,h],SK,54);limb(c,[sh,((sh[0]+el[0])/2-20,(sh[1]+el[1])/2)],WH,88)
  k=1+.10*max(0,1-abs(t-p-.12)*5);bottle(c,h[0]+38,h[1]-60,.95*k,GR,None,-.62-.16*tip,cork=False);fist(c,h[0]+6,h[1]+6,-.3,2.1)
  hit(t,g+.5,9,0);text(c,"HE WON GOLD",520,250,170,WH,st=26)
  text(c,"ON RAT POISON",520,430,170,PINK,st=26,sc=back((t-p)/.2),maxw=880)
def s1(c,t):
  d=wt(1,"who");soft(c,country,"country");n=wt(1,"ninety")
  hicks(c,430,880,1.45,t*.6,sp=5,mood=1)
  if t<n:tag(c,"1904",520,330,190,WH,INK,back(t/.25))
  else:text(c,"90\u00b0F",520,350,300,PINK,st=34,sc=back((t-n)/.25))
  # a bird gives up in the heat
  u=t-d+.55;y=520+1500*u*u if u>0 else 520;y=min(y,1290);x=840
  if u>-1.2:
    c.save();c.translate(x,y);c.rotate(0 if u<0 else 3.14)
    f=26*math.sin(t*16) if u<0 else 8
    curve(c,[(-14,0),(-50,-10-f),(-70,-30-f),(-92,-8-f),(-60,8),(-30,16),(0,14)],(.35,.42,.55),INK,6);ell(c,0,4,40,28,(.45,.52,.66),INK,6);ell(c,34,-14,21,19,(.45,.52,.66),INK,6);poly(c,[(52,-18),(76,-10),(52,-4)],YEL,INK,5)
    if u<0:ell(c,40,-18,4,4,INK,None)
    else:line(c,[(34,-24),(46,-12)],INK,5);line(c,[(46,-24),(34,-12)],INK,5)
    c.restore()
def s2(c,t):
  k=wt(2,"bullshit");g=wt(2,"car")-.12;soft(c,stadium,"stadium")
  x=-200+660*eo(t/1.2);lorz(c,x-60,880,1.35,t if t<k else k,sp=9 if t<k else 0,mood=0 if t<k else 1)
  if t<k:
    R=random.Random(8)
    for i in range(16):y=(R.uniform(0,1300)+t*R.uniform(220,340))%1300;c.save();c.translate(R.uniform(60,1020),y);c.rotate(t*4+i);rect(c,-13,-8,26,16,(PINK,YEL,LB)[i%3],None);c.restore()
    text(c,"WINNER!",520,340,260,YEL,st=32,sc=back((t-wt(2,"fred"))/.25))
  hit(t,g+.12,16,0)
  if t>g:car(c,1500-730*eo((t-g)/.35),1195,.92,t*.2);text(c,"TOOK A CAR",520,340,200,PINK,st=30,sc=back((t-g)/.2))
def s3(c,t):
  soft(c,lambda k:lane(k,t,520),None);x=520;y=1180+4*math.sin(t*20);bust(c,x-78,y-280,1.2,PINK,"31",t);car(c,x,y,1.25,t);tag(c,"MILE 9",520,380,170,YEL,INK,back((t-wt(3,"mile"))/.22))
def s4(c,t):
  soft(c,country,"country");p=wt(4,"trainers")-.1;hicks(c,400,880,1.4,t*.55,sp=5,wob=1.2)
  if t<p:tag(c,"THOMAS HICKS",520,360,150,WH,INK,back((t-wt(4,"thomas"))/.22))
  else:
    trainer(c,1300-460*eo((t-p)/.35),880,1.4,0);q=wt(4,"plan");text(c,"!",850,520,240,YEL,st=30,sc=back((t-q)/.2))
def s5(c,t):
  soft(c,wall,"wall");a=wt(5,"rat");b=wt(5,"brandy");e=wt(5,"egg");f=wt(5,"what");spot(c,520,800,620,.6)
  wood(c,-60,1090,1200,150,(.60,.42,.27),2,4)
  if t<f-.05:
    if t<b-.08:x="RAT POISON";hit(t,wt(5,"rat",1),16,0);bottle(c,520,910,1.5*back((t-a+.12)/.2),GR,None,.03*math.sin(t*5))
    elif t<e-.08:x="+ BRANDY";bottle(c,520,910,1.5,(.75,.42,.18),"XXX",.03*math.sin(t*5))
    else:
      x="+ EGG WHITES";egg(c,520,930,1.45)
    if t>a-.1:text(c,x,520,350,180,PINK if "RAT" in x else WH,st=28,maxw=880)
  else:
    ell(c,520,1075,400,72,(.86,.90,.95));bottle(c,330,900,1.05,GR);bottle(c,710,900,1.05,(.75,.42,.18),"XXX");egg(c,520,960,.85)
    text(c,"BREAKFAST",520,350,220,YEL,st=30,sc=back((t-f)/.2),maxw=880)
def s6(c,t):
  h=wt(6,"they")-.05
  if t<h:
    def swirl(k):
      rect(k,-60,-60,1200,2040,(.55,.50,.75))
      for i in range(9,0,-1):ell(k,480+40*math.sin(t+i),800,i*135-(t*60)%135,i*135-(t*60)%135,((.62,.55,.80),(.75,.66,.86))[(i+int(t*60/135))%2],None)
    soft(c,swirl,None,blur=10);hicks(c,430,900,1.7,t*.5,sp=5,wob=.8)
    for i in range(3):a=t*2.4+i*2.09;x,y=450+210*math.cos(a),640+60*math.sin(a);c.save();c.translate(x,y);c.scale(.9,.9);ell(c,0,0,38,28,YEL,INK,6);ell(c,30,-24,22,21,YEL,INK,6);poly(c,[(48,-28),(72,-20),(48,-13)],(1,.55,.2),INK,5);ell(c,34,-28,4,4,INK,None);c.restore()
  else:
    soft(c,stadium,"stadium");u=t-h;x=230+240*cl(u/1.7)
    for d in(-175,185):trainer(c,x+d,950,1.05,t+d,sp=8,mood=1)
    c.save();c.translate(x,850);c.rotate(-.12+.08*math.sin(t*5));hicks(c,0,40,1.1,.25,sp=0);c.restore();line(c,[(905,860),(905,1290)],INK,16);line(c,[(905,860),(905,1290)],WH,8);tag(c,"FINISH",890,820,72,WH,INK)
def s7(c,t):
  g=wt(7,"guy")-.3;b=wt(7,"boston");f=wt(7,"foot")-.12
  if t<g:
    soft(c,stadium,"stadium");spot(c,480,900,700);hicks(c,440,850,2.0,.3,sp=0,num=None);ribbon(c,440,950,490,1110);medal(c,490,1145,1.1,.1*math.sin(t*5));text(c,"GOLD!",520,320,300,YEL,st=34,sc=back((t-wt(7,"gold"))/.2))
  else:
    soft(c,lambda k:lane(k,t,420),None);lorz(c,480,870,1.5,t,sp=10)
    if t<f:tag(c,"BOSTON, 1905",520,340,150,WH,INK,back((t-b)/.22))
    else:hit(t,f+.12,14,0);text(c,"ON FOOT",520,340,270,YEL,st=34,sc=back((t-f)/.18))
run([s0,s1,s2,s3,s4,s5,s6,s7],whip=[3],nocap=[0])
