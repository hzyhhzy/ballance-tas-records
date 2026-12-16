"""Measure actual angular progress over several quadrants. Use only paired controls.
Select the first part of each sequence by the best ensuing motion across a rolling horizon.
"""
from fastcoil5 import *
def run(seed,tag,st,end,step=168,follow=280,n=144,gens=9,mode=0,noise=265):
 st,end,step,follow,n,gens,mode,noise=map(int,(st,end,step,follow,n,gens,mode,noise))
 assert not((st|end|step|follow)&1)
 rg=random.Random(noise);p=Probe(st,seed,nt);x=p.seed.copy();K=(10,9,5,6);dirs=(4,6,2,10,8,9,1,5)
 begin=st;hist=[];H0=None
 while st<end:
  cur=pose(p.ask([dict(limit=st+1,ranges=edits(x,st,st+1),pose=True)])[0])
  a,h,v,u,r=phase(cur);s=a*2/math.pi;ix=math.floor(s)
  if H0 is None:H0=h
  N=step if end-st>step+70 else end-st
  look=min(follow,end-st-N+136)
  L=(N+look)//2
  # Follow the best control sequence from the last window, and add phase-locked variants.
  base=bytes(x[st:st+2*L:2]);pop=[];seen=set()
  def sample(wide):
   z=rg.random()
   target=rg.choice((32.22,32.41,32.07,31.89,32.75,32.4))if not wide else rg.uniform(28.6,34.8)
   qtr=rg.gauss(target,.47 if not wide else .93)
   lag=min(8.8,2.73*(13.25-v))+rg.gauss(-.58,2.12 if not wide else 5.35)
   dur=rg.choice([0,0,0,0,1,2,3,4]if not wide else [-7,-4,-3,-2,-1,0,1,2,3,5,7])
   shifts=[rg.gauss(0,1.21)for j in range(rg.choice((1,2,3,4)))]
   cuts=[0]+sorted(max(0,min(L,round(lag+(j+1+ix-s)*qtr+shifts[j%len(shifts)]+rg.gauss(0,.61)))) for j in range(-1,3+L//27))+[L]
   c=bytearray(L)
   for k,(i,j) in enumerate(zip(cuts,cuts[1:])):
    v0=K[(ix+k-1)%4];c[i:j]=bytes([v0])*(j-i)
    if j-i<4:continue
    if dur>0:
     m=min(j,i+dur);c[i:m]=bytes([v0&K[(ix+k-2)%4]])*(m-i)
    elif dur<0:
     m=min(j,i-dur);c[i:m]=bytes([K[(ix+k)%4]])*(m-i)
   if wide and rg.random()<.32:
    i=rg.randint(0,min(L-3,38));j=min(L,i+rg.randint(1,17));b=dirs[round(2*s+2+.062*(i+j)/2+rg.uniform(-1.1,2.4))%8]
    c[i:j]=bytes([b])*(j-i)
   return bytes(c)
  def mutate(old):
   c=bytearray(old)
   for _ in range(rg.choice((1,1,1,2,2,3,4))):
    cuts=[i for i,k,l in runs(c)if i>0];wide=rg.random()<.14
    i=rg.choice(cuts)if cuts and rg.random()<.81 else rg.randint(1,L-1)
    d=rg.randint(1,rg.choice((1,1,1,2,3,4,8)if not wide else (3,5,8,13,18)))
    lo=max(0,i-d);hi=min(L,i+d);z=rg.random()
    if z<.218:c[lo:i]=bytes([c[i]])*(i-lo)
    elif z<.437:c[i:hi]=bytes([c[i-1]])*(hi-i)
    elif z<.56:
     if rg.random()<.5:c[i:]=c[hi:]+bytes([c[-1]])*(hi-i)
     else:c[i:]=(bytes([c[i-1]])*d+c[i:])[:L-i]
    elif z<.68:
     c[lo:hi]=c[i:hi]+c[lo:i]
    elif z<.78 and pop:
     j=rg.randint(i,L);c[i:j]=rg.choice(pop)[1][i:j]
    elif z<.85:
     j=min(L-d,max(0,i+rg.choice((-32,-31,-29,31,32,33,64,65))));c[j:j+d]=bytes([K[(ix+math.floor((s-ix)+j/32)+rg.choice((-1,0,0,1)))%4]])*d
    else:
     b=c[i]&c[i-1]
     if b not in (4,8,1,2)or rg.random()<.46:b=rg.choice(dirs)
     i,j=sorted((i,rg.choice((lo,hi))));c[i:j]=bytes([b])*(j-i)
   return bytes(c)
  def measure(q,tm):
   a2,h2,v2,u2,r2=phase(q);y=q[1];g=q[4]
   d=y-h2;dt=h2-h
   if abs(d)>1.18 or r2<3.22 or r2>4.56 or v2<7.25 or not tm*.0092-.9<dt<tm*.0168+.5:return
   risk=max(0,-.88-d)+.033*max(0,abs(u2)-1.9)+.079*max(0,-g-1.44)+.088*max(0,g-4.2)
   power=max(0,11.3-v2)
   phi=dt+.010*min(0,d)+.004*max(-2,min(g-1.81,1.))
   return [phi,v2,r2,d,g,u2,risk,power]
  targetSpeed=[.063,.026,.132,.084,.021,.061,.011,.028][mode]
  every=32
  for g in range(gens):
   vec=[]
   for at in range(9000):
    if at==0 and not g:c=base
    elif (not g and at<n+160)or not pop or rg.random()<.071:c=sample(rg.random()<(0.68 if mode in(1,2,4,5)else .32))
    else:c=mutate(pop[int(rg.random()**1.54*len(pop))][1])
    if len(c)!=L or c in seen:continue
    seen.add(c);vec.append(c)
    if len(vec)>=(n if g else n+186):break
   commands=[dict(limit=st+2*L,ranges=[[st+2*i,st+2*i+2*amt,k+256]for i,k,amt in runs(c)],pose=True,trace_from=st+N-1,trace_stride=every)for c in vec]
   for c,res in zip(vec,many(p,commands,n=156)):
    if res['lives']!=6 or not res.get('ball') or not res['trace']or any(not l[1]for l in res['trace']):continue
    qs=[b['position']+b['velocity']for _,b,*_ in res['trace']]+[pose(res)]
    vs=[measure(q,min(2*L,N+every*i))for i,q in enumerate(qs)]
    if any(e is None for e in vs):continue
    P,V,R,D,G,U,F,B=zip(*vs)
    q=qs[0];q1=qs[-1]
    n0=min(len(vs),5);last=vs[-n0:]
    gain=.15*P[0]+.42*P[-1]+.26*sum(P[-n0:])/n0+.17*sum(P)/len(P)
    power=.09*V[0]+.15*V[-1]+.76*sum(V[-n0:])/n0
    risk=.51*max(F)+.44*F[-1]+.043*max(B)**2+.046*B[-1]**2
    val=gain+targetSpeed*power-risk
    if mode==1:val+=.084*sum((4.16-j) for j in R)/len(R)
    if mode==2:val+=.12*min(p[1]/p[2] for p in last)
    if mode==3:val-=.11*abs(D[-1])+.016*abs(U[-1])+.055*abs(D[0])
    if mode==4:val+=.22*sum(v/r for v,r in zip(V,R))/len(R)
    if mode==5:val+=.24*sum(min(v/r,3.61)for v,r in zip(V,R))/len(V)+.063*min(V)
    if mode==7:val+=.046*min(V[-n0:])
    pop.append((-val,c,q,q1,power,gain))
   best=[];keys=set();uniq=set();counts={}
   for item in sorted(pop):
    val,c,q,q1,*_=item
    key=tuple(round(z,4)for z in q+q1)
    if key in keys:continue
    k0=tuple(round(z,4)for z in q)
    if counts.get(k0,0)>=6:continue
    keys.add(key);counts[k0]=counts.get(k0,0)+1;best.append(item)
    if len(best)>=51:break
   pop=best
  if not pop:print(tag,'halt',st,phase(cur),flush=True);break
  _,c,q,q1,pw,gn,*_=pop[0]
  x[st:st+2*L]=[k for k in c for _ in range(2)]
  p.advance(st+N,edits(x,st,st+N));st+=N
  az,H,V,U,R=phase(q)
  hist.append([st,q,[az,H,V,U,R],q1,pw,gn,3.6*(st-begin)/max(H-H0,.01)])
  save(x,W/f'{tag}.tas');(W/(tag+'.json')).write_text(json.dumps(hist))
  print(tag,st,*(round(v,4) for v in [H,V,U,R,pw,hist[-1][-1]]),flush=True)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
