"""Cross the bridge row without braking and reverse on the last steel rim.
Distinguish the entry above P23 from sneaking up from the underside.
"""
from launch21 import *
def run(seed,tag,st,end,pr='-',mode=0,gens=28,eta=8860,side=1):
 st,end,mode,gens,eta,side=map(int,(st,end,mode,gens,eta,side))
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 print('parents',len(pool),flush=True)
 def score(r):
  if r['lives']!=4 or r['energy']<2213 or not r.get('ball'):return
  tr=r['trace'];x,y,z,v,g,w=pose(r)
  if st<eta-294 and not touched(r,P22):return
  def snap(X,Y,Z,V,G,W,coef=1.):
   def f(k):
    a,b,c,u,s,h=k['position']+k['velocity']
    return .39*abs(a-X)+.46*abs(b-Y)+.47*abs(c-Z)+.042*abs(u-V)+.064*abs(s-G)+.12*max(0,h-W)
   return min((f(k)+.011*coef*(i-eta),i,k)for i,k,*_ in tr if k)
  b1,h,e1=snap(-850.63+side*2.21,-102.22,685.8,-1,-5,-14.7)
  b2,j,e2=snap(-850.63+side*1.94,-104.2,677.17,-.04,-5.05,-14.11)
  d,i,k=nearest(tr,P23);a,b,c,u,s,l=k['position']+k['velocity']
  hit=touched(r,P23)and r['energy']>=2316
  if mode==0:
   e0,_,_=snap(-848.51,-103.46,681.1,-2,-1.16,-15.39); err=.23*b1+.48*e0+.92*b2+.092*(z-676)+.172*max(0,w+14.25)+.09*abs(x+848.71)+.265*max(0,-105.73-y)+.198*max(0,e2["velocity"][2]+15.2)
   ok=abs(e2['position'][0]+850.63-side*1.84)<1.75 and e2['position'][2]<678 and w<-10
  elif mode==1:
   err=.42*b2+.006*(j-eta)+.091*d+.247*max(0,-106.7-y)+.019*b1+.126*max(0,w+13)+.069*abs(x+850.45)+.132*max(0,y+105.64)+.078*max(0,z-672)
   ok=abs(z-672)<2.5 and w<-10 and y>-109.23
  else:
   err=d+.034*b2+.018*abs(x+850.65)+.027*max(0,7-w)+.005*(i-eta)+.012*max(0,y+109)
   if hit:
    err=-21+.009*(i-eta)+.137*(y+109)+.078*(g+8.7)+.115*(677-z)+.102*(10-w)+.143*abs(x+851)+.053*abs(v+3.2+.75*(x+851.15))+.017*b2+.292*max(0,z-682.4)
    if mode==3:err+=.105*(y+109)+.114*(g+9)+.037*abs(x+851.48)+.1*max(0,v-.6)+.016*min(5,w-10)
   ok=hit
  brief=lambda k:[round(z,3)for z in k['position']+k['velocity']]
  return err,ok,pose(r),i,round(d,3),brief(k),h,brief(e1),j,brief(e2),r['energy']
 if mode in (0,2,4):
  n=len(pool);ref=get('high26a')
  for _ in range(384):
   x=rng.choice(pool[:n]).copy()
   h=rng.randrange(-35,42);i=rng.randint(st,min(end-36,max(st+10,eta-125)));j=rng.randint(max(i,eta-74),eta-12);k=rng.randint(max(j,eta-8),eta+39)
   if rng.random()<.48:
    d=9100-eta+h;x[i:end]=ref[i+d:end+d]
   else:
    for a,b,keys in [(i,j,[9,9,9,9,8]),(j,k,[10,10,8,8,9,9]),(k,end,[4,4,6,5,6,8])]:
     if a<end:x[a:min(b,end)]=[rng.choice(keys)]*(min(b,end)-a)
   pool.append(x)
 tune(p,pool,tag,end,score,n0=792,n=228,gens=gens,keep=71,trace=max(st,eta-347),stride=6,allowed=(9,9,9,9,9,9,9,8,8,8,10,10,1,5,4,6,0),nudge=29 if mode<3 else 18)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
