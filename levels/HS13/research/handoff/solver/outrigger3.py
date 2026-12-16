"""Retain downhill speed as the stone line ends. The outer wooden panel is concave until Z 230.
Use inside flatmode. Modes 0 enter the wood, 1 cross last stones, 2 return to middle, 3 roll downhill.
"""
from wind3 import *
def run(seed,tag,st,end,pr='-',mode=0,gens=14,side=1,bias=0):
 st,end,mode,gens,side=map(int,(st,end,mode,gens,side));bias=float(bias)
 p=Probe(st,seed,nt);pool=parents(seed,pr,st);print('parents',len(pool),flush=True)
 out=5 if side>0 else 9;inside=out^12
 def score(r):
  if not r.get('ball')or r['lives']!=4:return
  a,y,z,v,g,w=pose(r);h=y-rampH(z);u=side*v;s=side*(a-X3)
  if mode==0:
   bad=max(0,3.33-s)+.75*max(0,s-6.65)+.4*max(0,abs(u)-4.3)+max(0,-.77-h)
   steer=.08*abs(s-4.6-bias)+.012*abs(u+1.9*(s-4.7))
  if mode==1:
   bad=max(0,3.21-s)+.51*max(0,s-9.58)+.43*max(0,abs(u)-7.2)+max(0,-.9-h)
   steer=.094*abs(s-5.26-bias)+.02*abs(u+.68*(s-4.67))
  if mode==2:
   bad=1.4*max(0,abs(s)-2.6)+.33*max(0,abs(u)-4.6)+max(0,-1.36-h)
   steer=.215*abs(s-.43-bias)+.033*abs(u+1.23*s)
  if mode==3:
   bad=max(0,abs(s)-2.51)+.4*max(0,abs(u)-4.7)+max(0,-1.13-h)
   steer=.063*abs(s-bias)+.026*abs(u)
  if mode==4:
   bad=.62*max(0,abs(s)-6.91)+.52*max(0,abs(u)-6.5)+max(0,-1.09-h)
   steer=.08*abs(s-3.38-bias)+.03*abs(u+.58*(s-3.67))
  cost=z+.282*(14.1+w)-.047*min(6.,g)-.073*h+steer+1.62*bad
  ok=bad<.41 and w<-12.2
  return cost-7*ok,ok,pose(r),round(h,2),r['energy']
 n=end-st
 ref=get('high26a');r0=p.ask([dict(ranges=[],limit=st+1,pose=True)])[0]
 a,y,z,v,g,w=pose(r0)
 eta=int(14341+(281.42-z)*8.83)
 for off in range(-30,34,4):
  q=pool[0].copy();q[st:end]=ref[eta+off:eta+off+n];pool.append(q)
 for j in range(142):
  q=pool[0].copy()
  b,c,d=sorted(rng.randrange(st,end)for u in range(3))
  for l,r in ((st,b),(b,c),(c,d),(d,end)):
   q[l:r]=[rng.choice([inside,inside,inside,out,out,1,1,1,1,1])]*(r-l)
  pool.append(q)
 tune(p,pool,tag,end,score,n0=546,n=185,gens=gens,keep=54,allowed=(1,1,1,1,1,inside,inside,inside,inside,out,out,out,8,4),nudge=45)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
