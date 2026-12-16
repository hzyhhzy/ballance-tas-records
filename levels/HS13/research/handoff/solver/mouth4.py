from tweak import *
A=(-506.556,-286.4744,-1130.965)
B=(-506.58,-286.478,-1124.08)
L=(-441.73,-290.94,-1102.54)
C=(-256.386,-292.14,-1131.60)
D=(-237.356,-293.69,-1131.57)
E=(-196.694,-305.04,-1136.23)
Z4=-1127.525
def run(seed='cp3ten0',tag='bridge4',st=31970,end=32590,side=1,gens=10,pr='',mode=0):
 st=int(st);end=int(end);side=int(side);gens=int(gens);mode=int(mode)
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 print('pool',len(pool),flush=True)
 out=6 if side==1 else 5;inside=out^3
 def score(r):
  if r['lives']!=5 or not r.get('ball'):return
  a,y,z,v,vy,w=pose(r);q=(z-Z4)*side;w*=side
  if side:
   err=.136*(-539-a)+.24*abs(q-8.75)+.097*abs(w+.37)+.26*(13.65-v)+.68*max(0,-286.07-y)+.019*abs(vy)+.82*max(0,abs(q-8.1)-1.76)
   ok=a>-542 and 7.1<q<9.94 and y>-286.15 and v>12.2 and abs(w)<3.6
  else:
   err=.23*(-537-a)+.21*abs(z-Z4)+.15*(14-v)+.08*abs(w)+.27*max(0,-290-y)
   ok=abs(z-Z4)<3.4 and v>12 and a>-543 and y>-291
  if ok:err-=10
  return err,ok,pose(r),r['energy']
 h=st;d=end-h
 def seg(a,b,keys):return h+int(d*a),h+int(d*b),keys
 blocks=[seg(.0,.25,[4,4,out]),seg(.14,.45,[4,4,out]),seg(.29,.56,[4,out,out]),seg(.42,.62,[out,out,4]),seg(.54,.74,[4,inside,out,4]),seg(.64,.85,[inside,4,4]),seg(.76,.98,[inside,out,4,4])]
 reach(p,pool,tag,blocks,end,score,n0=608,n=152,gens=gens,keep=55,goal=39,allowed=(4,4,4,4,5,6,5,6))
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
