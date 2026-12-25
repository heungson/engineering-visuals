import math, wave, subprocess, imageio_ffmpeg, textwrap
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from math import sin,cos,pi
from pathlib import Path
F=24
script=Path('script.txt').read_text(encoding='utf-8-sig').splitlines()
titles=['Inside or outside?','Start at the center','A sphere around P','Choose one edge','Follow the line','Move along the edge','Look straight ahead','A constant radius','Trace all four edges','From a face to a sphere','Six equal areas','One full covering','Move P outside','Two crossings','One direction','Equal areas','Zero net coverage','The 3D winding number']
bg='#091929';white='#f3f8fc';gray='#a6bed4';orange='#ff995e';green='#47e2bd';muted='#486681'
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if b else '')+'.ttf',n)
head,small,label,cap,big=font(48,True),font(19,True),font(26,True),font(28),font(65,True)
audio=bytearray();lengths=[];subs=[]
def stamp(t):return '00:%02d:%02d,%03d'%(int(t//60),int(t%60),round(t%1*1000))
for i,line in enumerate(script):
 with wave.open(str(i)+'.wav') as v:
  assert v.getparams()[:3]==(1,2,22050)
  raw=v.readframes(v.getnframes())
 n=max(10,math.ceil(len(raw)/44100+1.2));t=sum(lengths);lengths.append(n)
 audio+=bytes(22050)+raw+bytes(n*44100-len(raw)-22050)
 subs.append(f'{i+1}\n{stamp(t+.3)} --> {stamp(t+n-.2)}\n'+textwrap.fill(line,52))
Path('winding.srt').write_text('\n\n'.join(subs),encoding='utf8')
with wave.open('voice.wav','wb') as v:v.setparams((1,2,22050,0,'NONE',''));v.writeframes(audio)
def ease(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def edge(t):
 k=min(3,int(t));u=2*(t-k)-1
 return [(u,1,1),(1,-u,1),(-u,-1,1),(-1,u,1)][k]
def frame(i,t):
 im=Image.new('RGB',(1280,720),bg);d=ImageDraw.Draw(im)
 def txt(x,y,msg,f=label,c=white,anchor='lm'):d.text((x,y),msg,font=f,fill=c,anchor=anchor)
 txt(57,44,'GEOMETRY    /    3D WINDING NUMBER',small,green)
 txt(57,99,titles[i],head)
 txt(1220,50,'%02d   /   18'%(i+1),small,gray,'rm')
 d.line((58,590,1222,590),muted,1)
 rows=textwrap.wrap(script[i],80)
 for j,row in enumerate(rows):txt(640,650+37*(j-(len(rows)-1)/2),row,cap,white,'mm')
 d.rectangle((0,714,1280*(sum(lengths[:i])+t*lengths[i])/sum(lengths),719),green)
 a=.7;b=.32;scale=130;cx=374;cy=356
 if i==0:a+=.7*(1-ease(t))
 if i==6:a*=1-ease(t*3);b*=1-ease(t*3)
 if i==7:a*=ease(t*2);b*=ease(t*2)
 if i==9:a*=1-ease(t);b*=1-ease(t)
 if i==10:a=1.15*ease(t);b=.44*ease(t)
 if i==11:a=1.15+2*t;b=.44
 if i>=12:a=1.18;b=.26;scale=119;cx=528
 if i==17:a=.72+t;b=.36;cx=374;scale=130
 z=3*ease(t*1.6) if i==12 else (3 if 13<=i<=16 else 0)
 p=(0,0,z);r=.79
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
  d.ellipse((x-R,y-R,x+R,y+R),'#122f48','#7297b2',2)
  for k in range(3):
   pts=[]
   for h in np.linspace(0,2*pi,85):
    v=[r*cos(h),r*sin(h)];v.insert(k,0);v[2]+=z;pts.append(v)
   line(pts,'#365875',1)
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
 info=[('P','The point we want to test'),('P','Same distance to all six faces'),('Glass sphere','Centered on P'),('A','On the straight edge'),('P  →  B  →  A','B is on the sphere'),('A moves','B follows the same direction'),('Straight edge','Curved line on the sphere'),('PB stays fixed','Only the direction changes'),('4 curves','One enclosed area'),('1 face','One sixth of the sphere'),('6 faces','Each covers the same area'),('6 × 1/6 = 1','Inside the cube'),('P','Outside the cube'),('Enter  →  Exit','Two points on one line'),('−1  +  1','Both map to the same point'),('− area  +  area','The signs are opposite'),('0','Outside the cube'),('1   Inside','0   Outside')][i]
 txt(773,313,info[0],head,orange if i in [3,6,13] else green);txt(773,380,info[1],label,white)
 if i==17:
  txt(775,464,'Try the 3D model',small,green)
  txt(775,502,'heungson.github.io/engineering-visuals/',small,white)
 return im
if __name__=='__main__':
 print(lengths,sum(lengths),flush=True)
 for i in range(18):frame(i,.68).resize((480,270)).save(f'check{i}.png')
 cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(F),'-i','-','-i','voice.wav','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','winding.mp4']
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i,n in enumerate(lengths):
  print(i,flush=True)
  for j in range(n*F):
   if j==0 or i in [0,5,6,7,8,9,10,11,12,17]:data=frame(i,j/(n*F-1)).tobytes()
   proc.stdin.write(data)
 proc.stdin.close();assert proc.wait()==0
