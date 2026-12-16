"""Use the unpaused 264 Hz directional guide at both coarse and fine stages.
The guide is only an initial distribution. Candidates must replay from the new history.
"""
import os,sys,runpy
import bare264 as pairs
import arc,tweak as tw
from tweak import *
def reach_pairs(p,pool,tag,blocks,end,score,n0=704,n=256,gens=19,keep=56,goal=40,trace=None,stride=10,delta=30,allowed=(6,10,2,2,4,8,1,0),wit=None):
 st=p.start
 assert all(x[:st]==p.seed[:st] for x in pool)
 lim=len(pool)
 alt=list(pool[:26])
 if pairs.shift is not None:
  ref=tw.get(os.environ.get("HS264_REF","refV12"))
  for i,off in enumerate([0,1,-1,2,-2,3,-3,5,-5,7,-7,9,-9,12,-12,16,-16,22,-22,30,-30,37,-37]):
   dt=2*(round(pairs.shift/2)+off)
   if not 0<=st+dt<end+dt<=len(ref):continue
   q=pool[0].copy()
   q[st:end]=ref[st+dt:end+dt]
   alt.append(q)
 for j in range(min(270, int(.58*max(355,3*(pairs.cap or 220))))):
  q=rng.choice(pool[:min(lim,18)]).copy()
  ts=sorted([max(st,min(end,2*round(rng.randint(a,b)/2))) for a,b,_ in blocks])
  for a,b,(_,__,keys) in zip(ts,ts[1:]+[end],blocks):q[a:b]=[rng.choice(keys)]*(b-a)
  alt.append(q)
 # Keep room for the guide splice and its mutations.
 return pairs.tune_pairs(p,alt,tag,end,score,n0,n,gens,keep,goal,trace,stride,allowed,None,delta,wit)
if __name__=='__main__':
 assert os.getenv('HS_FPS')=='264'
 pairs.shift=None if sys.argv[1]=='-' else int(sys.argv[1]);pairs.cap=int(sys.argv[2])
 sys.argv=sys.argv[3:]
 tw.tune=pairs.tune_pairs
 tw.reach=arc.reach=reach_pairs
 runpy.run_path(str(Path(__file__).resolve().parent/sys.argv[0]),run_name='__main__')
