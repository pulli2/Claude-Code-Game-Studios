# Gemälde aus eigenen Godot-Bildern (Pinselstriche), Kinderzeichnungen, Fotoabzüge
import random, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S='/mnt/project-files/stadt/bilder/'; O='/home/user/w/stadt/assets/bilder/'
def paint(src,crop,out,size,seed,sat=1.25):
    im=Image.open(S+src).convert('RGB'); w,h=im.size
    im=im.crop([int(crop[0]*w),int(crop[1]*h),int(crop[2]*w),int(crop[3]*h)]).resize(size,Image.LANCZOS)
    from PIL import ImageEnhance
    im=ImageEnhance.Color(im).enhance(sat); im=ImageEnhance.Brightness(im).enhance(1.15)
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(3)),np.uint8)
    g=np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(6)),np.float32); gy,gx=np.gradient(g)
    r=random.Random(seed); c=Image.new('RGB',size,(196,178,146)); d=ImageDraw.Draw(c); W,H=size
    for L,wd,n in ((70,24,2200),(38,12,7000),(18,6,15000)):
        for i in range(n):
            x,y=r.randrange(W),r.randrange(H); col=a[y,x]
            if wd==6 and abs(gx[y,x])+abs(gy[y,x])<1.2: continue
            t=math.atan2(gx[y,x],-gy[y,x])+r.gauss(0,.3) if abs(gx[y,x])+abs(gy[y,x])>.6 else r.gauss(.5,.5)
            k=r.uniform(-16,16); q=tuple(int(max(0,min(255,v+k+r.uniform(-7,7)))) for v in col)
            dx,dy=math.cos(t)*L/2,math.sin(t)*L/2
            for s in range(-2,3):
                e=tuple(max(0,min(255,v+s*5+r.randrange(-4,5))) for v in q); ox,oy=-math.sin(t)*s*wd/5,math.cos(t)*s*wd/5
                d.line([x-dx+ox+r.uniform(-3,3),y-dy+oy,x+dx+ox+r.uniform(-3,3),y+dy+oy],fill=e,width=max(2,wd//4))
    c.save(O+out,quality=92)
paint('strasse.jpg',(.1,.05,.85,1),'gemaelde_1.jpg',(1000,720),1)
paint('garten.jpg',(.3,.1,.95,.95),'gemaelde_2.jpg',(900,680),2)
paint('laube.jpg',(.2,.0,.75,1),'gemaelde_3.jpg',(720,760),3)
paint('cafe_innen.jpg',(.25,.1,.7,.95),'gemaelde_4.jpg',(740,800),4,1.4)
paint('feuer.jpg',(.1,.05,.8,1),'gemaelde_5.jpg',(900,690),5,1.5)
# abstrakt
r=random.Random(8); c=Image.new('RGB',(900,1100),(226,214,190)); d=ImageDraw.Draw(c)
P=[(196,74,46),(28,66,84),(222,158,58),(60,96,80),(24,24,28),(214,196,168)]
for i in range(26):
    col=r.choice(P); x,y=r.randrange(900),r.randrange(1100); w=r.randrange(80,330); h=r.randrange(60,420); t=r.gauss(0,.12)
    for s in range(int(w/3)):
        ox=x-w/2+s*3; e=tuple(max(0,min(255,v+r.randrange(-13,14))) for v in col)
        d.line([ox,y-h/2+r.gauss(0,9),ox+t*h,y+h/2+r.gauss(0,16)],fill=e,width=5)
c.save(O+'gemaelde_6.jpg',quality=92)
# Kinderzeichnungen
def crayon(d,r,pts,col,w=7):
    for k in range(3):
        q=[(x+r.gauss(0,2.2),y+r.gauss(0,2.2)) for x,y in pts]; e=tuple(max(0,min(255,v+r.randrange(-14,15))) for v in col); d.line(q,fill=e,width=w-k*2,joint='curve')
def scrib(d,r,x0,y0,x1,y1,col,st=9):
    p=[];y=y0
    while y<y1: p+=[(x0+r.gauss(0,5),y),(x1+r.gauss(0,5),y+st/2)]; y+=st
    crayon(d,r,p,col,5)
def circ(x,y,q,n=26,r0=None): return [(x+q*math.cos(2*math.pi*i/n),y+q*math.sin(2*math.pi*i/n)) for i in range(n+2)]
def page(seed): 
    r=random.Random(seed); c=Image.new('RGB',(840,600),(247,244,236)); return c,ImageDraw.Draw(c),r
R,B,G,Y,K,Br,V=(206,48,40),(44,92,190),(52,140,62),(240,190,36),(40,38,40),(130,80,44),(140,70,160)
def man(d,r,x,y,s,col):
    crayon(d,r,circ(x,y,26*s),K); crayon(d,r,[(x,y+26*s),(x,y+100*s)],col,12); crayon(d,r,[(x-40*s,y+50*s),(x,y+42*s),(x+40*s,y+50*s)],col)
    crayon(d,r,[(x-26*s,y+150*s),(x,y+100*s),(x+26*s,y+150*s)],K); d.ellipse([x-11*s,y-8*s,x-5*s,y-2*s],fill=K); d.ellipse([x+5*s,y-8*s,x+11*s,y-2*s],fill=K)
    crayon(d,r,[(x-11*s,y+8*s),(x,y+14*s),(x+11*s,y+8*s)],R,4)
c,d,r=page(1); scrib(d,r,0,540,840,596,G); crayon(d,r,[(300,540),(300,250),(560,250),(560,540)],Br); scrib(d,r,310,260,550,535,(232,200,120),14); crayon(d,r,[(280,255),(430,110),(580,255),(280,255)],R,9)
for x in (340,470):
    for y in (290,390): crayon(d,r,[(x,y),(x+55,y),(x+55,y+60),(x,y+60),(x,y)],B)
crayon(d,r,circ(740,90,48),Y,10); scrib(d,r,705,55,775,125,Y)
for i in range(9): a=2*math.pi*i/9; crayon(d,r,[(740+62*math.cos(a),90+62*math.sin(a)),(740+96*math.cos(a),90+96*math.sin(a))],Y)
man(d,r,120,370,1.1,B); man(d,r,215,385,1,R); man(d,r,680,440,.65,G); c.save(O+'kind_1.jpg',quality=90)
c,d,r=page(2); crayon(d,r,circ(400,330,120,30),(230,130,40),10); scrib(d,r,310,240,490,420,(236,150,60),13); crayon(d,r,circ(560,220,70),(230,130,40),10)
crayon(d,r,[(505,175),(500,95),(550,150)],(230,130,40),9); crayon(d,r,[(575,150),(620,90),(622,180)],(230,130,40),9); crayon(d,r,[(290,370),(210,300),(190,200),(230,150)],(230,130,40),12)
for x in (330,370,440,480): crayon(d,r,[(x,430),(x,520)],(230,130,40),10)
for s in (-1,1): d.ellipse([560+s*26-7,205,560+s*26+7,221],fill=K); [crayon(d,r,[(560+s*20,240),(560+s*110,225+k*22)],K,3) for k in range(3)]
d.polygon([(550,234),(570,234),(560,246)],fill=R); scrib(d,r,0,520,840,590,G); [crayon(d,r,circ(x,470,16),V) or crayon(d,r,[(x,486),(x,535)],G) for x in (90,150,700,770)]; c.save(O+'kind_2.jpg',quality=90)
c,d,r=page(3); scrib(d,r,0,420,840,590,B,12); crayon(d,r,[(200,360),(260,460),(580,460),(650,360),(200,360)],Br,10); scrib(d,r,260,370,590,450,Br,12); crayon(d,r,[(420,360),(420,80)],K,9); crayon(d,r,[(425,90),(620,330),(425,330)],R,9); crayon(d,r,[(415,120),(260,330),(415,330)],Y,9); scrib(d,r,430,220,540,325,R,12)
man(d,r,330,290,.6,G); crayon(d,r,circ(90,90,44),Y,10); [crayon(d,r,[(x,y),(x+20,y-14),(x+38,y),(x+56,y-14),(x+76,y)],K,5) for x,y in ((560,110),(680,170),(150,200))]; c.save(O+'kind_3.jpg',quality=90)
# Fotoabzüge schwarzweiß mit weißem Rand
L=[('strasse.jpg',.1),('hof.jpg',.2),('cafe_aussen.jpg',.15),('garten.jpg',.1),('feuer.jpg',.2),('salon.jpg',.1),('kueche.jpg',.2),('hof_rueck.jpg',.15)]
A=Image.new('RGB',(4*320,2*420),(255,255,255)); r=random.Random(3)
for i,(f,x) in enumerate(L):
    im=Image.open(S+f).convert('L'); w,h=im.size; cw=h*.74; im=im.crop([int(x*w),0,int(x*w+cw),h]).resize((284,384),Image.LANCZOS); im=im.point(lambda v:min(255,int((v/255)**.8*265)))
    A.paste(im.convert('RGB'),(i%4*320+18,i//4*420+18))
A.save(O+'abzuege.jpg',quality=90)
