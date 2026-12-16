"""Maximize motion after the wall under both local input edits and changes to earlier airborne rotation."""
from crossend import *
def run(seed,tag,st,end,pr='-',mode=0,gens=25,duration=110,nudge=20):
 st,end,mode,gens,duration,nudge=map(int,(st,end,mode,gens,duration,nudge))
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 def score(r):
  if not r.get('ball')or r['lives']!=5 or r['energy']<3670:return
  x,y,z,v,g,w=pose(r);a,b,c=r['ball']['angular_velocity']
  h=y+285.24;u=z-Z
  err=abs(u)+.12*abs(w)
  if x< -647.65 or y< -286.6 or abs(u)>2.38:return
  normal=min(10.,max(-3.,(x+647.6)))+.29*min(9,v)+.044*min(2.13,g)+1.68*min(0,h)+.153*min(2.4,-c)
  extrap=x+647.6+.65*v+.17*min(h,0)+.12*g-.17*c
  cost=.053*err-.8*normal-.2*extrap
  if mode==1:cost=-1.2*(x+647.6)-2.1*min(0,h)-.379*v+.15*c-.077*g+.035*err
  if mode>=2:cost=-(x+647.6)-[.217,.32,.157,.29,.13][mode]*v-.12*min(.28,h)+.013*abs(g)+.092*err+.3*max(0,abs(u)-1.68)
  ok=x>-644.8 and h>-.6 and v>3.
  return cost,ok,pose(r),[round(u,3)for u in (a,b,c)],r['energy']
 keys=(4,4,4,4,4,4,4,5,5,5,5,6,6,6,6,1,2,0)
 tune(p,pool,tag,end,score,n0=808,n=238,gens=gens,keep=80,allowed=keys,mutable=(st,min(end,st+duration)),nudge=nudge)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
