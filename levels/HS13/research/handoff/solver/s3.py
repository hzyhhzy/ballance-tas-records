from probe import *
import random,math
def fmt(u):return ' '.join('%.2f'%z for z in u['position']+u['velocity']) if u else '-'
