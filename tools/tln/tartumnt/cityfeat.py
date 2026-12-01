import json, numpy as np, cv2
from scipy import ndimage as nd
E=json.load(open('cityedge.json')); S0=E['s0']; N=np.array(E['N']); S=np.array(E['S'])
R=0.2; W=40
L=len(N); G=np.zeros((L,400),bool)
oo=np.arange(400)*R-W
for s,gl in E['gaps'].items():
  i=int(s)-S0
  for a,b in gl:
    if b-a>=0.8: G[i,(oo>=a)&(oo<b)]=True
G=nd.binary_closing(G,np.ones((7,1)))
G=nd.binary_opening(G,np.ones((8,1)))
G=nd.binary_opening(G,np.ones((1,4)))
G=nd.binary_closing(G,np.ones((3,3)))
lab,n=nd.label(G)
feats=[{'k':'road','p':[[S0+i,N[i]] for i in range(L)]+[[S0+i,S[i]] for i in range(L-1,-1,-1)]}]
for c in range(1,n+1):
  m=(lab==c).astype(np.uint8)
  if m.sum()<40: continue
  cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
  for ct in cs:
    ct=cv2.approxPolyDP(ct,1.0,True)[:,0,:]
    feats.append({'k':'isle','p':[[S0+int(y),round(x*R-W,2)] for x,y in ct]})
json.dump(feats,open('cityfeat.json','w')); print(len(feats))
