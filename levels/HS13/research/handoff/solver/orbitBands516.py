"""Pareto search for early release of a wooden ball, scored using first impact and settled velocity."""
from fastcoil5 import *
import sys,time,hashlib
def run(seed,tag,start,eta,j,parents,gens=58,n=191,length=146,variant=0,noise=73611):
 st,eta,j,gens,n,length,mode,noise=map(int,(start,eta,j,gens,n,length,variant,noise))
 assert st%2==0 and eta%2==0 and length%2==0
 p=Probe(st,seed,nt);end=eta+length
 x=p.seed;target=points[j];H=-639.086+14.4*j
 assert len(x)>end and max(x[st:end])<=15
 rand=random.Random(noise);D=(4,6,2,10,8,9,1,5);M=(end-st)//2
 def cmd(c):
  return dict(ranges=[[st+2*i,st+2*i+2*m,k+256]for i,k,m in runs(c)],limit=end,trace_from=max(st,eta-166),trace_stride=2,pose=True)
 def score(r):
  if 'error'in r:raise ValueError(r['error'])
  if not r.get('ball') or r['lives']!=6:return
  tr=[];have=False;last=None;at=None;pa=None
  for f,b,_,en,*_ in r['trace']:
   if not b:return
   X,y,Z=b['position'];u,g,w=b['velocity'];X-=339.837;Z+=614.666;R=math.hypot(X,Z)
   if R<.01:return
   a=math.atan2(Z,X)
   if pa is None:th=a+math.tau*round((y-H-.57295779513*a)/3.6)
   else:th+=math.remainder(a-pa,math.tau)
   pa=a
   d=math.dist(b['position'],target)
   if last is not None and en-last>=90 and d<3.55:have=True;at=f
   last=en
   tr.append((f,R,H+.57295779513*th-y,(X*w-Z*u)/R,(X*u+Z*w)/R,g,th,d))
  if not tr:return
  meet=min(tr,key=lambda a:a[7]);f,r,h,v,u,g,a,d=meet
  if d>4.55 or f>eta+length-24:return
  stop=tr[-1];fs,R,Dh,T,U,G,A,B=stop
  if f<st+2 or Dh<-.91:return
  post=[q for q in tr if q[0]>=f+1]
  if not post or v<0.03 or h>3.19 or h<.43:return
  # Extrapolate radius to the supporting groove just before impact.
  picks=[q for q in post if q[2]>=3.47 and (q[5]>-5.6 or q[4]<.2)]
  climb=picks[0] if picks else post[-1]
  fc,Rc,Dc,Vc,Uc,Gc,Ac,_=climb
  pre=[q for q in post if q[0]<fc and q[2]<3.95]
  start=(pre[-1] if pre else post[0]);t,R0,D0,V0,U0,G0,A0,_=start
  time=max(-.04,min(.078,(3.737-D0)/max(3.5,-G0+.572958*V0/R0)))
  intercept=R0+time*(U0+.5*time*(V0**2/R0+14))
  penalty=.3*max(0,3.22-D0)+.65*max(0,D0-3.9)+.37*max(0,Dc-3.942)+.014*max(0,-9.2-G0)
  anti=4.018-intercept+penalty
  slip=max(0,3.84-Rc)+.51*max(0,Dc-3.72)+.041*max(0,-Uc-2.44)+.082*max(0,1.85-Gc)+.053*max(0,6.32-Vc)
  if not picks:slip+=.55
  ahead=[q for q in tr if q[0]<f-4]
  under=min(ahead,key=lambda q:abs(q[1]-3.63)+.72*abs(q[2]-.414))if ahead else meet
  ft,r1,h1,v1,u1,g1,a1,_=under
  lift=.775*h1+.147*(-g1)+.064*(u1+2.18)+.006*max(0,6.6-v1)
  lag=.051*max(0,8.81-v)-.043*min(1.51,u)+.119*(h-1.78)-.047*(g+6.25)
  drift=min(2.,max(0,Dh-3.89)+max(0,3.79-R)+.04*max(0,-G)+.019*max(0,-U))
  gap=max(0,d-2.999) if not have else 0.
  held=3.26<Dh<4.23 and 3.56<R<4.36 and abs(U)<2.79 and G>-.95 and T>3.5 and fs-f>56
  win=held and fs-f>84 and 3.29<Dh<4.23 and abs(U)<2.49 and R>3.58 and T>5.62 and G>-.79
  val=.79*anti+.23*slip+.057*drift
  if mode==1:val+=.039*(8.97-v)+.018*(9.12-V0)+.024*max(0,7.67-U0)
  if mode==2:val+=.276*lag+.341*lift
  if mode==3:val=.27*anti+.82*slip+.27*drift+.017*max(0,6.78-Vc)
  if mode==4:val+=.076*abs(a-1.16)+.031*(9.-v)
  if mode==5:val+=.063*abs(a+.67)+.038*max(0,7.98-v)
  if mode==6:val+=.048*abs(a-.39)+.11*(g1*-1)+.037*abs(u1+4.3)
  if mode==7:val=-.079*min(9.83,v)+.78*anti+.123*slip+.056*drift+.023*max(0,h-1.88)
  if mode==8:val=.86*anti+.088*slip+.03*drift+.12*abs(a-.3)+.024*abs(h-1.5)
  if held:val-=.118
  if win:val-=.072
  # Reward a recoverable reaction after first touching the rail.
  late=[q for q in post if fc+8<=q[0]<=fc+44]
  high=min((q[2]+.89*max(0,3.98-q[1]) for q in late if q[0]>fc+19),default=6.5)
  bounce=max(-4.,min(9.,1.27*(Gc-.573*Vc/Rc)+.55*Uc+.23*(Vc-6.)))
  arm=.086*(6.0-bounce)+.43*max(0.,high-3.81)+.56*max(0.,3.91-Rc)+.21*max(0.,Dc-3.81)
  if mode>=9:
   val=arm*.57+.21*anti+.091*slip+.04*drift-.023*min(9.51,v)
   if mode==10:val+=.028*max(0.,8.3-V0)+.013*max(0,6.3-U0)+.06*abs(a-.079)
   if mode==11:val+=.051*abs(a+.78)+.021*abs(u-.69)
   if mode==12:val+=.016*max(0.,9.8-Vc)+.025*max(0.,1.43-g1)+.053*abs(a-.7)
   if mode==13:val-=.044*min(v,11.7)+.036*min(8.7,U0)
  if held:val-=.13
  # Ray from the free motion to the next contact plane. Use exact state for
  # subsequent frames. Keep a set of both feasible pickup and feasible catch.
  def deficit(q):
   _,r1,d1,s1,a1,w1,*_=q
   pro=w1-.573*s1/max(.01,r1);acc=22.+s1**2/max(.01,r1);ret=min(.28,max(0.,-2*a1/acc))
   # Vertical drop through the moment when the radius reaches the same value.
   vdrop=ret*(ret*9.9-pro)
   # Distance to the top of the inner face near R=3.8.
   can=max(.04,4.-(5.435-r1)**2)**.5
   return d1+vdrop-5.15+can+.25*max(0,3.72-r1)-.012*min(12.,s1)
  reach=deficit(climb)
  span=[q for q in post if fc+11<=q[0]<=fc+57]
  rail=min((deficit(q)+.04*max(0,5.57-q[3])+.65*max(0.,3.67-q[1])for q in span if q[0]>fc+21),default=4.)
  if not picks or not span:reach+=2.8
  aim=abs(a-([.114,.20,-.075,.34,-.267,.64][mode%6] if not j else [-.44,-1.38,-.04,-.33,-.57,-.17][mode%6]))
  shape=reach*.78+.285*rail+.085*arm+.12*anti-.009*min(10.,Vc)+.26*max(0.,3.8-Rc)
  val=shape+.165*aim+.013*abs(u)
  if held:val-=.29
  if have and win:val=-20+.003*(f-eta)-.05*T-.057*A
  case=(int(have),int(held),round(d*610),round(h*190),round(v*44),round(a*144),round(R0*182),round(D0*170),round(Dc*72),round(Gc*20))
  return val,gap,have,held,win,case,meet,start,climb,stop,lift,at,last,lag,anti,slip,drift,under,high,arm,bounce,reach,rail,aim,shape
 pop=[];done=set();bank=[];ns=0
 def init(y):
  if y[:st]!=x[:st] or len(y)<end or max(y[st:end])>15:return
  q=bytes(y[st:end:2])
  if q not in bank:bank.append(q)
 init(x)
 for pr in parents.split(','):
  if pr=='-':continue
  spec=pr.split('@');pr=spec[0]
  for i in range(10 if len(spec)>1 else 24):
   if not (W/(pr+str(i)+'.tas')).exists():break
   ref=get(pr+str(i))
   if len(spec)>1:
    for dt in (-10,-6,-4,-2,0,2,4,6,10):
     o=int(spec[1])+dt;temp=x.copy();temp[st:end]=ref[st+o:end+o];init(temp)
   else:init(ref)
 print('seed bank',tag,len(bank),st,end,flush=True)
 def mutate(old,data,wide):
  q=bytearray(old);N=M;lo=0;hi=M
  mid=round(((data[6][0]if data else eta)-st)/2)
  if data:
   l,r=rand.choice([(-89,12),(-47,22),(-66,-8),(-33,12),(-47,23),(-11,22),(7,38),(-81,-19),(-127,16),(-115,-27),(-86,-12),(-41,2)])
   lo=max(lo,mid+l);hi=min(hi,mid+r)
   if hi-lo<6:lo=0;hi=N
  for _ in range(rand.choice([1,1,1,1,2,2,3,4] if not wide else [1,2,2,3,4,6,7])):
   i=rand.randrange(lo,hi);k=rand.random()
   z=rand.choice([1,1,1,2,2,3,5,7,10,15,22] if not wide else [2,5,8,14,18,28,42])
   if k<.33:
    cuts=[i for i in range(max(lo,1),hi) if q[i]!=q[i-1]]
    if not cuts:continue
    i=rand.choice(cuts)
    if rand.random()<.5:
     a=max(lo,i-z);q[a:i]=bytes([q[i]])*(i-a)
    else:
     a=min(hi,i+z);q[i:a]=bytes([q[i-1]])*(a-i)
   elif k<.49:
    h=min(hi,i+z+1)
    if rand.random()<.5:q[i:h]=q[i+1:h]+q[i:i+1]
    else:q[i:h]=q[h-1:h]+q[i:h-1]
   elif k<.69 and data:
    a=data[6][6]+.037*(i-mid+z/2)
    if i<mid-5:a+=rand.uniform(2.3,4.21)
    elif i<mid+3:a+=rand.uniform(.14,2.71)
    elif i>=mid+15:a+=rand.uniform(-.22,1.67)
    else:a+=rand.uniform(-.3,1.28)
    h=min(N,i+z);q[i:h]=bytes([D[round(a*4/math.pi)%8]])*(h-i)
   elif k<.78 and pop:
    h=min(hi,i+z);q[i:h]=rand.choice(pop)[1][i:h]
   elif k<.87:
    h=min(hi-1,i+z);q[i],q[h]=q[h],q[i]
   else:
    h=min(hi,i+z);q[i:h]=bytes([rand.choice(D+D+(0,))])*(h-i)
  return bytes(q)
 def savepop(top,final=False):
  rows=[]
  for i,(a,q) in enumerate(top[:50 if final else 2]):
   y=x.copy();y[st:end]=[u for u in q for _ in range(2)]
   save(y,W/f'{tag}{i}.tas')
   rows.append([a[0],[],a[2] and a[4],a[2],a[3],a[4],*[[round(u,5)for u in v]for v in a[6:10]],a[11],a[12],round(a[14],6),a[17],*a[18:]])
  (W/(tag+'.json')).write_text(json.dumps(rows))
 try:
  for gen in range(gens):
   batch=list(bank) if not gen else []
   done.update(batch)
   for _ in range(n*35):
    if len(batch)>=(max(n*3,len(bank)+192) if gen==0 else n):break
    if not pop or rand.random()<.044:
     b=mutate(rand.choice(bank),None,True)
    else:
     a,b=pop[int(rand.random()**1.22*len(pop))]
     b=mutate(b,a,rand.random()<.18)
    if b not in done:batch.append(b);done.add(b)
   for q,r in zip(batch,many(p,[cmd(c)for c in batch],n=108)):
    ns+=1
    a=score(r)
    if a is not None:pop.append((a,q))
   if not pop:continue
   keys=set();sel=[]
   # Preserve solutions on both sides of the scoring surface and each side of the catch threshold.
   for how,count in enumerate((14,12,11,7,10,9,11,8,9,10,10,9,8,9,11,7,7,10,9,10,8,11,10,10,11,11,9,8,9,7)):
    def rank(a):
     v,m,h,ret,ok,*_=a;z=a[9];l=a[10];lag,b,s,k=a[13:17]
     if how==0:return (not (h and ok),not h,v)
     if how==1:return (not ok,not ret,m,v)
     rho,keep,ang,shape=a[21:25];gc=a[8][5];c=ang*.23
     if how<9:
      return (shape+(.1,.8,1.73,2.92,4.2,7.21,12.32,28.,74.)[how]*m+c,)
     if how<14:
      return (min(6.,max(0.,shape+.06))*(.08,.25,.6,1.,1.42)[how-9]+m+.021*ang,)
     if how==14:return (not h,rho+c,)
     if how==15:return (not h,keep+.32*b,)
     if how==16:return (not h,shape-.053*a[8][3]-.085*a[6][3])
     if how==17:return (not h,shape+.036*abs(a[6][3]-9.06)+.053*abs(a[6][4]))
     if how==18:return (not h,b+.036*s+.09*ang)
     if how==19:return (not h,-a[20]+.47*b,)
     if how==20:return (not h,a[18]+b*.16+.055*s,)
     if how==21:return (not h,b-.065*a[7][4]+c)
     if how==22:return (not h,a[19]*.31-.073*a[6][3]+.42*b,)
     if how==23:return (not h,a[19]-.01*a[6][4]+.076*ang,)
     if how==24:return (not h,.118*shape-.105*gc+.023*ang)
     if how==25:return (not ret,m+.023*ang+.015*b)
     if how==26:return (b+.146*s+3.63*m+.08*ang,)
     if how==27:return (rho+2.5*m-.054*a[8][3]+.18*ang,)
     if how==28:return (min(4.,max(0.,keep+.24))*.12+m+.084*ang,)
     return (not h,.26*shape+.63*b-.067*a[6][3])
    opts=sorted(pop,key=lambda s:rank(s[0]))
    take=0
    for a,q in opts:
     if a[5] in keys:continue
     keys.add(a[5]);sel.append((a,q));take+=1
     if take>=count:break
   pop=sel
   best=pop[0][0];limit=min((z[6][7]for z,_ in pop if z[4]),default=9.)
   wins=sum(e[2] and e[4] for e,q in pop)
   if gen%4==0 or gen==gens-1 or wins:
    print(tag,gen,ns,wins,'mind',round(limit,5),'pt',*[round(t,3)for t in best[6][1:5]],'land',*[round(t,3)for t in best[7][1:5]],'end',*[round(t,3)for t in best[9][1:6]],flush=True)
    savepop(pop,gen==gens-1 or wins>14)
   if wins>14:break
 finally:p.close()
if __name__=='__main__':run(*sys.argv[1:])
