from arc import *
from unmap import rotate
cx,cz=339.845,-614.745
def state(p):
 a,y,z,v,vy,w=p
 a-=cx;z-=cz;r=math.hypot(a,z)
 return math.atan2(z,a),r,(a*w-z*v)/r,(a*v+z*w)/r
def spin_score(ymin,ang=None):
 def score(r):
  if r['lives']!=6 or r.get('ball') is None:return
  p=pose(r);a,y,z,v,vy,w=p
  theta,rad,tan,rv=state(p)
  err=-y-.15*min(tan,15)-.046*min(vy,3)+.23*abs(rad-4.01)+.085*abs(rv)+.6*max(0,3.8-rad)
  if ang is not None:err+=.22*abs(math.remainder(theta-ang,math.tau))
  win=tan>10.4 and y>ymin and abs(rad-4)<.48 and abs(rv)<2.1
  if not win:err+=4+max(0,-vy-1)*.5
  return err,win,p,round(theta,3),round(tan,3),round(rad,3),round(rv,3)
 return score
