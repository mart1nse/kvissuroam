import math, json
import numpy as np
C=[[-4990,3270],[-4924,3214],[-4805,3271],[-4682,3405],[-4350,3594],[-4152,3737],[-3420,4344],[-3300,4500],[-3123,4742],[-2829,5156],[-2700,5380],[-2155,6239],[-1800,6798],[-1591,7129],[-1078,7904]]
def chaikin(l,n=4):
  for _ in range(n):
    o=[l[0]]
    for a,b in zip(l[:-1],l[1:]): o+= [[a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25],[a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75]]
    o.append(l[-1]); l=o
  return l
L=chaikin(C)
# resample every 2 m
pts=[L[0]]; acc=0
for a,b in zip(L[:-1],L[1:]):
  d=math.dist(a,b); t=2-acc
  while t<=d: pts.append([a[0]+(b[0]-a[0])*t/d,a[1]+(b[1]-a[1])*t/d]); t+=2
  acc=d-(t-2)
json.dump([[round(x,2),round(z,2)] for x,z in pts],open('line.json','w')); print(len(pts)*2)
