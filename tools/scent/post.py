import numpy as np,sys,cv2
from PIL import Image
def load(f):
    b=np.fromfile(f,'<i4',2);w,h=b;d=np.fromfile(f,'<f4',offset=8).reshape(h,w,13);return d
def atrous(c,alb,n,a,it=4,sc=.6,sa=.06,sn=.25):
    k=np.array([1,4,6,4,1])/16.
    for i in range(it):
        s=1<<i;num=np.zeros_like(c);den=np.zeros(c.shape[:2]);L=c.mean(2)
        for dy in range(-2,3):
            for dx in range(-2,3):
                M=np.float32([[1,0,dx*s],[0,1,dy*s]]);sh=lambda x:cv2.warpAffine(x,M,(x.shape[1],x.shape[0]),borderMode=cv2.BORDER_REPLICATE)
                q=sh(c);w=k[dy+2]*k[dx+2]*np.exp(-((sh(alb)-alb)**2).sum(2)/sa**2-((sh(n)-n)**2).sum(2)/sn**2-np.abs(sh(a)-a)*20-((sh(L)-L)/(sc*(.5**i)*(L+.15)))**2)*(sh(a)>.001)
                num+=q*w[...,None];den+=w
        c=(num/np.maximum(den,1e-6)[...,None]).astype(np.float32)
    return c
def tone(x,e=.665):
    x=x*e;x=np.where(x>.7,.7+(1-np.exp(-(x-.7)/.42))*.30,x);y=np.clip(x,0,1)**(1/2.2);return np.clip(y+.16*y*(1-y)*(2*y-1)*1.6,0,1)
def run(src,out,bg=(251,243,210),dn=True,it=4,e=None):
    d=load(src).astype(np.float32);c,al,n,a,g=d[...,:3],d[...,3:6],d[...,6:9],d[...,9],d[...,10:13]
    if dn:
        dm=np.maximum(al,.04);f0=atrous(c/dm,al,n,a,it);c=f0*dm
        g2=g*(a<.999)[...,None]+(a>=.999)[...,None];k=np.ones_like(a)*(1-a);
        for s in(1.6,4):
            w=cv2.GaussianBlur(1-a,(0,0),s)+1e-4;b=cv2.GaussianBlur(g2*(1-a)[...,None],(0,0),s)/w[...,None]
            m=np.clip((np.abs(cv2.GaussianBlur(g2.mean(2),(0,0),3)-1))*6,0,1)[...,None];g2=b if s<2 else g2*m+b*(1-m)
        g=g2
    C=tone(c) if e is None else tone(c,e);R=np.clip(g,0,1.0)**.66;mn=R.min(2);s=np.clip(1-mn,0,1);s=np.where(s<.012,0,s-.012*(1-s));
    B=np.array(bg)/255.;T=np.clip((R-mn[...,None])*B/np.maximum(s,.02)[...,None],0,1)
    H,W=s.shape;yy,xx=np.mgrid[0:H,0:W];f=lambda d,k:np.clip(d/k,0,1);ed=np.minimum.reduce([f(xx,W*.16),f(W-1-xx,W*.30 if W<1000 else W*.12),f(H-1-yy,H*.08),f(yy,H*.1)]);s=s*(ed*ed*(3-2*ed))**1.5;al2=a+(1-a)*s;rgb=(a[...,None]*C+((1-a)*s)[...,None]*T)/np.maximum(al2,1e-4)[...,None]
    im=Image.fromarray((np.dstack([np.clip(rgb,0,1),np.clip(al2,0,1)])*255+.5).astype('uint8'),'RGBA');im.save(out);return im
if __name__=='__main__': run(sys.argv[1],sys.argv[2])
