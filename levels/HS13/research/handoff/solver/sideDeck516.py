"""Seek a clean deflection up the long-side life platform and keep forward momentum.
End all trajectories at common frames, never transplant a physical state."""
from side41 import *
def run(seed,tag,st,pr,t,m=0,gen=22,guide='mfravrtDj20',lead=0):
 st,t,m,gen,lead=map(int,(st,t,m,gen,lead))
 end=t+[73,128,158,205,283,390,577,747,873][m]
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 if guide!='-':
  ref=get(guide)
  for v in range(-10,11,2):
   for cut in [st,max(st,t-66),max(st,t-24),max(st,t+19)]:
    a=pool[0].copy();d=lead+v
    if cut>=end or end+d>=len(ref):continue
    a[cut:end]=ref[cut+d:end+d];pool.append(a)
 def score(r):
  if r['lives']<5 or r['energy']<4200 or not r.get('ball'):return
  x,y,z,u,g,w=pose(r);life=r['lives']==6
  tr=[(i,*b['position'],*b['velocity'])for i,b,*_ in r['trace']if b]
  if not tr:return
  if m<=3:
   bump=min((abs(a+449.08)+.93*abs(b+293.02)+1.02*abs(c+1123.63)+.075*max(0,12.82-v)+.094*max(0,3.66-h)+.111*abs(k-5.41)+.004*abs(i-t),i)for i,a,b,c,v,h,k in tr)
   rail=min((.73*abs(a+449.88)+1.66*abs(b+293.12)+.97*abs(c+1123.98)+.138*abs(v-13.3)+.134*abs(h+.87)+.181*abs(k-6.01)+.004*abs(i-t+7),i)for i,a,b,c,v,h,k in tr)
   jmp=max(tr,key=lambda q:q[5]-.71*abs(q[1]+448.53)-.66*abs(q[3]+1123.15)-.037*abs(q[0]-t-10))
   i,a,b,c,v,h,k=jmp
   jump=.67*abs(a+448.57)+.59*max(0,-292.86-b)+.54*abs(c+1123.24)+.048*abs(v-.63)+.196*max(0,8.63-h)+.046*abs(k-.82)+.006*abs(i-t-7)
   tx,ty,tz,tu,tw=[(-447.91,-291.1,-1122.69,1.99,4.4),(-447.18,-290.62,-1120.76,3.1,6.2),(-446,-290.56,-1118.13,3.,8.9),(-445.3,-290.54,-1114.98,2.9,9.78)][m]
   e=.27*max(0,tx-x)+.19*max(0,x+442)+.88*max(0,ty-y)+.13*max(0,y-ty-1.34)+.18*max(0,tz-z)+.011*abs(z-tz)+.073*max(0,tu-u)+.062*max(0,tw-w)+.057*max(0,-4.2-g)
   if m==0:price=.24*rail[0]+.55*bump[0]+.56*jump+.34*e
   elif m==1:price=.142*rail[0]+.172*bump[0]+.42*jump+.69*e
   else:price=.021*bump[0]+.018*jump+e
   ok=x>tx-.98 and y>ty-.52 and z>tz-1.03 and w>tw-2.58 and u>tu-4. and g>-3.9
   if ok:price=-10+.72*e-.118*(z-tz)-.045*min(11,w)-.04*min(6,u)+.074*abs(x-tx)-.032*min(3,g)
   return price,ok,pose(r),[round(l,4)for l in jmp],round(rail[0],4),round(bump[0],4),round(jump,4)
  d,b=min((math.dist(k[1:4],L),k)for k in tr)
  i,a,h,c,v,g0,j=b
  if m==4:
   e=.27*abs(x+445.63)+.18*abs(z+1109.86)+.492*max(0,-290.8-y)+.064*max(0,4.23-u)+.13*max(0,9.74-w)+.04*max(0,-2.7-g)
   ok=e<1.7
   price=e-.041*min(8,u)-.016*min(13,w)
  elif m==5:
   e=.119*max(0,6.7-v)+.104*max(0,j-.59)+.008*(i-t-346)+.121*abs(c+1106.53)+.077*abs(a+441.65)
   price=max(0,d-4.2)+.27*e+.003*abs(i-t-338)
   ok=life and z<-1106.39 and y>-294
   if life:price=-12+.27*e-.141*(x+441)+.109*(z+1108.1)-.032*u+.041*w+.43*max(0,-292.53-y)+.04*max(0,-1109.91-z)
  elif m==6:
   e=-.148*(x+427.1)+.115*(z+1121.5)-.048*u+.083*max(0,w+9)+.53*max(0,-295.3-y)+.37*max(0,-1124.7-z)+.041*max(0,-5-g)
   ok=life and z<-1118.96 and y>-297.2 and x>-436
   price=e-(18 if life else 0)+.57*max(0,d-4.35)
  else:
   target=-1128.16 if m==7 else -1131.31
   e=-.244*(x+396.)+.058*abs(z-target)+.098*max(0,13.72-u)+.029*abs(w+(6 if m==7 else 1.11))+.061*abs(y+295.49+.0524*(x+400))+.018*abs(g)
   ok=life and abs(z-target)<5.3 and abs(y+295.49+.0524*(x+400))<1.73 and u>11
   price=e-(24 if life else 0)-(15 if ok else 0)
  return price,ok,pose(r),i,r['lives'],r['energy'],[round(q,4)for q in b],round(d,5)
 hi=min(end,t+[20,58,118,190,265,390,577,747,873][m])
 keys=[4,4,4,4,5,5,6,6,6,6,6,2,2,1,0]if m<3 else [6,6,6,6,2,2,2,10,10,4,5,1,8] if m<5 else [4,4,4,5,5,5,5,5,6,6,6,1,1,2,2,10,0]
 tune(p,pool,tag,end,score,n0=602,n=195,gens=gen,keep=72,goal=999,trace=max(st,t-40 if m<=3 else t+265),stride=4 if m<3 else 7 if m<6 else 13,allowed=tuple(keys),mutable=(st,hi),nudge=[37,28,24,26,24,23,51,37,30][m])
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
