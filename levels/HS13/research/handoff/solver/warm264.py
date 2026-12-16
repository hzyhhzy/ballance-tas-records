"""Run a search over the effective even direction samples of a 264 Hz movie.
Usage via step.py: warm264 reference_lead cap donors search_script.py ...
All ESC taps must remain in the fixed prefix or later suffix. Span is [start,end).
Mutations preserve full key pairs, include translating short input runs and
adding opposite impulses, and use historical inputs as steering guides.
"""
import runpy,sys,os
import tweak as tw
from tweak import *
from inspect import signature
from fps264 import check
def tune_pairs(p,pool,tag,end,score,n0=512,n=224,gens=18,keep=53,goal=10000,trace=None,stride=8,allowed=dirs,mutable=None,nudge=34,wit=None):
 st=p.start; first=(st+1)//2*2
 lo,hi=mutable if mutable else (st,end)
 N=(end-first+1)//2;lo=max(0,(lo-first+1)//2);hi=min(N,(hi-first+1)//2)
 assert 0<=lo<hi<=N and all(q[:st]==p.seed[:st]for q in pool)
 if cap:
  n=max(n,cap);keep=max(keep,cap//3)
  n0=min(n0,max(355,cap*3));n=min(n,cap);keep=min(keep,max(28,cap*3//7))
 delta=max(2,nudge//2)
 base=pool[0]
 if first>=st and sum(bool(k&128) for k in base[:st])%2:raise ValueError('ESC in progress')
 def clean(q):return bytes(k&15 for k in q[first:end:2])
 init=list(dict.fromkeys(map(clean,pool)))
 # Add partial suffixes at the equivalent point in earlier good runs. Keep the live prefix and all physical pauses.
 for src in donors:
  if src=='-':continue
  file,offset,side=src.split(':');offset=round(int(offset)/2)*2;side=int(side)
  ref=tw.get(file)
  for j,dj in enumerate((0,-1,1,3,-3,5,-5,8,-8,11,-11,15,-15,21,-21,27,-27)):
   dt=offset+dj*2
   if first+dt<0 or end+dt>len(ref):continue
   raw=ref[first+dt:end+dt:2]
   if max(raw)>15:continue
   if side==1:other=bytes(raw)
   else:other=bytes((k&3)|((k&4)<<1)|((k&8)>>1)for k in raw)
   for cut in [lo,(lo*2+hi)//3,(lo+hi)//2,(lo+hi*2)//3,(lo+hi*4)//5]:
    x=init[j%min(len(init),13)]
    init.append(x[:cut]+other[cut:hi]+x[hi:])
 if shift is not None:
  ref=tw.get(os.environ.get('HS264_REF','sprintQ264'))
  # Shift by an integer number of effective samples.
  for j,d in enumerate([0,1,-1,2,-2,4,-4,7,-7,11,-11,17,-17,24,-24,34,-34]):
   dt=2*(round(shift/2)+d)
   if first+dt<0 or end+dt>=len(ref):continue
   other=bytes(k&15 for k in ref[first+dt:end+dt:2])
   for cut in [lo,(lo+hi)//2,lo+(hi-lo)*2//3]:
    x=init[j%min(len(init),13)]
    init.append(x[:cut]+other[cut:hi]+x[hi:])
 init=list(dict.fromkeys(init))
 cache={b:tuple(i for i,k,n in runs(b)if lo<=i<=hi and i)for b in init}
 ordered=init.copy();ordered.reverse()
 def mutate(old,wide=False):
  z=bytearray(old)
  if old not in cache:cache[old]=tuple(i for i,k,n in runs(old)if lo<=i<=hi and i)
  borders=cache[old]
  for _ in range(rng.choice((1,1,1,1,1,2,2,3,4) if not wide else (1,2,3,4,7))):
   v=rng.random();t=rng.randrange(lo,hi)
   d=rng.choice((-1,1))*rng.randint(1,rng.choice((1,2,4,delta) if not wide else (4,delta,delta*2)))
   if v<.28 and borders:
    t=rng.choice(borders);u=min(hi,max(lo,t+d))
    if d>0:z[t:u]=bytes([z[t-1]])*(u-t)
    elif t<len(z):z[u:t]=bytes([z[t]])*(t-u)
   elif v<.415 and borders:
    t=min(hi-1,rng.choice(borders))
    if d>0:
     d=min(d,hi-t);z[t:hi]=bytes([z[max(t-1,0)]])*d+z[t:hi-d]
    else:
     d=min(-d,t-lo);z[t-d:hi]=z[t:hi]+bytes([z[hi-1]])*d
   elif v<.555 and borders:
    t=rng.choice(borders);e=next((b for b in borders if b>t),hi)
    if t>=e:continue
    d=int(rng.choice((-1,1))*rng.randint(1,rng.choice([1,2,3,6,delta])))
    # Move a short run without adding or removing any impulses on either axis.
    if d>0:
     q=min(hi,e+d);z[t:q]=z[e:q]+z[t:e]
    else:
     a=max(lo,t+d);z[a:e]=z[t:e]+z[a:t]
   elif v<.755 and hi-lo>=3:
    m=rng.choice((1,1,1,2,2,3,4,6));gap=rng.choice((0,0,0,1,1,2,4,6,10,15,24))
    seq=(1,-1,-1,1)if rng.random()<.16 else (1,-1)
    L=m*len(seq)+gap*(len(seq)-1)
    if L>hi-lo:continue
    if borders and rng.random()<.46:t=rng.choice(borders)+rng.randint(-8,8)
    t=max(lo,min(hi-L,t));bits=3 if z[t]&12 and not z[t]&3 else 12 if z[t]&3 and not z[t]&12 else rng.choice((3,12))
    f,b=(1,2)if bits==3 else(4,8)
    if rng.getrandbits(1):f,b=b,f
    for ix,key in enumerate(seq):
     j=t+ix*(m+gap)
     for l in range(j,j+m):z[l]=(z[l]&~bits)|(f if key>0 else b)
   elif v<.82 and len(init)>1:
    alt=rng.choice(init);z[t:hi]=alt[t:hi]
   else:
    e=min(hi,t+abs(d))
    if v>.96 and borders and not wide:
     t=min(hi-1,rng.choice(borders));e=next((b for b in borders if b>t),hi)
    z[t:e]=bytes([rng.choice(allowed)&15])*(e-t)
  assert len(z)==N
  return bytes(z)
 def sample():
  if ordered:return list(ordered.pop())
  return list(mutate(rng.choice(init),True))
 def make(o):
  return [[first+2*i,min(end,first+2*(i+n)),256+k]for i,k,n in runs(o)]
 # Hold the same key on both physical half steps. Never normalize outside the searched interval.
 print('paired',tag,first,end,len(init),n,gens,flush=True)
 return evolve(p,make,sample,lambda x:list(mutate(bytes(x))),score,tag,base,n0,n,gens,keep,goal,end+1 if trace is None else trace,stride,end,wit)
if __name__=='__main__':
 assert os.getenv('HS_FPS')=='264'
 shift=None if sys.argv[1]=='-' else int(sys.argv[1]);cap=int(sys.argv[2]);donors=sys.argv[3].split(',');sys.argv=sys.argv[4:]
 tw.tune=tune_pairs
 runpy.run_path(str(Path(__file__).resolve().parent/sys.argv[0]),run_name='__main__')
