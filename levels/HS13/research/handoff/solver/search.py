from boxes import *
def evolve(p,make,sample,mut,score,tag,base,n0=672,n=320,gens=20,keep=50,goal=20,trace=0,stride=6,end=0,wit=None):
 pop=[];seen=set();best=1e12
 for g in range(gens):
  opts=[];cs=[]
  target=n if g else n0
  for _attempt in range(target*80):
   if len(opts)>=target:break
   o=sample() if not pop or rng.random()<.1 else mut(pop[int(rng.random()**2*len(pop))][1])
   k=tuple(o)
   if k in seen:continue
   ranges=make(o);seen.add(k)
   opts.append(o);cs.append(dict(ranges=ranges,limit=end,trace_from=trace,trace_stride=stride,pose=True,witness=bool(wit),witness_bodies=wit or []))
  for o,r in zip(opts,many(p,cs)):
   if 'error' in r:raise ValueError((o,r))
   z=score(r)
   if z is not None:pop.append((z[0],o,*z[1:]))
  pop.sort(key=lambda z:z[0]);bins=set();sel=[]
  for rec in pop:
   key=tuple(round(z,2) for z in rec[3])
   if key in bins:continue
   sel.append(rec);bins.add(key)
   if len(sel)>=keep:break
  pop=sel
  if not pop:continue
  wins=sum(z[2] for z in pop)
  final=wins>=goal or g==gens-1 or not cs
  if pop[0][0]<best or final:
   best=pop[0][0];print(tag,g,wins,round(best,3),str(pop[0][1])[:45],*[round(u,2) for u in pop[0][3]],str(pop[0][4:])[:120],flush=True)
   # Checkpoint the champion immediately. Only materialize the whole
   # population at the end, when the next route stage can read it.
   written=pop if final else pop[:1]
   for j,(_,o,*_) in enumerate(written):
    y=base.copy()
    for t,w,k in make(o):y[t:w]=[k%256]*(w-t)
    save(y,W/f'{tag}{j}.tas')
   (W/(tag+'.json')).write_text(json.dumps(written))
  if final:break
 return pop
