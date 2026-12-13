"""Extract quantities from RK4 states and compare independently with theory."""
from dataclasses import replace, asdict
import numpy as np
import pandas as pd
from .physics import Parameters, derived, kinetic_energy, Q
from .numerical import simulate


def relative(n,a):
    return abs(n-a)/abs(a)*100 if np.isfinite(n) and np.isfinite(a) and a!=0 else np.nan


def measure(r):
    p=r.params; d=derived(p)
    radius=period=pitch=np.nan
    if p.B and p.theta==0: radius=0.0
    elif p.B and p.cycles>=1:
        xy=r.numerical[:,:2]
        # Scaled algebraic circle fit to sampled numerical positions.
        scale=np.max(np.linalg.norm(xy,axis=1)); u=xy/scale
        coeff=np.linalg.lstsq(np.column_stack((2*u,np.ones(len(u)))),np.sum(u*u,axis=1),rcond=None)[0]
        radius=scale*np.sqrt(max(0,coeff[2]+coeff[0]**2+coeff[1]**2))
        phase=np.unwrap(np.arctan2(r.numerical[:,4],r.numerical[:,3]))
        slope=np.polyfit(r.t/r.t[-1],phase,1)[0]/r.t[-1]
        period=2*np.pi/abs(slope)
        pitch=(r.numerical[-1,2]-r.numerical[0,2])/r.t[-1]*period
    return {**asdict(p),'steps':p.nsteps,'h_s':p.duration/p.nsteps,'motion':d['motion'],
            'radius_exact_m':d['radius'],'radius_rk4_m':radius,'radius_error_pct':relative(radius,d['radius']),
            'period_exact_s':d['period'],'period_rk4_s':period,'period_error_pct':relative(period,d['period']),
            'pitch_exact_m':d['pitch'],'pitch_rk4_m':pitch,'pitch_error_pct':relative(pitch,d['pitch']),
            'energy_keV':d['energy_keV'],'max_energy_drift_pct':100*np.max(np.abs(r.energy_drift)),
            'position_rmse_m':np.sqrt(np.mean(r.position_error**2)),
            'max_position_error_m':np.max(r.position_error),'final_position_error_m':r.position_error[-1],
            'max_velocity_error_m_s':np.max(r.velocity_error)}


def trajectory_frame(r):
    out={'t_s':r.t}
    for i,name in enumerate(['x_m','y_m','z_m','vx_m_s','vy_m_s','vz_m_s']):
        out[f'{name}_rk4']=r.numerical[:,i];out[f'{name}_exact']=r.exact[:,i]
    out.update(position_error_m=r.position_error,velocity_error_m_s=r.velocity_error,
               energy_rk4_keV=kinetic_energy(r.numerical)/(Q*1e3),energy_exact_keV=kinetic_energy(r.exact)/(Q*1e3),energy_drift_pct=100*r.energy_drift)
    return pd.DataFrame(out)


def sweep(base,fields=(0.1,0.5,1,2),angles=(0,30,45,60,90)):
    return pd.DataFrame([measure(simulate(replace(base,B=float(b),theta=float(a)))) for b in fields for a in angles])


def convergence(base,steps=(12,24,48,96,192,384)):
    # Same physical final time for every run. Position error normalized by v0*T.
    if base.B==0 or base.theta==0: raise ValueError('Gunakan B>0 dan sudut>0 untuk uji konvergensi nontrivial.')
    rows=[]
    for n in steps:
        r=simulate(replace(base,steps_per_cycle=int(n)))
        e=r.position_error[-1]/(base.speed*base.period)
        rows.append({'steps_per_cycle':n,'h_s':r.t[1]-r.t[0],'normalized_final_position_error':e,'max_energy_drift_pct':100*np.max(np.abs(r.energy_drift))})
    df=pd.DataFrame(rows)
    h=df.h_s.to_numpy();e=df.normalized_final_position_error.to_numpy()
    orders=np.full(len(e),np.nan)
    for i in range(1,len(e)):
        if e[i]>0 and e[i-1]>0: orders[i]=np.log(e[i-1]/e[i])/np.log(h[i-1]/h[i])
    df['observed_order']=orders
    return df
