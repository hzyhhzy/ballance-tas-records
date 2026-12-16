"""Maximize angular progress after collecting in the wood spiral.
Catch on the first viable winding. Use next 2-4 quadrants to rate exits and preserve lateral velocity.
"""
from fastcoil5 import *
def run(seed,tag,st,pr,t,ix,stage=0,g=25,style=0,old="-"):
 st,t,ix,m,g,prof=map(int,(st,t,ix,stage,g,style))
 assert (st|t)%2==0
 p=Probe(st,seed,nt);pool=parents(seed,pr,st);orig=pool[:42]
 goal=points[ix];H=-639.086+ix*14.4
 end=t+[149,221,289,390,525,662,843][m]
 if old!='-':
  for key in old.split(','):
   s,when=key.split(':');a=get(s);d=int(when)-t
   for delta in (0,-2,2,-4,4,-6,6,-10,10,-18,18,-30,30):
    x=p.seed.copy();x[st:end]=a[st+d+delta:end+d+delta]
    pool.append(x)
 K=(4,6,2,10,8,9,1,5)
 def axis(a):return K[round(4*a/math.pi)%8]
 # v18 goes deep in one chord. Include shallow/late, fast/early and full turns with spin-preserving inputs.
 if m<=2:
  for _ in range(478 if m==0 else 361):
   x=rng.choice(pool[:min(80,len(pool))]).copy()
   tm0=t+rng.randint(-165,-87);tm1=t+rng.randint(-135,-49);tm2=t+rng.randint(-74,-34)
   tm3=t+rng.randint(-46,-17);tm4=t+rng.randint(-26,15);tm5=t+rng.randint(-3,30)
   tm6=t+rng.randint(20,60);tm7=t+rng.randint(50,100)
   cuts=sorted([tm0,tm1,tm2,tm3,tm4,tm5,tm6,tm7])
   a=rng.gauss(1.72-.27*ix,.28)+rng.choice((0,0,0,0,.49,-.28))
   b=rng.random()
   base=[1.64,3.79,3.034,2.50,1.79,1.31,1.47,1.67] if b<.54 else [1.18,2.97,3.44,2.11,1.45,.94,1.76,1.83]
   for lo,hi,ang in zip(cuts,cuts[1:]+[min(end,t+114)],base):
    l=max(st,lo);h=min(end,hi)
    if h<=l or rng.random()<.41:continue
    D=a+.0225*((l+h)*.5-t)+ang+rng.gauss(0,.34)
    x[l:h]=[axis(D)]*(h-l)
   pool.append(x)
 else:
  # Move the next diagonal transitions as a block, preserving durations.
  for _ in range(270):
   x=rng.choice(orig).copy()
   lo=rng.randrange(max(st,t+48),max(st+1,t+100,end-30));sh=rng.randrange(-16,17,2)
   if rng.random()<.5:x[lo:end]=x[lo+sh:end+sh]
   else:
    n=min(rng.randint(1,18),end-lo);x[lo:lo+n]=[rng.choice(K)]*n
   pool.append(x)
 def score(res):
  if not res.get('ball')or res['lives']!=6 or res['energy']<5760+ix*75:return
  tr=[(i,b,en)for i,b,_,en,*_ in res['trace']if b]
  if not tr:return
  got=True;near=None;hit=None
  if st<t+22:
   k=next(((i,b)for (j,z,e),(i,b,en) in zip(tr,tr[1:]) if en>e+80 and i<t+99 and math.dist(b['position'],goal)<3.75),None)
   if not k:return
   hit,near=k
  tail=[]
  for i,b,e in tr:
   if i<min(t+105,end-77)or i<end-(136 if m<=2 else 214):continue
   q=b['position']+b['velocity']
   a,h,v,u,r=phase(q);D=q[1]-h
   if not 3.22<r<4.65 or abs(D)>1.27 or v<5.94:return
   tail.append([h,v,r,D,u,q[4]])
  if not tail:return
  h0,V,R,D,U,G=zip(*tail)
  q=pose(res);ang,h,v,u,r=phase(q)
  span=h-(H+.573*1.7-7.2+(end-t)*.0138)
  if span<-1.8 or (v<7.4 or r<3.4 or r>4.53):return
  d=q[1]-h
  if abs(d)>1.05:return
  # Measure the forward phase at a fixed frame. Instantaneous vertical motion on a polygon vertex can mislead.
  def avg(L):return sum(L)/len(L)
  N=min(13,len(V));cur=.54*avg(V[-N:])+.28*v+.18*avg(V)
  power=avg([a/b for a,b in zip(V,R)])
  risk=.069*max(0,-min(D)-.87)+.11*max(0,abs(u)-2.3)+.091*max(0,-.41-q[4])+.123*max(0,q[4]-4.06)+.026*abs(d)+.1*max(0,abs(d)-.71)
  risk+=.127*max(0,11.08-v)**2+.108*max(0,10.13-min(V[-N:]))**2
  impact=.018*max(0,-min(G)-2.21)+.026*max(0,max(G)-4.9)+.03*max(0,max(map(abs,U))-2.77)
  pmean=avg(h0)
  wt=[.095,.035,.183,.067,.055,.11,.08,.033][prof]
  merit=.72*h+.28*pmean+wt*cur-risk-impact
  if prof==1:merit+=.093*power+.13*(4.14-avg(R))
  if prof==2:merit+=.076*min(V[-N:])+.14*power
  if prof==3:merit+=.02*max(G)+.11*power-.072*abs(u)+.18*min(0,d+.4)
  if prof==4:merit+=.236*power-.063*max(0,-min(G))
  if prof==5:merit+=.048*min(V)-.099*abs(d)-.071*abs(4.1-r)
  if prof==6:merit+=.148*(4.-avg(R))+.182*power-.071*abs(avg(D)+.33)
  if prof==7:merit+=.112*max(0,h-H+6.1)-.033*max(0,abs(d)-.21)
  key=[round(v*28),round(h*251),round(u*12),round(d*82),round(q[4]*16),round(cur*77)]
  return -merit,True,key,pose(res),[round(z,5)for z in [h,cur,r,d,u,v,power,span]],hit,res['energy']
 first=max(st,t-115 if st<t+26 else end-221)
 dirs=(10,10,10,9,9,9,5,5,5,6,6,6,1,2,4,8,0)
 tune(p,pool,tag,end,score,n0=max(693,len(pool)+38),n=232,gens=g,keep=86,goal=188,trace=first,stride=4 if m<=2 else 6,allowed=dirs,nudge=(28,21,19,23,24,21,24)[m])
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
