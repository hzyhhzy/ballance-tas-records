"""Match the two turns in the air after the P23 rebound. Keep different spins from the last contact.
Use the closed form merely to propose paired controls. Every row is scored in the simulator.
"""
from launch21 import *
def run(seed,tag,st=9250,bounce=9380,pr='-',gens=19,n=192,span=376,feat=0):
 st,bounce,gens,n,span,feat=map(int,(st,bounce,gens,n,span,feat))
 cut=bounce+18;end=bounce+span;assert cut%2==st%2==0
 p=Probe(st,seed,nt);base=p.seed;alts=parents(seed,pr,st)
 def bit(a):return bytes(a[st:cut:2])
 org=bit(base);opts=list(dict.fromkeys(bit(k)for k in alts));N=len(org);clock=time.monotonic()
 def perturb(k,l):
  k=bytearray(k)
  for _ in range(l):
   a=rng.randrange(max(0,N-rng.choice((18,28,37,N,N))),N)
   b=min(N,a+rng.choice((1,1,1,1,2,2,3,5,7,14,23)))
   if rng.random()<.37:
    w=rng.choice((1,2,0));k[a:b]=[(z&12)|w for z in k[a:b]]
   elif rng.random()<.67:k[a:b]=bytes([rng.choice((9,10,8,9,10,9,10,8,5,1,2,4,6))])*(b-a)
   else:
    j=a-1 if a>0 else b
    if j<N:k[a:b]=bytes([k[j]])*(b-a)
  return bytes(k)
 def ranges(b):return [[st+2*j,st+2*(j+h),d+256]for j,d,h in runs(b)]
 def rot(x):return round(x/2)*2
 def propose(b,r):
  # Vertical free-flight drag and horizontal terminal speeds. Time measured in raw frames.
  x,y,z,u,g,v=pose(r);a,beta,c=r['ball']['angular_velocity']
  if not 668.6<z<674 or v<2.18 or g>5.86 or r['energy']<2300:return
  tm=(y+130.29)/13.3333
  for _ in range(5):
   t=-math.expm1(-tm*1.51728)/1.51728
   tm=(y+130.29+(g+13.3333)*t)/13.3333
  if not 1.8<tm<2.9:return
  def add(s):
   s/=132
   return 14.29*(s+math.expm1(-1.51728*s)/1.51728)
  t0=cut+tm*132;d=add(tm*132);zz=z+v*t+d
  if zz<691.05:return
  def inv(x):
   a,b=0.,tm*132
   for _ in range(13):
    m=(a+b)/2
    if add(m)<x:a=m
    else:b=m
   return b
  X=rng.uniform(-844.0,-841.1);Z=688.81-.122*(X+843.4)-.045*(X+843.4)**2+rng.uniform(-.17,.13)
  w=rot(t0-inv((zz-Z)/2))
  if w<cut+40:return
  k=rot(rng.uniform(cut+4,t0-174));l=rng.choice([0,0,0,1,2,-1,-1,-1,-1])
  l=max(-1,min(l,1))
  lo=(d-add(t0-k))*l
  need=X-(x+u*t+lo)
  if need<1.6 or need>add(t0-k):
   k=cut;l=0;need=X-(x+u*t)
   if need<.3:return
  h=rot(t0-inv(need));h=max(k,h)
  return (b,k,l,h,w)
 def build(row):
  b,k,l,h,w=row
  return b+bytes(((1 if j>=h else ((l if l>=0 else 2)if j<k else 0))|(4 if j<w else 8))for j in range(cut,end,2))
 def test(r):
  if not r.get('ball')or r['lives']!=4 or r['energy']<2308:return
  x,y,z,u,g,v=pose(r)
  tr=[(i,*b['position'],*b['velocity'])for i,b,*_ in r['trace']if b]
  if len(tr)<12:return
  k=max(tr,key=lambda e:e[4] if -132<e[2]<-129.4 else -1)
  d,i,j=min((math.dist(z[1:4],P24),z[0],z) for z in tr)
  hit=d<3.04 and r['energy']>=2421
  if span<381:
   X=-841.97;Y=-130.25;Z=688.64;U=10.52;G=1.84;V=-2.11
   dx=x-X;dy=y-Y;dz=z-Z+.21*dx
   loss=-.46*dx-.245*(u-U)+1.6*abs(dz)+.57*abs(dy)+.101*abs(g-G)+.092*abs(v-V)
   loss+=1.61*max(0,-131-y)+1.46*max(0,abs(dz)-.33)+.54*max(0,abs(dx)-1.75)+1.76*max(0,d-3.23)
   if g<-5:loss+=3.6
   hit=u>9.58 and abs(dz)<.55 and abs(dy)<.66 and g>-4
  else:
   X=-838.+(span-423)*.098;dx=x-X
   loss=-.512*dx-.198*(u-12.37)+.27*abs(z-(687.32-.39*(x+838)))+.42*abs(y+130.29)+.062*abs(v+4.7)
   if not hit:loss+=12+3.3*max(0,d-2.96)+1.33*max(0,abs(y+130.31)-.21)
  return loss,hit,pose(r),[round(z,3)for z in k],round(d,4),i,r['energy']
 pre={};full=set();rez=[];elite=[];scores=[];features={};saved=1e10
 for t in range(gens):
  planned=[];batch={}
  while len(batch)<(n*2 if t==0 else n//2):
   b=perturb(rng.choice(opts[:15]) if not elite or rng.random()<.55 else rng.choice(elite[:25])[1][0],rng.choice([1,1,1,2,3,4]))
   if b in pre:continue
   batch[b]=dict(ranges=ranges(b),limit=cut,trace_from=cut+1,pose=True)
  if not t:
   for b in opts[:30]:batch[b]=dict(ranges=ranges(b),limit=cut,trace_from=cut+1,pose=True)
  active=[]
  for b,r in zip(batch,many(p,list(batch.values()))):
   if not r.get('ball'):continue
   pre[b]=r;o=propose(b,r)
   if o:active.append(b)
  if active:rez=(active+rez)[:241]
  if not rez:continue
  for attempt in range(n*32):
   if len(planned)>=n:break
   q=rng.random()
   if not elite or q<.26:
    row=propose((b:=rng.choice(rez)),pre[b])
   else:
    row=elite[int(len(elite)*rng.random()**2)][1]if not features or q<.82 else rng.choice(list(features.values()))[1]
    b,k,l,h,w=row
    if q<.45:row=propose(b,pre[b])
    else:
     k=min(h,max(cut,k+2*rng.choice((-11,-2,-1,0,0,0,1,2,13))))
     h=max(k,min(end-8,h+2*rng.choice((-5,-2,-1,-1,0,1,1,2,5))))
     w=max(cut,min(end-8,w+2*rng.choice((-2,-1,-1,0,0,0,1,1,2))))
     row=(b,k,l,h,w)
   if not row:continue
   z=build(row)
   if z in full:continue
   full.add(z);planned.append((row,z))
  for (row,z),r in zip(planned,many(p,[dict(ranges=ranges(z),limit=end,trace_from=bounce+314,trace_stride=3,pose=True)for row,z in planned])):
   s=test(r)
   if s:
    rec=(s,row,z);elite.append(rec)
    key=tuple(round(e*1.35)for e in pre[row[0]]['ball']['angular_velocity'])
    if key not in features or s[0]<features[key][0][0]:features[key]=rec
  elite.sort(key=lambda q:q[0][0]);D={};c={}
  for r in elite:
   s,h,z=r;key=tuple(round(v,2)for v in s[2])
   if c.get(h[0],0)>=8 or key in D:continue
   c[h[0]]=c.get(h[0],0)+1;D[key]=r
   if len(D)>=68:break
  elite=list(D.values())
  if not elite:continue
  if len(features)>91:features=dict(sorted(features.items(),key=lambda q:q[1][0][0])[:91])
  s,h,z=elite[0];print(tag,t,len(full),len(active),len(features),round(s[0],4),[round(q,2)for q in s[2]],s[4:],h[1:],round(time.monotonic()-clock,1),flush=True)
  if t==gens-1 or s[0]<saved:
   saved=s[0]
   c=elite if t==gens-1 else elite[:1]
   for j,(s,h,z)in enumerate(c):
    v=base.copy();v[st:end]=[i for i in z for _ in range(2)];save(v,W/(tag+str(j)+'.tas'))
   (W/(tag+'.json')).write_text(json.dumps([[s[0],list(z),*s[1:],h[1:]]for s,h,z in c]))
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
