"""Approach the last rail from the inside and bounce off it ahead of the wall-to-deck jump."""
from side41 import *
def run(seed,tag,st,end,pr,eta,mode=0,gens=21,dz=0.):
 st,end,eta,mode,gens=map(int,(st,end,eta,mode,gens));dz=float(dz)
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 print('pool',len(pool),flush=True)
 def score(r):
  if r['energy']<4200 or not r.get('ball')or r['lives']!=5:return
  x,y,z,v,g,w=pose(r)
  tr=[(t,k['position']+k['velocity'])for t,k,*_ in r['trace'] if k]
  if not tr:return
  def rail(a,b,c,u,h,j):
   return .63*abs(a+449.82)+1.67*abs(b+293.12)+1.14*abs(c+1123.974-dz)+.138*abs(u-13.52)+.159*abs(h+1.03)+.197*abs(j-6.17)
  def bump(a,b,c,u,h,j):
   return 1.52*abs(a+449.05)+1.96*abs(b+293.17)+1.33*abs(c+1123.61-dz)+.153*max(0,12.92-u)+.232*max(0,4.33-h)+.187*abs(j-5.22)
  def climb(a,b,c,u,h,j):
   return .74*abs(a+448.526)+1.13*max(0,-292.85-b)+.95*abs(c+1123.374-dz)+.106*abs(u-.33)+.211*max(0,9.-h)+.103*abs(j+.087)
  a,f,k=min((rail(*k)+.002*abs(t-eta+10),t,k)for t,k in tr)
  b,h,l=min((bump(*k)+.002*abs(t-eta+4),t,k)for t,k in tr)
  c,j,m=min((climb(*k)+.002*abs(t-eta-3),t,k)for t,k in tr)
  e=.286*max(0,-447.02-x)+.183*max(0,x+444.3)+.82*max(0,-290.56-y)+.22*abs(z+1120.73)+.086*max(0,3.64-v)+.11*max(0,6.46-w)+.018*abs(g)
  if mode==0:err=.808*a+.361*b+.14*c+.062*e
  if mode==1:err=.319*a+.86*b+.324*c+.098*e
  if mode==2:err=.18*a+.30*b+.97*c+.21*e
  if mode==3:err=.064*a+.144*b+.276*c+.61*e
  if mode==4:err=.105*a+.314*b+.56*c+.19*e
  if mode==5:err=.12*a+.88*b+.081*c+.028*e
  ok=x>-447.68 and y>-291.2 and -1122.45<z<-1110.2 and v>1.4 and w>4.58
  if ok:err=-21+.055*a+.064*b+.054*c+.44*e-.117*(z+1121)-.108*min(3,g)
  brief=lambda a:[round(u,3)for u in a]
  return err,ok,pose(r),f,round(a,3),brief(k),h,round(b,3),brief(l),j,round(c,3),brief(m)
 if mode in (0,4,5):
  for name,at in [('high26a',33864),('qmd0',32575)]:
   old=get(name)
   for off in range(-48,52,9):
    u=at-eta+off
    for mix in range(st,eta-34,16):
     q=pool[0].copy();q[mix:end]=old[mix+u:end+u];pool.append(q)
  for _ in range(318):
   q=rng.choice(pool[:5]).copy()
   i=rng.randint(st,eta-92);j=rng.randint(max(i+5,eta-179),eta-53);k=rng.randint(j+4,eta-12);l=rng.randint(eta-12,eta+21)
   for t,u,keys in [(i,j,[4,4,5,5,5,6]),(j,k,[4,4,4,6,6,5]),(k,l,[6,6,6,6,4,2]),(l,end,[6,6,6,6,2])]:q[t:u]=[rng.choice(keys)]*(u-t)
   pool.append(q)
 tune(p,pool,tag,end,score,n0=max(584,len(pool)+17),n=201,gens=gens,keep=74,goal=26,trace=max(st,eta-51),stride=3,allowed=(4,4,4,4,5,5,6,6,6,6,6,2,2,1,0),mutable=(st,min(end,eta+[9,17,39,91,53,14][mode])),nudge=[37,23,20,26,32,26][mode])
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
