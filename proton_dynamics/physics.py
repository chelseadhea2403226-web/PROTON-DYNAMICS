"""SI units throughout. Nonrelativistic test particle, B along +z, E=0."""
from dataclasses import dataclass
import numpy as np

M = 1.67262192369e-27  # kg, rounded reference constant
Q = 1.602176634e-19    # C
C = 299792458.0       # m/s

@dataclass(frozen=True)
class Parameters:
    B: float = 0.5
    theta: float = 45.0
    speed: float = 1e6
    cycles: float = 3.0
    steps_per_cycle: int = 192
    zero_field_duration: float = 1e-6

    def __post_init__(self):
        if not all(np.isfinite(x) for x in (self.B,self.theta,self.speed,self.cycles,self.zero_field_duration)):
            raise ValueError('Parameter harus berhingga.')
        if self.B < 0 or not 0 <= self.theta <= 90 or not 0 < self.speed <= 0.05*C:
            raise ValueError('B >= 0, sudut 0–90°, dan 0 < v <= 0.05c.')
        if self.cycles <= 0 or self.zero_field_duration <= 0 or not isinstance(self.steps_per_cycle,int) or self.steps_per_cycle < 8:
            raise ValueError('Durasi positif dan minimal 8 langkah per periode.')
        if self.cycles*self.steps_per_cycle > 500000:
            raise ValueError('Jumlah langkah melebihi batas 500.000.')

    @property
    def omega(self): return Q*self.B/M
    @property
    def period(self): return 2*np.pi/self.omega if self.B else np.nan
    @property
    def duration(self): return self.cycles*self.period if self.B else self.zero_field_duration
    @property
    def nsteps(self): return max(1,int(np.ceil(self.cycles*self.steps_per_cycle)))


def initial_state(p):
    a=np.deg2rad(p.theta)
    vx=0.0 if p.theta == 0 else p.speed*np.sin(a)
    vz=0.0 if p.theta == 90 else p.speed*np.cos(a)
    return np.array([0.,0.,0.,vx,0.,vz])


def rhs(t,y,p):
    """Derivative of [x,y,z,vx,vy,vz]; v cross B has signs +vy,-vx."""
    x, y_, z, vx, vy, vz=y
    return np.array([vx,vy,vz,p.omega*vy,-p.omega*vx,0.])


def analytical(t,p):
    t=np.asarray(t,dtype=float)
    _,_,_,vp,_,vz=initial_state(p)
    a=p.omega*t
    # Stable at B=0 and near zero: sinc(x)=sin(pi*x)/(pi*x).
    x=vp*t*np.sinc(a/np.pi)
    y=-vp*t*(a/2)*np.sinc(a/(2*np.pi))**2
    return np.column_stack((x,y,vz*t,vp*np.cos(a),-vp*np.sin(a),np.full_like(t,vz)))


def kinetic_energy(states):
    return 0.5*M*np.sum(np.asarray(states)[...,3:]**2,axis=-1)


def derived(p):
    vp, vz=initial_state(p)[[3,5]]
    return dict(radius=vp/p.omega if p.B else np.nan, period=p.period,
                pitch=vz*p.period if p.B else np.nan,
                energy_keV=0.5*M*p.speed**2/(Q*1e3),
                motion='Lurus' if p.B==0 or p.theta==0 else ('Melingkar' if p.theta==90 else 'Heliks'))
