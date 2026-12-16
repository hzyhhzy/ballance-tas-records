"""Approach one pickup from either deck, carrying lateral speed towards its partner."""
from mouth4 import *
def pickups(r):
 hits=[]
 last=None
 for i,k,s,e,*tail in r['trace']:
  if last is not None and e-last>=94 and k:
   d,j=min((math.dist(k['position'],p),j)for j,p in enumerate([A,B]))
   if d<3.82:hits.append((j,i))
  last=e
 return hits
def run(seed,tag,st,end,pr='',side=1,focus=0,mode=0,gens=22):
 st=int(st);end=int(end);side=int(side);focus=int(focus);mode=int(mode);gens=int(gens)
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 print('parents',len(pool),flush=True)
 P,Q=(A,B) if focus==0 else(B,A);dir=1 if focus==0 else -1
 inside=5 if side==1 else 6;out=inside^3
 def score(r):
  if r['lives']!=5 or not r.get('ball'):return
  tr=r['trace'];a,y,z,v,vy,w=pose(r);hits=pickups(r)
  d,i,k=nearest(tr,P)
  if not k:return
  x,b,c,u,g,j=k['position']+k['velocity'];j*=dir
  got=any(idx==focus for idx,_ in hits)
  both=len(set(idx for idx,t in hits))==2
  d2,m,mk=nearest([t for t in tr if t[0]>=i],Q)
  carry=.063*max(0,7.6-j)+.029*abs(u-2.6)-.038*min(5,g)
  if mode==0:
   err=d+.0046*carry+.00032*(i-st)+.0015*abs(u)
   if got:err=-12+.0017*(i-st)+.051*abs(u-3.2)+.04*abs(j)+.028*abs(c-P[2])+.014*d2+.016*abs(a+506)
  elif mode==1:
   err=d+.137*carry+.087*max(0,5-j)+.027*abs(c-P[2])
   if got:err=-14+carry+.11*d2+.013*abs(a+506)-.014*min(14,w*dir)
  elif mode==2:
   err=d+.117*carry+.07*max(0,2.8-g)+.026*abs(u)-.015*j
   if got:err=-14+carry+.08*d2+.045*max(0,4-g)+.03*max(0,-289.11-b)+.028*abs(u)
  elif mode==3:
   err=d+.04*d2+.066*max(0,4.2-j)
   if got:err=-15+.88*d2+.1*carry+.028*abs(a+506)-.035*min(5,g)
  elif mode==4:
   err=d+.09*max(0,11-u)-.003*j
   if got:err=-15-.069*u-.02*g-.026*j+.002*(i-st)+.033*max(0,-291-y)
  if both:err=-42+.004*(m-st)+.042*(-v)+.1*max(0,-291-y)
  return err,got,k['position']+k['velocity'],i,round(d,5),round(d2,4),hits,r['energy'],[round(t,3)for t in pose(r)]
 h=st;d=end-st
 def seg(a,b,keys):return h+int(d*a),h+int(d*b),keys
 if mode in (0,1,4):
  blocks=[seg(.0,.19,[4,4,inside,inside]),seg(.08,.28,[inside,inside,4,4]),seg(.16,.39,[inside,4,inside,inside]),seg(.25,.52,[4,inside,out,4]),seg(.35,.56,[4,out,inside]),seg(.5,.64,[4,out,inside]),seg(.55,.77,[9,10,8,inside,out,4]),seg(.58,.88,[8,8,inside,inside,out,4]),seg(.67,.96,[8,9,10,1,2,4])]
  reach(p,pool,tag,blocks,end,score,n0=1096,n=237,gens=gens,keep=96,goal=52 if mode==0 else 102,trace=end-264,stride=5,allowed=(4,4,4,5,6,5,6,5,6,9,10,8,1,2))
 else:
  tune(p,pool,tag,end,score,n0=855,n=242,gens=gens,keep=74,trace=max(st,end-247),stride=4,allowed=(1,2,4,4,4,5,6,5,6,8,8,9,10),nudge=39)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
