"""Keep the paper ball on the outside rail and reach the downhill lane with speed."""
from launch21 import *
def run(seed,tag,st,pr,mode=0,gen=21,eta=8100,branch=-1,style=0):
 st,mode,gen,eta,branch,style=map(int,(st,mode,gen,eta,branch,style))
 end=eta+[-158,-72,10,78,128,211,310,472,560][mode]
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 def score(r):
  if not r.get('ball') or r['lives']<3 or r['energy']<2025:return
  a,y,z,u,g,w=pose(r)
  b=(a+908.55)*branch;v=u*branch
  if mode<3:
   R=[1.94,1.85,.27][mode]
   A,G,V=[(-58.03,-.2,.13),(-58.62,-1.28,-1.9),(-59.53,1.2,-5.8)][mode]
   if branch>0 and mode==2:V=-.6;R=1.83
   X=[828.48,818.82,809.8][mode]
   j=[.22,.16,.092][mode]
   lateral=(.44 if not style else .16)*abs(b-R)+.328*max(0,abs(b-R)-.47)+.117*abs(v-V)+.092*max(0,-5-v)
   air=.44*abs(y-A)+.174*max(0,-1.5-g)+.085*abs(g-G)+.45*max(0,abs(y-A)-.61)
   speed=.208*max(-3,w+14)+.16*max(0,w+13.84)+.139*min(8,z-X)
   good=y>A-.52 and z<X+1.2 and abs(b-R)<.98 and w<-13.2
   cost=speed+lateral+air
   if mode==2:cost+=.14*(min(4,-u+5.1))
  else:
   # At the wall, speed alone is misleading. Test the future matched height, too.
   X,Y,Z,U,G,V=[(-905.1,-60.06,803.48,9.,-.8,-14.49),(-900.52,-60.82,798.31,11.1,-1.31,-14.45),(-892.89,-62.31,789.65,13.06,-6.70,-14.3),(-882.54,-69.51,779.0,13.9,-11.5,-14.28),(-865.14,-81.34,761.31,6.71,-2.05,-16.41),(-863.79,-82.39,750.93,.61,-3.22,-16.23)][mode-3]
   dz=z-Z;dx=a-X
   # Target a diagonal descent intersecting the high edge near x=-874.
   drift=dx+dz
   yh=y-Y+min(1.,max(0.,-G/14.3))*dx
   term=.19*dz-.058*dx+.153*(w-V)+.106*(U-u)+.54*max(0,w+12.58)
   tight=[0.,.33,.70,.87,.93,1.0][mode-3]
   height=.18*abs(yh)+.73*max(0,abs(yh)-1.52)+.127*abs(g-G)
   path=.132*abs(drift)+.151*tight*abs(drift+.41*(u+w))+.345*max(0,abs(drift)-2)
   if mode==3:path=.107*abs(dx)+.21*max(0,abs(dx)-2.8)
   cost=term+height+path
   if style and mode<7:cost+=.052*abs(w-V)+.037*(z-Z)+.092*(w+14)
   good=w<-12.2 and u>U-3.1 and abs(drift)<2.1 and abs(yh)<1.54
   if mode>=7:
    tr=r['trace'];d,i,k=nearest(tr,P21);h,j,c=nearest(tr,L21)
    if not k or not c:return
    aa=touched(r,P21);bb=r['lives']==4
    cost=.78*max(0,d-2.94)+.74*max(0,h-4.57)+.22*abs(y-Y)+.146*abs(a-X)+.033*abs(u-U)+.204*(z-Z)+.139*(w+15.5)+.015*(i-end)-3*aa-4*bb
    if aa and bb:cost=-23+.158*dz+.086*abs(dx)+.182*(w+16)+.054*abs(u+.91*dx)+.17*abs(y-Y)+.045*abs(g-G)
    good=aa and bb
    return cost,good,pose(r),i,j,round(d,3),round(h,3),r['energy'],r['lives']
  return cost,good,pose(r),r['energy']
 src=len(pool);first=eta-325
 for _ in range(204):
  q=rng.choice(pool[:min(src,25)]).copy()
  t=first+rng.randint(4,27);h=t+rng.randint(34,92);j=h+rng.randint(-4,73)
  if mode<=2:
   for A,B,F in [(t,h,(10,10,10,8)),(h,j,(8,8,9,10)),(j,eta-122,(8,8,8,9))]:
    A=max(A,st);B=min(B,end)
    if A<B:q[A:B]=[rng.choice(F)]*(B-A)
  s=rng.randint(eta-158,eta-28)
  if mode<6:
   a=max(s,st);b=min(eta+327,end)
   if b>a:q[a:b]=[9]*(b-a)
  if mode>=5:
   f=rng.randint(eta+316,eta+484);d=rng.randint(3,48)
   for a,b,c in [(f-d,f,(8,8,10)),(f,f+31,(8,10,9)),(f+31,end,(9,8,10,8))]:
    a=max(a,st);b=min(b,end)
    if b>a:q[a:b]=[rng.choice(c)]*(b-a)
  pool.append(q)
 tune(p,pool,tag,end,score,n0=582,n=201,gens=gen,keep=66,goal=110,trace=end-203 if mode>=7 else None,stride=4,allowed=(8,8,8,8,8,9,9,9,9,9,9,10,10,10,1,2),nudge=23 if mode<3 else 36)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
