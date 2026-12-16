"""Evaluate the third checkpoint on a fresh input tail, including held key / Esc tests. Report net elapsed frames and the actual state returned under that input."""
from crossend import *
from collect import withpause
def run(seed,tag,st,cut,end,pr='-',goal=4056,limit=38,ntest=26,early=0):
 st,cut,end,goal,limit,ntest,early=map(int,(st,cut,end,goal,limit,ntest,early));p=Probe(st,seed,nt)
 pool=parents(seed,pr,st)[:limit];print('pool',len(pool),flush=True)
 cs=[];seen=set();args=[]
 for j,x in enumerate(pool):
  for i in [cut,*range(st+2,cut+1,17)]:
   key=bytes(x[st:i])+bytes([4])*(end-i)
   if key in seen:continue
   seen.add(key);args.append((j,i))
   cs.append(dict(ranges=edits(x,st,i)+[[i,end,260]],limit=end,stop_at_checkpoint=True,pose=True))
 rows=[]
 for (j,i),r in zip(args,many(p,cs)):
  if r.get('sector')!=4 or not r.get('checkpoint') or not r.get('ball')or r['lives']!=5:continue
  a,b,c,v,g,w=pose(r);t=r['checkpoint']
  if v<8:continue
  rows.append([t-.9*v+.11*abs(w),t,j,i,v,r['energy'],pose(r)])
 rows.sort();best=[];used=set()
 for q in rows:
  if tuple(q[-1])in used:continue
  used.add(tuple(q[-1]));best.append(q)
  if len(best)>=ntest:break
 print('gates',len(rows),best[:1],flush=True)
 if not best:p.close();return
 masks=[];opts=[];trials=[]
 for h,(_,t,j,i,v,e,R) in enumerate(best):
  x=pool[j].copy();x[i:]=[4]*(len(x)-i);masks.append(x)
  if e>=goal:
   trials.append([t-.94*v+.128*abs(R[-1]),t,0,0,h,e,R,0])
  for f in [t-19,t-117,t-247,t-310,t-401,t-453]:
   if f<st:continue
   delays=[75,95,127,161,191,239,291,377,447,522,607,744] if h<5 else [95,147,219,321,488,635]
   for n in delays:
    opts.append((f,n|1,h))
 def test(ops):
  for b in range(0,len(ops),158):
   sub=ops[b:b+158];qs=[]
   for f,n,h in sub:
    y=withpause(masks[h],f,n)
    qs.append(dict(ranges=edits(y,st,end+n+1),limit=end+n+1,pose=True,stop_at_checkpoint=True))
   for (f,n,h),r in zip(sub,p.ask(qs)):
    if not r.get('checkpoint')or r['sector']!=4 or r['lives']!=5 or not r.get('ball'):continue
    raw=r['checkpoint'];t=raw-n-1;state=pose(r)
    if r['energy']<goal or state[3]<7.1:continue
    pen=math.dist(state,best[h][-1])
    trials.append([t-.94*state[3]+.128*abs(state[-1])+.004*(n+1)+min(2,pen),raw,f,n+1,h,r['energy'],state,pen])
 test(opts)
 trials.sort()
 if not trials:print('no pause for',goal);p.close();return
 if trials[0][3]>0:
  _,raw,f,n,h,*_=trials[0]
  test([(i,j-1,h)for i in range(f-6,f+9,1) for j in range(max(10,n-42),n,2)if i>=st and i<raw-n-4])
 trials.sort();goods=[];seen=set()
 for rec in trials:
  _,raw,f,n,h,e,state,pen=rec;key=tuple(state)+(raw-n,n)
  if key in seen:continue
  seen.add(key)
  x=masks[h]if n==0 else withpause(masks[h],f,n-1)
  taps=[i for i,k in enumerate(x[:raw+1])if k&128]
  assert len(taps)%2==0 and all((b-a)%2==0 for a,b in zip(taps[::2],taps[1::2]))
  early=sum(b-a for a,b in zip(taps[::2],taps[1::2]))-n
  save(x,W/(tag+str(len(goods))+'.tas'));goods.append(dict(raw=raw,effective=raw-early-n,extra=n,tap=f,score=e,velocity=state[3:],position=state[:3],start=best[h][3],err=pen))
  if len(goods)>=27:break
 (W/(tag+'.gate')).write_text(json.dumps(goods));print(goods[0],flush=True)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
