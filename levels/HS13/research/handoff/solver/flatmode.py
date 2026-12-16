"""Run an HS13 route script with a fixed +X gameplay camera.
Scripts use 4=+X, 8=-X, 1=-Z, 2=+Z throughout. Disk TAS always stores the
game's true keys. The simulator still receives a standard unmodified recording.
"""
from pathlib import Path
import sys,runpy,os
import run,probe
def clockwise(k):
 return (k&~15) | ((k&1)<<3) | ((k&2)<<1) | ((k&4)>>2) | ((k&8)>>2)
def invert(k):return clockwise(clockwise(clockwise(k)))
outtab=bytes(map(clockwise,range(256)))
intab=bytes(map(invert,range(256)))
def remap(replay,t):return list(bytes(replay).translate(t))
def edit(r):return [[a,b,clockwise(x)]for a,b,x in r]
def real(q):
 if isinstance(q,list):return [real(a)for a in q]
 if not isinstance(q,dict):return q
 n=q.copy()
 if 'ranges' in n:n['ranges']=edit(n['ranges'])
 if 'siblings' in n:n['siblings']=real(n['siblings'])
 return n
initial_reader,initial_writer,initial_send=run.load,run.save,probe.Probe.send
def load(p):return remap(initial_reader(p),intab)
def save(x,p):
 if any(k&16 for k in x):raise ValueError(f'Movie # {p} contains Shift')
 return initial_writer(remap(x,outtab),p)
def send(self,c):return initial_send(self,real(c))
def enable():
 run.save=probe.save=save
 run.load=probe.load=load
 probe.Probe.send=send
