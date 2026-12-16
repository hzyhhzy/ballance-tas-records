from tweak import *
def copy(seed,tag,st,source,lo,hi,mode=0,add='',hold=0):
 st=int(st);lo=int(lo);hi=int(hi);mode=int(mode);hold=int(hold)
 x=get(seed)
 if mode:
  from info import load as plain
  u=plain(W/f'{source}.tas')
 else:u=get(source)
 y=u[lo:hi]; assert len(y)==hi-lo
 x[st:st+len(y)]=y
 if add!='':
  k=int(add);start=st+len(y)
  x[start:]=[k]*(len(x)-start) if not hold else [k]*hold+[0]*(len(x)-start-hold)
 save(x,W/f'{tag}.tas')
 print(seed,source,tag,st,st+len(y))
if __name__=='__main__':copy(*sys.argv[1:])
