"""Receding-horizon rolling on the inside of the helical rail. At each
decision keep some of the current plan and its best local refinements.
Use the helical phase and tangential speed for the horizon merit."""
from helix5 import *
def phase(q):
 x,y,z,v,g,w=q
 x-=339.837;z+=614.666
 rad=math.hypot(x,z);a=math.atan2(z,x)
 h=-639.086+.572957795*a;h+=3.6*round((y-h)/3.6)
 vt=(x*w-z*v)/rad;vr=(x*v+z*w)/rad
 return a,h,vt,vr,rad
