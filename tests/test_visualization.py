from proton_dynamics.physics import Parameters
from proton_dynamics.numerical import simulate
from proton_dynamics.analysis import sweep, convergence, trajectory_frame
from proton_dynamics import visualization as vis


def test_plotly_figures():
    r=simulate(Parameters())
    figures=[vis.trajectory(r),vis.trajectory(r,2),vis.components(r),vis.energy(r),vis.errors(r),vis.animation(r),vis.convergence_plot(convergence(r.params)),vis.heatmap(sweep(r.params),'radius_rk4_m','Radius')]
    for fig in figures:
        assert len(fig.data)>0
        assert len(fig.to_json())>100
    assert len(figures[5].frames)>1


def test_sweep_and_export():
    r=simulate(Parameters())
    df=sweep(r.params)
    assert len(df)==20
    assert df.radius_error_pct.dropna().max()<0.01
    assert df.period_error_pct.dropna().max()<0.01
    assert len(trajectory_frame(r))==r.params.nsteps+1
