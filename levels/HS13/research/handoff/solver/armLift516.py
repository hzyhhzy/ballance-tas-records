"""Search an ensemble of different approach rolls. Keep both sides of the crease.
Small signed impulse pairs change the orientation, but the true replay always decides."""
from crossend import *
def run(seed,tag,eta,offset=304,g=14,n=175,pr='-',variant=0):
 eta,offset,g,n,variant=map(int,(eta,offset,g,n,variant))
 # Keep the chosen contact frame and extend an odd look-back to the previous input pair.
 offset+=offset&1
 assert not((eta|offset)&1)
 st=eta-offset;end=eta+208;N=(end-st)//2
 p=Probe(st,seed,nt);src=p.seed;start=time.perf_counter()
 tick=lambda k:(k-st)//2
 def candidates():
  yield bytes(src[st:end:2])
  for name in pr.split(','):
   if name!='-':
    seq=get(name);yield bytes(seq[st:end:2])
  ref=get('sprintRSD264')
  for slide in range(-12,15,2):
   refst=32518-offset+slide;b=bytes(ref[refst:refst+N*2:2])
   yield b;yield bytes((7-k+4 if k in (5,6)else k)for k in b)
  yield bytes([4])*N
 def order(z,t):return [[st+i*2,st+(i+j)*2,k+256] for i,k,j in runs(z[:tick(t)])]
 def request(z,t,q,step=2):
  return dict(ranges=order(z,t),pose=True,limit=t,trace_from=q,trace_stride=step)
 def randomize(parent,l,h,den=1):
  z=bytearray(parent)
  if h<=l:return bytes(z)
  for _ in range(1+rng.randrange(den)):
   k=rng.randrange(l,h);j=min(h,k+rng.randint(1,rng.choice((2,3,5,11,19,34))))
   d=rng.random()
   if d<.25:
    seq=rng.choice(((5,6),(6,5),(5,6,6,5),(6,5,5,6),(4,5,4,6)))
    m=rng.choice((1,1,2,2,3,4))
    for a,k0 in enumerate(seq):
     b=k+m*a
     if b>=h:break
     z[b:min(h,b+m)]=bytes([k0])*min(m,h-b)
   elif d<.48:
    a=rng.randint(1,min(7,j-k));z[k:j]=z[k+a:j]+z[k:k+a]
   else:z[k:j]=bytes([rng.choice((4,4,4,4,4,5,5,6,6,5,6,0))])*(j-k)
  return bytes(z)
 def trim(pop,nb,phase):
  pop.sort(key=lambda a:a[0])
  bins={};seen=set();elite=[];reserve=[]
  for r in pop:
   key=tuple(round(f,3)for f in r[3])
   if key in seen:continue
   seen.add(key);b=r[2]
   if bins.get(b,0)<(1 if phase==0 else 3):
    bins[b]=bins.get(b,0)+1;elite.append(r)
    if len(elite)>=nb:break
   else:reserve.append(r)
  elite+=reserve[:nb-len(elite)]
  elite.sort(key=lambda a:a[0]);return elite
 def segment(k):
  i,b=k[:2]
  return (i,*b['position'],*b['velocity'],*b['angular_velocity'])
 ini=list(candidates());pop=[];seen=set()
 for turn in range(g):
  V=[]
  for jj in range(n*7):
   if len(V)>=(n if turn else 2*n):break
   if jj<len(ini)and not turn:w=ini[jj]
   else:
    w=rng.choice(ini)if not pop or rng.random()<.113 else pop[int(rng.random()**1.44*len(pop))][1]
    w=randomize(w,0,tick(eta-32),4)
   ident=w[:tick(eta-20)]
   if ident in seen:continue
   seen.add(ident);V.append(w)
  cs=[request(w,eta-18,eta-76,4)for w in V]
  for w,r in zip(V,many(p,cs)):
   if not r.get('ball') or r['lives']!=5:continue
   rows=[segment(k)for k in r['trace'] if k[1]]
   if not rows:continue
   row=min(rows,key=lambda x:abs(x[1]+651.52))
   i,x,y,z,u,h,l,ox,oy,oz=row
   if abs(x+651.52)>1.65 or abs(z-Z)>2.65 or u<11:continue
   s=1 if z<Z else -1
   shift=(x+651.52)*.72
   delta=(Z-z)*s
   q=max(.09,(-647.81-x)/u);a=(1-math.exp(-1.5*q))/1.5
   dz=l*s*a+14.33*(q-a)-delta
   endv=l*s*math.exp(-1.5*q)+14.33*(1-math.exp(-1.5*q))
   err=.084*abs(x+651.52)+.61*abs(y+287.88)+.145*abs(delta-.54)+.128*max(0.,13.94-u)+.035*abs(h+2.31)+.049*abs(l)+.106*abs(dz-.255)+.014*abs(endv-5.05)+.036*max(0.,oz+6.36)+.019*abs(oy)+.002*(i-eta+35)
   if variant==1:err+=.044*min(0.,oz+5.92)+.008*abs(oy)
   if variant==2:err+=.032*max(0.,-1.12-h)-.16*(y+287.88)
   if variant>=3:
    # Carry rotation about Z over the step without large X/Y spin on the way in.
    err=.07*abs(x+651.52)+.41*abs(y+287.955)+.133*abs(delta-.51)+.25*max(0.,13.68-u)+.035*abs(h+1.61)+.061*abs(l)+.129*abs(dz-.235)+.018*abs(endv-4.7)+.132*max(0.,oz+6.47)+.057*abs(oy)+.043*abs(ox+s*.08)+.005*(i-eta+35)
    if variant==4:err+=.07*abs(z-Z-.36)+.047*abs(ox+.18)-.031*(u-13.91)
    if variant==5:err+=.055*abs(z-Z+.43)-.032*(u-13.91)
   bins=(s,round(ox*1.66),round(oy*1.22),round(oz*2.3),round(h*1.56),round(l*1.34))
   pop.append((err,w,bins,row,(s,i)))
  pop=trim(pop,87,0)
  if not pop:continue
  if not turn%5: print(tag,'entry',turn,len(pop),round(pop[0][0],4),[round(x,2)for x in pop[0][3]],flush=True)
 if not pop:p.close();return
 groups=pop;seen=set();pop=[]
 def post(w,rec):
  s,i=rec
  z=bytearray(w)
  t=tick(i)+rng.randint(-8,5);q=tick(i)+rng.randint(12,21);v=q+rng.randint(1,20)
  toward=6 if s>0 else 5
  for a,b,k in ((t,q,toward),(q,v,rng.choice((4,4,toward^3,toward^3,toward))),(v,N,4)):
   z[a:b]=bytes([k])*(b-a)
  return bytes(z)
 for turn in range(g*2):
  V=[]
  for j in range(n*10):
   if len(V)>=(n if turn else n*3):break
   if not pop or rng.random()<(.52 if turn<8 else .2):
    q=rng.choice(groups);w=post(q[1],q[4])
   else:
    q=pop[int(rng.random()**1.68*len(pop))]
    t=max(st,rng.choice([eta-220,eta-164,eta-143,eta-113,eta-79,eta-53,eta-51,eta-24]))
    w=randomize(q[1],tick(t),tick(eta+34),3)
   ident=w[:tick(eta+78)]
   if ident not in seen:V.append(w);seen.add(ident)
  for w,r in zip(V,many(p,[request(w,eta+78,eta-36,2)for w in V])):
   if not r.get('ball')or r['lives']!=5:continue
   x,y,z,u,h,l=pose(r);ang=r['ball']['angular_velocity']
   if x<-648.62 or y<-289.37:continue
   rows=[segment(k)for k in r['trace']if k[1]and -648.3<k[1]['position'][0]<-647.]
   if not rows:continue
   q=max(rows,key=lambda a:a[5]-.68*max(0,a[4]-3.)+.29*min(4.,-a[9]))
   i,X,Y,C,U,H,L,A,B,D=q
   up=(y+286.22)+.182*h+.14*min(1.9,u)+.51*(x+647.4)-.11*ang[2]-.08*abs(z-Z)-.018*abs(l)
   height=.282*(H-8.74)+.752*(Y+288.165)-.051*abs(U-.08)-.078*(D+4.7)-.017*abs(L)
   if variant>=3:
    up=.81*(y+286.22)+.177*h+.148*min(3.56,u)+.721*(x+647.4)-.143*ang[2]-.12*abs(z-Z)-.019*abs(l)-.122*abs(ang[0])-.077*abs(ang[1])
    height=.233*(H-8.16)+.512*(Y+288.00)-.098*abs(U-1.17)-.135*(D+5.0)-.065*abs(A)-.043*abs(B)-.04*abs(L)
    if variant==4:up+=.065*max(-2.4,min(2.4,u))+.21*(x+647.4)
    if variant==5:up+=.18*(y+286.21)-.08*abs(ang[1])
   err=-up-(.49 if turn<g else .28)*height+.001*(i-eta)
   key=(round(H*6),round(ang[2]*4),round(ang[1]*3),round(C*7),round(A*3))
   pop.append((err,w,key,(x,y,z,u,h,l),q))
  pop=trim(pop,92,1)
  if not pop:continue
  if turn%5==0 or turn==g*2-1: print(tag,'hit',turn,len(pop),round(pop[0][0],4),[round(x,3)for x in pop[0][3]],[round(x,3)for x in pop[0][4]],round(time.perf_counter()-start,1),flush=True)
  if turn>=21 and pop[0][3][1]>-285.99 and pop[0][3][4]>1.08 and pop[0][3][0]>-646.91:break
 if not pop:p.close();return
 seen=set();best=[]
 for turn in range(g+1):
  V=[]
  for j in range(n*6):
   if len(V)>=n:break
   q=pop[j%len(pop)]if not best or rng.random()<.22 else best[int(rng.random()**1.55*len(best))]
   w=q[1] if not turn and j<len(pop) else randomize(q[1],tick(eta+rng.choice((-18,-5,0,9,19,31,46))),N,4)
   if w not in seen:V.append(w);seen.add(w)
  for w,r in zip(V,many(p,[request(w,end,eta+86,48)for w in V])):
   if not r.get('ball')or r['lives']!=5:continue
   x,y,z,u,h,l=pose(r);ang=r['ball']['angular_velocity']
   if y<-290.5:continue
   cost=-(x+647.45)-.22*u-1.87*min(.87,y+286.11)-.21*h+.127*ang[2]+.122*abs(z-Z)+.013*abs(l)
   q=(round(x*20),round(y*28),round(u*5),round(h*4),round(z*8))
   best.append((cost,w,q,(x,y,z,u,h,l),ang))
  best=trim(best,74,2)
  if not best or turn>=9 and best[0][3][0]>-643.12:break
 p.close();out=[]
 for j,(cost,w,q,tr,ang)in enumerate(best if best else pop):
  y=src.copy();y[st:end]=[k for k in w for _ in (0,1)]
  save(y,W/(tag+str(j)+'.tas'))
  out.append((cost,[],tr[0]>-644.86 and tr[1]>-285.86,tr,ang))
 (W/(tag+'.json')).write_text(json.dumps(out));print(tag,'final',out[0],round(time.perf_counter()-start,1),flush=True)
if __name__=='__main__':run(*sys.argv[1:])
