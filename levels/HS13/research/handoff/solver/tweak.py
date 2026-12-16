"""Fine and coarse edits around a working route. Bytes always denote actual game inputs
in the space chosen by the launcher. Supports exact input pauses via +256 in the probe.
"""
from arc import *
dirs=(1,1,1,5,9,5,9,2,10,6,4,8,0)
def parents(seed,pr,st):
 x=get(seed)
 ps=[x]
 if pr and (W/(pr+'.json')).exists():
  for j in range(len(json.loads((W/(pr+'.json')).read_bytes()))):
   path=W/f'{pr}{j}.tas'
   if not path.exists():continue
   q=load(path)
   if q[:st]==x[:st]:ps.append(q)
 return ps
def coded(x):return [256*i+k for i,k,n in runs(x)]
def unfold(o,n):
 x=bytearray(n)
 for j,u in enumerate(o):
  a,k=divmod(u,256);b=o[j+1]//256 if j+1<len(o) else n
  x[a:b]=bytes([k])*(b-a)
 return x
def tune(p,pool,tag,end,score,n0=512,n=224,gens=18,keep=53,goal=10000,trace=None,stride=8,allowed=dirs,mutable=None,nudge=34,wit=None):
 st=p.start;N=end-st
 lo,hi=mutable if mutable else (st,end)
 lo=max(0,lo-st);hi=min(N,hi-st)
 assert hi>lo and all(q[:st]==p.seed[:st]for q in pool)
 start=[coded(bytes(q[st:end]))for q in pool]
 first=list(reversed(start));delta=max(1,nudge)
 def mutate(o,wide=False):
  z=unfold(o,N)
  for _ in range(rng.choice((1,1,1,1,2,2,2,3,4) if not wide else (1,2,3,5,7))):
   v=rng.random()
   d=rng.choice((-1,1))*rng.randint(1,rng.choice((2,4,10,delta) if not wide else (8,delta,delta*2)))
   borders=[i//256 for i in o[1:] if lo<=i//256<=hi]
   if v<.49 and borders:
    t=rng.choice(borders);u=min(hi,max(lo,t+d))
    if d>0:z[t:u]=bytes([z[t-1]])*(u-t)
    elif t<len(z):z[u:t]=bytes([z[t]])*(t-u)
   elif v<.64 and borders:
    t=max(lo,min(hi-1,rng.choice(borders)))
    if d>0:
     d=min(d,hi-t);z[t:hi]=bytes([z[max(t-1,0)]])*d+z[t:hi-d]
    else:
     d=min(-d,t-lo);z[t-d:hi]=z[t:hi]+bytes([z[hi-1]])*d
   elif v<.70 and len(start)>1:
    t=rng.randrange(lo,hi)
    alt=unfold(rng.choice(start),N)
    z[t:hi]=alt[t:hi]
   else:
    t=rng.randrange(lo,hi)
    e=min(hi,t+abs(d))
    if v>.95 and borders and not wide:
     t=min(hi-1,rng.choice(borders));e=next((b for b in borders if b>t),hi)
    z[t:e]=bytes([rng.choice(allowed)])*(e-t)
  return coded(z)
 def sample():
  if first:return first.pop()
  return mutate(rng.choice(start),True)
 def make(o):return [[st+j//256,st+k//256,256+j%256]for j,k in zip(o,o[1:]+[N*256])]
 return evolve(p,make,sample,mutate,score,tag,pool[0],n0,n,gens,keep,goal,end+1 if trace is None else trace,stride,end,wit)
def sample_at(tr,flag):
 return [(i,k)for i,k,*_ in tr if k and flag(i,k)]
def touched(r,target):
 tr=r['trace']
 return any(t[3]-q[3]>=93 and t[1] and math.dist(t[1]['position'],target)<3.55 for q,t in zip(tr,tr[1:]))
def nearest(tr,dest):
 return min(((math.dist(k['position'],dest),i,k)for i,k,*_ in tr if k),default=(999,0,None))
