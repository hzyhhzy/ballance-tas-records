"""Compare approaches to a checkpoint depression at fixed upstream and downstream planes.
Use real key edits alone. Pauses remain immovable; scores require the proper checkpoint, lives and energy."""
from tweak import *
import sys,time
def run(seed,tag,cp,gens=24,n=186,noise=1121,shift=0,flags=0):
 cp,gens,n,noise,shift,flags=map(int,(cp,gens,n,noise,shift,flags))
 rg=random.Random(noise);a=cp==2
 if a:
  st,end,entry,exit,center,depth,base,goal,span=12054,12770,-550.,-500.,-531.996,-724.068,1,3110,4
  lat=(0,8,4);margin=2.24
 else:
  st,end,entry,exit,center,depth,base,goal,span=32744,33308,-615.,-570.,-595.70,-1124.91,4,4056,5
  lat=(0,1,2);margin=2.13
 st+=shift;end+=shift
 assert not (st|end)&1
 p=Probe(st,seed,nt);src=p.seed
 esc=[j for j in range(st,end) if src[j]&128]
 assert len(esc) in (0,2)
 pad=esc[-1]-esc[0] if esc else 0
 decode=[i for i in range(st,end,2)if not esc or i<esc[0] or i>=esc[1]]
 N=len(decode);old=bytes(src[i]&15 for i in decode)
 ref=None
 def asreal(k):
  y=src[st:end]
  for i,b in zip(decode,k):
   off=i-st
   y[off]=(y[off]&128)|b;y[off+1]=(y[off+1]&128)|b
  return y
 def query(k,stride=7):
  y=asreal(k)
  return dict(limit=end,ranges=[[i+st,i+st+amt,256+b]for i,b,amt in runs(y)],pose=True,trace_from=st,trace_stride=stride)
 def report(r):
  if r.get('lives')!=span or r.get('energy',0)<goal or not r.get('ball'):return
  tr=[]
  for f,b,s,e,l,*_ in r['trace']:
   if not b:return
   x,y,z=b['position'];u,v,w=b['velocity']
   if a:tr.append((f,-z,x-depth,y,-w,u,v))
   else:tr.append((f,x,z-depth,y,u,w,v))
  if not tr or s<cp+1:return
  def cross(point):
   if tr[-1][1]<point:return
   j=next((i for i,q in enumerate(tr)if q[1]>=point),len(tr))
   if not 0<j<len(tr):return
   u,z=tr[j-1:j+1]
   dt=(point-u[1])/(z[1]-u[1])
   return tuple(x+(y-x)*dt for x,y in zip(u,z))
  t0=cross(entry);t1=cross(exit);bowl=cross(center);out=cross(center+7.5)
  if not t0 or not t1 or not bowl or not out:return
  tm=t1[0]-t0[0]-pad
  d,v,g=t1[2],t1[4],t1[5];z=bowl[2];y=t1[3]
  hv=max(abs(d),abs(d+.143*g))
  if t1[4]<7.1 or abs(d)>3.72 or abs(t1[3]-(-158.6 if a else -285.25))>3.:return
  intercept=tm+.11*abs(d)+.039*abs(g)+2.51*max(0,hv-margin)+.77*max(0,(13.94 if a else 12.64)-v)
  if flags&4:intercept+=.151*max(0.,3.9-abs(z))+.21*max(0.,abs(z)-4.65)
  if flags&1:intercept+=.52*abs(d)+.41*abs(g)+.6*max(0,v*-1+12.6)
  row=[round(v,6) for v in (tm,z,d,v,g,y,t1[6],out[4],bowl[3],t0[0],t1[0],out[2],bowl[4],out[3],bowl[5])]
  return intercept,row
 def key(z):
  return (1 if z>0 else -1)*next((j for j,threshold in enumerate([.54,1.48,2.23,3.08,3.85,4.48,6.1,99.])if abs(z)<threshold),7)
 def fresh():
  x=bytearray(old if rg.random()<.34 else [base]*N)
  if rg.random()<.95:
   t0=rg.randint(0,77);r=rg.randint(1,2);v=lat[r]
   cut1=rg.randint(t0+2,min(t0+56,129));cut2=rg.randint(cut1+2,min(cut1+76,184))
   cut3=min(N,cut2+rg.randint(5,77))
   for f,k,b in [(t0,cut1,v),(cut1,cut2,lat[3-r]),(cut2,cut3,v)]:x[f:k]=bytes([base|b])*(k-f)
  return bytes(x)
 def mutate(q):
  x=bytearray(q)
  for _ in range(rg.choice((1,1,1,1,2,2,3,4))):
   wide=rg.random()<.28;cuts=[i for i in range(1,N)if q[i]!=q[i-1]]
   i=rg.randrange(0,N-10)if not cuts or rg.random()<.54 else rg.choice(cuts)
   d=rg.randint(1,rg.choice((1,2,4,6,11,20,38)if not wide else (7,17,34,46)))
   j=min(N,i+d);l=max(0,i-d);r=rg.random()
   if r<.32 and i>0:
    if rg.random()<.5:x[l:i]=bytes([x[i]])*(i-l)
    else:x[i:j]=bytes([x[i-1]])*(j-i)
   elif r<.47:
    x[i],x[j-1]=x[j-1],x[i]
   elif r<.61:
    d=min((N-i)//2,d)
    r=rg.choice((1,2));x[i:i+d]=bytes([base|lat[r]])*d;x[i+d:i+2*d]=bytes([base|lat[3-r]])*d
   elif r<.68 and pop:
    x[i:j]=rg.choice(pop)[1][i:j]
   else:
    b=rg.choice(lat)
    if flags&2 and rg.random()<.15:k=b
    else:k=b|base
    x[i:j]=bytes([k])*(j-i)
  return bytes(x)
 pop=[];seen=set();clock=time.time()
 ref=report(p.ask([query(old,1)])[0]);print(tag,'baseline',ref,flush=True)
 if not ref and not shift:raise ValueError('checkpoint outside window')
 for gen in range(gens):
  b=[];sz=n if gen else n+362
  for _ in range(40*sz):
   if len(b)>=sz:break
   if not gen and not b:q=old
   elif not gen or not pop or rg.random()<.067:q=fresh()
   else:q=mutate(rg.choice(pop)[1]if rg.random()<.61 else rg.choice(pop[:16])[1])
   if q in seen:continue
   seen.add(q);b.append(q)
  for q,r in zip(b,many(p,[query(k,8)for k in b],n=105)):
   w=report(r)
   if w is not None:pop.append((w[0],q,w[1]))
  groups={};kept=[];unique=set()
  for score,q,row in sorted(pop):
   k=key(row[1])
   if groups.get(k,0)>=9:continue
   sk=tuple(round(o*14)for o in row[:5])
   if sk in unique:continue
   unique.add(sk);groups[k]=groups.get(k,0)+1;kept.append((score,q,row))
  pop=kept
  if not pop:raise ValueError('empty rollout')
  if gen%5==0 or gen==gens-1:
   print(tag,gen,len(seen),len(pop),round(time.time()-clock,2),*pop[0][2][:5],sorted(groups.items()),flush=True)
 # Recheck every survivor with every raw frame before ranking.
 final=[];ys=[old]+[a[1]for a in pop]
 for q,r in zip(ys,many(p,[query(k,1)for k in ys],n=18)):
  h=report(r)
  if h:final.append((h[0],q,h[1]))
 top=[];counts={}
 for val,q,row in sorted(final):
  k=key(row[1]);cnt=counts.get(k,0)
  if cnt>=4:continue
  counts[k]=cnt+1
  path=tag+str(len(top))
  y=src.copy();y[st:end]=asreal(q)
  assert all((b^d)&128==0 for b,d in zip(y,src))
  save(y,W/(path+'.tas'));top.append([val,path,k,row])
 (W/(tag+'.json')).write_text(json.dumps(dict(st=st,end=end,entry=entry,exit=exit,esc=esc,original=ref,movies=top)))
 print(tag,'done',len(top),top[0],flush=True)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
