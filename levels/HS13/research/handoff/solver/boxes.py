from join import *
rng=random.Random(19378)
def get(tag):
 return load(W/(tag+'.tas'))
def runset(x,idx,offsets):
 y=x.copy()
 for t,o in zip(idx,offsets):
  if o>0:y[t:t+o]=[x[t-1]]*o
  elif o<0:y[t+o:t]=[x[t]]*(-o)
 return y
def seq(x,idx,off,st,end):
 y=x[st:end]
 for t,o in zip(idx,off):
  j=t-st
  if o>0:y[j:j+o]=[x[t-1]]*o
  elif o<0:y[j+o:j]=[x[t]]*(-o)
 return [[i,i+n,k+256] for i,k,n in runs(y,st)]
def many(p,cs,n=160):
 for i in range(0,len(cs),n):yield from p.ask(cs[i:i+n])
def bounds(i):return int(i)//2*2
def pose(r):
 return r['ball']['position']+r['ball']['velocity'] if r.get('ball') else [999]*6
def bod(r,j=0):
 return r['witness']['bodies'][j][1][0]
