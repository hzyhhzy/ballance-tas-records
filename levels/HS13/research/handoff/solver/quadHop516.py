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
 for ver,force,order in [('0.3.14','1','0'),('0.3.4','0','0'),('0.3.14','1','1'),('0.3.4','0','1')]:
  os.environ.update(HS13_ID_ORDER=order)
  os.environ.update(BALLANCE_BML_VERSION=ver,BALLANCE_RELEASE_HELD_FORCES=force)
  A.append(Probe(start,seed,1))
 x=A[0].seed;assert A[1].seed==x
 def enc(y):
  assert y[:start]==x[:start] and max(y[start:end])<=15
  return bytes(y[start:end:2])
 def make(b):
  return dict(ranges=[[start+2*i,start+2*i+2*m,256+k]for i,k,m in runs(b)],limit=end,pose=True,trace_from=start,trace_stride=14)
 def pair(q):
  a=q[0]
  return a.get('ball') and all(b.get('ball') and pose(a)==pose(b) and a['trace']==b['trace'] and a['energy']==b['energy'] and a['lives']==b['lives'] for b in q[1:])
 base=enc(x);h=(lo-start)//2;M=len(base)
 bank=[base]
 # One paired input translated by a few samples. Keep forward force exactly.
 cut=((28736 if start<28742 else 29040)-start)//2
 for j in (1,2,3,5,9,13,20,30):
  for k in (4,8):
   for span in (1,3,5,8):
    q=bytearray(base);a=cut-j;b=a+span
    if a<h or b>=M:continue
    q[a]=(q[a]&3)|k;q[b]=(q[b]&3)|(k^12);bank.append(bytes(q))
 for pr in parents.split(','):
  for j in range(10):
   if not (W/f'{pr}{j}.tas').exists():break
   y=get(pr+str(j))
   if y[:start]==x[:start]:bank.append(enc(y))
 def mutate(v,wide):
  b=bytearray(v)
  for _ in range(rand.choice((1,1,1,2,2,3,4)if wide else(1,1,1,1,2,3))):
   t=rand.random();i=rand.randrange(h,M)
   if t<.33:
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
  if a['lives']<5 or a['energy']<(3427 if end<28892 else 3520) or abs(dx)>4.4 or dh<-1.75 or w>-8:return None
  return z+.204*(w+14.2)+.119*abs(dx)+.053*abs(u)+3.05*max(0,abs(dx)-2.27)+2.1*max(0,abs(dx+.18*u)-2.46)+1.21*max(0,-.82-dh)+.014*abs(v)
 best=[];seen=set();hits=0
 pool=concurrent.futures.ThreadPoolExecutor(max_workers=len(A)-1)
 def run(batch):
  args=list(map(make,batch));f=[pool.submit(a.ask,args)for a in A[:-1]];r=A[-1].ask(args)
  return zip(*(j.result()for j in f),r)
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
      baseok=bool(pair(q))
     if not pair(q):continue
     hits+=1;c=value(q[0])
     if c is None:continue
     best.append((c+.000091*sum(i!=k for i,k in zip(base,b)),b,pose(q[0]),q[0]['energy']))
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
