"""Transfer direction inputs by matching the 132 physics steps/s, compensating for pauses."""
M=[0,2,4,6,8,10,11,13,15,17,19]
def off240(t):
 i=t-843
 j,k=divmod(i,20)
 return 916+22*j+2*sum(m<k for m in M)
