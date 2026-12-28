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
_bg=[0]
def P(c,f,s=INK,w=8,k=1):
  if f:
    c.set_source_rgb(*f);c.fill_preserve()
    if s:shade(c,k*(.4 if _bg[0] else 1))
  if s and _bg[0]:s=tuple(v*.74 for v in f) if f else (.45,.48,.58);w*=.55
  if s:c.set_source_rgb(*s);c.set_line_width(w);c.stroke()
  else:c.new_path()
def shadow(c,x,y,rx,ry=None,a=.28):
  "soft contact shadow on the ground: draw it before the object"
  ry=ry or rx*.2;c.save();c.translate(x,y);c.scale(rx,ry);g=C.RadialGradient(0,0,0,0,0,1);g.add_color_stop_rgba(0,.05,.03,.15,a*1.6);g.add_color_stop_rgba(.55,.05,.03,.15,a);g.add_color_stop_rgba(1,.05,.03,.15,0);c.set_source(g);c.arc(0,0,1,0,7);c.fill();c.restore()
_kick=[0,0]
def hit(t,t0,amp=11,flash=.12):
  "call in a scene: camera shake and a flash of light when something lands at time t0"
  u=t-t0
  if 0<=u<.45:_kick[0]=max(_kick[0],amp*math.exp(-u*9));_kick[1]=max(_kick[1],flash*max(0,1-u/.13))
def rect(c,x,y,w,h,f,s=INK,lw=8,k=1):c.rectangle(x,y,w,h);P(c,f,s,lw,k)
def ell(c,x,y,rx,ry,f,s=INK,lw=8):
  c.save();c.translate(x,y);c.scale(rx,ry);c.new_path();c.arc(0,0,1,0,7);c.restore();P(c,f,s,lw)
def poly(c,p,f,s=INK,lw=8):
  c.new_path();[c.line_to(*q) for q in p];c.close_path();P(c,f,s,lw)
def curve(c,p,f=None,s=INK,lw=8):
  p=list(p);p+=[p[-1]]*(-(len(p)-1)%3)
  c.new_path();c.move_to(*p[0])
  for i in range(1,len(p),3):c.curve_to(*p[i],*p[i+1],*p[i+2])
  P(c,f,s,lw)
def text(c,s,x,y,z,col=WH,font="Anton",st=0,sc=1,rot=0,maxw=None,stc=INK,deep=None):
  if sc<=0:return
  c.save();c.translate(x,y);c.rotate(rot);c.scale(sc,sc);c.select_font_face(font);c.set_font_size(z);c.set_line_join(1)
  e=c.text_extents(s)
  if maxw and e[2]>maxw:z=z*maxw/e[2];c.set_font_size(z);e=c.text_extents(s)
  ox,oy=-e[2]/2-e[0],-e[3]/2-e[1];deep=(z*.04 if st else 0) if deep is None else deep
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
def cap(c,words,t,after=0):
  if t<after or t<words[0][1]-.05:return
  j=max([k for k,w in enumerate(words) if w[1]<=t+.05],default=0)
  if t>words[j][2]+.16 and (j+1<len(words)):return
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
        u=max(0,t-words[k][1]);q=1+(.07*min(1,6/len(w))*math.exp(-u*9)*math.cos(u*16) if on else 0);c.save();c.translate(x+d/2,1392);c.scale(q,q);c.translate(-x-d/2,-1392)
        c.new_path();c.move_to(x,1430);c.text_path(w);c.set_source_rgba(.05,.03,.15,.45);c.set_line_width(26);c.stroke_preserve();c.fill()
        c.new_path();c.move_to(x,1420);c.text_path(w);c.set_source_rgb(*INK);c.set_line_width(26);c.stroke_preserve();c.set_source_rgb(*((1,.30,.25) if on and words[k][3:]==['mad'] else YEL if on else WH));c.fill();c.restore()
      x+=d+sp
  c.restore()
def wt(s,word,n=0):
  "seconds into scene s when the n-th `word` is spoken (exact word first, then words that start with it)"
  W=[(w[0].lower().strip(".,?!'\""),w[1]) for w in T[s]["words"]];x=[b for a,b in W if a==word] or [b for a,b in W if a.startswith(word)]
  return x[n]-T[s]["start"]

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

# ---- detail layer: richer characters, props and textures ----
dk=lambda col,k=.8:tuple(v*k for v in col)
def line(c,p,col=INK,w=4,a=1):
  if _bg[0]:a*=.45
  c.new_path();[c.line_to(*q) for q in p];c.set_source_rgba(*col,a);c.set_line_width(w);c.set_line_cap(1);c.stroke()
def bez(c,p,col=INK,w=4,a=1):
  p=list(p);p+=[p[-1]]*(-(len(p)-1)%3)
  if _bg[0]:a*=.45
  c.new_path();c.move_to(*p[0])
  for i in range(1,len(p),3):c.curve_to(*p[i],*p[i+1],*p[i+2])
  c.set_source_rgba(*col,a);c.set_line_width(w);c.set_line_cap(1);c.stroke()
def wood(c,x,y,w,h,col=(.62,.42,.24),n=4,seed=1,vert=False):
  "planks with grain, knots and nails"
  R=random.Random(seed);rect(c,x,y,w,h,col);c.save();c.rectangle(x,y,w,h);c.clip()
  for i in range(n):
    if vert:a=x+w*i/n;line(c,[(a,y),(a,y+h)],INK,5)
    else:a=y+h*i/n;line(c,[(x,a),(x+w,a)],INK,5)
    b=(w if vert else h)/n
    for j in range(4):
      o=a+b*(.2+.2*j)+R.uniform(-3,3);k=R.uniform(-7,7)
      if vert:bez(c,[(o,y),(o+k,y+h*.3),(o-k,y+h*.7),(o,y+h)],dk(col,.6),3,.6)
      else:bez(c,[(x,o),(x+w*.3,o+k),(x+w*.7,o-k),(x+w,o)],dk(col,.6),3,.6)
    p=(a+b/2,y+h*R.uniform(.2,.8)) if vert else (x+w*R.uniform(.2,.8),a+b/2);ell(c,*p,9,6,dk(col,.55),None);ell(c,*p,4,3,dk(col,.35),None)
    for e in(.03,.97):q=(a+b/2,y+h*e) if vert else (x+w*e,a+b/2);ell(c,*q,5,5,(.3,.3,.34),None)
  c.restore();rect(c,x,y,w,h,None)
def bricks(c,x,y,w,h,col=(.72,.33,.26),bw=74,bh=34,seed=1):
  R=random.Random(seed);rect(c,x,y,w,h,dk(col,.62));c.save();c.rectangle(x,y,w,h);c.clip()
  for r in range(int(h/bh)+1):
    for i in range(-1,int(w/bw)+2):
      k=R.uniform(.86,1.12);bx=x+i*bw+(r%2)*bw/2;c.rectangle(bx+3,y+r*bh+3,bw-6,bh-6);c.set_source_rgb(*[min(1,v*k) for v in col]);c.fill();line(c,[(bx+6,y+r*bh+6),(bx+bw-8,y+r*bh+6)],(1,1,1),3,.18)
  c.restore();rect(c,x,y,w,h,None)
def grass(c,x0,x1,y,t=0,n=40,h=34,col=GR2,seed=1):
  R=random.Random(seed)
  for i in range(n):
    x=R.uniform(x0,x1);k=h*R.uniform(.6,1.3);sw=5*math.sin(t*2+x*.02)
    for q in(-9,0,9):bez(c,[(x,y),(x+q*.3,y-k*.5),(x+q+sw*.5,y-k*.8),(x+q+sw,y-k)],col,6)
    if i%6==0:ell(c,x+sw,y-k-4,8,8,(YEL,PINK,WH)[i//6%3],INK,3);ell(c,x+sw,y-k-4,3,3,INK,None)
def cobbles(c,y0,y1,t=0,v=0,col=(.62,.60,.62),seed=3):
  R=random.Random(seed);rect(c,-20,y0,1120,y1-y0,dk(col,.55));y=y0+8;r=0
  while y<y1:
    h=26+(y-y0)*.07;w=h*2.3;o=(t*v*(1+(y-y0)/500))%w
    for i in range(-1,int(1120/w)+3):k=.86+.26*((i*7+r*13)%5)/5;ell(c,i*w-o+(r%2)*w/2,y+h/2,w*.45,h*.42,tuple(min(1,q*k) for q in col),INK,4)
    y+=h;r+=1
def window(c,x,y,w,h,lit=True):
  rect(c,x-9,y-9,w+18,h+18,WH);rect(c,x,y,w,h,(1,.86,.45) if lit else (.35,.5,.68),INK,6);line(c,[(x+w/2,y),(x+w/2,y+h)],INK,6);line(c,[(x,y+h/2),(x+w,y+h/2)],INK,6);line(c,[(x+w*.1,y+h*.35),(x+w*.35,y+h*.08)],(1,1,1),7,.55);rect(c,x-16,y+h+8,w+32,14,WH,INK,5)
def birds(c,t,y=420,n=5):
  for i in range(n):
    x=(i*83+t*70)%1300-120;b=y+(i%3)*34+8*math.sin(t*2+i);f=13*math.sin(t*9+i);bez(c,[(x-24,b-f),(x-14,b-12-f*.4),(x-6,b-4),(x,b),(x+6,b-4),(x+14,b-12-f*.4),(x+24,b-f)],INK,6)
def pole(c,x,y,h):
  rect(c,x-8,y-h,16,h,(.45,.30,.20),INK,5);line(c,[(x-3,y-h+20),(x-3,y-12)],(1,.9,.7),3,.35)
  for k in(0,34):
    rect(c,x-52,y-h+22+k,104,11,(.45,.30,.20),INK,4)
    for q in(-44,-22,22,44):ell(c,x+q,y-h+16+k,6,8,(.75,.92,.95),INK,3)
_road=road
def road(c,t,v=260,sky=(SKY,SKY2),air=True,poles=True):
  _road(c,t,v,sky,air)
  if air:birds(c,t)
  if poles:
    w=620;o=(t*v*.75)%w
    for k in(0,34):
      for q in(-44,22):
        for i in range(-1,3):x=i*w-o+300;bez(c,[(x+q,800+k),(x+q+w*.3,862+k),(x+q+w*.7,862+k),(x+q+w,800+k)],INK,3,.75)
    for i in range(-1,3):pole(c,i*w-o+300,1192,410)
  o=t*v*1.3;grass(c,-(o%1200),1200-(o%1200),1200,t,34,30);grass(c,1200-(o%1200),2400-(o%1200),1200,t,34,30)
  for y,a in((1268,.5),(1300,.35),(1520,.4),(1575,.28)):
    bez(c,[(-20,y),(300,y-8),(700,y+10),(1100,y)],dk(TAN2,.85),12,a);bez(c,[(-20,y+9),(300,y+1),(700,y+19),(1100,y+9)],(1,.92,.74),4,a)
def fist(c,x,y,a=0,s=1,col=SK):
  c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);ell(c,0,0,20,18,col,INK,6)
  for q in(-7,0,7):line(c,[(8,q),(17,q)],INK,3)
  ell(c,-2,-13,10,6,col,INK,4);c.restore()
def shoe(c,x,y,a=0,s=1,col=BR):
  c.save();c.translate(x,y);c.rotate(a);c.scale(s,s)
  curve(c,[(-20,-20),(-24,0),(-24,10),(-20,16),(0,18),(30,18),(50,16),(52,2),(36,-6),(20,-8),(12,-12),(10,-18),(8,-22),(0,-24),(-12,-24),(-20,-20)],col,INK,6);rect(c,-24,13,78,9,(.92,.88,.80),INK,4)
  for i in range(3):line(c,[(8+i*8,-12+i*4),(16+i*8,-4+i*3)],WH,4)
  c.restore()
def runner(c,x,y,s,t,shirt=PINK,hat=None,num=None,sp=11,mood=0,must=False,wob=0,pants=WH,hair=BR,skin=SK,arms=2):
  if s>.6 and mood!=3:shadow(c,x+10*s,y+352*s,150*s,26*s)
  c.save();c.translate(x,y-abs(math.sin(t*sp))*14*s);c.scale(s,s);c.rotate(.1+wob*math.sin(t*3)*.22);ph=t*sp;fl=math.sin(t*sp)
  def leg(p,far):
    a=.85*math.sin(p);k=(0,170);kn=(math.sin(a)*85,170+math.cos(a)*85);b=a-(.25+1.15*max(0,math.cos(p)));ft=(kn[0]+math.sin(b)*90,kn[1]+math.cos(b)*90);sk=dk(skin,.84) if far else skin;pt=dk(pants,.84) if far else pants
    limb(c,[k,kn,ft],sk,31);bez(c,[(kn[0]-9,kn[1]-2),(kn[0]-3,kn[1]+8),(kn[0]+5,kn[1]+8),(kn[0]+10,kn[1]-1)],INK,4,.7)
    m=(kn[0]+(ft[0]-kn[0])*.62,kn[1]+(ft[1]-kn[1])*.62);limb(c,[m,(ft[0]-math.sin(b)*8,ft[1]-math.cos(b)*8)],WH,30);nx,ny=math.cos(b)*14,-math.sin(b)*14
    for q in(.70,.78):z=(kn[0]+(ft[0]-kn[0])*q,kn[1]+(ft[1]-kn[1])*q);line(c,[(z[0]-nx,z[1]-ny),(z[0]+nx,z[1]+ny)],shirt,5)
    h=((k[0]+kn[0])/2,(k[1]+kn[1])/2);limb(c,[k,h],pt,48);nx,ny=math.cos(a)*22,-math.sin(a)*22;line(c,[(h[0]-nx+math.sin(a)*12,h[1]-ny+math.cos(a)*12),(h[0]+nx+math.sin(a)*12,h[1]+ny+math.cos(a)*12)],shirt,6)
    shoe(c,ft[0]+4,ft[1]-2,-b*.75,.86,dk(BR,.8) if far else BR)
  def arm(p,far):
    a=.9*math.sin(p);el=(math.sin(a)*62,40+math.cos(a)*62);h=(el[0]+math.cos(a-.3)*58,el[1]-math.sin(a+.5)*50);sk=dk(skin,.84) if far else skin;limb(c,[(0,40),el,h],sk,25);limb(c,[(0,38),(math.sin(a)*24,38+math.cos(a)*24)],dk(shirt,.84) if far else shirt,42);fist(c,h[0]+4,h[1]-2,-a*.4,.95,sk)
  leg(ph+math.pi,1);arm(ph,1);limb(c,[(0,45),(0,160)],shirt,86)
  c.save();c.new_path();c.set_line_width(86);c.rectangle(-42,0,84,205);c.clip()
  line(c,[(-31,20),(-31,196)],WH,7,.9);bez(c,[(-24,150),(-8,160),(10,158),(30,146)],INK,4,.35);bez(c,[(-20,172),(0,182),(16,180),(36,168)],INK,4,.35);bez(c,[(4,30),(14,44),(26,42),(34,28)],INK,5,.8);c.restore()
  leg(ph,0)
  if num:
    c.save();c.translate(6,103);c.rotate(.04*fl);rect(c,-33,-25,66,50,(1,1,.97),INK,5);text(c,num,0,0,36,INK,font="Archivo Black",maxw=54)
    for q in(-27,27):
      for r in(-19,19):ell(c,q,r,3.4,3.4,(.55,.58,.65),INK,1.5)
    c.restore()
  if arms==2:arm(ph+math.pi,0)
  limb(c,[(4,-10),(4,5)],skin,34)
  if hat is None:curve(c,[(-46,-70),(-72,-50+6*fl),(-66,-24+8*fl),(-44,-22),(-30,-30),(-34,-60),(-46,-70)],hair,INK,6)
  ell(c,10,-62,58,64,skin,INK,7);c.new_path();c.arc(6,-72,62,math.pi*.98,6.1);c.close_path();P(c,hair,INK,7)
  for i in range(5):bez(c,[(-46+i*22,-84),(-40+i*20,-108+i*2),(-24+i*17,-122+abs(i-2)*5),(-10+i*13,-126+abs(i-2)*7)],dk(hair,.55),4,.8)
  bez(c,[(-38,-96),(-24,-118),(-6,-124),(12,-124)],(1,.9,.75),5,.4)
  if hat:
    c.new_path();c.arc(6,-84,62,math.pi,6.283);c.close_path();P(c,hat,INK,7);rect(c,10,-96,92,16,hat,INK,7)
    for q in(-24,6,34):bez(c,[(6,-144),(6+q*.7,-134),(6+q,-116),(6+q*1.15,-90)],dk(hat,.5),4,.8)
    ell(c,6,-146,8,6,hat,INK,4);line(c,[(-50,-92),(58,-92)],WH,6,.9)
  ell(c,-16,-54,13,17,skin,INK,6);bez(c,[(-20,-60),(-12,-64),(-8,-54),(-16,-48)],INK,4,.7);rect(c,-14,-78,9,20,hair,None)
  if mood==2:
    for q in(20,52):
      ell(c,q,-58,17,18,WH,INK,4);c.new_path()
      for i in range(26):r=1+i*.55;c.line_to(q+r*math.cos(i*.7+t*6),-58+r*math.sin(i*.7+t*6))
      c.set_source_rgb(*INK);c.set_line_width(4);c.stroke()
  elif mood==3:
    for q in(24,52):curve(c,[(q-9,-60),(q-4,-52),(q+4,-52),(q+9,-60)],None,INK,5)
  else:
    b=.12 if (t+x*.01)%2.3<.1 else 1
    for q in(24,52):
      ell(c,q,-60,13,15*b,WH,INK,4)
      if b==1:r=6 if mood==0 else 4;ell(c,q+4,-59,r,r+1,INK,None);ell(c,q+6,-62,2.2,2.2,WH,None)
  for q,k in((14,-1),(44,1)):bez(c,[(q,-84-(8 if mood==1 else 0)-3*k*(mood!=1)),(q+6,-91-(10 if mood==1 else 0)),(q+14,-91-(10 if mood==1 else 0)),(q+20,-84-(8 if mood==1 else 0)+3*k*(mood!=1))],hair,8)
  c.save();c.translate(20,-34);c.scale(13,8);c.arc(0,0,1,0,7);c.restore();c.set_source_rgba(.95,.3,.35,.38);c.fill()
  ell(c,72,-46,15,11,skin,INK,5);ell(c,74,-50,5,3,WH,None);line(c,[(70,-38),(74,-37)],INK,3)
  if must:
    curve(c,[(34,-28),(42,-42),(60,-40),(66,-33),(72,-40),(84,-38),(88,-24),(78,-28),(70,-26),(64,-24),(54,-22),(42,-20),(34,-28)],hair,INK,4)
    for q in(44,54,76):line(c,[(q,-35),(q-3,-27)],dk(hair,.55),2.5)
  elif mood==0:curve(c,[(34,-24),(42,-8),(56,-6),(64,-22),(54,-20),(44,-20),(34,-24)],(.55,.10,.16),INK,4);line(c,[(40,-20),(58,-19)],WH,4)
  else:bez(c,[(28,-17),(33,-26),(43,-26),(49,-18)],INK,6)
  if sp>5 and s>.6:
    for i in range(4):
      p=(t*1.7+i/4)%1;c.save();c.translate(-50-90*p,-90-(20+14*i)*p+90*p*p);c.scale(1,1.5);c.arc(0,0,8*(1-p)+2,0,7);c.restore();c.set_source_rgba(.75,.93,1,.95*(1-p));c.fill()
  c.restore()
_bust=bust
def bust(c,x,y,s,shirt,num,wave=None,hat=None,mad=False):
  _bust(c,x,y,s,shirt,None,wave,hat);c.save();c.translate(x,y);c.scale(s,s)
  if num:rect(c,-36,92,72,54,(1,1,.97),INK,5);text(c,num,0,119,42,INK,font="Archivo Black",maxw=60)
  if wave is not None:
    hx=118+26*math.sin(wave*9)
    for i in range(4):a=-2.1+i*.36;line(c,[(hx,-86),(hx+math.cos(a)*34,-86+math.sin(a)*34)],INK,19);line(c,[(hx,-86),(hx+math.cos(a)*34,-86+math.sin(a)*34)],SK,10)
    ell(c,hx,-84,19,18,SK,INK,6);ell(c,hx,-84,14,13,SK,None)
  for q in(-1,1):ell(c,q*63,-36,11,16,SK,INK,6)
  for q in(-22,24):bez(c,[(q-12,-54),(q-5,-61),(q+5,-61),(q+12,-54)],BR,7);ell(c,q+2,-37,2.6,3,WH,None)
  for i in range(5):bez(c,[(-50+i*24,-60),(-44+i*21,-88),(-26+i*13,-104),(-8+i*4,-112)],dk(BR,.55),4,.8)
  if mad:
    ell(c,2,8,38,20,SK,None);bez(c,[(-18,18),(-8,4),(12,4),(22,18)],INK,8);ell(c,-22,-56,16,8,SK,None);ell(c,24,-56,16,8,SK,None);line(c,[(-38,-62),(-10,-48)],BR,9);line(c,[(40,-62),(12,-48)],BR,9);ell(c,2,-16,9,8,SK,INK,4)
  else:ell(c,2,-16,9,8,SK,INK,4);line(c,[(-22,4),(26,4)],INK,3)
  c.restore()
def car(c,x,y,s,t):
  c.save();c.translate(x,y);c.scale(s,s);shadow(c,0,122,380,34,.34);c.restore()
  c.save();c.translate(x,y+math.sin(t*22)*4);c.scale(s,s)
  for i in range(4):p=(t*2.2+i/4)%1;c.new_path();c.arc(-350-150*p,14-60*p,12+34*p,0,7);c.set_source_rgba(.85,.85,.88,.7*(1-p));c.fill()
  rect(c,-352,4,70,14,(.55,.57,.62),INK,6)
  curve(c,[(-178,-60),(-190,-150),(-168,-196),(-140,-196),(-116,-190),(-112,-120),(-108,-50)],(.42,.24,.16),INK,8)
  for r in range(3):
    for q in range(2):ell(c,-158+q*24,-170+r*34,4,4,INK,None)
  curve(c,[(-300,0),(-320,-110),(-280,-130),(-190,-130),(-150,-130),(-150,-60),(-110,-60),(20,-60),(60,-130),(90,-130),(150,-130),(250,-110),(310,-90),(320,0),(320,0),(100,0),(-100,0),(-300,0),(-300,0)],RED,INK,11)
  bez(c,[(-280,-108),(-240,-120),(-200,-118),(-172,-112)],WH,9,.6);bez(c,[(90,-114),(150,-114),(230,-98),(288,-80)],WH,8,.55);bez(c,[(-292,-30),(-100,-22),(120,-22),(304,-34)],YEL,8);bez(c,[(-292,-20),(-100,-12),(120,-12),(304,-24)],INK,3)
  bez(c,[(-96,-52),(-92,-20),(-92,-10),(-90,-6)],INK,5);bez(c,[(26,-52),(30,-20),(30,-10),(30,-6)],INK,5);rect(c,-4,-44,24,8,(.8,.82,.86),INK,4)
  for i in range(5):bez(c,[(150+i*22,-112+i*5),(146+i*22,-90),(146+i*22,-66),(150+i*22,-46)],INK,5,.85)
  for q in range(9):ell(c,-280+q*70,-4,4,4,(.95,.85,.5),None)
  rect(c,-300,-10,620,34,INK,INK,6);line(c,[(-290,2),(310,2)],(.6,.6,.7),4,.5)
  rect(c,286,-70,20,62,(.8,.82,.86),INK,5)
  for q in range(4):line(c,[(288,-60+q*14),(304,-60+q*14)],INK,3)
  ell(c,324,-74,28,32,(.8,.82,.86),INK,8);ell(c,332,-74,16,24,(1,.95,.6),INK,4);ell(c,328,-84,5,7,WH,None);g=C.LinearGradient(340,0,560,0);g.add_color_stop_rgba(0,1,.95,.6,.5);g.add_color_stop_rgba(1,1,.95,.6,0);c.new_path();c.move_to(338,-90);c.line_to(580,-150);c.line_to(580,20);c.line_to(338,-58);c.close_path();c.set_source(g);c.fill()
  limb(c,[(50,-120),(20,-200)],(.75,.77,.8),8);c.save();c.translate(14,-206);c.rotate(-.25);ell(c,0,0,42,13,None,INK,12);line(c,[(-36,0),(36,0)],(.75,.77,.8),6);c.restore()
  curve(c,[(-300,-6),(-300,-86),(-250,-104),(-200,-104),(-140,-104),(-106,-70),(-104,-2)],None,INK,20);curve(c,[(-300,-6),(-300,-86),(-250,-104),(-200,-104),(-140,-104),(-106,-70),(-104,-2)],None,dk(RED,.72),10)
  curve(c,[(116,-2),(118,-80),(160,-104),(215,-104),(270,-104),(306,-70),(308,-2)],None,INK,20);curve(c,[(116,-2),(118,-80),(160,-104),(215,-104),(270,-104),(306,-70),(308,-2)],None,dk(RED,.72),10)
  c.restore()
  for q in(-200,215):
    c.save();c.translate(x+q*s,y+36*s);c.scale(s,s);ell(c,0,0,84,84,(.16,.16,.2));c.save();c.rotate(t*9)
    for i in range(20):c.rotate(math.pi/10);line(c,[(74,0),(82,0)],(.45,.45,.5),5)
    ell(c,0,0,62,62,TAN,INK,6)
    for i in range(6):c.rotate(math.pi/6);line(c,[(-58,0),(58,0)],INK,10);line(c,[(-56,0),(56,0)],(.62,.42,.24),5)
    c.restore();ell(c,0,0,18,18,YEL,INK,6);ell(c,-4,-5,5,4,WH,None);bez(c,[(-58,-40),(-44,-62),(-20,-72),(0,-73)],WH,5,.35);c.restore()
def bottle(c,x,y,s,col,lab=None,rot=0,cork=True):
  c.save();c.translate(x,y);c.rotate(rot);c.scale(s,s)
  B=[(-28,-190),(-28,-110),(-90,-110),(-90,-40),(-90,40),(-90,120),(-90,170),(-30,170),(30,170),(90,170),(90,170),(90,120),(90,-40),(90,-110),(28,-110),(28,-190)]
  curve(c,B,tuple(min(1,v*1.25+.08) for v in col),INK,9);c.save();c.new_path();c.move_to(*B[0])
  for i in range(1,16,3):c.curve_to(*B[i],*B[i+1],*B[i+2])
  c.close_path();c.clip();c.new_path();c.move_to(-100,-78);c.curve_to(-40,-92,40,-64,100,-78);c.line_to(100,180);c.line_to(-100,180);c.close_path();c.set_source_rgb(*col);c.fill();bez(c,[(-100,-78),(-40,-92),(40,-64),(100,-78)],WH,6,.7)
  for i,(q,r) in enumerate(((-60,-50),(-20,-46),(48,-52),(66,130),(-50,140),(10,150),(30,-44))):c.new_path();c.arc(q,r,5+i%3*2,0,7);c.set_source_rgba(1,1,1,.5);c.set_line_width(3);c.stroke()
  g=C.LinearGradient(-90,0,90,0);g.add_color_stop_rgba(0,1,1,1,.35);g.add_color_stop_rgba(.3,1,1,1,0);g.add_color_stop_rgba(.75,0,0,.1,0);g.add_color_stop_rgba(1,0,0,.1,.38);c.set_source(g);c.paint();c.restore()
  rect(c,-34,-150,68,14,dk(col,.7),INK,6);
  if cork:
    rect(c,-32,-228,64,50,(.76,.55,.36),INK,8)
    for q,r in((-16,-212),(6,-200),(18,-216),(-6,-190)):ell(c,q,r,4,3,(.45,.28,.16),None)
  rect(c,-91,-34,182,140,(.97,.92,.80),INK,7);rect(c,-80,-24,160,120,None,dk((.97,.92,.80),.6),4)
  for q,r in((-1,-1),(1,-1),(-1,1),(1,1)):ell(c,q*70,36+r*50,5,5,PINK,None)
  if lab:
    text(c,lab,0,28,50,INK,maxw=130)
    for q in(-1,1):poly(c,[(q*58+8*math.cos(a*1.2566-1.57)*(1 if 0 else 1)*(1.4 if 1 else 1),74+11*math.sin(a*1.2566-1.57)) for a in(0,2,4,1,3)],PINK,None)
    line(c,[(-40,66),(40,66)],INK,4);line(c,[(-28,80),(28,80)],INK,4)
  else:skull(c,0,18,.78);text(c,"DANGER",0,80,24,PINK,maxw=120)
  bez(c,[(-68,-70),(-73,-56),(-73,-48),(-71,-40)],WH,9,.85);line(c,[(-72,116),(-72,146)],WH,8,.7);c.restore()
def person(c,x,y,s,i,up=0,happy=True):
  "one spectator with a face, hat and clothes; up=0..1 raises the arms"
  R=random.Random(i*7+3);sh=(PINK,YEL,LB,WH,GR,(.55,.35,.65))[R.randrange(6)];sk=(SK,(.80,.58,.42),(.55,.37,.26),(1,.84,.72))[R.randrange(4)];ha=(BR,INK,(.85,.62,.25),(.55,.2,.12),(.75,.75,.78))[R.randrange(5)];k=R.randrange(5)
  c.save();c.translate(x,y);c.scale(s,s)
  for q in(-1,1):
    if up>.05:limb(c,[(q*30,30),(q*48,-4*up),(q*42,-52*up)],sk,13)
  ell(c,0,52,42,46,sh,INK,5);line(c,[(0,14),(0,90)],INK,3,.5);poly(c,[(-12,12),(0,30),(12,12)],WH,INK,3);ell(c,0,30,4,4,PINK if k%2 else NAVY,None)
  ell(c,0,-14,27,30,sk,INK,5)
  if k<2:rect(c,-20,-66,40,34,(INK,NAVY)[k],INK,4);rect(c,-20,-42,40,7,PINK,None);rect(c,-34,-36,68,8,(INK,NAVY)[k],INK,4)
  elif k==2:c.new_path();c.arc(0,-24,27,math.pi,6.283);c.close_path();P(c,(.93,.82,.55),INK,4);rect(c,-38,-28,76,8,(.93,.82,.55),INK,4)
  else:c.new_path();c.arc(0,-18,28,math.pi,6.283);c.close_path();P(c,ha,INK,4)
  if k==4:ell(c,-26,-4,9,18,ha,INK,4);ell(c,26,-4,9,18,ha,INK,4)
  for q in(-9,9):ell(c,q,-14,3,4,INK,None)
  if up>.3:ell(c,0,1,7,8,(.55,.10,.16),INK,3)
  elif happy:bez(c,[(-8,-1),(-4,6),(4,6),(8,-1)],INK,3)
  else:bez(c,[(-7,3),(-3,-1),(3,-1),(7,3)],INK,3)
  if k==1:bez(c,[(-9,-4),(-3,-8),(3,-8),(9,-4)],ha,5)
  c.restore()
def crowd(c,t,y,rows=4,up=1,gap=95):
  for r in range(rows):
    for i in range(13):
      b=abs(math.sin(t*8+i*1.7+r));person(c,-20+i*gap+(r%2)*gap/2,y+r*gap-b*24*up,.92,r*31+i,b*up if (i+r)%2 else 0,up>0)
def flags(c,t,y,n=9,sag=50):
  P0=[(i*1120/n-20,y+sag*math.sin(math.pi*i/n)) for i in range(n+1)];line(c,P0,INK,5)
  for i in range(n):
    x=(P0[i][0]+P0[i+1][0])/2;z=(P0[i][1]+P0[i+1][1])/2;k=8*math.sin(t*5+i);poly(c,[(x-34,z),(x+34,z),(x+k,z+70)],(PINK,YEL,LB,WH,GR)[i%5],INK,5)

# ---- calm backgrounds: everything behind the main subject goes through soft() ----
_soft={}
def soft(c,draw,key=None,blur=7,fade=.24,tint=(.92,.95,.98),sat=.74):
  """Paint draw(ctx) as a quiet backdrop: thin tinted outlines, less colour, lighter and slightly out of focus.
  Give key="name" when the backdrop does not move: it is then drawn once and reused (much faster)."""
  im=_soft.get(key) if key else None
  if im is None:
    import cv2
    s=C.ImageSurface(C.FORMAT_RGB24,W//2+60,H//2+60);k=C.Context(s);k.set_line_join(1);k.scale(.5,.5);k.translate(60,60);_bg[0]=1
    try:draw(k)
    finally:_bg[0]=0
    s.flush();a=np.frombuffer(s.get_data(),np.uint8).reshape(H//2+60,W//2+60,4)
    b=a[:,:,:3].copy();g=cv2.cvtColor(cv2.cvtColor(b,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR);b=cv2.addWeighted(b,sat,g,1-sat,0)
    b=cv2.addWeighted(b,1-fade,np.full_like(b,[int(255*v) for v in tint[::-1]]),fade,0)
    if blur:b=cv2.GaussianBlur(b,(0,0),blur/2)
    a[:,:,:3]=b;s.mark_dirty();im=s
    if key:_soft[key]=im
  c.save();c.translate(-60,-60);c.scale(2,2);c.set_source_surface(im,0,0);c.paint();c.restore()
def spot(c,x,y,r,a=.5):
  "a gentle pool of light behind the main subject"
  g=C.RadialGradient(x,y,0,x,y,r);g.add_color_stop_rgba(0,1,.98,.9,a);g.add_color_stop_rgba(1,1,.98,.9,0);c.set_source(g);c.paint()
# ---- camera, transitions, light and film texture: applied to every scene automatically ----
import cv2
cv2.setNumThreads(1)
SC=[]
_yy,_xx=np.mgrid[0:H,0:W].astype(np.float32);_r=np.sqrt(((_xx-W/2)/(W*.80))**2+((_yy-H*.45)/(H*.68))**2)
_VIG=cv2.merge([np.uint8(255*np.clip(1.0-.17*np.clip(_r-.45,0,1)**1.4*1.9,0,1))]*3);del _yy,_xx,_r
_g=np.random.default_rng(7);_GR=[]
for _ in range(5):
  _n=cv2.GaussianBlur(_g.normal(0,1,(H,W)).astype(np.float32),(0,0),.8);_n=_n/_n.std()*1.0;_GR.append((cv2.merge([np.uint8(np.clip(_n,0,30))]*3),cv2.merge([np.uint8(np.clip(-_n,0,30))]*3)))
def _scene(i,t):
  u=t-T[i]["start"];d=T[i]["end"]-T[i]["start"];s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s);c.set_line_join(1)
  z=1.01+.03*cl(u/d);dx=dy=0;c.translate(W/2+dx,H*.42+dy);c.scale(z,z);c.translate(-W/2,-H*.42)
  _kick[0]=_kick[1]=0;SC[i](c,u);k=tuple(_kick);s.flush();im=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)[:,:,2::-1].copy()
  if k[0]>1:im=cv2.warpAffine(im,np.float32([[1,0,k[0]*math.sin(t*95)],[0,1,k[0]*math.cos(t*81)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
  if k[1]>.02:im=cv2.addWeighted(im,1-k[1],np.full_like(im,255),k[1],0)
  return im
TR=.2;WHIP=set();NOCAP=set()
def frame(n):
  t=n/FPS;i=next((k for k in range(len(SC)) if t<T[k]["end"]),len(SC)-1);im=_scene(i,t);u=t-T[i]["start"]
  if i in WHIP and u<TR:  # whip pan from the last scene, direction changes each time
    k=1-(1-u/TR)**3;v=3*(1-u/TR)**2;old=_scene(i-1,T[i]["start"]-1e-3);out=np.empty_like(im)
    if i%3:
      o=int(W*k);A,B=(old,im) if i%3==1 else (im,old)
      if i%3==1:out[:,:W-o]=old[:,o:];out[:,W-o:]=im[:,:o]
      else:out[:,o:]=old[:,:W-o];out[:,:o]=im[:,W-o:]
      b=int(70*v/3)|1;im=cv2.blur(out,(b,1))
    else:
      o=int(H*k);out[:H-o]=old[o:];out[H-o:]=im[:o];b=int(90*v/3)|1;im=cv2.blur(out,(1,b))
  sm=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA);gl=cv2.GaussianBlur(cv2.subtract(sm,np.full_like(sm,205)),(0,0),14);im=cv2.add(im,cv2.resize(gl,(W,H),interpolation=cv2.INTER_LINEAR))  # glow
  im=cv2.multiply(im,_VIG,scale=1/255)
  s=C.ImageSurface(C.FORMAT_RGB24,W,H);buf=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4);cv2.cvtColor(im,cv2.COLOR_RGB2BGRA,dst=buf);s.mark_dirty();cap(C.Context(s),T[i]["words"],t,T[i].get("line1",0) if i in NOCAP else 0);s.flush();im=buf[:,:,2::-1]
  p,q=_GR[(n//2)%5];return cv2.subtract(cv2.add(np.ascontiguousarray(im),p),q)
def run(scenes,whip=(),nocap=()):
  "whip: scene numbers entered with a whip pan (default is a clean cut). nocap: scenes whose FIRST line has no captions because the on-screen title already says it"
  WHIP.update(whip);NOCAP.update(nocap)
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
