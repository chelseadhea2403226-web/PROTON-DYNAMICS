"""Explicit, fixed-step, classical Runge-Kutta 4, no external ODE solver."""
from dataclasses import dataclass
import numpy as np
from .physics import Parameters, rhs, initial_state, analytical, kinetic_energy


def rk4(fun, t, y, h):
    k1=fun(t,y)
    k2=fun(t+h/2,y+h*k1/2)
    k3=fun(t+h/2,y+h*k2/2)
    k4=fun(t+h,y+h*k3)
    return y+h*(k1+2*k2+2*k3+k4)/6

@dataclass
class Result:
    params: Parameters
    t: np.ndarray
    numerical: np.ndarray
    exact: np.ndarray

    @property
    def position_error(self): return np.linalg.norm(self.numerical[:,:3]-self.exact[:,:3],axis=1)
    @property
    def velocity_error(self): return np.linalg.norm(self.numerical[:,3:]-self.exact[:,3:],axis=1)
    @property
    def energy_drift(self):
        e=kinetic_energy(self.numerical)
        return (e-e[0])/e[0]


def simulate(p):
    t=np.linspace(0,p.duration,p.nsteps+1)
    y=np.empty((len(t),6)); y[0]=initial_state(p)
    fun=lambda time,state:rhs(time,state,p)
    for i,h in enumerate(np.diff(t)):
        y[i+1]=rk4(fun,t[i],y[i],h)
    if not np.all(np.isfinite(y)):
        raise FloatingPointError('Simulasi tidak berhingga; kecilkan langkah waktu.')
    return Result(p,t,y,analytical(t,p))
