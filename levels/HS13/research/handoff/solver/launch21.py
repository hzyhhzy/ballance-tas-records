from firsthop import *
P21=(-864.6659,-84.5532,760.5483)
L21=(-864.5451,-80.9677,755.6105)
P22=(-864.2702,-93.6225,705.0225)
P23=(-849.8873,-108.8826,669.9960)
P24=(-841.9996,-129.8711,685.5298)
P25=(-724.0003,-149.9104,669.7223)
CP2=(-724.0649,-157.4770,531.9899)
def launch(seed='firstcpb',tag='aim21',st=7560,diff=108,gens=25,mode=0,pr=''):
 st=int(st);diff=int(diff);end=8188-diff;gens=int(gens);mode=int(mode)
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 print('parents',len(pool),flush=True)
 def score(r):
  if not r.get('ball')or r['lives']!=3:return
  a,y,z,v,vy,w=pose(r)
  # target just off the ground. Must touch ground x -900 at y -61
  e=.144*(z-791.6)+.067*abs(a+893.25)+.31*max(0,abs(a+893.25)-4)+.059*(13.6-v)+.158*(14.1+w)+.05*abs(y+62.44)+.31*max(0,-64-y)+.29*abs(z-a-1684.3)*0+.06*abs(a-z+1684.9)+.03*abs(vy+5.3)
  ok=abs(a+893.25)<5 and abs(z-792)<6 and -65<y<-59 and v>10 and w<-10
  if ok:e-=7
  return e,ok,pose(r),r['energy']
 if not mode:
  ref=get('fixedbase')
  for r in range(-28,28,4):
   q=p.seed.copy()
   q[st:end]=ref[st+diff+r:end+diff+r]
   pool.append(q)
 tune(p,pool,tag,end,score,n0=710,n=299,gens=gens,keep=65,allowed=(8,8,8,8,9,9,9,9,9,10,10,10,1,2),nudge=53)
 p.close()
if __name__=='__main__':launch(*sys.argv[1:])
