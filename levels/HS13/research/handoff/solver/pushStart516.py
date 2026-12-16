"""Shorten the stone interlude. Push only the third crate and angle for the paper pad.
The two relevant bodies are evaluated independently. Launch via flatmode.py."""
from openbox import *
from tweak import *
C=(-732.0052,-221.14,-323.635)
CB=[48515,48511]
def run(seed,tag,start,st,end,pr='-',mode=0,gens=26,offset=0):
 start,st,end,mode,gens,offset=map(int,(start,st,end,mode,gens,offset))
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 print('parents',len(pool),flush=True)
 def score(r):
  if r['lives']!=4:return
  a=bod(r);b=bod(r,1);vbase=r['witness']['bodies'][0][1][2] if mode<4 else None
  sx=a[0];down=b[1]
  def brief(q):return [round(z,3)for z in q]
  if mode<4 and not r.get('ball'):return
  x,y,z,v,g,w=pose(r)
  if mode==0:
   err=.65*abs(x+720.12)+.95*abs(z+308.09)+.221*(v+9.3)+.099*abs(w+4.1)+.73*max(0,-220.74-y)+.39*max(0,y+219.7)
   ok=abs(x+720.1)<1.2 and abs(z+308.11)<1.26 and v<-6.76 and -220.97<y<-219.6
  if mode==1:
   err=.46*abs(x+725.75)+.52*abs(z+309.61)+.16*(v+6.6)+.29*(w+3.83)+.88*max(0,sx+729.47)+.22*max(0,vbase[0]+3.28)+.22*abs(a[2]+308.4)+.49*max(0,down+216.03)+.36*max(0,-221-y)
   ok=sx<-728.48 and abs(z+309.5)<2.12 and x<-723 and w<-1.6 and down<-215.62
  if mode==2:
   err=.42*abs(x+729.44)+.63*(z+313.41)+.21*(w+6.1)+.052*abs(v+3.31)+1.12*max(0,sx+729.46)+.19*abs(a[2]+308.43)+.43*max(0,down+218.6)+1.05*max(0,-221.54-y)
   ok=sx<-729.24 and down<-218.5 and z<-310.8 and w<-4
  if mode==3:
   err=.27*abs(x+731.13)+.59*(z+316.91)+.25*(w+8.26)+.067*abs(v+2.3)+1.65*max(0,sx+729.07)+.45*max(0,down+218.87)+1.12*max(0,-222.-y)
   ok=sx<-729.17 and down<-218.83 and z<-314.8 and w<-5.5
  if mode>=4:
   tr=r['trace']
   gap=next((i for i,k,*_ in tr if not k),None)
   ts=[(i,k)for i,k,*_ in tr if k]
   if not ts:return
   dist,t,k=min((math.dist(k['position'],C),i,k)for i,k in ts)
   motion=k['position']+k['velocity']
   safe=sx<-729.05 and down<-218.84
   err=dist+.065*(motion[5]+8)+.004*(t-end)+4.61*max(0,sx+729.14)+1.91*max(0,down+218.94)
   ok=bool(gap and safe)
   if ok:err=-51+.085*(gap-start-1122)+.012*abs(motion[0]+731.78)+.009*motion[5]
   if ok and mode>=6:
    # Once the third box is clear, maximize entry depth between two adjacent frame times.
    err=-52+.081*(gap-start-1110)+.174*(dist-3.4)+.0105*abs(motion[0]-C[0])+.009*motion[5]+.012*abs(motion[3])
    err+=.027*max(0,a[0]+732.2)+.032*max(0,a[2]+308.04)
    if mode==7:err+=.079*abs(a[2]+308.75)+.027*abs(a[0]+733.8)
   elif ok and mode>=5:
    err+=(.233 if mode==5 else .085)*abs(a[2]+308.75)+.078*abs(a[0]+733.8)+.22*max(0,a[2]+308.49)
   return err,ok,motion,gap,gap-start if gap else None,brief(a),brief(b),r['energy'],round(dist,3)
  return err-(7 if ok else 0),ok,pose(r),brief(a),brief(vbase),brief(b),r['energy']
 if mode==0 or (len(pool)==1 and mode<2):
  ref=get('high26a')
  for u in range(-6,7):
   x=p.seed.copy();dt=19693-start+u+offset
   x[st:end]=ref[st+dt:end+dt];pool.append(x)
 tune(p,pool,tag,end,score,n0=583,n=233,gens=gens,keep=68,trace=max(st,start+1022)if mode>=4 else None,stride=4 if mode<5 else 2,allowed=(1,1,1,1,1,9,9,9,9,8,8,5,5,5,10,10,2,4,6,0),nudge=36 if mode==6 else 22,wit=CB)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
