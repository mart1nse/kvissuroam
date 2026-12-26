# the body as one smooth sheet: a bicubic B-spline fitted to measured lines (data.py)
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
# u 0..NU from the nose's middle round the right side to the tail's middle (mirrored ghosts), v 0..NV from the bottom lip over the door, the glass and the roof to the car's middle line
NU,NV=60,40
def bas(t):
    return np.stack([(1-t)**3,3*t**3-6*t*t+4,-3*t**3+3*t*t+3*t+1,t**3],-1)/6
def dbas(t):
    return np.stack([-3*(1-t)**2,9*t*t-12*t,-9*t*t+6*t+3,3*t*t],-1)/6
def ddb(t):
    return np.stack([6*(1-t),18*t-12,-18*t+6,6*t],-1)/6
NC=(NU+1)*(NV+3)
def rows(u,v,du=0,dv=0):
    """sparse rows for x (mirrored: sign) and yz"""
    u=np.clip(u,0,NU-1e-9); v=np.clip(v,0,NV-1e-9); iu=u.astype(int); iv=v.astype(int); fu=u-iu; fv=v-iv
    f=[bas,dbas,ddb]; A=f[du](fu); B=f[dv](fv); n=len(u)
    R=np.repeat(np.arange(n),16); C=np.zeros((n,16),int); S=np.ones((n,16)); W=np.zeros((n,16))
    for a in range(4):
        j=iu+a-1; s=np.where((j<0)|(j>NU),-1.,1.); j=np.where(j<0,-j,j); j=np.where(j>NU,2*NU-j,j)
        for b in range(4):
            k=a*4+b; C[:,k]=j*(NV+3)+iv+b; S[:,k]=s; W[:,k]=A[:,a]*B[:,b]
    yz=sp.csr_matrix((W.ravel(),(R,C.ravel())),(n,NC)); x=sp.csr_matrix(((W*S).ravel(),(R,C.ravel())),(n,NC)); return x,yz
class Surf:
    def __init__(s,c=None): s.c=c
    def at(s,u,v,du=0,dv=0):
        x,yz=rows(np.asarray(u,float).ravel(),np.asarray(v,float).ravel(),du,dv); return np.stack([x@s.c[:,0],yz@s.c[:,1],yz@s.c[:,2]],-1)
    def nrm(s,u,v):
        n=np.cross(s.at(u,v,1,0),s.at(u,v,0,1)); return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def reg(lam):
    g=np.arange(0,NU+1e-9,1.); h=np.arange(0,NV+1e-9,1.); U,V=[q.ravel() for q in np.meshgrid(g,h,indexing='ij')]
    out=[]
    for du,dv,w in((2,0,1),(1,1,1.41),(0,2,1)):
        x,yz=rows(U,V,du,dv); out.append((x*lam*w,yz*lam*w))
    return sp.vstack([o[0] for o in out]),sp.vstack([o[1] for o in out])
def fit(init,P,W,fixuv=None,lam=.02,it=12,verbose=False):
    """init(u,v)->pts to start from; P data points, W weights; fixuv: (idx,u,v) for data whose parameter is partly pinned (nan = free)"""
    g=np.linspace(0,NU,NU*2+1); h=np.linspace(0,NV,NV*2+1); U,V=[q.ravel() for q in np.meshgrid(g,h,indexing='ij')]
    X0=init(U,V); x,yz=rows(U,V); rx,ry=reg(.02)
    def solve(ax,ay,T,w,rx,ry,c0=None,anchor=0):
        D=sp.diags(w); c=np.zeros((NC,3)); I=sp.identity(NC)*anchor
        for k in range(3):
            A=sp.vstack([D@(ax if k==0 else ay),rx if k==0 else ry,I]); b=np.concatenate([w*T[:,k],np.zeros(rx.shape[0]),(c0[:,k] if c0 is not None else np.zeros(NC))*anchor])
            c[:,k]=sl.spsolve((A.T@A+1e-9*sp.identity(NC)).tocsc(),A.T@b)
        return c
    S=Surf(solve(x,yz,X0,np.ones(len(U)),rx,ry)); rx,ry=reg(lam)
    fu,fv=fixuv
    from scipy.spatial import cKDTree
    ff=np.linspace(0,NU,NU*4+1); fh=np.linspace(0,NV,NV*4+1); U2,V2=[q.ravel() for q in np.meshgrid(ff,fh,indexing='ij')]
    for i in range(it):
        Q=S.at(U2,V2); 
        # closest parameter, pinned ones among the grid's own line
        uu=np.zeros(len(P)); vv=np.zeros(len(P))
        free=np.isnan(fu)&np.isnan(fv); _,j=cKDTree(Q).query(P[free]); uu[free]=U2[j]; vv[free]=V2[j]
        for pin,ax,arr in((~np.isnan(fu),U2,fu),(~np.isnan(fv)&np.isnan(fu),V2,fv)):
            for val in np.unique(arr[pin]):
                m=np.abs(ax-val)<1e-6; sel=pin&(arr==val); _,j=cKDTree(Q[m]).query(P[sel]); uu[sel]=U2[m][j]; vv[sel]=V2[m][j]
        for _ in range(4):      # Newton steps on the parameter
            p=S.at(uu,vv); a=S.at(uu,vv,1,0); b=S.at(uu,vv,0,1); d=P-p
            aa=(a*a).sum(1); bb=(b*b).sum(1); ab=(a*b).sum(1); da=(d*a).sum(1); db=(d*b).sum(1); det=np.maximum(aa*bb-ab*ab,1e-12)
            su=np.clip((da*bb-db*ab)/det,-.4,.4); sv=np.clip((db*aa-da*ab)/det,-.4,.4)
            pu=~np.isnan(fu); pv=~np.isnan(fv); su=np.where(pu,0,np.where(pv,np.clip(da/np.maximum(aa,1e-9),-.4,.4),su)); sv=np.where(pv,0,np.where(pu,np.clip(db/np.maximum(bb,1e-9),-.4,.4),sv))
            uu=np.clip(uu+su,0,NU); vv=np.clip(vv+sv,0,NV)
        ax,ay=rows(uu,vv); S=Surf(solve(ax,ay,P,W,rx,ry,S.c,.002))
        if verbose: e=np.linalg.norm(S.at(uu,vv)-P,axis=1); print(i,'rms mm',round(1000*np.sqrt((e**2).mean()),2),'max',round(1000*e.max(),1))
    e=np.linalg.norm(S.at(uu,vv)-P,axis=1)
    return S,e,uu,vv
