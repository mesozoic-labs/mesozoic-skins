import numpy as np
from scipy import ndimage as nd; from skimage import measure
def contour(m):
    m=nd.binary_fill_holes(m); c=max(measure.find_contours(np.pad(m,1).astype(float),0.5),key=len)-1; return c[:,::-1]
def resample(c,n):
    c=np.r_[c,c[:1]]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; t=np.linspace(0,d[-1],n,endpoint=False)
    return np.stack([np.interp(t,d,c[:,k]) for k in(0,1)],1)
def place(c,b):
    """photo contour (px) -> plate plane of the scan (forward, up) in file units, with fit b"""
    q=c*np.array([b.get('mirror',1)*(-1 if b['side']=='left' else 1),-1]); q0=resample(q,900).mean(0)
    a=np.radians(b['rot']); cs,sn=np.cos(a),np.sin(a)
    return b['units_per_px']*((q-q0)@np.array([[cs,sn],[-sn,cs]]))+np.array(b['shift'])
