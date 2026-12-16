"""Plan successive half revolutions using velocity, swept phase and measured follow-through when selecting the next branch."""
from fastcoil5 import *
def run(seed,tag,st,end,step=122,follow=142,n=140,gens=6,alpha=.142,noise=1):
 st,end,step,follow,n,gens,noise=map(int,(st,end,step,follow,n,gens,noise));alpha=float(alpha);rng.seed(4903+noise)
 assert not(st%2 or end%2 or step%2 or follow%2)
 p=Probe(st,seed,nt);x=p.seed.copy();hist=[];keys=(10,9,5,6)
 def evalq(q):
  a,h,v,u,r=phase(q);g=q[4];dy=q[1]-h
  if not 3.33<r<4.63 or abs(dy)>1.165 or v<8.62:return 999
  return -h-.033*dy+.019*abs(u)+.048*abs(dy)+.115*abs(r-4.074)+.089*max(0,.4-g)+.053*max(0,g-3.6)+.155*max(0,11.73-v)**2-alpha*min(v,13.92)
 while st<end:
  start=pose(p.ask([dict(limit=st+1,ranges=edits(x,st,st+1),pose=True)])[0]);z=phase(start)
  F=z[0]*2/math.pi;ix=math.floor(F);N=step if end-st>=step+61 else end-st
  L=N+min(follow,end-st-N+74)
  L//=2
  base=bytes(x[st:st+2*L:2]);score=[];seen=set()
  def sample():
   lag=rng.gauss(-.6,3.7)+min(4.3,2.53*(13.2-z[2]));dt=rng.gauss(32.59,.94)
   pts=[0]+sorted(max(0,min(L,round(lag+(j+1+ix-F)*dt+rng.gauss(0,2.26)))) for j in range(-1,L//26+3))+[L]
   c=bytearray(L)
   for k,(i,j)in enumerate(zip(pts,pts[1:])):
    c[i:j]=bytes([keys[(ix+k-1)%4]])*(j-i)
   return bytes(c)
  def mutate(c):
   b=bytearray(c)
   for _ in range(rng.choice((1,1,1,1,2,2,3,3))):
    changes=[i for i,k,l in runs(b) if i>0]
    pos=rng.choice(changes)if changes and rng.random()<.82 else rng.randint(1,L-1)
    amount=rng.randint(1,rng.choice((1,2,3,4,7,11)))
    left=max(0,pos-amount);right=min(L,pos+amount)
    h=rng.random()
    if h<.285:b[left:pos]=bytes([b[pos]])*(pos-left)
    elif h<.57:b[pos:right]=bytes([b[pos-1]])*(right-pos)
    elif h<.74 and changes:
     d=b[pos-1]&b[pos]
     if d not in (1,2,4,8):d=rng.choice((1,2,4,8))
     i,j=sorted([pos,rng.choice((left,right))]);b[i:j]=bytes([d])*(j-i)
    elif h<.87:
     if rng.random()<.5:b[pos:]=b[right:]+bytes([b[-1]])*(right-pos)
     else:b[pos:]=bytes([b[pos-1]])*(pos-left)+b[pos:L-(pos-left)]
    else:b[pos:right]=bytes([rng.choice((6,10,9,5,2,1,4,8,0))])*(right-pos)
   return bytes(b)
  for gen in range(gens):
   tests=[];cand=[]
   for at in range(5000):
    if not gen and not at:c=base
    elif not gen and at<153 or rng.random()<.072:c=sample()
    elif not gen or not score:c=mutate(base)
    else:c=mutate(score[int(len(score)*rng.random()**1.67)][1])
    if c in seen:continue
    seen.add(c);cand.append(c)
    tests.append(dict(limit=st+2*L,ranges=[[st+2*i,st+2*i+2*l,v+256]for i,v,l in runs(c)],pose=True,trace_from=st+N-1,trace_stride=follow+100))
    if len(tests)>=(n if gen else n+127):break
   for c,r in zip(cand,many(p,tests)):
    if r['lives']!=6 or not r.get('ball') or not r['trace']or not r['trace'][0][1]:continue
    k=r['trace'][0][1];q=k['position']+k['velocity'];q1=pose(r)
    v=evalq(q);w=evalq(q1)
    if max(v,w)>985:continue
    angle,h,t,u,r0=phase(q);_,h1,t1,u1,r1=phase(q1)
    if abs(h-z[1]-N*.01363)>.9 or abs(h1-h-(2*L-N)*.01363)>.78:continue
    val=.78*w+.22*v
    score.append((val,c,q,q1,v,w))
   best=[];uniq=set()
   for el in sorted(score):
    ix0=tuple(round(d,4)for d in el[2]+el[3])
    if ix0 in uniq:continue
    uniq.add(ix0);best.append(el)
    if len(best)>=42:break
   score=best
  if not score:raise ValueError((st,z))
  # Rerank leading prefixes by their good continuations, avoiding a lucky single velocity sample.
  f0=.50 if N+st==end else .28
  top=min(score,key=lambda t:t[4]*f0+t[5]*(1-f0));_,c,q,q1,*_=top
  x[st:st+2*L]=[k for k in c for _ in range(2)]
  p.advance(st+N,edits(x,st,st+N));st+=N
  hist.append((st,q,phase(q),top[0],q1))
  save(x,W/f'{tag}.tas');(W/(tag+'.json')).write_text(json.dumps(hist))
  print(st,*[round(e,4)for e in phase(q)],flush=True)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
