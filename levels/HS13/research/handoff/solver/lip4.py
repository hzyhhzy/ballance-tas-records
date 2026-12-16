"""Keep small +Z drift on the outer rail, then climb the left side of the life platform."""
from side41 import *
def run(seed,tag,st,end,pr='',mode=0,gens=18,eta=0,side=1):
 st,end,mode,gens,eta,side=map(int,[st,end,mode,gens,eta,side])
 if not eta:eta=end-(0,44,126,192,88,228)[mode]
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 if mode in (3,5):
  for z in pool:z[eta+73:end]=[6]*max(0,end-eta-73)
 print('pool',len(pool),flush=True)
 def score(r):
  if r['energy']<4200 or r['lives']!=5 or not r.get('ball'):return
  a,y,z,v,g,w=pose(r)
  if mode==0:
   err=.144*(-461-a)+.18*abs(z+1125)+.053*abs(w-1.1)+.26*(13.65-v)+.63*max(0,-293.23-y)+.028*abs(g)+.58*max(0,abs(z+1124.85)-1.44)
   ok=a>-469 and abs(z+1125)<1.7 and y>-293.71 and v>12 and abs(w)<4.8
   return err-6*ok,ok,pose(r),r['energy']
  tr=r['trace']
  def err(i,k):
   x,b,c,u,h,j=k['position']+k['velocity']
   if mode==1:
    q=math.hypot((x+448.91)*2.2,(c+1122.91)*1.64,(b+292.59)*1.37)
    q+=.115*abs(j-5.1)+.12*max(0,12.8-u)+.137*max(0,-1.8-h)-.096*min(3,h)
   elif mode==4:
    q=abs(x+449.11)+.5*abs(b+292.92)+1.2*abs(c+1122.79)+.12*abs(j-5.6)+.21*max(0,13-u)-.18*min(2,h)
   else:
    q=-(b+292.56+.018*max(0,h)**2)-.086*min(14,c+1122.55)+.84*max(0,-1122.62-c)-.044*min(8,j)
    q+=1.19*max(0,-448.7-x)+.46*max(0,x+443)
    q-=.28*min(4,x+448.6)+.053*min(5,max(0,u))
    if mode in (3,5):q+=.21*max(0,-1116-c)+.38*max(0,-447.67-x)
   return q+.0013*(i-st)
  q,i,k=min(((err(i,k),i,k)for i,k,*_ in tr if k),default=(None,0,None))
  if not k:return
  X,Y,Z,U,G,V=k['position']+k['velocity']
  ok=a>-448.68 and -1120.6<z<-1098 and y>-292.47 and a<-430
  if ok:q=-32+.41*math.dist([a,y,z],[-443,-291.45,-1106.52])+.052*abs(v-6.1)+.103*max(0,9-w)-.035*min(8,w)+.2*max(0,-291.37-y)
  elif mode in (1,4):
   if -449.64<a<-446 and y>-292.69 and z>-1123.6 and g>1.8:q=min(q,-4+abs(z+1121.68)*.1+.1*abs(v-1)-.29*min(7,g)-.21*(y+292))
  else:q+=.3*min(13,max(0,-292-y))+.15*max(0,-1121-z)+.24*max(0,-448-a)
  return q,ok,k['position']+k['velocity'],i,r['energy'],[round(t,3) for t in pose(r)]
 if mode==0:
  def frac(x):return st+round(x*(end-st))
  blocks=[(st,frac(.17),[4,4,4,6,5]),(frac(.02),frac(.38),[4,4,4,5,6]),(frac(.19),frac(.69),[4,4,4,6]),(frac(.58),frac(.86),[4,6,6,5]),(frac(.78),frac(.98),[4,4,6])]
  reach(p,pool,tag,blocks,end,score,n0=510,n=146,gens=gens,keep=46,goal=33,allowed=(4,4,4,4,4,5,6))
 elif mode in (1,2):
  def b(lo,hi,ks):return max(st,eta+lo),max(st,eta+hi),ks
  blocks=[b(-291,-166,[4,4,5,6,6]),b(-197,-96,[4,4,6]),b(-165,-68,[6,6,6,4]),b(-104,-34,[4,6,2,6]),b(-57,-4,[4,2,6,6]),b(-13,41,[6,6,2,4])]
  reach(p,pool,tag,blocks,end,score,n0=726,n=187,gens=gens,keep=63,goal=20,trace=max(st,eta-72),stride=5,delta=19,allowed=(4,5,6,6,4,6,2,1))
 else:
  tune(p,pool,tag,end,score,n0=514,n=182,gens=gens,keep=58,goal=25,trace=max(st,eta-60),stride=5,nudge=21,mutable=(st,min(end,eta+159)),allowed=(4,5,6,6,4,6,2,1,9,10))
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
