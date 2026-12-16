"""Keep the actual inputs common while measuring the two BML editions in independent processes."""
import flatmode
flatmode.enable()
from tweak import *
import concurrent.futures,random
from wind3 import rampH
def play(tag,seed='ogaCP30',parents='rollSyncA,rollSyncB',start=23482,lo=23554,end=23936,n=138,gens=22,noise=42719):
 start,lo,end,n,gens,noise=map(int,(start,lo,end,n,gens,noise))
 assert start<=lo<end and (start|lo|end)%2==0
 rand=random.Random(noise)
 A=[]
 for ver,force in [('0.3.14','1'),('0.3.4','0')]:
  os.environ.update(BALLANCE_BML_VERSION=ver,BALLANCE_RELEASE_HELD_FORCES=force)
  A.append(Probe(start,seed,1))
 x=A[0].seed;assert A[1].seed==x
 def enc(y):
  assert y[:start]==x[:start] and max(y[start:end])<=15
  return bytes(y[start:end:2])
 def make(b):
  return dict(ranges=[[start+2*i,start+2*i+2*m,256+k]for i,k,m in runs(b)],limit=end,pose=True,trace_from=23548,trace_stride=32)
 def pair(q):
  a,b=q
  return a.get('ball')and b.get('ball')and pose(a)==pose(b)and a['trace']==b['trace']and a['energy']==b['energy']and a['lives']==b['lives']
 base=enc(x);h=(lo-start)//2;M=len(base)
 bank=[base]
 for pr in parents.split(','):
  for j in range(40):
   if not (W/f'{pr}{j}.tas').exists():break
   bank.append(enc(get(pr+str(j))))
 def mutate(v,wide):
  b=bytearray(v)
  for _ in range(rand.choice((1,1,1,2,2,3,4)if wide else(1,1,1,1,2,3))):
   t=rand.random();i=rand.randrange(h,M)
   if t<.26:
    i=rand.randrange(h,min(h+55,M))
   if t<.16 and len(bank)>1:
    cut=rand.randrange(h,min(M,h+42))
    b[:cut]=rand.choice(bank)[:cut]
   elif t<.44:
    i=rand.randrange(h,min(h+100,M))
    j=min(i+rand.randint(1,rand.choice([2,4,8,19])),M-1)
    if t<.24:b[i],b[j]=b[j],b[i]
    else:
     k=rand.choice((4,8));b[i]=1|k;b[j]=1|(k^12)
   else:
    m=min(M-i,rand.randint(1,rand.choice((2,5,11,18,42) if wide else (1,2,3,8,15))))
    u=rand.choice((1,1,1,1,5,9,5,9,b[i-1],b[min(M-1,i+m)]))
    b[i:i+m]=bytes([u])*m
  return bytes(b)
 def value(a):
  x,y,z,u,v,w=pose(a);dx=x+724.162;dh=y-rampH(z)
  if a['lives']<5 or a['energy']<3220 or abs(dx)>4.4 or dh<-1.4 or w>-8:return None
  return z+.268*(w+14.2)+.025*abs(dx)+.009*abs(u)+3.05*max(0,abs(dx)-2.27)+2.1*max(0,abs(dx+.18*u)-2.46)+2.53*max(0,-.53-dh)+.014*abs(v)
 best=[];seen=set();hits=0
 pool=concurrent.futures.ThreadPoolExecutor(max_workers=1)
 def run(batch):
  args=list(map(make,batch));f=pool.submit(A[0].ask,args);r=A[1].ask(args)
  return zip(f.result(),r)
 try:
  for g in range(gens):
   vec=list(dict.fromkeys(bank))if not g else []
   seen.update(vec)
   for _ in range(n*42):
    if len(vec)>=n:break
    parent=rand.choice(bank) if not best or rand.random()<.18 else rand.choice(best[:rand.choice((5,11,36,54))])[1]
    b=mutate(parent,g<4 or rand.random()<.38)
    if b in seen:continue
    seen.add(b);vec.append(b)
   for i in range(0,len(vec),46):
    chunk=vec[i:i+46]
    for j,(b,q) in enumerate(zip(chunk,run(chunk))):
     if not g and not i and not j:
      print('ref',pose(q[0]),pose(q[1]),flush=True)
      assert not pair(q),'expected branch in reference'
     if not pair(q):continue
     hits+=1;c=value(q[0])
     if c is None:continue
     best.append((c,b,pose(q[0]),q[0]['energy']))
   kept=[];bins=set()
   for a,b,pos,en in sorted(best):
    key=tuple(round(v*f)for v,f in zip(pos,[50,43,100,33,25,41]))
    if key in bins:continue
    bins.add(key);kept.append((a,b,pos,en))
    if len(kept)>=58:break
   best=kept
   if best:
    print(tag,g,len(seen),hits,len(best),round(best[0][0],5),[round(u,4)for u in best[0][2]],flush=True)
    if g%5==0 or g==gens-1:
     items=[]
     for i,(c,b,pos,en) in enumerate(best[:28]):
      y=x.copy();y[start:end]=[k for k in b for _ in range(2)]
      save(y,W/f'{tag}{i}.tas')
      items.append([c,[],True,pos,5,en,sum(m!=r for m,r in zip(base,b))])
     (W/(tag+'.json')).write_text(json.dumps(items))
   else:print('no hit',g,hits,flush=True)
 finally:
  pool.shutdown()
  for p in A:p.close()
if __name__=='__main__':play(*sys.argv[1:])
