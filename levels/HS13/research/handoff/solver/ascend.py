from spiral import *
def loop(p,x,horizon=420,n0=232,n=144,gens=4,tight=False):
 st=p.start
 u=p.ask([dict(limit=st+2,ranges=edits(x,st,st+2),pose=True)])[0]
 start=pose(u);theta,r,v,vr=state(start)
 ps=theta/math.pi*2;J=int(math.floor(ps));end=st+horizon
 count=int(horizon/52)+1
 # Record each scheduled direction change.
 keys=[(10,9,5,6)[j%4] for j in range(J,J+count+2)]
 def sample():
  dt=rng.gauss(59 if v<12 else 57,2.8);lag=rng.uniform(-10,9)
  return sorted(max(st,min(end,2*round((st+(1+j+J-ps)*dt+rng.gauss(0,6)+lag)/2))) for j in range(count))
 def mut(o):
  a=o.copy()
  for _ in range(rng.choice([1,1,2,2,3,4])):
   j=rng.randrange(count);w=rng.randrange(1,12);d=2*rng.randint(-w,w)
   for i in range(j,count if rng.random()<.2 else j+1):
    a[i]=max(st,min(end,a[i]+d))
  return sorted(a)
 def make(o):return [[a,b,k] for a,b,k in zip([st]+o,o+[end],keys) if a<b]
 score=spin_score(start[1]+horizon/75.)
 pop=[];seen=set()
 for g in range(gens):
  opts=[];cs=[]
  while len(opts)<(n if g else n0):
   o=sample() if not pop or rng.random()<.075 else mut(pop[int(rng.random()**2*len(pop))][1])
   if tuple(o) in seen:continue
   seen.add(tuple(o))
   opts.append(o);cs.append(dict(limit=end,ranges=make(o),pose=True))
  for o,r in zip(opts,many(p,cs)):
   q=score(r)
   if q is None:continue
   val,win,u,a,v,b,rv=q
   # Angular distance gives height with less contact noise.
   dt=math.remainder(a-theta-horizon*math.tau/236,math.tau)+horizon*math.tau/236
   theo=start[1]+dt*3.6/math.tau
   val=-.74*theo-.26*u[1]-.103*min(v,14.5)+.05*max(0,14-v)**2+.28*abs(b-4.04)+.12*abs(rv)+.12*abs(theo-u[1])+.28*max(0,.84-u[4])
   if not win:val+=3
   pop.append((val,o,win,u,a,v,b,rv))
  pop.sort();bins=set();sel=[]
  for rec in pop:
   key=tuple(round(i,2) for i in rec[3])
   if key in bins:continue
   bins.add(key);sel.append(rec)
   if len(sel)>=40:break
  pop=sel
 if not pop:return
 y=x.copy()
 for t,w,k in make(pop[0][1]):y[t:w]=[k]*(w-t)
 print(st,end,round(start[1],3),'->',*[round(z,3) for z in pop[0][3]],pop[0][4:],pop[0][1],flush=True)
 return y,pop
