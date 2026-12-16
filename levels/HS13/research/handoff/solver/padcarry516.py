"""Align a previous control sequence to the first playable frame after a transformation.
Run within flatmode.py when using S3-S5 logical input scripts. Cap all copies to their requested range.
"""
from tweak import *
def run(seed,tag,lo,hi,ref,at,dur,mode=0,hold=1,delta=4):
 lo,hi,at,dur,mode,hold,delta=map(int,(lo,hi,at,dur,mode,hold,delta))
 x=get(seed);control=get(ref)
 assert len(control)>=at+dur
 p=Probe(lo,seed,nt)
 tr=p.ask([dict(ranges=[],limit=hi,trace_from=lo,trace_stride=1,pose=True)])[0]['trace']
 gap=next((i for i,k,*_ in tr if not k),None)
 active=next((i for i,k,*_ in tr if gap and i>gap and k),None)
 print("inactive",gap,"resume",active,flush=True)
 if not active:p.close();return
 p.advance(active-12,[])
 ed=[];pool=[];args=[]
 if len(x)<69000:x.extend([0]*(69000-len(x)))
 for off in range(-delta,delta+1):
  y=x.copy();st=active+off;end=st+dur
  y[active-12:st]=[0]*(12+off)
  y[st:end]=control[at:at+dur];y[end:]=[hold]*(len(y)-end)
  outend=active+dur
  pool.append(y);args.append(off)
  ed.append(dict(ranges=edits(y,active-12,outend),limit=outend,pose=True,trace_from=active+22,trace_stride=7 if mode<2 else 23,witness=True,witness_bodies=[48515,48511]if mode==0 else []))
 results=[]
 for ind,r in enumerate(p.ask(ed)):
  if 'error' in r:print(r['error']);continue
  t=r['trace'];x,y,z,v,g,w=pose(r)
  tra=next((i for i,k,*_ in t if not k),None)
  if mode==0:
   box=bod(r);sl=bod(r,1)
   cost=(0 if box[0]<-729.05 and sl[1]<-218.73 else 1,(tra or 99999),math.dist((x,y,z),(-731.5,-221.2,-320.15)) if not tra else 0.)
   extra=box+sl
  elif mode==1:
   cost=(-r['lives'],-r['energy'],z+.16*abs(x+724.)+.36*max(0,-218.-y))
   extra=[]
  else:
   cost=(0 if r['finish'] else 1,-r['lives'],-r['energy'],-max((k['position'][1]for i,k,*_ in t if k),default=-10000))
   extra=[]
  results.append((cost,ind,args[ind],r['energy'],r['lives'],tra,[round(q,3)for q in pose(r)+extra]))
 results.sort()
 for j,rec in enumerate(results):
  save(pool[rec[1]],W/f'{tag}{j}.tas')
  if j<4:print(rec,flush=True)
 (W/(tag+'.json')).write_text(json.dumps(dict(inactive=gap,active=active,results=results)))
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
