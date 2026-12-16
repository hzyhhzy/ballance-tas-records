"""Compare the winding number, height relative to the supporting rail, and radius near P54/P55."""
from siphon import *
from tweak import *
def spins(tr):
 out=[];q=0;tprev=None
 for i,k,sec,e,l,*_ in tr:
  if not k:continue
  v=k['position']+k['velocity']
  t,r,w,u=state(v)
  if tprev is not None:q+=math.remainder(t-tprev,math.tau)
  else:q=t
  tprev=t
  out.append((i,v[1],q/math.tau,r,w,u,v[4],v[1]-.57295779513*q,e))
 return out
