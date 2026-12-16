from tube import *
def cands(tag,count=None):
 return [get(tag+str(i)) for i in range(count or len(json.loads((W/(tag+'.json')).read_text())))]
def reach(p,pool,tag,blocks,end,score,n0=704,n=256,gens=19,keep=56,goal=40,trace=None,stride=10,delta=30,allowed=(6,10,2,2,4,8,1,0),wit=None):
 st=p.start
 same=all(x[:st]==pool[0][:st] for x in pool)
 assert same and p.seed[:st]==pool[0][:st]
 nb=len(blocks)
 def sample():
  ts=[rng.randrange(a,b+1,2) for a,b,l in blocks]
  return [rng.randrange(len(pool))]+sorted(ts)+[rng.choice(l) for a,b,l in blocks]
 def make(o):
  j=o[0];ts=o[1:nb+1]
  return edits(pool[j],st,ts[0])+[[t,u,k] for t,u,k in zip(ts,ts[1:]+[end],o[1+nb:])]
 def mut(o):
  z=o.copy()
  for _ in range(rng.choice([1,1,1,2,2,3])):
   r=rng.random()
   if r<.12 and len(pool)>1:z[0]=rng.randrange(len(pool))
   elif r<.77:
    j=rng.randrange(1,nb+1);z[j]=min(end,max(st,z[j]+rng.choice([-1,1])*rng.randint(1,rng.choice([3,9,delta]))*2))
   else:
    j=rng.randrange(nb+1,nb*2+1)
    z[j]=rng.choice(allowed if rng.random()<.48 else blocks[j-nb-1][2])
  return z[:1]+sorted(z[1:nb+1])+z[nb+1:]
 return evolve(p,make,sample,mut,score,tag,pool[0],n0,n,gens,keep,goal,end+2 if trace is None else trace,stride,end,wit)
