"""Independent differential geometry and quadrature on all retained forward states."""
from pathlib import Path
import sys,json,math
import numpy as np
from scipy.special import comb
from numpy.polynomial.legendre import leggauss
E=Path(__file__).resolve().parents[1]/'evidence'
z,w=leggauss(128)
def sample(a,d,alpha,t):
    u=np.array([1.,0.]);v=np.array([np.cos(a),np.sin(a)])
    control=d*np.array([-u,(-1+alpha)*u,(-1+2*alpha)*u,(1-2*alpha)*v,(1-alpha)*v,v])
    def poly(c):
        j=np.arange(len(c));n=len(c)-1
        h=t[:,None]
        return (comb(n,j)*(h**j)*((1-h)**(n-j)))@c
    r=poly(control)
    dr=poly(5*np.diff(control,axis=0))
    ddr=poly(20*np.diff(control,2,axis=0))
    speed=np.linalg.norm(dr,axis=1)
    k=(dr[:,0]*ddr[:,1]-dr[:,1]*ddr[:,0])/speed**3
    return r,speed,k
def rect(a,d,alpha,spacing):
    n=max(16,math.ceil(2*d/spacing))
    while True:
        r,speed,k=sample(a,d,alpha,np.linspace(0,1,n+1))
        ds=np.linalg.norm(np.diff(r,axis=0),axis=1)
        if max(ds)<=1.001*spacing:break
        n*=2
    assert min(speed)>1e-10 and min(np.sign(a)*k)>-1e-8
    assert max(abs(k[0]),abs(k[-1]))<1e-8
    return ds@((k[:-1]**2+k[1:]**2)/2)
errors=[]
for record in map(json.loads,open(sys.argv[1])):
    if record['mode']!='dp':continue
    for corner,states in zip(record['diag']['corner_search'],record['states'],strict=True):
        for state in states:
            if 'E' not in state:continue
            a=corner['turn_angle'];d=state['d'];alpha=state['alpha']
            _,speeds,k=sample(a,d,alpha,(z+1)/2)
            ref=w@(speeds*k*k)*.5
            est=[rect(a,d,alpha,step)for step in (.04,.02,.01,.005)]
            errors.append([abs(x/ref-1)for x in est]+[abs(est[1]-state['E'])])
assert len(errors)==260
out={'samples':len(errors),'steps_m':[.04,.02,.01,.005],
     'median_relative':np.median(errors,axis=0)[:4].tolist(),
     'max_relative':np.max(errors,axis=0)[:4].tolist(),
     'max_abs_replication_rounded_angle':float(np.max(errors,axis=0)[4])}
print(out)
(E/'geometry.json').write_text(json.dumps(out,indent=2)+'\n')
