from run import *
import json
try:
 from ujson import loads as search_loads
except ImportError:
 search_loads=json.loads
S=Path(os.environ['HS_ENGINE']).resolve()
class Probe:
 def __init__(self,st=0,seed='b',n=1):
  path=W/(seed+'.tas')
  self.start=st;self.seed=load(path);self.n=n
  assert n <= int(os.environ.get('HS_THREADS','13'))
  self.p=subprocess.Popen([str(Path(os.environ['HS_PROBE'])),str(path.resolve()),str(st),'--level','13','--threads',str(n)],cwd=S,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
  self.ready()
 def ready(self):
  x=self.p.stdout.readline().strip()
  assert x==b'READY',x
 def send(self,c):
  self.p.stdin.write(json.dumps(c,separators=(',',':')).encode()+b'\n');self.p.stdin.flush()
 def ask(self,c):
  self.send(c)
  decode=search_loads if self.n>1 else json.loads
  return [decode(self.p.stdout.readline()) for _ in range(len(c if isinstance(c,list) else c['siblings']))]
 def advance(self,t,ranges):
  self.send(dict(advance=t,ranges=ranges));self.ready();self.start=t
 def close(self):
  self.p.stdin.close();self.p.wait()
