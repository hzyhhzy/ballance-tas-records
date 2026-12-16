from launch21 import *
def twin(seed='aim210',tag='s21',st=7920,diff=106,gens=25,pr='aim21',mode=0):
 st=int(st);diff=int(diff);end=8550-diff;gens=int(gens);mode=int(mode)
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 print('parents',len(pool),flush=True)
 def score(r):
  if not r.get('ball')or r['lives']<3:return
  tr=r['trace'];a,y,z,v,vy,w=pose(r)
  d,i,k=nearest(tr,P21);h,j,b=nearest(tr,L21)
  if not k or not b:return
  aa=touched(r,P21);bb=r['lives']==4;ok=aa and bb
  err=1.2*max(.0,d-2.95)+.21*d+.12*h+max(0,h-4.45)+.032*abs(a+864.34)+.034*(w+14)+.06*max(0,-84-y)+.002*max(i,j)+.1*abs(k['velocity'][2]+14)
  if aa:err-=5
  if bb:err-=4
  if ok:err=-15+.188*(z-750)+.068*abs(a+863.9)+.034*abs(v+.42*(a+864.1))+.153*(14.18+w)+.091*abs(y+82.33)+.325*max(0,-84-y)+.021*abs(vy)+.004*(max(i,j)-end)
  return err,ok,pose(r),i,round(d,3),j,round(h,3),r['energy'],r['lives']
 if not mode:
  ref=get('fixedbase')
  for i,q in enumerate(pool):
   t=max(st,8188-diff)+diff
   q[(t-diff):end]=ref[t:end+diff]
  if len(pool)<10:
   for h in range(-20,24,4):
    q=p.seed.copy();t=max(8188-diff,st);q[t:end]=ref[t+diff+h:end+diff+h];pool.append(q)
 tune(p,pool,tag,end,score,n0=836,n=344,gens=gens,keep=72,trace=end-195,stride=5,allowed=(8,8,8,8,9,9,9,9,9,10,10,10,1,2),nudge=42)
 p.close()
if __name__=='__main__':twin(*sys.argv[1:])
