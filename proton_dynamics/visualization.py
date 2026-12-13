"""Reusable Plotly figures for the dashboard (SI converted for display)."""
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from .physics import kinetic_energy, Q


def trajectory(r, dimensions=3, compare=True):
    fig=go.Figure()
    idx=np.unique(np.linspace(0,len(r.t)-1,min(len(r.t),3000)).astype(int))
    for name,states,color,dash in [('RK4',r.numerical,'#0072B2','solid'),('Analitik',r.exact,'#D55E00','dash')]:
        if name=='Analitik' and not compare: continue
        x,y,z=states[idx,:3].T*100
        if dimensions==3:
            fig.add_trace(go.Scatter3d(x=x,y=y,z=z,mode='lines',name=name,line=dict(color=color,width=5,dash=dash)))
        else:
            fig.add_trace(go.Scatter(x=x,y=y,mode='lines',name=name,line=dict(color=color,dash=dash)))
    if dimensions==3:
        fig.update_layout(scene=dict(xaxis_title='x (cm)',yaxis_title='y (cm)',zaxis_title='z (cm)',aspectmode='data'))
    else: fig.update_layout(xaxis_title='x (cm)',yaxis_title='y (cm)',yaxis=dict(scaleanchor='x',scaleratio=1))
    return fig.update_layout(title=f'Lintasan proton {dimensions}D',height=520,template='plotly_white')


def components(r):
    fig=make_subplots(rows=2,cols=1,shared_xaxes=True,subplot_titles=('Posisi','Kecepatan'))
    for i,axis in enumerate('xyz'):
        fig.add_trace(go.Scatter(x=r.t*1e9,y=r.numerical[:,i]*100,name=axis),row=1,col=1)
        fig.add_trace(go.Scatter(x=r.t*1e9,y=r.numerical[:,i+3]/1e6,name='v'+axis),row=2,col=1)
    fig.update_yaxes(title_text='cm',row=1,col=1);fig.update_yaxes(title_text='10⁶ m/s',row=2,col=1)
    fig.update_xaxes(title_text='Waktu (ns)',row=2,col=1)
    return fig.update_layout(height=560,template='plotly_white')


def energy(r):
    fig=make_subplots(rows=2,cols=1,shared_xaxes=True,subplot_titles=('Energi kinetik','Deviasi relatif energi'))
    for label,a in [('RK4',r.numerical),('Analitik',r.exact)]:
        fig.add_trace(go.Scatter(x=r.t*1e9,y=kinetic_energy(a)/(Q*1e3),name=label),row=1,col=1)
    fig.add_trace(go.Scatter(x=r.t*1e9,y=100*r.energy_drift,name='Deviasi RK4'),row=2,col=1)
    fig.update_yaxes(title_text='keV',row=1,col=1);fig.update_yaxes(title_text='%',row=2,col=1)
    fig.update_xaxes(title_text='Waktu (ns)',row=2,col=1)
    return fig.update_layout(height=550,template='plotly_white')


def errors(r):
    fig=make_subplots(rows=2,cols=1,shared_xaxes=True)
    fig.add_trace(go.Scatter(x=r.t*1e9,y=r.position_error*1e6,name='Galat posisi'),row=1,col=1)
    fig.add_trace(go.Scatter(x=r.t*1e9,y=r.velocity_error,name='Galat kecepatan'),row=2,col=1)
    fig.update_yaxes(title_text='µm',row=1,col=1);fig.update_yaxes(title_text='m/s',row=2,col=1)
    fig.update_xaxes(title_text='Waktu (ns)',row=2,col=1)
    return fig.update_layout(height=500,template='plotly_white')


def convergence_plot(df):
    h=df.h_s.to_numpy(); e=df.normalized_final_position_error.to_numpy()
    fig=go.Figure()
    fig.add_trace(go.Scatter(x=h,y=e,mode='lines+markers',name='RK4'))
    fig.add_trace(go.Scatter(x=h,y=e[0]*(h/h[0])**4,mode='lines',line=dict(dash='dash'),name='Acuan h⁴'))
    return fig.update_layout(title='Konvergensi global RK4',xaxis=dict(type='log',title='h (s)'),yaxis=dict(type='log',title='Galat posisi ternormalisasi'),template='plotly_white')


def heatmap(df, key, label, factor=1):
    p=df.pivot(index='theta',columns='B',values=key)
    fig=go.Figure(go.Heatmap(x=p.columns,y=p.index,z=p.to_numpy()*factor,colorscale='Viridis',colorbar=dict(title=label)))
    return fig.update_layout(title=label,xaxis_title='B (T)',yaxis_title='Sudut (°)',template='plotly_white')


def animation(r):
    idx=np.unique(np.linspace(0,len(r.t)-1,min(120,len(r.t))).astype(int));x,y,z=r.numerical[idx,:3].T*100
    fig=go.Figure(data=[go.Scatter3d(x=x,y=y,z=z,mode='lines',name='Lintasan RK4',line=dict(width=5,color='#0072B2')),go.Scatter3d(x=[x[0]],y=[y[0]],z=[z[0]],mode='markers',name='Proton',marker=dict(size=7,color='#D55E00'))])
    fig.frames=[go.Frame(data=[go.Scatter3d(x=[x[i]],y=[y[i]],z=[z[i]])],traces=[1],name=str(i)) for i in range(len(idx))]
    fig.update_layout(title='Animasi lintasan RK4 (waktu diperlambat)',scene=dict(xaxis_title='x (cm)',yaxis_title='y (cm)',zaxis_title='z (cm)',aspectmode='data'),height=580,template='plotly_white',updatemenus=[dict(type='buttons',buttons=[dict(label='Putar',method='animate',args=[None,dict(frame=dict(duration=50,redraw=True),fromcurrent=True)]),dict(label='Jeda',method='animate',args=[[None],dict(mode='immediate',frame=dict(duration=0,redraw=False))])])],sliders=[dict(steps=[dict(label=f'{r.t[j]*1e9:.1f}',method='animate',args=[[str(i)],dict(mode='immediate',frame=dict(duration=0,redraw=True))]) for i,j in enumerate(idx)],currentvalue=dict(prefix='Waktu (ns): '))])
    return fig
