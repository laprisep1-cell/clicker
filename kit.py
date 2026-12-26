import cairocffi as C,math,random,json,sys,subprocess,numpy as np
W,H,FPS=1080,1920,60
T=json.load(open("timing.json"))
INK=(.07,.09,.14);SKY=(.47,.80,.90);SKY2=(.70,.90,.93);GR=(.24,.62,.42);GR2=(.16,.48,.35);PINK=(.93,.27,.38);PK2=(.99,.62,.64);WH=(1,.98,.94);YEL=(1,.80,.20);NAVY=(.12,.15,.29);SK=(.96,.76,.62);SICK=(.62,.78,.42)
cl=lambda x,a=0,b=1:max(a,min(b,x))
def eo(x):x=cl(x);return 1-(1-x)**3
def back(x):x=cl(x);return 1+2.7*(x-1)**3+1.7*(x-1)**2
def shade(c,k=1):
  x0,y0,x1,y1=c.fill_extents()
  if x1-x0<26 or y1-y0<26:return
  if x1-x0>800:k*=.45
  c.save();c.clip_preserve();g=C.LinearGradient(x0,y0,x0+(x1-x0)*.4,y1)
  g.add_color_stop_rgba(0,1,1,1,.30*k);g.add_color_stop_rgba(.42,1,1,1,0);g.add_color_stop_rgba(.6,.05,.03,.2,0);g.add_color_stop_rgba(1,.05,.03,.2,.30*k)
  c.set_source(g);c.paint();c.restore()
def P(c,f,s=INK,w=8,k=1):
  if f:
    c.set_source_rgb(*f);c.fill_preserve()
    if s:shade(c,k)
  if s:c.set_source_rgb(*s);c.set_line_width(w);c.stroke()
  else:c.new_path()
def shadow(c,x,y,rx,ry=None,a=.28):
  "soft contact shadow on the ground: draw it before the object"
  ry=ry or rx*.2;c.save();c.translate(x,y);c.scale(rx,ry);g=C.RadialGradient(0,0,0,0,0,1);g.add_color_stop_rgba(0,.05,.03,.15,a*1.6);g.add_color_stop_rgba(.55,.05,.03,.15,a);g.add_color_stop_rgba(1,.05,.03,.15,0);c.set_source(g);c.arc(0,0,1,0,7);c.fill();c.restore()
_kick=[0,0]
def hit(t,t0,amp=26,flash=.5):
  "call in a scene: camera shake and a flash of light when something lands at time t0"
  u=t-t0
  if 0<=u<.45:_kick[0]=max(_kick[0],amp*math.exp(-u*9));_kick[1]=max(_kick[1],flash*max(0,1-u/.13))
def rect(c,x,y,w,h,f,s=INK,lw=8,k=1):c.rectangle(x,y,w,h);P(c,f,s,lw,k)
def ell(c,x,y,rx,ry,f,s=INK,lw=8):
  c.save();c.translate(x,y);c.scale(rx,ry);c.new_path();c.arc(0,0,1,0,7);c.restore();P(c,f,s,lw)
def poly(c,p,f,s=INK,lw=8):
  c.new_path();[c.line_to(*q) for q in p];c.close_path();P(c,f,s,lw)
def curve(c,p,f=None,s=INK,lw=8):
  c.new_path();c.move_to(*p[0])
  for i in range(1,len(p),3):c.curve_to(*p[i],*p[i+1],*p[i+2])
  P(c,f,s,lw)
def text(c,s,x,y,z,col=WH,font="Anton",st=0,sc=1,rot=0,maxw=None,stc=INK,deep=None):
  if sc<=0:return
  c.save();c.translate(x,y);c.rotate(rot);c.scale(sc,sc);c.select_font_face(font);c.set_font_size(z);c.set_line_join(1)
  e=c.text_extents(s)
  if maxw and e[2]>maxw:z=z*maxw/e[2];c.set_font_size(z);e=c.text_extents(s)
  ox,oy=-e[2]/2-e[0],-e[3]/2-e[1];deep=(z*.075 if st else 0) if deep is None else deep
  def path(d=0):c.new_path();c.move_to(ox,oy+d);c.text_path(s)
  if st:
    if deep>3:
      path(deep*1.9);c.set_source_rgba(.05,.03,.15,.28);c.set_line_width(st);c.stroke_preserve();c.fill()
      d=deep
      while d>0:path(d);c.set_source_rgb(*stc);c.set_line_width(st);c.stroke_preserve();c.fill();d-=5
    path();c.set_source_rgb(*stc);c.set_line_width(st);c.stroke_preserve()
  else:path()
  c.set_source_rgb(*col);c.fill_preserve()
  if z>90 and col!=INK:
    c.clip();g=C.LinearGradient(0,-e[3]/2,0,e[3]/2);g.add_color_stop_rgba(0,1,1,1,.38);g.add_color_stop_rgba(.48,1,1,1,.10);g.add_color_stop_rgba(.5,0,0,0,0);g.add_color_stop_rgba(1,.1,0,.2,.20);c.set_source(g);c.paint()
  c.new_path();c.restore()
def tag(c,s,x,y,z,bg,fg,sc=1,rot=0):
  if sc<=0:return
  c.save();c.translate(x,y);c.rotate(rot);c.scale(sc,sc);c.select_font_face("Anton");c.set_font_size(z);e=c.text_extents(s)
  c.rectangle(-e[2]/2-22,-e[3]/2-12,e[2]+68,e[3]+56);c.set_source_rgba(.05,.03,.15,.32);c.fill()
  rect(c,-e[2]/2-34,-e[3]/2-28,e[2]+68,e[3]+56,bg,INK,9,.3);c.restore();text(c,s,x,y,z,fg,sc=sc,rot=rot)
def meat(c,x,y,r,rot=0,seed=1,sq=1):
  R=random.Random(seed);n=9;pts=[(math.cos(i*6.283/n)*r*R.uniform(.72,1.12),math.sin(i*6.283/n)*r*R.uniform(.6,.95)) for i in range(n)]
  c.save();c.translate(x,y);c.scale(1/sq**.5,sq);c.rotate(rot)
  def path(k):
    c.new_path()
    for i in range(n):
      a=pts[i];b=pts[(i+1)%n];m=((a[0]+b[0])/2*k,(a[1]+b[1])/2*k)
      if i==0:
        z=pts[-1];c.move_to((z[0]+a[0])/2*k,(z[1]+a[1])/2*k)
      p=c.get_current_point();q=(a[0]*k,a[1]*k)
      c.curve_to(p[0]+(q[0]-p[0])*.67,p[1]+(q[1]-p[1])*.67,m[0]+(q[0]-m[0])*.67,m[1]+(q[1]-m[1])*.67,*m)
    c.close_path()
  path(1);P(c,WH,INK,max(4,r*.1));path(.82);P(c,PINK,None)
  c.set_line_cap(1)
  for i in range(3):
    yy=(-.32+.3*i)*r;curve(c,[(-.42*r,yy),(-.1*r,yy-.16*r),(.1*r,yy+.16*r),(.4*r,yy-.03*r)],None,PK2,r*.075)
  c.restore()
def splat(c,x,y,r,p,seed):
  if not 0<p<1:return
  R=random.Random(seed)
  for i in range(8):
    a=-math.pi*R.random();d=r*(1+2*eo(p))*R.uniform(.7,1.2);ell(c,x+math.cos(a)*d,y+math.sin(a)*d*.7+60*p*p,9*(1-p)+1,9*(1-p)+1,PINK,None)
def cloudless(c,a=SKY,b=SKY2):
  g=C.LinearGradient(0,0,0,1300);g.add_color_stop_rgb(0,*[v*.82 for v in a]);g.add_color_stop_rgb(.35,*a);g.add_color_stop_rgb(1,*b);c.set_source(g);c.paint()
def cloud(c,x,y,s,a=1):
  for dy,col in((10*s,(.62,.80,.90)),(0,(1,1,1))):
    c.new_path()
    for dx,ddy,r in((-90,10,48),(-35,-22,64),(40,-10,56),(95,14,42)):c.new_sub_path();c.arc(x+dx*s,y+ddy*s+dy,r*s,0,7)
    c.rectangle(x-95*s,y+8*s+dy,195*s,46*s);c.set_source_rgba(*col,.9*a);c.fill()
def clouds(c,t,y=600,n=4,v=18,a=1):
  for i in range(n):cloud(c,(i*377+t*v*(1+i%3*.5))%1500-200,y+(i*131)%330,.7+.35*(i%3)/2,a)
def pine(c,x,y,s,col=(.10,.38,.30)):
  rect(c,x-8*s,y-20*s,16*s,30*s,(.45,.27,.18),INK,4*s)
  for i in range(3):poly(c,[(x-(62-14*i)*s,y-(18+44*i)*s),(x,y-(110+44*i)*s),(x+(62-14*i)*s,y-(18+44*i)*s)],col,INK,5*s)
def rays(c,x,y,t,col,n=16):
  c.set_source_rgba(*col)
  for i in range(n):
    a=t*.15+i*6.283/n;c.new_path();c.move_to(x,y);c.line_to(x+2200*math.cos(a),y+2200*math.sin(a));c.line_to(x+2200*math.cos(a+3.14/n),y+2200*math.sin(a+3.14/n));c.fill()
def farm(c,t,sun=True):
  cloudless(c)
  if sun:rays(c,860,330,t,(1,1,1,.13));ell(c,860,330,105,105,YEL)
  curve(c,[(-20,1130),(250,960),(500,1010),(700,1080),(850,1000),(1000,980),(1100,1050),(1100,1300),(1100,1950),(1100,1950),(600,1950),(200,1950),(-20,1950)],GR2)
  # house
  rect(c,95,850,330,270,WH);poly(c,[(60,860),(260,690),(460,860)],PINK);rect(c,325,690,48,90,NAVY)
  rect(c,220,960,85,160,NAVY);rect(c,130,920,60,70,YEL);rect(c,335,920,60,70,YEL)
  curve(c,[(-20,1130),(300,1090),(700,1130),(1100,1100),(1100,1400),(1100,1950),(1100,1950),(600,1950),(200,1950),(-20,1950)],GR)
  for i in range(6):rect(c,560+i*100,1010,26,130,WH,INK,6)
  rect(c,540,1040,560,22,WH,INK,6)
def crouch(c,x,y,t,look=0,shock=False):
  c.save();c.translate(x,y)
  poly(c,[(-105,330),(-55,60),(55,60),(105,330)],NAVY);poly(c,[(-48,320),(-30,100),(30,100),(48,320)],WH,INK,6)
  a=math.sin(t*5)*22
  if shock:
    for s in(-1,1):curve(c,[(s*50,95),(s*110,80),(s*135,20),(s*125,-60)],None,INK,40);curve(c,[(s*50,95),(s*110,80),(s*135,20),(s*125,-55)],None,NAVY,26);ell(c,s*125,-68,20,20,SK,INK,6)
  else:
    curve(c,[(45,100),(90,150),(120,150),(150+a,130)],None,INK,40);curve(c,[(45,100),(90,150),(120,150),(150+a,130)],None,NAVY,26)
    c.set_line_cap(1);curve(c,[(150+a,30),(150+a,60),(160+a*.6,150),(165+a*.4,215)],None,INK,16);ell(c,150+a,128,20,20,SK,INK,6)
  ell(c,0,0,68,74,SK);c.new_path();c.arc(0,-8,76,math.pi,6.283);c.close_path();P(c,PINK);ell(c,0,-88,26,20,PINK)
  for s in(-1,1):
    ell(c,s*24+look*8,8-(10 if shock else 0),15 if shock else 7,17 if shock else 8,WH if shock else INK,INK,5)
    if shock:ell(c,s*24+look*8,-10,5,6,INK,None)
  if shock:ell(c,0,42,13,18,INK,None)
  else:curve(c,[(-18,36),(-8,46),(8,46),(18,36)],None,INK,6)
  c.restore()
def kettle(c,x,y,t):
  for i in range(3):
    p=(t*.5+i/3)%1;ell(c,x-30+i*30+math.sin(p*7+i)*18,y-60-p*200,28*(1-p)+4,28*(1-p)+4,WH,None)
  for s in(-1,1):poly(c,[(x+s*60,y+90),(x+s*85,y+170),(x+s*60,y+170)],INK)
  for i in range(5):h=45+18*math.sin(t*14+i*2);poly(c,[(x-70+i*28,y+175),(x-56+i*28,y+175-h),(x-42+i*28,y+175)],YEL,PINK,5)
  c.new_path();c.arc(x,y,115,0,math.pi);c.close_path();P(c,NAVY);ell(c,x,y,122,28,SKY2)
def rain(c,t,n,gy,sp=1500,seed=3,rr=(34,66),stay=True):
  R=random.Random(seed)
  for i in range(n):
    t0=R.uniform(0,3.6);x=R.uniform(50,1030);r=R.uniform(*rr);g=gy+R.uniform(0,330);v=sp*R.uniform(.85,1.2);d=(g+150)/v;p=t-t0
    if p<0:continue
    if p<d:meat(c,x,-150+v*p,r,p*4+i,i)
    else:
      q=p-d;k=1-.45*math.exp(-q*9)*math.cos(q*28);meat(c,x,g,r,d*4+i,i,cl(k*.8,.4,1.2));splat(c,x,g,r,q/.4,i)
def face(c,x,y,s,t,hat,beard,sick=0,chew=0,flip=1):
  c.save();c.translate(x,y);c.scale(s*flip,s)
  sk=tuple(SK[i]+(SICK[i]-SK[i])*sick for i in range(3));j=abs(math.sin(t*9))*14*chew
  poly(c,[(-190,400),(-130,200),(130,200),(190,400)],NAVY if beard else PINK);rect(c,-45,130,90,90,sk)
  ell(c,-128,10,26,36,sk);ell(c,128,10,26,36,sk);ell(c,0,20+j*.4,126,150+j*.5,sk)
  if beard:curve(c,[(-122,40),(-125,240+j),(125,240+j),(122,40),(70,70),(-70,70),(-122,40)],(.45,.27,.18))
  else:curve(c,[(-80,72),(-30,42),(-10,50),(0,62),(10,50),(30,42),(80,72)],None,INK,22)
  if hat:rect(c,-95,-265,190,150,INK);rect(c,-95,-150,190,26,PINK);rect(c,-150,-126,300,26,INK)
  else:c.new_path();c.arc(0,-70,122,math.pi,6.283);c.close_path();P(c,YEL);ell(c,0,-72,185,24,YEL)
  big=sick>.4
  for q in(-1,1):
    ell(c,q*46,-20,26+8*sick,24+12*sick,WH,INK,6);ell(c,q*46+(0 if big else 9),-16,7 if big else 10,7 if big else 10,INK,None)
    curve(c,[(q*20,-62-10*sick),(q*35,-74),(q*55,-74),(q*72,-62+14*sick)],None,INK,9)
  curve(c,[(0,-5),(18,20),(22,36),(-4,36)],None,INK,7)
  if big:curve(c,[(-38,104),(-20,88),(-10,116),(0,102),(12,88),(20,116),(38,100)],None,INK,8)
  else:ell(c,4,100+j*.5,26,5+j,INK,None)
  c.restore()
def vulture(c,x,y,s,t,ph=0,spit=0):
  f=math.sin(t*7+ph);c.save();c.translate(x,y+f*-14*s);c.scale(s,s)
  for q in(-1,1):
    e=-150*f
    poly(c,[(q*30,-20),(q*150,-60+e*.5),(q*330,-20+e),(q*305,20+e),(q*285,8+e),(q*255,50+e*.85),(q*230,34+e*.8),(q*190,75+e*.6),(q*160,55+e*.5),(q*110,85+e*.3),(q*30,50)],INK,(.32,.36,.5),7)
  ell(c,0,20,62,88,INK,(.32,.36,.5),7);poly(c,[(-30,90),(-45,150),(0,130),(45,150),(30,90)],INK,(.32,.36,.5),7)
  ell(c,0,-48,48,26,WH,INK,6);ell(c,0,-78,36,38,PINK,INK,6)
  for q in(-1,1):ell(c,q*15,-88,10,10,WH,INK,4);ell(c,q*15,-86,4,4,INK,None)
  if spit:ell(c,0,-52,13,16,INK,None)
  poly(c,[(-13,-72),(13,-72),(3,-40-10*(1-spit))],YEL,INK,5);c.restore()
def bigv(c,x,y,t):
  c.save();c.translate(x,y);c.rotate(math.sin(t*2)*.03)
  curve(c,[(-420,900),(-420,420),(-250,330),(0,330),(250,330),(420,420),(420,900)],INK,(.32,.36,.5),9)
  for i in range(7):ell(c,-210+i*70,330+abs(i-3)*-12+20,62,60,WH)
  curve(c,[(-90,320),(-80,200),(-150,120),(-150,0),(-150,-190),(150,-190),(150,0),(150,120),(80,200),(90,320)],PINK)
  for i in range(3):curve(c,[(-60,235+i*28),(-20,250+i*28),(20,250+i*28),(60,235+i*28)],None,INK,6)
  b=1 if (t%2.2)>.12 else .1
  for q in(-1,1):ell(c,q*72,-35,42,42*b,WH);ell(c,q*72+8*math.sin(t*3),-32,15,15*b,INK,None);curve(c,[(q*25,-70),(q*50,-95),(q*90,-105),(q*125,-90)],None,INK,14)
  curve(c,[(-50,20),(-40,-20),(40,-20),(50,20),(55,90),(30,150),(0,185),(-18,130),(-55,90),(-50,20)],YEL);c.restore()
def cap(c,words,t):
  i=max([k for k,w in enumerate(words) if w[1]<=t],default=0);g=[];cur=[]
  for k,w in enumerate(words):
    cur.append(k)
    if len(cur)==3 or w[0][-1] in".,?" and w[0]!="Mrs." or sum(len(words[z][0]) for z in cur)>15:g.append(cur);cur=[]
  if cur:g.append(cur)
  G=next(z for z in g if i in z);c.select_font_face("Archivo Black");z=84;c.set_font_size(z)
  ws=[words[k][0].upper() for k in G];sp=34;wd=[c.text_extents(w)[4] for w in ws];tot=sum(wd)+sp*(len(ws)-1)
  if tot>850:z*=850/tot;c.set_font_size(z);sp*=850/tot;wd=[c.text_extents(w)[4] for w in ws];tot=sum(wd)+sp*(len(ws)-1)
  x=520-tot/2;pop=1+.06*(1-eo((t-words[G[0]][1])/.15));c.save();c.translate(520,1390);c.scale(pop,pop);c.translate(-520,-1390);c.set_line_join(1)
  X=x
  for on in(0,1):
    x=X
    for k,w,d in zip(G,ws,wd):
      if (k==i)==bool(on):
        u=max(0,t-words[k][1]);q=1+(.14*math.exp(-u*8)*math.cos(u*20) if on else 0);c.save();c.translate(x+d/2,1392);c.scale(q,q);c.translate(-x-d/2,-1392)
        c.new_path();c.move_to(x,1430);c.text_path(w);c.set_source_rgba(.05,.03,.15,.45);c.set_line_width(26);c.stroke_preserve();c.fill()
        c.new_path();c.move_to(x,1420);c.text_path(w);c.set_source_rgb(*INK);c.set_line_width(26);c.stroke_preserve();c.set_source_rgb(*(YEL if on else WH));c.fill();c.restore()
      x+=d+sp
  c.restore()
def wt(s,word,n=0):
  "seconds into scene s when the n-th word starting with `word` is spoken"
  return [w[1] for w in T[s]["words"] if w[0].lower().startswith(word)][n]-T[s]["start"]

TAN=(.93,.76,.50);TAN2=(.84,.63,.38);BR=(.45,.27,.18);GOLD=(1,.76,.15);RED=(.86,.20,.22);LB=(.30,.55,.85)
def limb(c,p,col,w):
  c.set_line_cap(1);c.set_line_join(1)
  def go(cc,ww,dx=0,dy=0,a=1):
    c.new_path();[c.line_to(q[0]+dx,q[1]+dy) for q in p];c.set_source_rgba(*cc,a);c.set_line_width(ww);c.stroke()
  go(INK,w+14);go(col,w)
  if w>=18:go((.05,.03,.2),w*.34,w*.26,w*.12,.16);go((1,1,1),w*(.2 if w<60 else .1),-w*(.22 if w<60 else .34),-w*.12,.42 if w<60 else .28)
def runner(c,x,y,s,t,shirt=PINK,hat=None,num=None,sp=11,mood=0,must=False,wob=0,pants=WH):
  if s>.6 and mood!=3:shadow(c,x+10*s,y+352*s,150*s,26*s)
  c.save();c.translate(x,y-abs(math.sin(t*sp))*14*s);c.scale(s,s);c.rotate(.1+wob*math.sin(t*3)*.22)
  ph=t*sp
  def leg(p):
    a=.85*math.sin(p);k=(0,170);kn=(math.sin(a)*85,170+math.cos(a)*85);b=a-(.25+1.15*max(0,math.cos(p)));ft=(kn[0]+math.sin(b)*90,kn[1]+math.cos(b)*90)
    limb(c,[k,((kn[0]),kn[1]),ft],SK,30);limb(c,[k,((k[0]+kn[0])/2,(k[1]+kn[1])/2)],pants,46);limb(c,[ft,(ft[0]+28,ft[1]+4)],BR,22)
  def arm(p):
    a=.9*math.sin(p);el=(math.sin(a)*62,40+math.cos(a)*62);h=(el[0]+math.cos(a-.3)*58,el[1]-math.sin(a+.5)*50);limb(c,[(0,40),el,h],SK,24)
  leg(ph+math.pi);arm(ph);limb(c,[(0,45),(0,160)],shirt,84);leg(ph)
  if num:text(c,num,4,105,46,INK,font="Archivo Black")
  arm(ph+math.pi)
  limb(c,[(4,-10),(4,5)],SK,34);ell(c,10,-62,58,64,SK,INK,7)
  c.new_path();c.arc(6,-72,62,math.pi*.98,6.1);c.close_path();P(c,BR,INK,7)
  if hat:c.new_path();c.arc(6,-84,62,math.pi,6.283);c.close_path();P(c,hat,INK,7);rect(c,10,-96,92,16,hat,INK,7)
  if mood==2:
    for q in(20,52):
      c.new_path()
      for i in range(26):r=1+i*.55;c.line_to(q+r*math.cos(i*.7+t*6),-58+r*math.sin(i*.7+t*6))
      c.set_source_rgb(*INK);c.set_line_width(4);c.stroke()
  elif mood==3:
    for q in(24,52):curve(c,[(q-9,-60),(q-4,-52),(q+4,-52),(q+9,-60)],None,INK,5)
  else:
    b=.12 if (t+x*.01)%2.3<.1 else 1
    for q in(24,52):
      ell(c,q,-60,13,15*b,WH,INK,4)
      if b==1:ell(c,q+4,-58 if mood==0 else -60,6 if mood==0 else 4,7 if mood==0 else 4,INK,None)
  c.save();c.translate(20,-34);c.scale(12,7);c.arc(0,0,1,0,7);c.restore();c.set_source_rgba(.95,.3,.35,.35);c.fill()
  if sp>5 and s>.6:
    for i in range(3):
      p=(t*1.7+i/3)%1;c.save();c.translate(-50-90*p,-90-40*p+90*p*p);c.scale(1,1.5);c.arc(0,0,8*(1-p)+2,0,7);c.restore();c.set_source_rgba(.75,.93,1,.95*(1-p));c.fill()
  ell(c,72,-46,14,10,SK,INK,5)
  if must:curve(c,[(30,-28),(45,-38),(60,-34),(74,-24)],None,INK,13)
  else:curve(c,[(34,-22),(42,-12 if mood==0 else -30),(52,-12 if mood==0 else -30),(60,-22)],None,INK,6)
  c.restore()
def skull(c,x,y,s,col=WH):
  c.save();c.translate(x,y);c.scale(s,s);rect(c,-26,20,52,34,col,INK,7);ell(c,0,-6,48,42,col,INK,7)
  for q in(-1,1):ell(c,q*18,-4,12,13,INK,None);c.rectangle(q*9-2,30,4,22);c.fill()
  poly(c,[(0,8),(-7,22),(7,22)],INK,None);c.restore()
def bottle(c,x,y,s,col,lab=None,rot=0):
  c.save();c.translate(x,y);c.rotate(rot);c.scale(s,s)
  curve(c,[(-28,-190),(-28,-110),(-90,-110),(-90,-40),(-90,40),(-90,120),(-90,170),(-30,170),(30,170),(90,170),(90,170),(90,120),(90,-40),(90,-110),(28,-110),(28,-190)],col,INK,9)
  rect(c,-36,-225,72,42,BR,INK,8);rect(c,-90,-30,180,130,WH,INK,7)
  if lab:text(c,lab,0,35,46,INK,maxw=160)
  else:skull(c,0,30,.95)
  curve(c,[(-66,-70),(-70,-60),(-70,-50),(-70,-40)],None,WH,9);c.restore()
def road(c,t,v=260,sky=(SKY,SKY2),air=True):
  cloudless(c,*sky)
  if air:clouds(c,t,620,4,18)
  w=900;o=(t*v*.08)%w;c.new_path();c.move_to(-w,1950)
  for i in range(-1,4):
    for dx,dy in((0,1010),(170,850),(300,930),(470,790),(690,950)):c.line_to(i*w-o+dx,dy)
  c.line_to(2000,1010);c.line_to(2000,1950);c.close_path();m=tuple((sky[1][k]*.55+(.35,.45,.65)[k]*.45) for k in range(3));c.set_source_rgb(*m);c.fill()
  for k,(col,y,sp,w) in enumerate(((GR2,1040,.25,620),(GR,1110,.5,460))):
    o=(t*v*sp)%w
    if k:
      for i in range(-1,5):
        for dx,s in((90,.95),(210,.7),(330,1.1)):pine(c,i*w-o+dx,y-50,s)
    c.new_path();c.move_to(-w,1950)
    for i in range(-1,5):c.curve_to(i*w-o+w*.25,y-120,i*w-o+w*.75,y-120,(i+1)*w-o,y)
    c.line_to(1700,1950);c.close_path();P(c,col)
  rect(c,-20,1190,1120,760,TAN)
  R=random.Random(2)
  for i in range(30):
    y=R.uniform(1235,1880);d=(y-1190)/700;x=(R.uniform(0,1400)-t*v*(1.3+d))%1400-150;r=R.uniform(10,24)*(1+d);ell(c,x,y,r,r*.36,TAN2,None);ell(c,x-r*.2,y-r*.1,r*.6,r*.16,(1,.88,.66),None)
  for i in range(16):
    x=(i*97-t*v*1.3)%1552-200
    for q in(-14,0,14):c.move_to(x,1196);c.line_to(x+q,1160-abs(q)*-.6);c.set_source_rgb(*GR2);c.set_line_width(8);c.set_line_cap(1);c.stroke()
def dust(c,x,y,t,n=7,s=1):
  for i in range(n):
    p=(t*1.4+i/n)%1;r=(16+60*p)*s;c.new_path();c.arc(x-p*230*s,y-p*70*s+math.sin(i*4)*22,r,0,7);c.set_source_rgba(.97,.86,.66,.85*(1-p));c.fill()
def car(c,x,y,s,t):
  c.save();c.translate(x,y+math.sin(t*22)*4);c.scale(s,s)
  curve(c,[(-300,0),(-320,-110),(-280,-130),(-190,-130),(-150,-130),(-150,-60),(-110,-60),(20,-60),(60,-130),(90,-130),(150,-130),(250,-110),(310,-90),(320,0),(320,0),(100,0),(-100,0),(-300,0),(-300,0)],RED,INK,11)
  rect(c,-300,-10,620,34,INK,INK,6);ell(c,318,-70,24,28,YEL,INK,8);limb(c,[(50,-120),(20,-200)],INK,8);ell(c,14,-206,34,12,INK,INK,8)
  c.restore()
  for q in(-200,215):
    c.save();c.translate(x+q*s,y+36*s);c.scale(s,s);c.rotate(t*9);ell(c,0,0,82,82,INK);ell(c,0,0,60,60,TAN,INK,6)
    for i in range(4):c.rotate(math.pi/4);c.move_to(-60,0);c.line_to(60,0);c.set_source_rgb(*INK);c.set_line_width(7);c.stroke()
    ell(c,0,0,15,15,YEL,INK,6);c.restore()
def bust(c,x,y,s,shirt,num,wave=None,hat=None):
  c.save();c.translate(x,y);c.scale(s,s);limb(c,[(0,60),(0,160)],shirt,100)
  if num:text(c,num,0,120,54,INK,font="Archivo Black")
  if wave is not None:limb(c,[(45,60),(110,10),(118+26*math.sin(wave*9),-80)],SK,26)
  ell(c,0,-40,64,70,SK,INK,8);c.new_path();c.arc(0,-52,68,math.pi,6.283);c.close_path();P(c,BR,INK,8)
  for q in(-22,24):ell(c,q,-34,7,9,INK,None)
  curve(c,[(-26,0),(-10,22),(14,22),(30,0)],WH,INK,6);c.restore()
def apple(c,x,y,r,rot=False):
  ell(c,x-r*.35,y,r*.72,r*.9,(.55,.45,.2) if rot else RED,INK,6);ell(c,x+r*.35,y,r*.72,r*.9,(.55,.45,.2) if rot else RED,INK,6);ell(c,x,y+r*.1,r*.7,r*.72,(.55,.45,.2) if rot else RED,None)
  limb(c,[(x,y-r*.7),(x+r*.2,y-r*1.3)],BR,5)
  if rot:ell(c,x-r*.3,y+r*.1,r*.2,r*.17,BR,None);ell(c,x+r*.4,y-r*.2,r*.14,r*.14,BR,None)
def dog(c,x,y,s,t):
  c.save();c.translate(x,y-abs(math.sin(t*13))*26*s);c.scale(s,s);f=math.sin(t*13)
  for q,k in((-95,f),(-70,-f),(85,-f),(110,f)):limb(c,[(q,30),(q+k*60,120)],BR,24)
  limb(c,[(-120,-10),(-190,-70+f*24)],BR,20);limb(c,[(-95,0),(100,0)],BR,100);ell(c,170,-70,68,56,BR);limb(c,[(200,-52),(250,-50)],BR,42);ell(c,268,-62,16,14,INK,None)
  poly(c,[(196,-30),(262,-26),(246,14+8*f),(200,6)],PINK,INK,6);ell(c,186,-86,10,12,WH,INK,5);poly(c,[(120,-110),(100,-30),(148,-62)],INK,INK,6);c.restore()
def tree(c,x,y,rot=True):
  limb(c,[(x,y),(x,y-330)],BR,64)
  for dx,dy,r in((-130,-400,130),(120,-410,135),(0,-510,150),(0,-370,130)):ell(c,x+dx,y+dy,r,r*.85,GR,INK,9)
  for dx,dy,r in((-130,-400,122),(120,-410,127),(0,-510,142),(0,-370,122)):ell(c,x+dx,y+dy,r,r*.85,GR,None)
  for i,(dx,dy) in enumerate(((-170,-400),(-60,-480),(70,-540),(160,-420),(20,-370),(-90,-340))):apple(c,x+dx,y+dy,30,rot)

# ---- camera, transitions, light and film texture: applied to every scene automatically ----
import cv2
cv2.setNumThreads(1)
SC=[]
_yy,_xx=np.mgrid[0:H,0:W].astype(np.float32);_r=np.sqrt(((_xx-W/2)/(W*.80))**2+((_yy-H*.45)/(H*.68))**2)
_VIG=cv2.merge([np.uint8(255*np.clip(1.0-.27*np.clip(_r-.45,0,1)**1.4*1.9,0,1))]*3);del _yy,_xx,_r
_g=np.random.default_rng(7);_GR=[]
for _ in range(5):
  _n=cv2.GaussianBlur(_g.normal(0,1,(H,W)).astype(np.float32),(0,0),.8);_n=_n/_n.std()*1.9;_GR.append((cv2.merge([np.uint8(np.clip(_n,0,30))]*3),cv2.merge([np.uint8(np.clip(-_n,0,30))]*3)))
def _scene(i,t):
  u=t-T[i]["start"];d=T[i]["end"]-T[i]["start"];s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_join(1)
  z=1.02+.045*cl(u/d)+(.10*(1-eo(u/.35)) if i else 0);dx=5*math.sin(t*1.7);dy=5*math.sin(t*1.3+1);c.translate(W/2+dx,H*.42+dy);c.scale(z,z);c.translate(-W/2,-H*.42)
  _kick[0]=_kick[1]=0;SC[i](c,u);k=tuple(_kick);s.flush();im=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)[:,:,2::-1].copy()
  if k[0]>1:im=cv2.warpAffine(im,np.float32([[1,0,k[0]*math.sin(t*95)],[0,1,k[0]*math.cos(t*81)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
  if k[1]>.02:im=cv2.addWeighted(im,1-k[1],np.full_like(im,255),k[1],0)
  return im
TR=.2
def frame(n):
  t=n/FPS;i=next((k for k in range(len(SC)) if t<T[k]["end"]),len(SC)-1);im=_scene(i,t);u=t-T[i]["start"]
  if i and u<TR:  # whip pan from the last scene, direction changes each time
    k=1-(1-u/TR)**3;v=3*(1-u/TR)**2;old=_scene(i-1,T[i]["start"]-1e-3);out=np.empty_like(im)
    if i%3:
      o=int(W*k);A,B=(old,im) if i%3==1 else (im,old)
      if i%3==1:out[:,:W-o]=old[:,o:];out[:,W-o:]=im[:,:o]
      else:out[:,o:]=old[:,:W-o];out[:,:o]=im[:,W-o:]
      b=int(150*v/3)|1;im=cv2.blur(out,(b,1))
    else:
      o=int(H*k);out[:H-o]=old[o:];out[H-o:]=im[:o];b=int(220*v/3)|1;im=cv2.blur(out,(1,b))
  sm=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA);gl=cv2.GaussianBlur(cv2.subtract(sm,np.full_like(sm,205)),(0,0),14);im=cv2.add(im,cv2.resize(gl,(W,H),interpolation=cv2.INTER_LINEAR))  # glow
  im=cv2.multiply(im,_VIG,scale=1/255)
  s=C.ImageSurface(C.FORMAT_RGB24,W,H);buf=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4);cv2.cvtColor(im,cv2.COLOR_RGB2BGRA,dst=buf);s.mark_dirty();cap(C.Context(s),T[i]["words"],t);s.flush();im=buf[:,:,2::-1]
  p,q=_GR[(n//2)%5];return cv2.subtract(cv2.add(np.ascontiguousarray(im),p),q)
def run(scenes):
  SC[:]=scenes;N=int(T[-1]["end"]*FPS);a=sys.argv[1:]
  if not a:return
  if a[0]=="stills":
    ims=[cv2.resize(frame(int(float(x)*FPS))[:,:,::-1],(405,720),interpolation=cv2.INTER_AREA) for x in a[1:]]
    while len(ims)%6:ims.append(ims[0]*0)
    cv2.imwrite("sheet.jpg",np.vstack([np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)]),[1,90]);return
  if a[0]=="count":print(N);return
  p=subprocess.Popen(f"ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 21 -maxrate 14M -bufsize 20M -preset veryfast -pix_fmt yuv420p {a[2]}".split(),stdin=subprocess.PIPE)
  for n in range(int(a[0]),int(a[1])):p.stdin.write(frame(n).tobytes())
  p.stdin.close();sys.exit(p.wait())
