from firsthop import *
def withpause(x,i,n):
 assert i>=0 and n>=3
 k=x[i]&15
 return x[:i]+[128+k]+[k]*n+[128+k]+x[i+1:]
