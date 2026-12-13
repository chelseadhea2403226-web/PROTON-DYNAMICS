"""Interactive vector and stability visualizations with explicit display scale."""
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from .physics import Q
from .diagnostics import force_frame, stability_frame, rk4_amplification
from .visualization import trajectory


def vector_scene(r, index):
    fig=trajectory(r,3,False)
    xyz=r.numerical[:,:3]*100
    point=xyz[index]; v=r.numerical[index,3:]; b=np.array([0.,0.,r.params.B]); f=Q*np.cross(v,b)
    span=max(float(np.max(np.ptp(xyz,axis=0))),1e-9)
    length=0.15*span
    fig.add_trace(go.Scatter3d(x=[point[0]],y=[point[1]],z=[point[2]],mode='markers',name='Proton',marker=dict(size=5,color='#333333')))
    for name,vec,color in [('v (arah)',v,'#0072B2'),('F (arah)',f,'#D55E00'),('B (arah)',b,'#009E73')]:
        norm=np.linalg.norm(vec)
        if norm==0: continue
        u=vec/norm*length; end=point+u
        fig.add_trace(go.Scatter3d(x=[point[0],end[0]],y=[point[1],end[1]],z=[point[2],end[2]],mode='lines',line=dict(color=color,width=6),name=name))
        fig.add_trace(go.Cone(x=[end[0]],y=[end[1]],z=[end[2]],u=[u[0]],v=[u[1]],w=[u[2]],anchor='tip',sizemode='absolute',sizeref=length*.25,colorscale=[[0,color],[1,color]],showscale=False,showlegend=False,hoverinfo='skip'))
    return fig.update_layout(title='Arah v, F dan B (panjang panah dinormalisasi)',uirevision='vector-camera')


def force_plot(r):
    df=force_frame(r); fig=make_subplots(rows=2,cols=1,shared_xaxes=True,subplot_titles=('Komponen gaya Lorentz','Daya magnetik F · v (galat pembulatan)'))
    for name in ('Fx_N','Fy_N','Fz_N','F_N'):
        fig.add_trace(go.Scatter(x=df.t_ns,y=df[name]*1e15,name=name.replace('_N','')),row=1,col=1)
    fig.add_trace(go.Scatter(x=df.t_ns,y=df.power_W,name='F · v'),row=2,col=1)
    fig.update_yaxes(title_text='fN',row=1,col=1);fig.update_yaxes(title_text='W',row=2,col=1);fig.update_xaxes(title_text='Waktu (ns)',row=2,col=1)
    return fig.update_layout(template='plotly_white',height=550)


def stability_plot(r):
    df=stability_frame(r); fig=make_subplots(rows=2,cols=1,subplot_titles=('Deviasi energi RK4 vs prediksi diskret','Faktor amplifikasi pada sumbu imajiner'))
    for key,name in [('measured_pct','RK4'),('predicted_pct','Prediksi diskret')]:
        fig.add_trace(go.Scatter(x=df.t_ns,y=df[key],name=name),row=1,col=1)
    a=np.linspace(0,3.2,350)
    fig.add_trace(go.Scatter(x=a,y=rk4_amplification(a),name='|R(iωh)|'),row=2,col=1)
    fig.add_hline(y=1,line_dash='dash',row=2,col=1)
    fig.add_vline(x=np.sqrt(8),line_dash='dot',row=2,col=1)
    current=r.params.omega*r.params.duration/r.params.nsteps
    fig.add_trace(go.Scatter(x=[current],y=[rk4_amplification(current)],mode='markers',name='Parameter aktif',marker=dict(size=10)),row=2,col=1)
    fig.update_xaxes(title_text='Waktu (ns)',row=1,col=1);fig.update_xaxes(title_text='ωh (rad)',row=2,col=1);fig.update_yaxes(title_text='Deviasi (%)',row=1,col=1)
    return fig.update_layout(template='plotly_white',height=600)
