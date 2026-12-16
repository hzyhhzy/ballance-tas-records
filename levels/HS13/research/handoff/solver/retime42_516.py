"""Search earlier reversals at A and vary x and z independently on the return to B."""
from side41 import *
def run(seed,tag,st,t,prefixes,g=44,n=215,style=0,noise=37713):
 st,t,g,n,style,noise=map(int,(st,t,g,n,style,noise));assert (st|t)%2==0
 p=Probe(st,seed,nt);pc=p.seed
 e=t+87;step=(e-st+1)//2;idx=(t-st)//2
 R=random.Random(noise);bank=[];seen=set();pop=[];M=step
 def take(a):
  b=bytes(a[st:e:2])
  if len(b)==M and max(b)<=15 and b not in bank:bank.append(b)
 take(pc)
 for spec in prefixes.split(','):
  if not spec or spec=='-':continue
  name,ix=spec.split(':');D=int(ix)-t;l=get(name)
  for k in range(-22,24,2):
   q=pc.copy();q[st:e]=l[st+D+k:e+D+k];take(q)
 k0=idx-86
 def perturb(b,wide=False):
  y=bytearray(b)
  for r in range(R.choice((1,1,1,2,2,3,4)if not wide else (2,2,3,4,6))):
   d=R.choice((1,1,1,2,2,3,5,8,14)if not wide else(1,3,5,7,12,19,27))
   sign=R.choice((1,-1));ax=R.choice((3,3,12,12,12,15))
   i=R.randrange(max(0,idx-152),idx+2);cut=R.random()
   if cut<.6:i=R.randrange(max(0,k0-44),max(2,min(M,k0+51)))
   elif cut<.82:i=R.randint(0,min(idx-8,54))
   else:i=R.randrange(max(0,idx-80),idx+17)
   j=min(M,i+d)
   move=R.random()
   if move<.24:
    # Displace a transition in one horizontal direction.
    br=[z for z in range(1,idx+5)if (y[z]^y[z-1])&ax]
    if not br:continue
    i=R.choice(br);j=max(0,min(idx+8,i+d*sign))
    v=y[i-1] if j>i else y[i]
    for s in range(min(i,j),max(i,j)):y[s]=(y[s]&~ax)|(v&ax)
   elif move<.45:
    z=bytes(y);jump=sign*(min(7,d) if not wide else d)
    stop=min(idx+4,i+R.choice((15,21,52,66,125,M)))
    for s in range(i,stop):
     k=max(0,min(M-1,s+jump));y[s]=(y[s]&~ax)|(z[k]&ax)
   elif move<.53:
    z=R.choice(bank if not pop else [b[1]for b in pop[:42]])
    for s in range(i,min(idx+4,i+R.choice((8,24,50,100,166,M)))):y[s]=(y[s]&~ax)|(z[s]&ax)
   elif move<.73:
    u,v=(1,2)if ax==3 else (4,8)
    z=u|v
    if sign==-1:u,v=v,u
    w=min(d,5)
    l=R.randint(0,10)
    for k,a in ((i,u),(i+l+w,v)):
     for s in range(k,min(k+w,M)):y[s]=(y[s]&~z)|a
   else:
    a=R.choice((8,10,2,6,0,8,10,2)if i<k0 else(6,6,6,6,6,2,4,5,6,0,10))
    for s in range(i,j):y[s]=(y[s]&~ax)|(a&ax)
  if R.random()<.85:
   j=idx+R.randint(-6,9);i=min(M,j+R.randint(0,22))
   y[j:i]=bytes([R.choice((5,5,5,6,4))])*(i-j)
   y[i:]=bytes([4])*(M-i)
  return bytes(y)
 def query(c):
  return dict(limit=e,ranges=[[st+2*i,min(e,st+2*i+2*l),k+256]for i,k,l in runs(c)],trace_from=t-69,trace_stride=2,pose=True)
 def score(r):
  if not r.get('ball') or r['lives']!=5 or r['energy']<4110:return
  a=[(f,*b['position'],*b['velocity'])for f,b,*_ in r['trace']if b]
  if len(a)<12:return
  d,q=min((math.dist(v[1:4],B),v)for v in a)
  if d>4.35:return
  apt=[q for q in a if q[3]>-1125.67 and q[0]<t+46]
  if not apt:return
  kick=max(apt,key=lambda q:q[5])
  h=max(apt+[q for q in a if q[3]>-1125.36],key=lambda q:q[2])
  hit=touched(r,B)and r['energy']>4230
  f,x,y,z,u,v,w=kick;dx=q[1]-B[0];dz=q[3]-B[2];off=q[0]-t-39
  # Horizontal controls after the last hit have a strictly positive damping kernel.
  near=min((B[1]-a0[2]-3+.16*(min(0,a0[1]-B[0])**2+max(0,abs(a0[3]-B[2])-.55)**2) for a0 in a if a0[0]>=f),default=2.)
  left=B[1]-h[2]-3
  pace=.034*abs(h[1]-B[0])+.018*abs(h[3]-B[2])+.00033*abs(f-t)
  best=d-3.
  potential=left+.09*max(0,B[0]-h[1])+.034*abs(h[3]-B[2])+.045*max(0,7.41-u)
  val=best+.012*pace+.000079*abs(off)
  if hit:val-=18.+.13*(pose(r)[0]+504)+.067*pose(r)[3]-.0016*(q[0]-t)-.19*max(0,-291.34-pose(r)[1])
  s=[round(f*.5),round(x*50),round(y*160),round(z*80),round(u*24),round(v*64),round(w*49),round(d*1150)]
  return val,hit,tuple(s),list(q),list(kick),list(h),best,left,potential,near,pace,r['energy'],pose(r)
 for gen in range(g):
  batch=bank[:] if gen==0 else [];seen.update(batch)
  for a in range(n*27):
   if len(batch)>=(n if gen else n*3):break
   b=perturb(R.choice(bank) if not pop or R.random()<.065 else pop[int(len(pop)*R.random()**1.4)][1],R.random()<.183)
   if b in seen:continue
   seen.add(b);batch.append(b)
  for c,r in zip(batch,many(p,[query(q) for q in batch],105)):
   a=score(r)
   if a:pop.append((a,c))
  keep=[];ks=set();sectors={}
  for m,count in enumerate((21,11,11,9,8,9,9,7,5)):
   def rank(row):
    a=row[0];val,hit,s,q,k,b,err,l,pr,near,pace,*_=a
    dt=abs(k[0]-t);ux=k[4];vx=k[5]
    return (not hit,(val,pr+.08*pace,l+.032*dt-.017*ux,near+.13*err,err+.045*abs(q[5]),err-.031*ux-.042*vx,err+.023*abs(b[1]-B[0]),.33*err-.16*vx+.13*abs(k[1]+509.48),near+.1*pace+.056*abs(k[3]+1124.71))[m])
   used=0
   for a,c in sorted(pop,key=rank):
    if a[2]in ks:continue
    h=tuple(a[2][:7]);cap=sectors.get(h,0)
    if cap>=3:continue
    keep.append((a,c));ks.add(a[2]);sectors[h]=cap+1;used+=1
    if used>=count:break
  pop=keep
  if not pop:break
  good=sum(a[1]for a,c in pop);top=pop[0][0];done=gen==g-1 or good>21
  if gen%4==0 or done or good>0:
   print(tag,gen,len(seen),good,round(top[6],7),top[3][0],*[round(u,3)for u in top[4][1:]],flush=True)
  if done or gen%12==0:
   out=[]
   for i,(a,c) in enumerate(pop[:46 if done else 1]):
    z=pc.copy();z[st:e]=[v for v in c for _ in range(2)][:e-st];save(z,W/f'{tag}{i}.tas')
    out.append([a[0],[],a[1],a[-1],a[3][0],a[6]+3,a[3][1:],a[-2],*a[4:11]])
   (W/(tag+'.json')).write_text(json.dumps(out))
  if done:break
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
