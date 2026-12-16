"""Advance on the inside face of the fifth-sector spiral, re-evaluating the next half-turn.
Only real input pairs are changed. Compare turns by continuous azimuth, not position alone.
"""
from fastcoil5 import *
import math
def run(seed,tag,st,end,step=106,follow=180,n=157,gens=9,mode=0,noise=187):
 st,end,step,follow,n,gens,mode,noise=map(int,(st,end,step,follow,n,gens,mode,noise))
 assert not(st%2 or end%2 or step%2 or follow%2)
 p=Probe(st,seed,nt);x=p.seed.copy();hist=[];keys=(10,9,5,6);edge=(2,8,1,4)
 rg=random.Random(noise);begin=st;rad0=[3.705,3.82,3.635,3.77,3.95,3.65,3.71,3.615][mode];phi=0.
 wt=[.52,.27,.90,.31,.14,.31,.22,.39][mode]
 def velo(q):
  a,h,t,r,b=phase(q)
  return [a,h,t,r,b,q[1]-h,q[4]]
 first=None
 while st<end:
  start=pose(p.ask([dict(limit=st+1,ranges=edits(x,st,st+1),pose=True)])[0]);z=velo(start)
  if first is None:
   first=z
   print('start',st,*[round(j,3)for j in z],flush=True)
  F=z[0]*2/math.pi;ix=math.floor(F)
  N=step if end-st>=step+60 else end-st
  L=(N+min(follow,end-st-N+108))//2
  base=bytes(x[st:st+2*L:2]);score=[];seen=set()
  def sample():
   # Inward impulses to descend to the lower-radius part of the inner surface.
   gap=max(-.4,min(.52,z[4]-rad0));aim=-min(13,19*gap) if z[3]<1.35 else -6
   lag=rg.gauss(aim,5.2)+min(4.5,2.8*(12.8-z[2]))
   dt=rg.gauss(30.8+3.5*gap+2.42*max(0,11.-z[2]),1.7)
   pts=[0]+sorted(max(0,min(L,round(lag+(j+1+ix-F)*dt+rg.gauss(0,3.55)))) for j in range(-1,L//26+3))+[L]
   c=bytearray(L)
   for k,(i,j)in enumerate(zip(pts,pts[1:])):
    c[i:j]=bytes([keys[(ix+k-1)%4]])*(j-i)
    if j-i>7 and rg.random()<.31:
     m=min(j,i+rg.randint(1,10));c[i:m]=bytes([edge[(ix+k-1)%4]])*(m-i)
   if z[2]<7.8 and rg.random()<.55:
    delta=rg.randrange(14,57);c[:delta]=bytes([rg.choice([keys[ix%4],edge[ix%4],keys[(ix-1)%4],keys[(ix+1)%4]])])*delta
   if gap>.18 and rg.random()<.29:
    i=rg.randint(0,7);j=i+rg.randint(1,14)
    c[i:j]=bytes([keys[(ix+rg.choice((1,1,2)))%4]])*(j-i)
   return bytes(c)
  def mutate(c):
   b=bytearray(c)
   for _ in range(rg.choice((1,1,1,1,2,2,3,3))):
    borders=[i for i,k,l in runs(b)if i>0];pos=rg.choice(borders)if borders and rg.random()<.72 else rg.randint(1,L-1)
    size=rg.randint(1,rg.choice((1,2,3,4,7,11,14)));left=max(0,pos-size);right=min(L,pos+size)
    r=rg.random()
    if r<.23:b[left:pos]=bytes([b[pos]])*(pos-left)
    elif r<.46:b[pos:right]=bytes([b[pos-1]])*(right-pos)
    elif r<.65:
     d=b[pos-1]&b[pos]
     if d not in (1,2,4,8):d=rg.choice(edge)
     i,j=sorted([pos,rg.choice((left,right))]);b[i:j]=bytes([d])*(j-i)
    elif r<.77:
     if rg.random()<.5:b[pos:]=b[right:]+bytes([b[-1]])*(right-pos)
     else:b[pos:]=(bytes([b[pos-1]])*(pos-left)+b[pos:])[:L-pos]
    elif r<.86:
     r=rg.randint(0,L-size);v=b[r:r+size];b[r:r+size]=b[left:left+size];b[left:left+size]=v
    else:b[pos:right]=bytes([rg.choice(keys+edge+(0,))])*(right-pos)
   assert len(b)==L
   return bytes(b)
  def measure(q,t):
   a,h,vt,vr,rad,d,g=velo(q);dtheta=math.remainder(a-z[0]-t*min(.025,(z[2]+.009*t)*.008525),math.tau)+t*min(.025,(z[2]+.009*t)*.008525)
   climb=h-z[1];dev=q[1]-(z[1]+dtheta*.5729578)
   if abs(dev)>1.38 or abs(climb-dtheta*.5729578)>.58 or not(3.27<rad<4.52) or vt<min(7.4,max(-.95,z[2]-.78)) or abs(vr)>6.:return None
   # Keep the radius sustainable between decisions. A single low sample on the way down isn't useful.
   shape=abs(rad-rad0)+.5*max(0.,3.59-rad)
   risk=.06*abs(vr)+.27*max(0.,abs(vr)-1.32)+.18*max(0.,-.01-g)+.21*max(0,g-3.5)+.24*max(0,-.80-dev)
   slow=max(0.,11.68-vt)
   val=-climb-.064*min(13.74,vt)-.192*min(3.63,vt/rad)+.08*slow*slow+wt*shape+risk
   if mode in (3,5,6,7):val-=.058*dev+.029*g
   return val,dtheta,dev,rad,vt,vr,g
  stride=max(16,N//2)
  for gen in range(gens):
   tests=[];cand=[]
   for at in range(6000):
    if not gen and not at:c=base
    elif not gen and at<193 or rg.random()<.073:c=sample()
    elif not gen or not score:c=mutate(base)
    else:c=mutate(score[int(len(score)*rg.random()**1.61)][1])
    if c in seen:continue
    seen.add(c);cand.append(c)
    tests.append(dict(limit=st+2*L,ranges=[[st+2*i,st+2*i+2*l,v+256]for i,v,l in runs(c)],pose=True,trace_from=st+N-1,trace_stride=stride))
    if len(tests)>=(n if gen else n+121):break
   for c,r in zip(cand,many(p,tests)):
    if r['lives']!=6 or not r.get('ball') or not r['trace'] or any(not u[1]for u in r['trace']):continue
    qs=[k['position']+k['velocity']for _,k,*_ in r['trace']]+[pose(r)]
    ms=[measure(q,min(N+i*stride,2*L))for i,q in enumerate(qs)]
    if any(m is None for m in ms):continue
    a,b=ms[0],ms[-1]
    val=.19*a[0]+.46*b[0]+.35*sum(m[0]for m in ms)/len(ms)
    strength=sum((m[3]-rad0)**2 for m in ms)/len(ms)
    if mode in (2,5):val+=.51*strength
    if mode in (6,7):val-=.06*sum(m[4]/m[3]for m in ms)
    score.append((val,c,qs[0],qs[-1],a,b))
   best=[];uniq=set();bins={}
   for el in sorted(score):
    ix0=tuple(round(d,4)for d in el[2]+el[3])
    if ix0 in uniq:continue
    key=tuple(round(d*v)for d,v in zip(el[4][3:],(12,3,2,1)))
    if bins.get(key,0)>=10:continue
    bins[key]=bins.get(key,0)+1;uniq.add(ix0);best.append(el)
    if len(best)>=49:break
   score=best
  if not score:
   print('no stable continuation',st,z,flush=True);break
  top=score[0];_,c,q,q1,a,b=top
  x[st:st+2*L]=[k for k in c for _ in range(2)]
  p.advance(st+N,edits(x,st,st+N));st+=N
  phi+=a[1];period=(st-begin)*math.tau/max(.1,phi)
  hist.append((st,q,phase(q),top[0],q1,phi,period))
  save(x,W/f'{tag}.tas');(W/(tag+'.json')).write_text(json.dumps(hist))
  print(tag,st,*[round(y,3)for y in velo(q)[1:]],round(period,2),flush=True)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
