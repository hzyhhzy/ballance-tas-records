"""Run a diverse set of impact states before the first checkpoint; score by the
actual next sector and the speed while leaving. Only the live directional keys vary."""
from firsthop import *
import random
def run(seed,tag,st,t,extra='-',g=54,n=238,noise=71528,style=0):
 st,t,g,n,noise,style=map(int,(st,t,g,n,noise,style))
 assert (st|t)%2==0
 R=random.Random(noise);p=Probe(st,seed,nt);pc=p.seed;end=t+90
 X,Y,Z=-908.45056,-49.3093763,848.49567
 assert len(pc)>=end
 I=(t-st)//2;M=I+45
 bank=[];seen=set();pop=[];keys=(8,8,8,9,9,10,10,10,1,2,0,5,6,4)
 def take(c):
  c=bytes(c)
  if len(c)==M and not max(c)>15 and c not in seen:bank.append(c);seen.add(c)
 def remap(src,D):
  for s0 in (-8,-4,0,6,14):
   a=src[st+D+s0:end+D+s0:2]
   if len(a)!=M:continue
   a=[k&15 for k in a]
   if s0!=0 and max(src[st+D+s0:t+D+s0:2])>15:continue
   for j in (0,14,I-86,I-56):
    j=max(0,j)
    c=pc[st:st+2*j:2]+a[j:]
    take(c[:I]+[9]*45)
    if s0==0:take(c)
 take([k&15 for k in pc[st:end:2]])
 for pr in extra.split(','):
  if not pr or pr=='-':continue
  q,u=pr.split(':');d=int(u)-t
  if (W/(q+'.tas')).exists():remap(get(q),d)
  else:
   for i in range(25):
    k=q+str(i)
    if not (W/(k+'.tas')).exists():break
    y=get(k)
    if d==0 and y[:st]==pc[:st]:take([a&15 for a in y[st:end:2]])
    elif i<3:remap(y,d)
 def mutate(b,wide):
  q=bytearray(b)
  for _ in range(R.choice([1,1,1,2,2,2,3,4] if not wide else[1,2,3,4,5,7,11])):
   a,b=R.choice([(-125,-57),(-99,-44),(-80,-26),(-74,-33),(-56,-18),(-47,-5),(-28,-4),(-18,14),(-12,23),(-4,26),(-178,-76)])
   i=R.randrange(max(0,I+a),max(1,I+b));lo=max(0,I+a);hi=min(M,I+b+1)
   d=R.choice([1,1,1,1,2,2,3,5,9,13] if not wide else[2,3,5,6,9,12,18,31]);l=min(i+d,M)
   how=R.random()
   if how<.29:
    at=[j for j in range(max(1,lo),hi) if q[j]!=q[j-1]]
    if not at:continue
    h=R.choice(at)
    if R.getrandbits(1):
     j=min(h+d,M);q[h:j]=bytes([q[h-1]])*(j-h)
    else:
     j=max(h-d,0);q[j:h]=bytes([q[h]])*(h-j)
   elif how<.47:
    h=R.choice(bank) if not pop or R.random()<.38 else R.choice(pop)[1]
    if R.random()<.32:l=M
    q[i:l]=h[i:l]
   elif how<.64:
    j=R.randrange(max(0,i-d*4-1),min(M,i+d*4+2));q[i],q[j]=q[j],q[i]
   elif how<.73:
    a=R.choice([1,2,4,8]);b=a^3 if a<4 else a^12
    m=R.randint(1,3);j=i+m+R.randrange(10)
    if j+m<M:
     for c,f in ((i,a),(j,b)):
      for k in range(c,c+m):q[k]=(q[k]&~(a|b))|f
   else:
    k=R.choice(keys if i<I-28 else (10,10,8,10,2,9,0,8) if i<I else (9,9,9,8,10,0,1))
    q[i:l]=bytes([k])*(l-i)
  if R.random()<.15:
   j=R.randint(I-4,I+5);q[j:]=bytes([R.choice([9,9,9,9,8])])*(M-j)
  return bytes(q)
 def request(q):return dict(ranges=[[st+2*i,st+2*i+2*m,256+k]for i,k,m in runs(q)],limit=end,pose=True,trace_from=t-56,trace_stride=2)
 def score(r):
  if not r.get('ball') or r['lives']!=3 or r['energy']<1611:return
  a=[(j-t,k['position'][0]-X,k['position'][1],k['position'][2]-Z,*k['velocity'],s)for j,k,s,*_ in r['trace'] if k]
  if not a or any(b[2]>-52.8 or max(abs(q)for q in b[4:7])>23.0 for b in a):return
  cp=next((b for b in a if b[7]==2 and b[2]<-51.),None)
  d,h=min((math.hypot(x,y-Y,z),b)for b in a for _,x,y,z,*_ in (b,))
  if d>8.6:return
  b=max(a,key=lambda q:q[5]-2.93*abs(q[3]-4.19)-.85*abs(q[1]+.6))
  j,u,y,z,v,g,w,_=b
  pre=min(a,key=lambda q:.52*abs(q[1]+.56)+.68*abs(q[3]-4.4)+.04*max(0,q[4]+8.6)+.29*max(0,q[5]+3.89)+.38*abs(q[2]+56.752))
  i0,x0,y0,z0,u0,g0,w0,_=pre
  front=abs(x0+.566)+2.4*abs(y0+56.737)+.41*abs(z0-4.44)+.126*abs(u0+8.99)+.058*abs(g0+3.82)+.061*abs(w0+13.6)
  v0=max(0.,g);dt=math.log1p(.075*v0)/1.5;C=(1.-math.exp(-1.5*dt))/1.5
  U=u+v*C+14.26*(dt-C);W0=z+w*C-14.26*(dt-C)
  lift=Y-y-(v0-20*dt)/1.5+.062*U**2+.069*W0**2
  base=.41*abs(u+.65)+.67*abs(y+56.764)+.32*abs(z-4.21)+.057*abs(v+3.06)+.057*abs(w+10.89)-.17*min(8.11,g)
  late=a[-1]
  dt=h[0]
  win=bool(cp);speed=.008*j+.065*(w+12)+.034*abs(u+.661)+.11*max(0,-56.84-y)
  settled=max(-19.,late[6])+.82*abs(late[4])+.31*abs(late[1])+.61*max(0,late[2]+56.81)
  val=d+.00059*dt+.00042*abs(v)+.001*speed
  if cp:val=-30+.036*cp[0]+.089*late[3]+.032*settled+.11*max(0.,cp[2]+55.28)
  key=tuple(round(x*v)for x,v in zip(b[:7],(1,298,498,210,22,32,20)))+(round(120*d),)
  return val,win,key,d,b,pre,h,front,lift,base,speed,cp,pose(r),r['energy'],late
 def savebest(pop,done):
  results=[]
  for k,(a,q)in enumerate(pop[:55 if done else 1]):
   z=pc.copy();z[st:end]=[c for m in q for c in (m,m)];save(z,W/f'{tag}{k}.tas')
   results.append([a[0],[],a[1],a[12],a[3],a[4],a[6],a[11],a[13],a[5]])
  (W/(tag+'.json')).write_text(json.dumps(results))
 try:
  for gen in range(g):
   batch=bank.copy() if gen==0 else []
   for j in range(n*20):
    if len(batch)>=(n if gen else max(len(bank)+164,n*3)):break
    if not pop or R.random()<.09:k=R.choice(bank)
    else:k=pop[int(R.random()**1.25*len(pop))][1]
    u=mutate(k,R.random()<.141)
    if u in seen:continue
    batch.append(u);seen.add(u)
   for c,r in zip(batch,many(p,[request(q)for q in batch],109)):
    a=score(r)
    if a is not None:pop.append((a,c))
   if not pop:raise ValueError('missed checkpoint approach')
   keep=[];ids=set()
   for m,nkeep in enumerate((17,10,13,9,11,9,7,7,9,11,10,8,8,7,9,7)):
    def grade(item):
     a=item[0];val,win,key,d0,b,pre,h,front,lift,base,spd=a[:11];j,x,y,z,u,g,w,_=b
     late=a[-1]
     if win:return -50+val+.03*abs(late[4])*(m%2)+.045*late[6]*(m%3)
     return (val,lift+.122*base+.17*d0+.12*abs(j),front+.21*base,.55*front+.69*base+.042*lift,d0+.34*base,d0+.22*spd+.025*j,d0-.012*g,base+.065*d0,d0+.017*abs(u+3.9)+.012*abs(w+11.9),lift+.14*spd+.073*abs(h[3]),d0+.105*front+.015*j,d0+.11*abs(z-4.1)+.016*abs(w+12.),base+.59*lift+.053*j,d0+.275*abs(x+.57)+.078*abs(z-4.14)-.032*g,lift-.23*y+.082*abs(u+2.34)+.081*base,d0+.22*abs(h[1])+.037*abs(h[4]-3.17))[m]
    used=0
    for a,c in sorted(pop,key=grade):
     if a[2] in ids:continue
     ids.add(a[2]);keep.append((a,c));used+=1
     if used>=nkeep:break
   pop=sorted(keep,key=lambda q:q[0][0]);best=pop[0][0];hits=sum(a[1]for a,c in pop)
   done=gen==g-1 or hits>34
   if done or gen%4==0 or hits:
    savebest(pop,done)
    print(tag,gen,len(seen),hits,round(best[3],7),*[round(z,3)for z in best[4][:7]],flush=True)
   if done:break
 finally:p.close()
if __name__=='__main__':run(*sys.argv[1:])
