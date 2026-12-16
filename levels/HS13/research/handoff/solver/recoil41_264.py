"""Trade the first rail pickup time for speed on the reversal at a common frame.
Use the approach from the old short pair as the initial target, then search the clock."""
from side41 import *
def run(seed,tag,st,pr,eta,mode=0,gens=23,focus=0):
 st,eta,mode,gens,focus=map(int,(st,eta,mode,gens,focus))
 end=eta+[118,106,123,151,163,169][mode]
 p=Probe(st,seed,nt);pool=parents(seed,pr,st);di=1-2*focus
 P=[A,B][focus];inner=1+focus;outer=inner^3
 def score(r):
  if not r.get('ball')or r['lives']!=5:return
  tr=[u for u in r['trace']if u[1]];d,t,k=nearest(tr,P)
  if not k:return
  hit=touched(r,P)
  def first(u):
   x,b,z,v,g,w=u['position']+u['velocity']
   return .33*abs(x+516.6)+.63*abs(b+289.74)+.5*abs((z-Z4)*di-1.1)+.091*max(0,14.15-v)+.16*max(0,10.95+w*di)+.079*max(0,g+8.59)
  def near(u):
   x,b,z,v,g,w=u['position']+u['velocity']
   return .42*abs(x+509.54)+.64*abs(b+290.02)+.92*abs((z-P[2])*di-.37)+.073*abs(v-10.3)+.22*max(0,7.16-g)+.081*abs(w*di+3.82)
  q,i,l=min((near(a),f,a)for f,a,*_ in tr)
  s,j,m=min((first(a),f,a)for f,a,*_ in tr)
  x,b,z,v,g,w=k['position']+k['velocity'];a,h,c,u,y,V=pose(r)
  # Estimate distance still needed to reach the farthest useful point on this rail.
  dx=(c-Z4)*di+3.98
  ready=.148*(a+514)+.069*(u+9.)+.47*max(0,abs(dx)-.53)+.121*abs(V)+.5*max(0,-289.89-h)
  carry=.046*max(0,v)+.016*abs(w)+.003*(t-eta)
  if mode==0:cost=.21*s+.74*q+.42*d+.003*(t-eta)-.08*hit
  elif mode==1:cost=.66*d+.35*q+.015*s+.6*carry+.023*ready-.25*hit
  elif mode==2:cost=d+.086*q+.009*min(6,s)+.24*carry+.062*ready-.7*hit
  else:cost=d+.027*q+.01*ready+.06*carry
  if hit and mode>=2:
   cost=-20+ready+.38*carry+.016*abs(w)+.001*abs(i-eta+26)-.015*min(4,g)
  fmt=lambda q:[round(a,5)for a in q['position']+q['velocity']]
  return cost,bool(hit),fmt(r['ball'] if mode>=3 else l),i,fmt(l),t,round(d,6),fmt(k),j,fmt(m),fmt(r['ball']),r['energy']
 if mode in (0,1,2):
  donor=get('refSX');d=35000-eta
  from map264 import off240
  d=off240(31577-536)-eta
  if focus:donor=[(a&~3)|((a&1)<<1)|((a&2)>>1)for a in donor]
  for off in range(-35,37,2):
   for t in (st,max(st,eta-214),max(st,eta-110),max(st,eta-55)):
    q=pool[0].copy();k=d+off;q[t:end]=donor[t+k:end+k];pool.append(q)
  for _ in range(196):
   q=rng.choice(pool[:27]).copy()
   i=rng.randint(max(st,eta-144),eta-39);j=rng.randint(max(i,eta-55),eta-14);h=rng.randint(j+1,eta+25)
   q[i:j]=[rng.choice((4,4+inner,4+inner,4+inner,inner))]*(j-i)
   q[j:h]=[rng.choice((8,8,8,8+inner,8+outer,inner))]*(h-j)
   q[h:end]=[8]*(end-h);pool.append(q)
 tune(p,pool,tag,end,score,n0=663,n=192,gens=gens,keep=68,trace=max(st,eta-155),stride=4 if mode<=2 else 3,allowed=(4,4,4+inner,4+inner,4+outer,8,8,8,8+inner,8+outer,inner,outer,0),mutable=(st,eta+[20,42,78,110,151,169][mode]),nudge=(44,36,24,18,16,13)[mode])
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
