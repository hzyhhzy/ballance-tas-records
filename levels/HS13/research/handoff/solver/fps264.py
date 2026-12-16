"""Force all TAS writers to preserve the 264 fps playback delta. Inputs remain real TAS keys."""
from pathlib import Path
import sys,run,struct,zlib,os,runpy
T=1000/264
W=Path(__file__).resolve().parent
def pack(keys,dt=T):
 b=bytearray((struct.pack('<fI',dt,0))*len(keys));b[4::8]=bytes(keys)
 return struct.pack('<I',len(b))+zlib.compress(b)
def save(keys,p):
 p.write_bytes(pack(keys))
def check(p):
 data=zlib.decompress(p.read_bytes()[4:])
 if data[0::8]!=struct.pack('<f',T)[:1]*(len(data)//8) or any(abs(t-T)>0.000001 for (t,k) in struct.iter_unpack('<fI',data)):raise ValueError(str(p)+' expected 264 Hz')
def enable():
 run.save=save
 for m in ('probe','oncourse38','flatmode'):
  if m in sys.modules:
   if m=='flatmode':sys.modules[m].initial_writer=save
   else:sys.modules[m].save=save
 os.environ['HS_FPS']='264'
