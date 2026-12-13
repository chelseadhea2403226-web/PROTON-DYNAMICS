"""Additional diagnostics for uniform magnetic field and classical RK4."""
import numpy as np
import pandas as pd
from .physics import M, Q, initial_state


def force_frame(r):
    v = r.numerical[:, 3:]
    field = np.array([0., 0., r.params.B])
    force = Q * np.cross(v, field)
    norm = np.linalg.norm(force, axis=1)
    power = np.einsum('ij,ij->i', v, force)
    scale = np.linalg.norm(v, axis=1)*norm
    cosine = np.divide(power, scale, out=np.full_like(power, np.nan), where=scale>0)
    return pd.DataFrame(dict(t_ns=r.t*1e9, Fx_N=force[:,0], Fy_N=force[:,1], Fz_N=force[:,2], F_N=norm, power_W=power, cosine_F_v=cosine))


def rk4_amplification(a):
    """Absolute amplification of RK4 for an imaginary eigenvalue i*a."""
    a = np.asarray(a, dtype=float)
    return np.abs(1 + 1j*a - a*a/2 - 1j*a**3/6 + a**4/24)


def stability_frame(r):
    p = r.params
    a = p.omega*(p.duration/p.nsteps)
    # |R(i a)|² = 1 - a⁶/72 + a⁸/576. log1p preserves tiny drifts.
    log_gain_sq = np.log1p(-a**6/72 + a**8/576)
    vp = initial_state(p)[3]
    predicted = (vp/p.speed)**2 * np.expm1(np.arange(len(r.t))*log_gain_sq)
    return pd.DataFrame(dict(t_ns=r.t*1e9, measured_pct=100*r.energy_drift, predicted_pct=100*predicted))


def scaling_fit(df, theta=90):
    """Fit log radius and log period vs log B independently from RK4 data."""
    sub = df[(df.theta==theta)&(df.B>0)].sort_values('B')
    rows=[]
    for key, name in [('radius_rk4_m','Radius'),('period_rk4_s','Periode')]:
        valid = sub[np.isfinite(sub[key])&(sub[key]>0)]
        if len(valid)<2: continue
        x=np.log(valid.B.to_numpy()); y=np.log(valid[key].to_numpy())
        slope, intercept=np.polyfit(x,y,1)
        residual=y-(slope*x+intercept)
        r2=1-np.sum(residual**2)/np.sum((y-y.mean())**2)
        rows.append(dict(besaran=name, eksponen=slope, R2_log=r2, jumlah_data=len(x)))
    return pd.DataFrame(rows)
