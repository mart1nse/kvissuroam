# the sheet fitted to data.py: writes c.pkl (its control points), which shell.py cuts
import os
import numpy as np
from surf import *
from scipy.interpolate import PchipInterpolator, CubicSpline
A=np.array
KEY=[(0,(0,.20,-1.56),(0,.48,-1.70),(0,.76,-1.36),(0,.90,-.47)),(.10,(.25,.20,-1.53),(.27,.48,-1.69),(.25,.755,-1.36),(.25,.898,-.46)),(.19,(.5,.20,-1.48),(.5,.48,-1.66),(.5,.75,-1.38),(.45,.888,-.39)),
(.25,(.66,.2,-1.42),(.68,.48,-1.585),(.63,.77,-1.46),(.57,.875,-.30)),(.30,(.72,.2,-1.36),(.77,.48,-1.44),(.70,.755,-1.40),(.615,.868,-.25)),(.36,(.74,.2,-1.2),(.805,.48,-1.25),(.71,.775,-1.22),(.645,.86,-.20)),
(.42,(.75,.2,-.95),(.82,.48,-.95),(.71,.80,-.9),(.67,.85,-.12)),(.5,(.75,.205,-.5),(.835,.48,-.5),(.72,.80,-.5),(.68,.842,0)),(.58,(.745,.205,0),(.835,.48,0),(.71,.80,.05),(.675,.838,.15)),(.66,(.74,.205,.5),(.825,.48,.5),(.70,.79,.5),(.665,.83,.5)),
(.72,(.735,.205,.8),(.815,.48,.8),(.70,.77,.85),(.65,.815,.72)),(.78,(.73,.21,1.05),(.815,.48,1.05),(.69,.73,1.15),(.62,.82,.92)),(.84,(.70,.22,1.4),(.77,.48,1.4),(.62,.68,1.4),(.54,.845,1.06)),(.90,(.6,.22,1.62),(.63,.48,1.70),(.5,.65,1.6),(.38,.875,1.14)),
(.95,(.32,.22,1.75),(.33,.48,1.84),(.27,.70,1.70),(.2,.893,1.18)),(1,(0,.22,1.80),(0,.48,1.87),(0,.72,1.72),(0,.90,1.195))]
ku=A([k[0] for k in KEY]); RG=[PchipInterpolator(ku,A([k[i] for k in KEY],float)) for i in(1,2,3,4)]
def init(u,v):
    r=A([f(u/NU) for f in RG]); t=v/NV; kv=A([0,.36,.64,1.]); out=np.zeros((len(u),3))
    for i in range(3):
        m=(t>=kv[i])&(t<=kv[i+1]); a=((t[m]-kv[i])/(kv[i+1]-kv[i]))[:,None]; out[m]=r[i][m]*(1-a)+r[i+1][m]*a
    return out
D=[]   # (point, weight, u pin, v pin)
def curve(pts,n=0,w=1.,u=np.nan,v=np.nan):
    p=A(pts,float)
    if n:
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; p=CubicSpline(s,p)(np.linspace(0,s[-1],n)) if len(p)>3 else PchipInterpolator(s,p)(np.linspace(0,s[-1],n))
    for q in p: D.append((q,w,u,v))
def sect(z,yx,w=1.):      # a cross section: (y, x) pairs
    curve([(x,y,z) for y,x in yx],w=w)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data.py')).read())
P=A([d[0] for d in D]); W=A([d[1] for d in D]); pins=(A([d[2] for d in D]),A([d[3] for d in D]))
if __name__=='__main__':
    import pickle,sys
    S,e,uu,vv=fit(init,P,W,pins,lam=LAM,it=10,verbose=True)
    for i in np.argsort(-e)[:14]: print(np.round(P[i],3),'off',round(e[i]*1000,1),'mm w',W[i])
    pickle.dump(S.c,open('c.pkl','wb'))
