"""Improve the wood spiral in a fixed time window. Use pitch/phase rather than the last contact's vertical jitter."""
from helix5 import *
def run(seed,tag,st,end,pr,mode=0,gens=21,eta=0,cut=0,wid=29):
 st,end,mode,gens,eta,cut,wid=map(int,[st,end,mode,gens,eta,cut,wid])
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 cut=cut or end
 print('seed',seed,len(pool),flush=True)
 def score(r):
  if not r.get('ball') or r['lives']!=6:return
  q=pose(r);x,y,z,u,g,w=q;ang,rad,v,t=state(q)
  # Calibrate using the centerline instead of the offset of a single vertex.
  a=math.atan2(z+614.666,x-339.837)
  h=-639.086+.572957795*a
  h+=round((y-h)/3.6)*3.6
  cost=.064*abs(t)+.195*abs(rad-4.11)+.173*max(0,.79-g)+.043*max(0,g-3.47)+.142*abs(y-h)
  power=.161*max(0,13.18-v)+.17*max(0,11.6-v)+1.2*max(0,3.85-rad)+.63*max(0,rad-4.47)
  if mode==0:e=-.83*h-.17*y+cost+power-.051*min(14,v)
  if mode==1:e=-.95*h-.05*y+.48*cost+.68*power-.064*min(14,v)
  if mode==2:e=-.74*h-.26*y+.77*cost+1.32*power-.13*min(13.5,v)
  if mode==3:e=-.89*h-.11*y+.21*cost+.52*power-.025*min(13.6,v)
  if mode==4:e=-.75*h-.25*y+cost+power-.066*min(14,v)+.33*max(0,rad-4.12)
  if mode in (5,6,7):
   d,i,k=nearest(r['trace'],points[eta])
   got=touched(r,points[eta])
   if not k or d>=3.59:return
   e=-.92*h-.08*y+.42*cost+.69*power-.062*min(13.7,v)
   if mode==6:e+=.60*power+.1*cost-.073*min(13.5,v)
   if mode==7:e-=.34*power+.2*cost
   if not got:e+=13+6*max(0,d-3)
  safe=abs(rad-4.11)<.35 and abs(y-h)<.24 and v>10.28 and g>-.56 and abs(t)<2.3
  if not safe:e+=4+.86*max(0,-g-.6)
  return e,safe,pose(r),*[round(s,4)for s in (a,h,rad,v,t)],r['energy']
 dirs=(10,6,5,9,10,6,5,9,4,8,1,2,0)
 tune(p,pool,tag,end,score,n0=621,n=183,gens=gens,keep=63,trace=st if mode>=5 else end+1,stride=5,allowed=dirs,nudge=wid,mutable=(st,cut))
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
