from boxes import *
def rotate(k,j):
 for t in range(j%4):k=(k&0xf0) | ((k&1)<<3)|((k&2)<<1)|((k&4)>>2)|((k&8)>>2)
 return k
