"""Compare passage over both hoops, glancing the second, or the first only. Rated upstream of any contact, then on measured trajectories."""
from launch21 import *
def arrive(y,z,g,w,Z):
 # Constant effective down-axis gravity, full forward paper control
 t=max(0.,(z-Z)/14.2857143)
 for _ in range(5):
  q=-math.expm1(-1.51728*t)*.659074
  t=max(0.,(z-Z+(w+14.285714)*q)/14.285714)
 return y+(g+13.333333)*q-13.333333*t,t,q
def run(seed,tag,st,pr,mode=0,gens=21,T=0,kind=0,side=1):
 st,mode,gens,T,kind,side=map(int,(st,mode,gens,T,kind,side))
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 crest,off,height,aim=[(645.70,.1,-143.62,0.),(645.72,2.9,-145.,-4.),(648.92,3.94,-145.37,-8.91),(645.71,3.87,-146.24,-7.55),(648.94,1.02,-144.18,-1.8),(645.73,3.97,-145.35,-2.5)][kind]
 end=[11230,11292,11328,11442,11494,11558,11634][mode]-T
 def score(r):
  if r['lives']!=4 or not r.get('ball'):return
  if st<10918-T and not touched(r,P25):return
  if r['energy']<2510:return
  x,y,z,u,g,w=pose(r);dx=(x+724.)*side;v=u*side
  tr=[(i,*k['position'],*k['velocity'])for i,k,*_ in r['trace']if k]
  if mode<=2:
   h,t,f=arrive(y,z,g,w,crest)
   V=v*(1-1.51728*f)
   reach=14.28*max(0.,t-f)
   axis=dx+v*f
   rez=max(0,abs(axis-off)-reach)
   tilt=max(-14.29,min(14.29,(off-axis)/max(.001,t-f)))
   vf=V+1.51728*f*tilt
   eta=(t*132+end+T)-11385+(648.9-crest)*9
   deficit=height-h
   val=.023*eta+(.968 if mode==0 else 1.72)*max(0.,deficit)+.047*max(-4.,-deficit)+.023*max(0,w+13.8)
   if kind==0:val+=.031*abs(axis-off)+.02*abs(vf)+.86*rez+.005*abs(v)
   else:val+=.04*abs(axis-off)+.056*abs(vf-aim)+1.35*rez+.3*abs(deficit)
   if z<crest+.41:val+=8
   if y<-150.:val+=3.*(-150-y)
   return val,h>=height-.1 and rez<.1,pose(r),round(h,4),round(eta+11385-(648.9-crest)*9-T,3),round(axis,3),round(vf,3),round(rez,3),r['energy']
  tr=[q for q in tr if q[0]>=11280-T]
  if not tr:return
  imp=[];last=None
  for i,a,b,c,l,h,j in tr:
   if last and 643.21<c<651.55 and i==last[0]+2:
    t,A,B,C,V,H,J=last
    mag=abs(h-.97727*H+.30303)+max(0.,abs(l-.97727*V)-.336)+max(0.,abs(j-.97727*J)-.336)
    if mag>.14:
     if not imp or i-imp[-1][1]>6:imp.append([i,i,c,J-j,mag])
     else:imp[-1][1]=i;imp[-1][3]+=J-j;imp[-1][4]+=mag
   last=i,a,b,c,l,h,j
  ji=min(tr,key=lambda q:abs(q[3]-648.92));jk=min(tr,key=lambda q:abs(q[3]-645.7))
  X,Y,Z,U,G,W=[(2.34,-146.58,639.96,-2.62,-5.,-13.78),(1.75,-149.22,634.45,-4.27,-4.,-13.93),(-.52,-150.91,628.33,.38,-.75,-14.27),(-.84,-151.45,620.82,-.73,-1.18,-13.85)][mode-3]
  result=.253*(z-Z)+.147*(w-W)+.13*abs(dx-X)+.055*abs(v-U)+.044*abs(g-G)+.123*abs(y-Y)+.52*max(0,abs(dx)-2.42)+1.36*max(0,Y-1.2-y)
  if z>=644.9:result+=.82*(z-644.9)+5
  if kind==0:
   ok=len(imp)==0 and min(ji[2],jk[2])>-144.81 and max(abs(ji[1]+724.),abs(jk[1]+724.))<2.28 and z<644.5
   result+=3.3*max(0,-144.46-jk[2])+1.16*max(0,abs(jk[1]+724)-1.55)+1.8*len(imp)+.126*max(0,jk[2]+143.1)
  else:
   first=imp[0][3]if imp else -4.
   avg=sum(i[3]for i in imp)
   a=ji if crest>646. else jk
   ok=first>.18 and avg>.18 and z<644.5 and len(imp)==1 and imp[0][2]>647.3
   if mode==3:result+=.338*abs((a[1]+724.)*side-off)+.351*abs(a[2]-height)+.22*max(0,1.-first)+.076*abs(a[4]*side-aim)
   result+=.135*max(0,.93-avg)+.25*max(0,len(imp)-1)
  if not ok:result+=5.
  show=lambda q:[round(a,3)for a in q]
  return result,ok and y>Y-1.61 and z<Z+5.1,pose(r),[show(s)for s in imp],show(ji),show(jk),r['energy']
 n=len(pool)
 for j in range(233):
  q=rng.choice(pool[:min(n,15)]).copy()
  if mode<3:
   a=max(st,rng.randint(10946,11042)-T);b=max(a,rng.randint(11036,11196)-T)
   c=max(b,rng.randint(11150,11298)-T);d=max(c,rng.randint(11237,11380)-T)
   part=[(a,b,[8,8,8,9,9,10,10,10]),(b,c,[8,8,8,8,9,9,10]),(c,d,[8,8,8,10,10,9]),(d,end,[8,8,8,9,10])]
   for i,h,D in part:
    h=min(end,h)
    if i<h:q[i:h]=[rng.choice(D)]*(h-i)
  else:
   a=rng.randrange(st,end);b=min(end,a+rng.randint(1,91));q[a:b]=[rng.choice((8,8,8,8,9,10,9,10))]*(b-a)
  pool.append(q)
 tune(p,pool,tag,end,score,n0=588,n=188,gens=gens,keep=61,trace=st if st<10918-T else max(st,11278-T) if mode>=3 else st,stride=6 if mode<3 else 2,allowed=(8,8,8,8,8,8,8,9,9,10,10,1,2,0,5,6,4)if mode<3 else (8,8,8,8,8,8,8,8,8,10,9,10,9,1,2),nudge=29)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
