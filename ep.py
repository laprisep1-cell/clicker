from kit import *
def s0(c,t):
  c.set_source_rgb(*YEL);c.paint();rays(c,520,900,t*2,(1,1,1,.28));rect(c,-20,1240,1120,720,TAN)
  runner(c,700+14*math.sin(t*3),930,1.02,t,WH,None,"20",7,2,True,1);k=1+.05*math.sin(t*8);bottle(c,270,1010,1.2*k,GR,None,.1*math.sin(t*4))
  text(c,"HE WON ON",520,290,190,WH,st=34);text(c,"RAT POISON",520,540,330,PINK,st=38,maxw=900,sc=1+.03*math.sin(t*7))
def s1(c,t):
  c.save();z=1+.02*t;c.translate(540,1000);c.scale(z,z);c.translate(-540,-1000);road(c,t,60,((1,.72,.35),(1,.88,.6)));rays(c,800,520,t,(1,1,1,.16));ell(c,800,520,150+6*math.sin(t*5),150+6*math.sin(t*5),YEL);dust(c,700,1230,t,9,1.6);dust(c,1000,1300,t+.4,9,1.6);c.restore()
  tag(c,"ST. LOUIS, 1904",460,270,120,WH,INK,back(t/.3),-.03);n=wt(1,"ninety");u=back((t-n)/.3)
  if u>0:
    c.save();c.translate(230,760);c.scale(u,u);limb(c,[(0,-220),(0,160)],WH,72);ell(c,0,190,76,76,PINK);h=360*eo((t-n)/.8);limb(c,[(0,170),(0,150-h*.9)],PINK,30);c.restore();text(c,"90°F",490,650,190,PINK,st=30,sc=u)
  w=wt(1,"almost");tag(c,"DUST",560,880,90,TAN2,INK,back((t-wt(1,"dusty"))/.25),.04);tag(c,"ALMOST NO WATER",560,1060,100,LB,WH,back((t-w)/.25),-.03)
def s2(c,t):
  g=wt(2,"and");road(c,t,300 if t<g else 760);tag(c,"FRED LORZ",430,280,120,WH,INK,back(t/.3),-.03);tag(c,"MILE 9",700,460,90,YEL,INK,back((t-wt(2,"nine"))/.25),.04)
  if t<g:
    k=cl((t-wt(2,"quits"))/.4);runner(c,480-60*k,930,.95,t,PINK,None,"31",11-6*k,1 if k>.3 else 0);dust(c,400,1230,t)
  else:
    x=520-1100*(1-eo((t-g)/.6));dust(c,x-300,1260,t,9,1.4);bust(c,x-70,930,1.05,PINK,"31",t);car(c,x,1180,1.12,t);text(c,"BEEP BEEP",x-60,680,130,PINK,st=26,sc=back((t-wt(2,"car"))/.2),rot=-.06)
def s3(c,t):
  d=wt(3,"disq")-.1;cloudless(c);rect(c,-20,560,1120,420,NAVY);R=random.Random(8)
  for r in range(4):
    for i in range(12):x=20+i*95+(r%2)*45;y=620+r*95-abs(math.sin(t*8+i*1.7+r))*(24 if t<d else 0);ell(c,x,y+40,40,44,(PINK,YEL,LB,WH,GR)[(i*3+r)%5],INK,5);ell(c,x,y-14,28,30,SK,INK,5)
  rect(c,-20,975,1120,40,WH);rect(c,-20,1015,1120,950,(.80,.42,.30))
  for y in(1300,1520,1740):c.set_source_rgb(*WH);c.rectangle(0,y,1080,10);c.fill()
  x=-150+670*eo(t/wt(3,"the",1)) if t<d else 520;runner(c,x,960,1.05,t,PINK,None,"31",11 if t<d else 0,0 if t<d else 1)
  if t<d:
    for i in range(50):y=(R.uniform(0,1300)+t*R.uniform(250,420))%1300;x2=R.uniform(0,1080);c.save();c.translate(x2,y);c.rotate(t*5+i);rect(c,-11,-7,22,14,(PINK,YEL,LB,WH)[i%4],None);c.restore()
    text(c,"WINNER?",520,340,250,YEL,st=36,sc=back((t-wt(3,"the",1))/.3))
  else:hit(t,d+.1);tag(c,"DISQUALIFIED",530,420,168,PINK,WH,1+1.2*(1-eo((t-d)/.18)),-.08)
def s4(c,t):
  h=wt(4,"his");c.set_source_rgb(*LB);c.paint();rays(c,520,760,t,(1,1,1,.14))
  if t<h:runner(c,520,900,1.25,t,LB if 0 else WH,None,"20",11,0,True);tag(c,"THOMAS HICKS",520,330,150,WH,INK,back((t-wt(4,"thomas"))/.25),-.03)
  else:
    text(c,"TODAY'S MENU",520,290,170,WH,st=30,sc=back((t-h)/.3))
    for w,x,y,l,fn in((wt(4,"strych"),250,690,"POISON",lambda:bottle(c,0,0,1.1,GR)),(wt(4,"brandy"),770,690,"BRANDY",lambda:bottle(c,0,0,1.1,(.75,.40,.15),"XXX")),(wt(4,"egg"),520,1110,"",lambda:(ell(c,0,10,190,82,WH),ell(c,20,0,62,46,YEL)))):
      u=back((t-w+.05)/.25)
      if u>0:
        c.save();c.translate(x,y);c.scale(u,u);c.rotate(.05*math.sin(t*6+x));fn();c.restore()
        if l:tag(c,l,x,y+275,66,PINK if l=="POISON" else WH,WH if l=="POISON" else INK,u)
def s5(c,t):
  q=wt(5,"they")-.05;cols=(PINK,YEL,GR,LB);c.set_source_rgb(*NAVY);c.paint()
  for i in range(14,0,-1):
    r=i*105-(t*150)%105;a=cols[(i+int(t*150/105))%4]
    c.new_path()
    for j in range(60):an=j*6.283/60;rr=r*(1+.09*math.sin(an*6+t*3));c.line_to(520+rr*math.cos(an),760+rr*math.sin(an))
    c.close_path();c.set_source_rgb(*a);c.fill()
  if t<q:
    runner(c,520+30*math.sin(t*2),880,1.4,t*.6,WH,None,"20",7,2,True,1.3);text(c,"WHOA",520,360,300,WH,st=40,sc=back((t-wt(5,"halluc"))/.3),rot=.08*math.sin(t*4))
  else:
    rect(c,-20,1240,1120,720,TAN);u=t-q;x=330+190*eo(u/1.6)
    for y in range(8):
      for z in range(2):rect(c,840+z*45,1240+y*45,45,45,WH if (y+z)%2 else INK,None)
    for d in(-190,190):runner(c,x+d,940,.95,t+d,NAVY,INK,None,8,0,d>0,pants=INK)
    c.save();c.translate(x,840);c.rotate(.12*math.sin(t*5));runner(c,0,40,1,.2+.1*math.sin(t*9),WH,None,"20",3,2,True);c.restore()
    tag(c,"TEAM EFFORT",520,360,150,WH,INK,back((u-.3)/.25),-.03)
def s6(c,t):
  hit(t,wt(6,"gold"),14,.35)
  c.set_source_rgb(*NAVY);c.paint();rays(c,520,760,t*3,(1,.8,.2,.22));a=back(t/.35);c.save();c.translate(520,760);c.rotate(.08*math.sin(t*4));c.scale(a,a)
  poly(c,[(-130,-460),(-20,-460),(60,-180),(-40,-180)],PINK);poly(c,[(130,-460),(20,-460),(-60,-180),(40,-180)],LB);ell(c,0,40,250,250,GOLD,INK,14);ell(c,0,40,205,205,(1,.85,.35),INK,7);skull(c,0,40,2.4);c.restore()
  tag(c,"GOLD MEDAL",520,1140,150,WH,INK,back((t-wt(6,"gold"))/.2),-.03)
run([s0,s1,s2,s3,s4,s5,s6])
