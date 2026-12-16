"""Fast rail rebound. Shape the launch on the middle rail and the spin on the outside rail.
Track an actual pickup event rather than the camera or a proxy height alone."""
from side41 import *
def run(seed,tag,start,prior,arrive,mode=0,g=21,donors='-',twist=0):
 st,t,m,g,bias=map(int,(start,arrive,mode,g,twist));p=Probe(st,seed,nt);base=p.seed;end=t+84
 pool=parents(seed,prior,st)[:62]
 if donors!='-':
  for token in donors.split(','):
   k,v=token.split(':');dy=int(v)-t
   a=get(k)
   for shift in range(-36,38,4):
    q=base.copy();e=dy+shift
    q[st:end]=a[st+e:end+e];pool.append(q)
 if m==0:
  for _ in range(460):
   q=rng.choice(pool[:26]).copy()
   j=t-rng.randrange(165,231,2)
   # Combined keys give full thrust along each component.
   a=j+rng.randrange(-49,42,2)
   b=j+rng.randrange(-10,17,2)
   z=t+rng.randrange(-21,23,2)
   for l,r,k in ((st,min(a,b),rng.choice((8,8,8,8,10,0))),(min(a,b),max(a,b),10 if a<b else 4),(max(a,b),z,6),(z,t+12,rng.choice((4,5,6))),(max(z,t+12),end,4)):
    if r>max(l,st):q[max(l,st):r]=[k]*(r-max(l,st))
   pool.append(q)
 def score(r):
  if not r.get('ball')or r['lives']!=5 or r['energy']<4105:return
  tr=[(j,*k['position'],*k['velocity'])for j,k,*_ in r['trace']if k]
  if not tr:return
  near,h=min((math.dist(a[1:4],B),a[0])for a in tr)
  hit=near<3.10 and r['energy']>=4220 and touched(r,B)
  x,y,z,u,v,w=pose(r)
  kick=max((a for a in tr if a[0]<t+33 and a[3]>-1125.63),key=lambda a:a[5],default=tr[-1])
  j,X,Y,Z,U,V,W=kick;V=max(0,V)
  T=math.log1p(.075*V)/1.5;F=(1.-math.exp(-1.5*T))/1.5
  apex=Y+(V-20*T)/1.5-.029
  dx=X-B[0]+U*F;dz=Z-B[2]+W*F
  F1=(T-F)*14.43
  # Lateral reachability at the apex; preserve maximum forward impulse where possible.
  low=max(0,abs(dx)-F1);side=max(0,abs(dz)-F1)
  pay=B[1]-apex-3+.119*low**2+.147*side**2+.028*abs(dx+F1)+.015*abs(dz)+.013*max(0,7.6-U)
  early=tr[:max(1,(len(tr)*2)//3)]
  def rank(a):
   i,P,Q,R,A,G,H=a
   return .099*abs(P+509.22)+.52*abs(Q+290.29)+.73*abs(R+1124.89)+.083*max(0,9.9-A)+.068*max(0,G+4.28)+.16*max(0,9.67-H)+.0017*abs(i-t)
  aim,d=min((rank(a),a)for a in early)
  c0=pay+.118*aim+.101*(near-3)+.00039*abs(j-t)
  c1=(near-3)+.204*pay+.023*aim+.00031*abs(j-t)
  if m==0:val=(.75*c0+.25*c1 if bias<1 else .46*c0+.54*c1)+.009*max(0,8.8-d[4])
  elif m==1:val=c0*.52+c1*.48
  elif m==2:val=c1
  else:val=near-3+.014*pay+.00045*(j-t)
  if hit:val=-26-.14*(x+503)-.08*u+.027*abs(w)+.028*abs(z-B[2])+.5*max(0,-291.72-y)+.0018*(h-t)
  key=[round(a*b)for a,b in zip(kick,[.4,8,45,46,8,27,10])]+[round(x*8),round(z*10),round(u*7)]
  return val,hit,key,pose(r),h,round(near,6),[round(a,4)for a in kick],r['energy'],[round(a,4)for a in d]
 keys=(6,6,6,6,6,6,6,4,4,4,2,2,8,8,10,1,5,0)
 tune(p,pool,tag,end,score,n0=max(427,len(pool)+72),n=182,gens=g,keep=65,goal=24,trace=t-54,stride=2,allowed=keys,mutable=(st,[t-63,t-15,t+8,t+52][m]),nudge=[28,21,13,9][m])
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
