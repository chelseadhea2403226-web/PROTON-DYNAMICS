import numpy as np
from proton_dynamics.physics import Parameters, initial_state, rhs, analytical, kinetic_energy, derived
from proton_dynamics.numerical import simulate
from proton_dynamics.analysis import measure, convergence


def test_lorentz_sign_and_power():
    p=Parameters(theta=90); y=initial_state(p); f=rhs(0,y,p)
    assert f[4]<0 and f[3]==0 and np.dot(y[3:],f[3:])==0


def test_zero_field():
    p=Parameters(B=0); r=simulate(p)
    np.testing.assert_allclose(r.numerical,r.exact,atol=1e-12,rtol=1e-12)
    assert np.isnan(derived(p)['radius'])


def test_parallel():
    r=simulate(Parameters(theta=0))
    assert np.all(r.numerical[:,:2]==0)
    assert np.isnan(measure(r)['period_rk4_s'])


def test_perpendicular():
    p=Parameters(theta=90);r=simulate(p)
    assert np.all(r.numerical[:,2]==0)
    assert measure(r)['radius_error_pct']<0.01
    assert measure(r)['period_error_pct']<0.01


def test_exact_energy_and_rk4_drift():
    r=simulate(Parameters())
    np.testing.assert_allclose(kinetic_energy(r.exact)/kinetic_energy(r.exact)[0],1,rtol=1e-13)
    assert np.max(np.abs(r.energy_drift))<1e-6


def test_convergence_order():
    df=convergence(Parameters())
    assert np.all(np.abs(df.observed_order.iloc[-3:]-4)<0.1)


def test_analytic_returns_after_one_period():
    p=Parameters(theta=45)
    y=analytical([p.period],p)[0]
    np.testing.assert_allclose(y[:2],0,atol=1e-14)
    np.testing.assert_allclose(y[3:],initial_state(p)[3:],atol=1e-8)
