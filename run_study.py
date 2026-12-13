"""Generate reproducible data and publication graphics without Streamlit."""
from pathlib import Path
from dataclasses import replace, asdict
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from proton_dynamics.physics import Parameters, kinetic_energy, Q
from proton_dynamics.numerical import simulate
from proton_dynamics.analysis import measure, sweep, convergence, trajectory_frame
from proton_dynamics import visualization as vis
from proton_dynamics.diagnostics import force_frame, stability_frame, scaling_fit

ROOT=Path(__file__).resolve().parent/'outputs'
FIG=ROOT/'figures';DATA=ROOT/'data';HTML=ROOT/'interactive'
for folder in [FIG,DATA,HTML]: folder.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.size':10,'axes.grid':True,'grid.alpha':0.22,'figure.dpi':120,'savefig.dpi':300,'axes.spines.top':False,'axes.spines.right':False})
base=Parameters();r=simulate(base);df=sweep(base);cv=convergence(base)
trajectory_frame(r).to_csv(DATA/'baseline_trajectory.csv',index=False)
df.to_csv(DATA/'parameter_sweep.csv',index=False)
cv.to_csv(DATA/'convergence.csv',index=False)
pd.DataFrame([measure(r)]).to_csv(DATA/'baseline_summary.csv',index=False)
(DATA/'parameters.json').write_text(json.dumps({'baseline':asdict(base),'fields_T':[0.1,0.5,1,2],'angles_deg':[0,30,45,60,90],'convergence_steps':[12,24,48,96,192,384]},indent=2))

def save(fig,name):
    fig.tight_layout();fig.savefig(FIG/(name+'.png'),bbox_inches='tight');plt.close(fig)

# Equal axis scale and common origin for fair comparison.
fig,ax=plt.subplots(figsize=(7,5))
for b in [0.1,0.5,1,2]:
    a=simulate(replace(base,B=b,theta=90));ax.plot(a.numerical[:,0]*100,a.numerical[:,1]*100,label=f'{b:g} T')
ax.set(xlabel='x (cm)',ylabel='y (cm)',title='Lintasan RK4 pada variasi medan magnet (θ = 90°)');ax.set_aspect('equal');ax.legend();save(fig,'01_medan_magnet')
fig=plt.figure(figsize=(11,7)); angles=[0,30,45,60,90]
for i,theta in enumerate(angles):
    ax=fig.add_subplot(2,3,i+1,projection='3d');a=simulate(replace(base,theta=theta));ax.plot(*(a.numerical[:,:3].T*100));ax.set(xlabel='x (cm)',ylabel='y (cm)',zlabel='z (cm)',title=f'θ = {theta}°');ax.set_xlim(-2.2,2.2);ax.set_ylim(-4.4,0.2);ax.set_zlim(0,40);ax.set_box_aspect((1,1,1.5));ax.set_xticks([-2,0,2]);ax.set_yticks([-4,-2,0]);ax.set_zticks([0,20,40]);ax.tick_params(labelsize=8)
fig.suptitle('Variasi sudut awal — skala visual z dipadatkan untuk keterbacaan',fontsize=13);save(fig,'02_sudut_3d')
fig,ax=plt.subplots(figsize=(7,4.5));a=df[df.theta==90];ax.plot(a.B,a.radius_exact_m*100,label='Analitik');ax.scatter(a.B,a.radius_rk4_m*100,marker='x',s=65,label='RK4');ax.set(xlabel='B (T)',ylabel='Radius (cm)',title='Jari-jari Larmor terhadap medan magnet');ax.legend();save(fig,'03_radius_vs_B')
fig,ax=plt.subplots(figsize=(7,4.5));ax.plot(a.B,a.period_exact_s*1e9,label='Analitik');ax.scatter(a.B,a.period_rk4_s*1e9,marker='x',s=65,label='RK4');ax.set(xlabel='B (T)',ylabel='Periode (ns)',title='Periode siklotron terhadap medan magnet');ax.legend();save(fig,'04_periode_vs_B')
fig,ax=plt.subplots(figsize=(7,4.5));a=df[df.B==0.5];ax.plot(a.theta,a.radius_exact_m*100,label='Radius analitik');ax.plot(a.theta,a.pitch_exact_m*100,label='Pitch analitik');ax.scatter(a.theta,a.radius_rk4_m*100,marker='x',label='Radius RK4');ax.scatter(a.theta,a.pitch_rk4_m*100,marker='+',label='Pitch RK4');ax.set(xlabel='Sudut awal (°)',ylabel='Panjang (cm)',title='Radius dan pitch terhadap sudut (B = 0,5 T)');ax.legend();save(fig,'05_radius_pitch_vs_sudut')
fig,ax=plt.subplots(figsize=(7,4.5));ax.plot(r.t*1e9,100*r.energy_drift);ax.set(xlabel='Waktu (ns)',ylabel='Deviasi energi (%)',title='Kekekalan energi: deviasi relatif RK4');save(fig,'06_deviasi_energi')
fig,ax=plt.subplots(figsize=(7,4.5));ax.plot(r.t*1e9,r.position_error*1e6);ax.set(xlabel='Waktu (ns)',ylabel='Galat posisi (µm)',title='Galat posisi RK4 terhadap solusi analitik');save(fig,'07_galat_posisi')
fig,ax=plt.subplots(figsize=(7,4.5));h=cv.h_s.to_numpy();e=cv.normalized_final_position_error.to_numpy();ax.loglog(h,e,'o-',label='RK4');ax.loglog(h,e[0]*(h/h[0])**4,'--',label='Acuan orde 4');ax.set(xlabel='Langkah waktu h (s)',ylabel='Galat posisi akhir ternormalisasi',title='Uji konvergensi RK4');ax.legend();save(fig,'08_konvergensi')
for name,key,label in [('09_heatmap_radius','radius_rk4_m','Radius (cm)'),('10_heatmap_pitch','pitch_rk4_m','Pitch (cm)')]:
    p=df.pivot(index='theta',columns='B',values=key)*100;fig,ax=plt.subplots(figsize=(7,4.5));im=ax.imshow(p.to_numpy(),aspect='auto',origin='lower',cmap='viridis');ax.set_xticks(range(len(p.columns)),[str(x) for x in p.columns]);ax.set_yticks(range(len(p.index)),[str(int(x)) for x in p.index]);ax.set(xlabel='Medan magnet (T)',ylabel='Sudut awal (°)',title=label+' hasil RK4');fig.colorbar(im,ax=ax,label=label);save(fig,name)
fig,ax=plt.subplots(figsize=(7,4.5));ax.plot(r.exact[:,0]*100,r.exact[:,1]*100,label='Analitik');ax.plot(r.numerical[:,0]*100,r.numerical[:,1]*100,'--',label='RK4');ax.set(xlabel='x (cm)',ylabel='y (cm)',title='Validasi lintasan pada bidang XY');ax.set_aspect('equal');ax.legend();save(fig,'11_validasi_lintasan')
fig,ax=plt.subplots(figsize=(7,4.5));
for i,axis in enumerate('xyz'): ax.plot(r.t*1e9,r.numerical[:,i+3]/1e6,label='v'+axis)
ax.set(xlabel='Waktu (ns)',ylabel='Kecepatan (10⁶ m/s)',title='Komponen kecepatan proton');ax.legend();save(fig,'12_komponen_kecepatan')
vis.trajectory(r).write_html(HTML/'trajectory_3d.html',include_plotlyjs=True)
vis.animation(r).write_html(HTML/'animation.html',include_plotlyjs=True)
ff=force_frame(r); sf=stability_frame(r); fit=scaling_fit(df)
ff.to_csv(DATA/'baseline_force.csv',index=False)
sf.to_csv(DATA/'baseline_stability.csv',index=False)
fit.to_csv(DATA/'scaling_fit.csv',index=False)
fig,ax=plt.subplots(figsize=(7,4.5))
for name in ['Fx_N','Fy_N','F_N']:
    ax.plot(ff.t_ns,ff[name]*1e15,label=name.replace('_N',''))
ax.set(xlabel='Waktu (ns)',ylabel='Gaya (fN)',title='Komponen gaya Lorentz');ax.legend();save(fig,'13_gaya_lorentz')
fig,ax=plt.subplots(figsize=(7,4.5));ax.plot(sf.t_ns,sf.measured_pct,label='RK4');ax.plot(sf.t_ns,sf.predicted_pct,'--',label='Prediksi diskret');ax.set(xlabel='Waktu (ns)',ylabel='Deviasi energi (%)',title='Disipasi numerik RK4');ax.legend();save(fig,'14_stabilitas_RK4')
print(pd.DataFrame([measure(r)]).T.to_string(header=False));print('\nKonvergensi:\n',cv.to_string(index=False));print(f'\nSelesai: {len(df)} skenario, {len(list(FIG.glob("*.png")))} grafik PNG, 2 visualisasi HTML. Folder: {ROOT}')
