"""Roll along a high-speed slope in even half-step pairs. Correct the next pulse using committed and preview progress."""
"""Use straight-line preview to tune paired side impulses along the long descents.
The only committed changes are to directional keys. Compare predicted and native progress at the end."""
from wind3 import *
def run(seed,tag,st,end,axis=3,adv=141,look=275,gens=7,n=151,noise=73,bias=0,xgoal=.17,refend=0,reset=1):
 st,end,axis,adv,look,gens,n,noise,bias=map(int,(st,end,axis,adv,look,gens,n,noise,bias))
 xgoal=float(xgoal);refend=int(refend);rng.seed(noise);p=Probe(st,seed,nt);x=p.seed.copy();offspring=[];start=st;hist=[];t0=time.perf_counter()
 main,plus,minus=(4,6,5)if axis==4 else(1,5,9)
 def pos(q):
  a,b,c,u,g,w=q
  if axis==4:return a,c+1138.12,u,w,b+295.50+.052408*(a+400.),g
  return -c,a-X3,-w,u,b-rampH(c),g
 assert not(st%2 or end%2 or adv%2 or look%2) and end>st
 if int(reset):x[st:end]=[main]*(end-st)
 else:assert all(k<16 for k in x[st:end])
 lives=6 if axis==4 else (5 if st>=22100 else 4)
 ref=p.ask([dict(ranges=[],trace_from=start,trace_stride=1,limit=end,pose=True)])[0]
 ref={i:pos(b['position']+b['velocity'])for i,b,*_ in ref['trace']if b}
 while st<end:
  m=min(st+adv,end);lim=min(st+look,end)
  if lim==end:m=end
  keep=m-st;N=(lim-st)//2;last=(0.,xgoal,14.4,0.,.02,0.)
  base=bytes(x[st:lim:2]);plain=bytes([main])*N;pop=[];seen=set()
  def score(q,f):
   a,b,v,u,h,g=pos(q)
   if axis==4:width=8.33
   else:width=6.5 if 418<a<505 or 205<a<278 or -260<a<-218 else 2.49
   if bias==3:width-=.58
   if bias==5:width-=.07
   # Give the ball room to roll over a raised edge on wide boards.
   eta=min(1.,max(0.,(a+394.)/80.))
   limit=max(0,-2.15-b)+.85*max(0,-2.41-b-.175*u)+max(0,b-8.59+eta*6.22)+.74*max(0,b+.17*u-8.9+eta*6.23)
   if -311.88<a<-296.12:limit+=max(0,b-2.05)
   fall=max(0,-.95-h)
   w=0.178 if bias==1 else .268 if bias==2 else .226 if bias in (0,3) else .300
   exit=.0
   if f and lim==end:exit=.143*abs(b-last[1])+.052*abs(u-last[3])+.089*abs(h-last[4])+.004*abs(g-last[5])
   w=w if f else .182
   if bias>=4:w=.153 if f else .199
   kinetic=.026*min(3.,g+.07*v)+.068*min(.7,h)-.051*max(0.,abs(b+.21*u)-width+.19)
   if bias>=4:kinetic=.012*min(2.5,g+.07*v)+.092*min(.74,h)-.07*max(0,abs(b+.105*u)-width+.19)
   return (a-last[0])+w*(v-last[2])+kinetic-.004*abs(u)-2.3*limit-3.5*fall-2.6*max(0,12.3-v)-exit
  def mut(src):
   z=bytearray(src)
   for j in range(rng.choice((1,1,1,1,1,2,2,2,3,4))):
    i=rng.randrange(N)
    q=rng.random()
    if q<.222 and i<N-1:
     pairs=rng.choice(((1,-1),(1,-1),(1,-1,-1,1),(-1,1,1,-1),(1,0,-1)))
     gap=rng.choice((0,0,0,1,2,4,8,12,15))
     n0=rng.choice((1,1,1,2,2,3,5));length=len(pairs)*n0+gap*(len(pairs)-1)
     if i+length>N:i=max(0,N-length)
     if i+length>N:continue
     f,b=rng.choice(((plus,minus),(minus,plus)))
     for j,t in enumerate(pairs):
      m0=i+j*(n0+gap)
      z[m0:m0+n0]=bytes([f if t>0 else b if t<0 else main])*n0
     continue
    if q<.396 and i<N-1:
     yy=[j for j in range(N) if z[j]!=main]
     if yy:
      a=rng.choice(yy);b=max(0,min(N-1,a+rng.choice((-1,1))*rng.randint(1,rng.choice((1,2,3,5,12,22,42)))))
      z[a],z[b]=z[b],z[a]
      continue
    if q<.493 and i<N-1:
     L=rng.choice((1,1,1,1,2,2,3,4,6));gap=rng.choice((0,0,0,1,2,3,5,8,13,18))
     if i+2*L+gap<=N:
      f,b=rng.choice(((plus,minus),(minus,plus)))
      z[i:i+L]=bytes([f])*L;z[i+L+gap:i+L*2+gap]=bytes([b])*L
      continue
    if q<.61:
     left=[i for i in range(1,N)if z[i]!=z[i-1]]
     if left:
      i=rng.choice(left);u=rng.randint(-5,5)
      if u>0:z[i:min(i+u,N)]=bytes([z[i-1]])*min(u,N-i)
      elif u<0:z[max(0,i+u):i]=bytes([z[i]])*min(-u,i)
      continue
    k=rng.choice((main,main,main,main,main,plus,minus,plus,minus))
    width=rng.choice((1,2,3,4,6,9,10,16,23,49));d=min(N-i,rng.randint(1,width))
    z[i:i+d]=bytes([k])*d
   return bytes(z)
  # Compare the best continuation at the current step and at the end of a short free-roll preview.
  # A reference using the same seed bytes is always included.
  for generation in range(gens):
   tests=[];obj=[]
   def push(z):
    if z in seen:return
    seen.add(z);obj.append(z)
    tests.append(dict(pose=True,limit=lim,ranges=[[st+2*i,st+2*(i+l),k+256]for i,k,l in runs(z)],trace_from=m-1 if m<lim else lim+1,trace_stride=max(4,(lim-m)//2)))
   if generation==0:
    push(base);push(plain)
    for kid in offspring:
     if len(kid)>N:continue
     push(kid+plain[len(kid):]);push(kid+base[len(kid):])
    for k0 in (plus,minus):
     for j in range(1,8):
      L=2*j;h=rng.randrange(0,max(1,N-L-1));push(base[:h]+bytes([k0])*L+base[h+L:])
    for _ in range(54):
     a=rng.randrange(0,N);b=rng.randrange(a+1,N+1);k=rng.choice((plus,minus))
     push(plain[:a]+bytes([k])*(b-a)+plain[b:])
   for _ in range(6*n):
    if len(obj)>=n+(40 if not generation else 0):break
    sel=rng.choice((base,plain)) if not pop or rng.random()<.052 else pop[int(rng.random()**1.88*len(pop))][1]
    z=mut(sel)
    if pop and rng.random()<.118:
     nxt=rng.choice(pop)[1];cut=rng.randrange(N)
     z=z[:cut]+nxt[cut:]
    push(z)
   for b,r in zip(obj,many(p,tests)):
    if not r.get('ball')or r['lives']!=lives:continue
    q=pose(r);merit=score(q,True);q0=q
    u0=pos(q);note=0.
    if m<lim:
     k=r['trace'][0][1]
     if not k:continue
     q0=k['position']+k['velocity']
     # The final instant alone can over-rate a brief bounce.
     if len(r['trace'])>=2 and r['trace'][1][1]:
      kp=r['trace'][1][1];q1=kp['position']+kp['velocity']
      merit+=.55*score(q1,False)
     merit+=.33*score(q0,False)
    # Keep some alternative lead-ins to the second half. Each uses the same true physics.
    pop.append((merit,b,q,q0))
   pop.sort(key=lambda z:z[0],reverse=True);sel=[];unik=set()
   states={}
   for t in pop:
    k=tuple(round(w,3)for w in t[2])
    lead=tuple(round(w,2)for w in t[3])
    if states.get(lead,0)>=6:continue
    states[lead]=states.get(lead,0)+1
    if k in unik:continue
    unik.add(k);sel.append(t)
    if len(sel)==74:break
   pop=sel
   if not pop:break
  if not pop:break
  # Continue several near-best paths through one more search round by retesting their suffixes.
  val,b,q,q0=pop[0];u=pos(q0)
  offspring=list(dict.fromkeys(row[1][keep//2:] for row in pop[:26]))
  dif=u[0]-refend
  x[st:lim]=[k for k in b for _ in range(2)];p.advance(m,edits(x,st,m))
  st=m;save(x,W/(tag+'.tas'))
  hist.append([st,lim,dif,u,last,val])
  print(tag,st,round(dif,4),round(dif/14.4*132,2),'f',*[round(t,2)for t in u],round(time.perf_counter()-t0,1),flush=True)
  (W/(tag+'.json')).write_text(json.dumps(dict(start=start,history=hist)))
  if u[2]<9 or u[4]<-2.4:break
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
