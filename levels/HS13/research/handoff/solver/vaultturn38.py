"""Use the high outer lip before the last right angle to cut across while retaining both velocity components."""
from crossend import *
def run(seed,tag,st,end,pr='-',mode=0,gens=18,eta=0,bias=0.):
 st,end,mode,gens,eta=map(int,(st,end,mode,gens,eta));bias=float(bias);eta=eta or st+209
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 print('parents',len(pool),flush=True)
 def score(r):
  if not r.get('ball') or r['lives']!=5:return
  a,y,z,v,g,w=pose(r);h=y-roadH(a);l=z-Z
  tr=r['trace']
  def lip(k):
   x,b,c,u,f,j=k['position']+k['velocity']
   return .841*abs(x+721.08)+.25*abs(c+1097.35-bias)+.07*abs(f+.6)+.188*max(0,8-u)+.19*max(0,j+13.8)+.44*abs(-269.75-b)-.026*min(f,4.15)
  def flight(k):
   x,b,c,u,f,j=k['position']+k['velocity']
   dy=b-roadH(x)
   return .345*abs(x+708.54)+.26*abs(c+1118.12)+.315*max(0,13.85-u)+.246*abs(b+275.83)+.13*abs(j+10.12)+.067*abs(f-2.1)
  def rail(k):
   x,b,c,u,f,j=k['position']+k['velocity']
   return .365*abs(x+692)+.14*abs(c-Z)+.16*max(0,13.7-u)+.84*max(0,roadH(x)-b-.55)+.085*abs(j)+.036*abs(b-roadH(x)+.32)
  q,i,u=min((lip(k),i,k)for i,k,*_ in tr if k)
  g1,j,t=min((flight(k),i,k)for i,k,*_ in tr if k)
  g2,k,q2=min((rail(b),i,b)for i,b,*_ in tr if b)
  risk=max(0,abs(l)-2.51)+max(0,-.72-h)+.45*max(0,abs(l+.21*w)-3.13)
  endcost=-.26*(a+683)+.073*abs(l)+.056*abs(w+.53*l)+.157*(14.22-v)+.061*abs(h+.47)+.94*risk
  done=h>-.75 and abs(l)<2.5 and a>-695 and v>11.6 and abs(w)<5.4
  if mode==0:e=.61*q+.35*g1+.15*min(g2,6)+.041*min(10,endcost)+.0028*(i-eta)
  if mode==1:e=.18*q+.64*g1+.31*g2+.076*min(12,endcost)+.006*(j-eta)
  if mode==2:e=.048*q+.13*g1+.46*g2+.67*endcost+.003*(j-eta)-7*done
  if mode==3:e=.014*q+.044*g1+.093*g2+endcost+.002*(k-eta)-8*done
  if mode==4:e=endcost-.033*min(6,g)+.027*g2-8*done
  brief=lambda k:[round(z,3)for z in k['position']+k['velocity']]
  return e,bool(done),pose(r),i,round(q,2),brief(u),j,round(g1,2),brief(t),k,round(g2,2),brief(q2),round(h,2),r['energy']
 if mode in (0,1,2):
  for _ in range(174):
   q=p.seed.copy()
   a=rng.randint(max(st,eta-177),eta-38);b=rng.randint(a+5,eta+37);c=rng.randint(max(b+23,eta+87),eta+231);d=rng.randint(c+10,min(end,eta+360))
   for l,t,keys in ((a,b,(9,1,5,1,9)),(b,c,(5,5,5,5,1)),(c,d,(6,4,4,6,5)),(d,end,(4,4,4,5,6))):
    q[l:t]=[rng.choice(keys)]*(t-l)
   pool.append(q)
 tune(p,pool,tag,end,score,n0=573,n=165,gens=gens,keep=62,trace=max(st,eta-87),stride=8,allowed=(1,1,1,5,5,5,9,9,4,4,4,4,6,6,6,2),nudge=47 if mode<3 else 26)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
