"""Move along the outside rail to P22 and conserve -Z before the rightward slalom."""
from launch21 import *
def run(seed,tag,st,pr,mode=0,gens=19,lead=94,style=0):
 st,mode,gens,lead,style=map(int,(st,mode,gens,lead,style))
 end=[8864,8930,9028,9098,9168,9206,9206][mode]-lead
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 def score(r):
  if not r.get('ball')or r['lives']!=4 or r['energy']<2117:return
  x,y,z,u,g,w=pose(r)
  X,Y,Z,U,G,V=[(-863.2,-87.04,736.9,-.7,.33,-15.91),(-863.3,-87.77,729.,-1.4,-.42,-15.14),(-863.87,-91.28,718.12,-.67,-1.04,-15.84),(-864.55,-91.43,710.16,2.15,-1.72,-14.14),(-861.74,-94.13,702.8,7.42,.09,-13.18),(-858.87,-94.14,698.9,10.29,-3.46,-13.54),(-858.87,-94.14,698.9,10.29,-3.46,-13.54)][mode]
  v=z-Z
  a=x-X+(min(.76,U/V*-1) if mode>2 else 0)*v
  dy=y-Y+G/(-V)*v
  if style and mode<3:a+=style
  if mode<4:
   f=.498*abs(a)+.58*abs(dy)+.062*abs(u-U)+.095*abs(g-G)+.357*v+.263*(w-V)+.226*max(0,w-V+.3)+.145*max(0,abs(u)-3.5)
   if mode==3:f+=.146*max(0,U-u)
   return f,abs(a)<.7 and abs(dy)<.5 and v<1.05 and w<V+.6,pose(r),r['energy']
  if r['energy']<2210:return
  q= .421*v-.258*(x-X)+.237*(w-V)-.123*(u-U)
  f=q+.675*abs(a)+.553*abs(dy)+.129*abs(g-G)+.083*abs(u-U)+.135*max(0,abs(w-V)-.43)
  if mode==4:f+=.093*abs(y-Y)+.112*abs(u-U)
  if mode>=6:f+=.229*abs(u-U)+.099*abs(g-G)+.184*abs(w-V)
  return f,abs(a)<.65 and abs(y-Y)<.82 and w<V+.65 and u>U-1.35,pose(r),r['energy']
 for h in range(52):
  q=rng.choice(pool[:13]).copy()
  if h<14:
   q[st:end]=[8]*(end-st)
  for _ in range(1+h%5):
   i=rng.randrange(st,end);n=min(end-i,rng.randrange(1,38))
   q[i:i+n]=[rng.choice((8,8,8,9,9,10,10,1,2))]*n
  pool.append(q)
 tune(p,pool,tag,end,score,n0=593,n=192,gens=gens,keep=61,trace=end+1,stride=10,allowed=(8,8,8,8,8,8,9,9,9,10,10,1,2,0),nudge=24)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
