from launch21 import *
def endrun(seed='path250',tag='floor25',st=11104,end=11574,gens=28,pr='path25',stage=1,mode=0):
 st=int(st);end=int(end);gens=int(gens);stage=int(stage);mode=int(mode)
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 print('parents',len(pool),flush=True)
 def score(r):
  if not r.get('ball')or r['lives']!=4:return
  a,y,z,v,vy,w=pose(r)
  off=abs(a+724.04)
  if stage==1:
   err=.188*(z-575)+.061*min(abs(a+726.1),abs(a+721.91))+.38*max(0,off-2.4)+.039*abs(v)+.153*(w+14.3)+1.79*max(0,-154.41-y)+.042*max(0,-154-y)+.029*abs(vy)
   ok=y>-155.1 and off<3.95 and w<-10.6 and z<581
  else:
   tr=r['trace']
   passed=any(s==3 for i,k,s,*_ in tr)
   ic=next((i for i,k,s,*_ in tr if s==3),end+20)
   ok=y>-156.68 and off<3.4 and w<-10.6 and passed
   err=.153*(z-529)+.084*off+.51*max(0,off-2.32)+.047*abs(v+.71*(a+724.1))+.146*(w+14.2)+1.61*max(0,-155.23-y)+.029*abs(vy)+.014*(ic-end)
  if ok:err-=9
  return err,ok,pose(r),r['energy'],r['sector']
 if not mode:
  for i,q in enumerate(pool):
   if i%3==0:
    d=200+3*(i%19);ref=get('fixedbase')
    q[st:end]=[k&15 for k in ref[st+d:end+d]]
   else:q[st:end]=[8]*(end-st)
 tune(p,pool,tag,end,score,n0=693,n=285,gens=gens,keep=70,trace=None if stage==1 else end-157,stride=6,allowed=(8,8,8,8,8,8,9,10,9,10,9,10,1,2),nudge=64)
 p.close()
if __name__=='__main__':endrun(*sys.argv[1:])
