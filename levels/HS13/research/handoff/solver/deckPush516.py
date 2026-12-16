"""Keep maximum longitudinal speed into the deflector in front of the fourth life.
A transition cut short at the post can win one gate, then cost the whole deck."""
from side41 import *
def run(seed,tag,st,pr,t,m=0,g=20,q=0):
 st,t,m,g,q=map(int,(st,t,m,g,q));end=t+[-52,-5,38,81,137,198,309][m]
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 def score(r):
  if not r.get('ball')or r['lives']!=5 or r['energy']<4215:return
  tr=[(i,*b['position'],*b['velocity'])for i,b,*_ in r['trace']if b]
  if not tr:return
  x,y,z,u,v,w=pose(r)
  def rail(k):
   i,X,Y,Z,U,V,W=k
   return .527*abs(X+450.12)+1.66*abs(Y+293.026)+1.34*abs(Z+1123.796)+.268*max(0,13.96-U)+.087*abs(V+1.78)+.103*abs(W-4.85)+.0042*(i-t+14)
  r1=min(tr,key=rail)
  post=max(tr,key=lambda a:a[5]-.75*abs(a[1]+448.6)-.54*abs(a[3]+1123.18)-.04*abs(a[0]-t))
  i,X,Y,Z,U,V,W=post
  touch=.117*abs(X+448.69)+.089*abs(Z+1123.22)+.42*max(0,-293.11-Y)+.088*abs(U-.6)+.153*max(0,9.4-V)+.068*abs(W-.52)+.0035*(i-t)
  if m==0:
   err=.226*abs(z+1124.83)+.095*abs(w-2.8)+.203*max(0,13.75-u)+.12*abs(x+454.08)-.081*(x+454.08)+.327*max(0,-293.34-y)+.042*abs(v+1.25)
   ok=u>13.05 and x>-455.2 and z>-1125.8
  elif m==1:
   err=.54*rail(r1)+.13*abs(x+449.22)+.42*abs(z+1123.41)+.27*max(0,13.45-u)+.075*abs(w-4.81)+.66*max(0,-293.44-y)+.053*max(0,-v-2.)
   ok=r1[4]>13.22 and err<.68
  else:
   a,b,c,h,j=[(-448.5,-291.57,-1122.55,1.82,4.2),(-447.4,-290.67,-1120.98,3.22,6.11),(-446.2,-290.51,-1118.6,3.8,8.78),(-445.,-290.49,-1114.58,2.94,10.47),(-443.75,-290.77,-1107.27,4.98,8.)][m-2]
   loss=.24*max(0,a-x)+.11*max(0,x+442)+1.29*max(0,b-y)+.185*max(0,c-z)+.083*max(0,h-u)+.127*max(0,j-w)+.092*max(0,-3.-v)
   if q:loss+=.12*max(0.,h-u)+.41*max(0.,a-.38-x)
   merit=.13*(z-c)+.033*w+.009*u-.025*abs(x-a)
   if m==2:err=.24*rail(r1)+.87*touch+.47*loss-.2*merit
   elif m==3:err=.13*rail(r1)+.47*touch+.68*loss-.41*merit
   else:err=loss-.94*merit-.043*u
   ok=y>b-.46 and x>a-1.56 and x< -441.5 and z>c-1.4 and u>-.72 and w>j-2.56 and V>7.16
   if ok:err-=9.
  return err,ok,pose(r),[round(b,4)for b in r1],[round(b,4)for b in post]
 tune(p,pool,tag,end,score,n0=801,n=218,gens=g,keep=78,goal=900,trace=max(st,t-85),stride=2,allowed=(4,4,4,4,6,6,6,6,5,5,5,2,0),mutable=(st,min(end,t+[-58,-14,29,73,122,190,306][m])),nudge=[39,29,28,19,25,18,18][m])
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
