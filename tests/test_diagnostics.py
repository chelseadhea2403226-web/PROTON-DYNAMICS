import numpy as np
from proton_dynamics.physics import Parameters, Q
from proton_dynamics.numerical import simulate
from proton_dynamics.analysis import sweep
from proton_dynamics.diagnostics import force_frame, stability_frame, rk4_amplification, scaling_fit
from proton_dynamics.advanced_visualization import vector_scene, force_plot, stability_plot


def test_force_orthogonal():
    r=simulate(Parameters()); df=force_frame(r)
    assert np.max(np.abs(df.cosine_F_v))<1e-14
    assert np.isclose(df.F_N.iloc[0],Q*r.params.B*r.params.speed/np.sqrt(2),rtol=1e-12,atol=0)


def test_zero_force():
    for p in (Parameters(B=0),Parameters(theta=0)):
        assert np.all(force_frame(simulate(p)).F_N==0)


def test_discrete_energy_prediction():
    r=simulate(Parameters(steps_per_cycle=12)); df=stability_frame(r)
    assert np.max(np.abs(df.measured_pct-df.predicted_pct))<1e-10
    assert np.isclose(rk4_amplification(np.sqrt(8)),1)
    assert rk4_amplification(3)>1


def test_power_law():
    df=scaling_fit(sweep(Parameters()))
    assert np.allclose(df.eksponen,-1,atol=1e-10)
    assert np.allclose(df.R2_log,1)


def test_advanced_figures():
    for p in (Parameters(),Parameters(B=0),Parameters(theta=0)):
        r=simulate(p)
        for fig in (vector_scene(r,0),force_plot(r),stability_plot(r)):
            assert len(fig.to_json())>100
