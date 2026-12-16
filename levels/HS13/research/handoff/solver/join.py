from s3 import *
def edits(x,st,end=None):
 end=len(x) if end is None else end
 return [[i,i+n,k+256] for i,k,n in runs(x[st:end],st)]
def series(p,x,st,end,n=12):
 return p.ask([dict(ranges=edits(x,p.start,end),limit=end,trace_from=st)])[0]['trace']
