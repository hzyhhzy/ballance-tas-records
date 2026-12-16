from tweak import *
X3=-724.1638
def rampH(z):return -156.4+.06992*(z-526.0)
def init(seed='sec2',tag='entry31',st=12062,end=12698,gens=32,side=1,pr=''):
 st=int(st);end=int(end);gens=int(gens);side=int(side)
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 out=5 if side>0 else 9;inside=out^12
 print('parents',len(pool),flush=True)
 def score(r):
  if not r.get('ball')or r['lives']!=4:return
  a,y,z,v,vy,w=pose(r)
  h=y-rampH(z);s=side*(a-X3);u=side*v
  err=.469*(z-463.2)+.069*abs(s-3.72)+1.36*max(0,s-4.04)+.021*abs(u+2.4*(s-3.8))+.143*(14+w)+.141*max(0,-.53-h)-.016*min(4,vy)+1.89*max(0,-.87-h)+.69*max(0,3.32-s)+.5*max(0,abs(s+.069*u-3.76)-.38)
  ok=3.36<s<4.125 and h>-1.0 and abs(u)<4 and w<-12.8
  if ok:err-=6
  return err,ok,pose(r),round(h,2),r['energy']
 ref=get('pass1') if False else None
 for i in range(17):
  q=p.seed.copy();q[st:end]=[1]*(end-st)
  n=end-177+i*6;m=n+61+i%4*6
  q[n:m]=[out]*(m-n);q[m:end]=[inside]*(end-m);pool.append(q)
 tune(p,pool,tag,end,score,n0=722,n=262,gens=gens,keep=60,allowed=(1,1,1,1,5,5,9,9,5,9,4,8),nudge=47)
 p.close()
if __name__=='__main__':init(*sys.argv[1:])
