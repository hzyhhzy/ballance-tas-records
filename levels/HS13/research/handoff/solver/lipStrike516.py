"""Use both lifts on the upper outside edge. Prefer longitudinal progress after the second impact."""
from firsthop import *
from math import log1p
def run(seed,tag,st,pr,t,m=0,g=24,style=0):
 st,t,m,g,s=map(int,(st,t,m,g,style))
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 end=t+[42,83,100,129,178,237,292,352,426][m]
 # Relative to the upright edge. Seed a diagonal run across the edge, then cut back.
 if m<5:
  donor=get('sprintRTX516')
  initial=min(len(pool),58)
  for j in range(590):
   q=rng.choice(pool[:initial]).copy();v=t+rng.randrange(-50,6,2)
   z=t+rng.randrange(-4,30,2);u=t+rng.randrange(58,95,2);h=t+rng.randrange(115,186,2)
   if j%4==1:
    a=max(st,t-rng.randrange(-8,104,2));d=4796-t+rng.randrange(-8,10,2);q[a:end]=donor[a+d:end+d]
   else:
    for a,b,k in ((v,z,5),(z,u,rng.choice((9,9,9,9,1))),(u,h,9),(h,t+238,rng.choice((1,9,9)))):
     a=max(a,st);b=min(b,end)
     if b>a:q[a:b]=[k]*(b-a)
   pool.append(q)
 def score(r):
  if not r.get('ball')or r['lives']!=3 or r['energy']<1410:return
  x,y,z,u,v,w=pose(r);x+=1106.4;z-=935.76
  if x< -9. or y< -13 or max(abs(u),abs(v),abs(w))>24:return
  tr=[(i-t,o['position'][0]+1106.4,o['position'][1],o['position'][2]-935.76,*o['velocity']) for i,o,*_ in r['trace'] if o]
  if not tr:return
  def near(row,ref):
   return sum(a*abs(k-h) for a,k,h in zip((.006,.34,.53,.28,.062,.097,.083),row,ref))
  def find(ref,window):
   return min(((near(b,ref),b) for b in tr if abs(b[0]-ref[0])<=window),default=(4.,tr[-1]))
  def rise(y,v):
   return y+(max(0.,v)-13.333333*log1p(max(0,v)*.075))/1.5
  before,a=find((0,-2.07,-7.82,2.18,-2.44,9.07,2.4),23)
  steady,b=find((40,-2.12,-6.35,2.67,.2,1.76,.05),30)
  launch,f=find((66,-2.14,-6.21,2.53,2.45,6.95,6.23),44)
  arc,h=find((97,-1.1,-5.19,3.31,5.41,2.7,1.66),42)
  j,X,Y,Z,U,G,W=f
  if m==0:
   e=.55*before+.51*steady+.12*abs(z-2.6)+.1*abs(w)+.18*max(0.,-6.21-rise(y,v))+.06*(a[0]*.12)
   good=e<.65
  elif m<=4:
   maxY=rise(y,v)
   refZ=[0,3.075,3.33,3.39,2.66][m];refW=[0,3.02,.75,-1.22,-3.31][m];refU=[0,4.29,5.74,7.3,9.12][m]
   kick=max((.185*c[4]+.157*min(7.4,c[5])+.13*min(5.9,c[6])-.25*abs(c[3]-2.51)-.016*c[0]+.16*(c[2]+6.2) for c in tr if 22<c[0]<115 and c[1]>-2.42 and c[2]>-6.49),default=-.73)
   bonus=(.65*launch+.16*before+.17*steady if m<3 else .11*launch+.175*arc)
   e=bonus-.146*kick-.24*(x+.153*u)+.088*abs(z-refZ)+.044*abs(w-refW)+.042*max(0,refU-u)
   e+=2.4*max(0.,-5.36-maxY)+.94*max(0,abs(z)-3.64)+.79*max(0.,abs(z+w*.12)-3.85)
   if s==1:e+=.64*launch+.12*steady-.024*min(U,4)
   if s==2:e+=.604*arc-.117*kick
   if s==3:e+=-.356*(x+.19*u)+.44*max(0,1.96-z)-.19*kick
   if s==4:e+=.21*abs(z-refZ)+.078*abs(w-refW)+.04*abs(u-refU)
   good=x>[-4.,-2.26,-1.91,-1.3,.1][m] and maxY>-5.48 and abs(z)<3.81
  else:
   d,i,k=nearest(r['trace'],C4)
   if not k:return
   f=[i,d,u,v,w]
   z0,w0,h0,u0=[(.23,-7.4,-5.22,11.6),(-.75,-.99,-5.48,13.43),(-1.,-1.4,-6.14,13.8),(-1.59,-1.3,-9.0,14.1)][m-5]
   e=-x-.314*u+.084*abs(z-z0)+.046*abs(w-w0)+.128*max(0,u0-u)+.134*abs(y-h0)
   e+=.875*max(0.,abs(z)-1.93)+.74*max(0.,-6.21-y) if m<7 else .418*max(0.,abs(z)-2.21)
   if m==5:
    e+=.265*abs(z-z0)+.081*abs(w-w0)+1.53*max(0,d-3.24)
    good=d<3.72 and y>-6.33
   else:
    good=touched(r,C4)and r['energy']>=1540 and x>10
    if not good:e+=37+2.1*d
    e+=.006*(i-t)
  return e,good,pose(r),[round(k,3)for k in f],r['energy']
 tune(p,pool,tag,end,score,n0=1024,n=246,gens=g,keep=89,goal=5000,trace=max(st,t-26 if m<5 else t+154),stride=2 if m<4 else 4,allowed=(1,1,1,5,5,9,9,9,4,8,0,2),mutable=(st,min(end,t+[31,66,86,111,165,222,287,348,418][m])),nudge=19 if m<4 else 28)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
