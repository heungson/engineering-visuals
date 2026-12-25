import math, subprocess, imageio_ffmpeg, textwrap
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from math import sin,cos,pi
from pathlib import Path
F=24
script=Path('script.txt').read_text(encoding='utf-8-sig').splitlines()
titles=['Inside or outside?','Start at the center','A sphere around P','Choose one edge','Follow the line','Move along the edge','Look straight ahead','A constant radius','Trace all four edges','From a face to a sphere','Six equal areas','One full covering','Move P outside','Two crossings','One direction','Equal areas','Zero net coverage','The 3D winding number']
bg='#000000';white='#f3f8fc';gray='#a6bed4';orange='#ff995e';green='#47e2bd';muted='#57718b'
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if b else '')+'.ttf',n)
head,small,label,cap,big=font(48,True),font(19,True),font(26,True),font(28),font(65,True)
lengths=[10,10,10,10,10,11,11,10,10,10,10,10,10,10,11,10,11,12]
def ease(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def edge(t):
 k=min(3,int(t));u=2*(t-k)-1
 return [(u,1,1),(1,-u,1),(-u,-1,1),(-1,u,1)][k]
def cube(i,t):
 im=Image.new('RGB',(1280,720),bg);d=ImageDraw.Draw(im)
 def txt(x,y,msg,f=label,c=white,anchor='lm'):d.text((x,y),msg,font=f,fill=c,anchor=anchor)
 a=.7;b=.32;scale=142;cx=374;cy=356
 if i==0:a+=.7*(1-ease(t))
 if i==6:a*=1-ease(t*3);b*=1-ease(t*3)
 if i==7:a*=ease(t*2);b*=ease(t*2)
 if i==9:a*=1-ease(t);b*=1-ease(t)
 if i==10:a=1.15*ease(t);b=.44*ease(t)
 if i==11:a=1.15+2*t;b=.44
 if i>=12:a=1.18;b=.26;scale=131;cx=551
 if i==17:a=.72+t;b=.36;cx=374;scale=142
 z=3*ease(t*1.6) if i==12 else (3 if 13<=i<=16 else 0)
 p=(0,0,z);r=.86
 def xy(v):
  x,y,h=v;return (cx+scale*(cos(a)*x-sin(a)*h),cy-scale*(cos(b)*y-sin(b)*(sin(a)*x+cos(a)*h)))
 def proj(v):
  x,y,h=v;l=r/math.hypot(x,y,h-z);return x*l,y*l,z+(h-z)*l
 def line(v,c=muted,w=2):d.line([xy(q) for q in v],fill=c,width=w,joint='curve')
 def dot(v,c,name='',dx=12,dy=13):
  x,y=xy(v);d.ellipse((x-7,y-7,x+7,y+7),c,white,1)
  if name:txt(x+dx,y+dy,name,label,c)
 for k in (-1,1):
  line([(x,y,k) for x,y,_ in [edge(j) for j in range(5)]])
  for u in (-1,1):line([(k,u,-1),(k,u,1)])
 def globe():
  x,y=xy(p);R=round(scale*r)
  d.ellipse((x-R,y-R,x+R,y+R),'#071923','#7297b2',2)
  for k in range(3):
   pts=[]
   for h in np.linspace(0,2*pi,85):
    v=[r*cos(h),r*sin(h)];v.insert(k,0);v[2]+=z;pts.append(v)
   line(pts,'#235066',1)
  if i in [9,10,11,17]:
   Y,X=np.mgrid[-R:R+1,-R:R+1]/R;Y=-Y
   Z=np.sqrt(np.maximum(0,1-X*X-Y*Y));H=cos(b)*Z-sin(b)*Y
   V=np.stack([cos(a)*H-sin(a)*X,cos(a)*Y+sin(b)*Z,cos(a)*X+sin(a)*H],axis=-1)
   m=np.argmax(abs(V),axis=2);key=m+3*(np.take_along_axis(V,m[...,None],axis=2)[...,0]<0)
   colors=np.array([[41,196,162],[255,164,91],[96,147,240],[207,128,221],[240,110,125],[195,207,97]])
   mask=(Z>0)&((key==0) if i==9 else True)
   arr=(colors[key]*(.65+.35*Z[...,None])).astype('uint8')
   im.paste(Image.fromarray(arr),(round(x)-R,round(y)-R),Image.fromarray(mask.astype('uint8')*255))
 if i>=2:globe()
 if 3<=i<=9:
  u=[0,0,0,0,0,ease(t),1-ease((t-.25)/.75),ease(t),1+3*ease(t),4][i]
  line([edge(j) for j in range(5 if i>=8 else 2)],orange,4)
  if i>=4:
   q=edge(u);line([p,q],white,2)
   line([proj(edge(h)) for h in np.linspace(0,u,150)],green,5)
   dot(proj(q),green,'B',-27,12)
  dot(edge(u),orange,'A',9,-16)
 if 13<=i<=16:
  for h in ([0] if i==13 else [-.8,-.4,0,.4,.8]):
   near=(0,h,1);far=(0,2*h,-1) if abs(h)<=.5 else (0,math.copysign(1,h),3-2/abs(h))
   line([p,far],white if h==0 else muted,2);dot(near,orange);dot(far,green);dot(proj(near),white)
 if i not in [10,11,17]:dot(p,white,'P',-29,18)
 info=[('P','The point we want to test'),('P','Equally far from all six faces'),('Glass sphere','Centered on P'),('A','On the straight edge'),('P  →  B  →  A','B is on the sphere'),('A moves','B follows the same direction'),('Straight edge','Curved line on the sphere'),('PB stays fixed','Only the direction changes'),('4 curves','One enclosed area'),('1 face','One sixth of the sphere'),('6 faces','Each covers the same area'),('6 × 1/6 = 1','Inside the cube'),('P','Outside the cube'),('Enter  →  Exit','Two points on one line'),('−1  +  1','Both map to the same point'),('− area  +  area','The signs are opposite'),('0','Outside the cube'),('1   Inside','0   Outside')][i]
 return im,info
sizes=[4,7,10,10,11,11]+lengths[:15]+[10,10,12]+lengths[15:]
names=['What is a winding number?','Count the turns','A pointer at P','One full turn','The turns cancel','From a circle to a sphere']+titles[:15]+['Look from P','Five faces fill the opening','One entry, one exit']+titles[15:]
def frame(j,t):
 i=j-6 if j<21 else j-9
 if j>=6 and not 21<=j<=23:im,info=cube(i,t)
 else:im=Image.new('RGB',(1280,720),bg)
 d=ImageDraw.Draw(im)
 def text(x,y,msg,f=label,c=white,anchor='lm'):d.text((x,y),msg,font=f,fill=c,anchor=anchor)
 def dot(x,y,c,r=7):
  d.ellipse((x-r,y-r,x+r,y+r),c,white,1)
 if j<6:
  out=j==4;cx=469 if out else 355;cy=346;R=171;px=153 if out else cx
  corners=[(cx-R,cy-R),(cx-R,cy+R),(cx+R,cy+R),(cx+R,cy-R),(cx-R,cy-R)]
  u=[.28+.16*t,.44+.56*t,.22*ease(t),.22+.78*ease(t*1.35),ease((t-.08)*1.35),1][j]
  k=min(3,int(4*u));f=4*u-k
  X,Y=[a+(b-a)*f for a,b in zip(corners[k],corners[k+1])]
  d.polygon(corners,'#071218',muted,2)
  d.line(corners[:k+1]+[(X,Y)],orange,5)
  start=math.atan2(-R,cx-R-px);angle=math.atan2(Y-cy,X-px)
  rot=start-angle
  if not out and rot<0:rot+=2*pi
  if not out and u==1:rot=2*pi
  def arc(r,a,b,c,w):d.line([(px+r*cos(h),cy+r*sin(h)) for h in np.linspace(a,b,180)],c,w)
  arc(106,0,2*pi,muted,1)
  for n in range(48):
   a=n*pi/24;d.line((px+112*cos(a),cy+112*sin(a),px+118*cos(a),cy+118*sin(a)),muted,1)
  arc(106,start,start-rot,green,6)
  if out and k:arc(93,-start,angle,orange,4)
  d.line((px,cy,X,Y),white,3);dot(px,cy,white);dot(X,Y,orange,9)
  dot(px+106*cos(angle),cy+106*sin(angle),green);text(px-26,cy+18,'P')
  info=[('Winding','number'),('Net turns','around a point'),('P stays fixed','Trace the square'),(str(round(rot*180/pi))+'°','Counterclockwise'),(str(round(rot*180/pi))+'°','Opposite turns cancel'),('2D  →  3D','Angle  →  Solid angle')][j]
  if j==5:
   for a in np.linspace(0,1,7):
    h=106*a*ease(t*1.7);d.ellipse((px-h,cy-106,px+h,cy+106),outline='#348578',width=2)
 if 21<=j<=23:
  x,y=366,346;r=185
  def ring(r):return [(x-r,y-r),(x+r,y-r),(x+r,y+r),(x-r,y+r)]
  outer,inner=ring(r),ring(r/2)
  colors=['#196d6b','#219983','#105653','#157d75']
  for n in range(4):
   m=(n+1)%4;d.polygon([outer[n],outer[m],inner[m],inner[n]],colors[n],bg,3)
  d.polygon(inner,green,bg,3)
  text(x,y,'Back face',label,bg,'mm')
  if j==21:
   off=int(2*r*ease((t-.65)*3))
   if off<2*r:d.rectangle((x-r,y-r,x+r,y+r-off),'#e87636')
   if off<r:text(x,y-off/2,'Near face',label,bg,'mm')
  if j==23:
   X=x+139;Y=y-51
   d.ellipse((X-18,Y-18,X+18,Y+18),outline=white,width=2);dot(X,Y,orange,9)
   d.line((X+20,Y,667,Y),white,2)
  info=[('View from P','Remove the near face'),('1 back + 4 sides','The same square'),('−1  +  1  =  0','Near face  →  Right face')][j-21]
 chapter='01    /    THE IDEA' if j<2 else '02    /    THE PLANE' if j<5 else '03    /    THE SPHERE' if j<18 else '04    /    OUTSIDE THE CUBE'
 text(54,44,'ENGINEERING  VISUALIZED  LAB',small,green);text(1225,44,chapter,small,gray,'rm')
 d.line((54,78,1226,78),'#263235',1)
 if j==0:
  text(719,215,'What is a',font(50),white)
  text(715,296,'winding',font(84,True),green);text(715,389,'number?',font(84,True),white)
 else:
  d.line((711,193,756,193),orange,4)
  text(710,225,names[j],font(29,True),gray)
  text(707,315,info[0],font(min(66,int(485/max(.1,font(60,True).getlength(info[0]))*60)),True),green)
  for n,v in enumerate(textwrap.wrap(info[1],28)):text(710,394+n*40,v,font(30),white)
 d.line((54,581,1226,581),'#25353b',2)
 d.line((54,581,54+1172*(sum(sizes[:j])+t*sizes[j])/sum(sizes),581),green,3)
 return im
def stamp(t):return '00:%02d:%02d,%03d'%(int(t//60),int(t%60),round(t%1*1000))
if __name__=='__main__':
 subs=[]
 for j,n in enumerate(sizes):
  sec=sum(sizes[:j]);subs.append(f'{j+1}\n{stamp(sec+.1)} --> {stamp(sec+n-.1)}\n'+textwrap.fill(script[j],52))
 Path('../transcripts').mkdir(exist_ok=True)
 Path('../transcripts/winding.srt').write_text('\n\n'.join(subs),encoding='utf8')
 Path('../transcripts/winding.vtt').write_text('WEBVTT\n\n'+'\n\n'.join(row.replace(',', '.', 2) for row in subs),encoding='utf8')
 cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(F),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','silent.mp4']
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for j,n in enumerate(sizes):
  print(j,flush=True)
  for k in range(n*F):proc.stdin.write(frame(j,k/(n*F-1)).tobytes())
 proc.stdin.close();assert proc.wait()==0
