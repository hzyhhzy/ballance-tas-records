from pathlib import Path
import struct,zlib,itertools,collections
def load(p):return [k for dt,k in struct.iter_unpack('<fI',zlib.decompress(p.read_bytes()[4:]))]
def runs(x,o=0):
 for k,g in itertools.groupby(x):
  n=len(list(g));yield o,k,n;o+=n
