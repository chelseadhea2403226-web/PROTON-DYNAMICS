"""Streamlit interface. Run with: python -m streamlit run app.py"""
from dataclasses import replace, asdict
import json
import io
import zipfile
import platform
from importlib.metadata import version
import numpy as np
import pandas as pd
import streamlit as st
from proton_dynamics.physics import Parameters, derived
from proton_dynamics.numerical import simulate
from proton_dynamics.analysis import measure, trajectory_frame, sweep, convergence
from proton_dynamics import visualization as vis
from proton_dynamics import advanced_visualization as adv
from proton_dynamics.diagnostics import force_frame, stability_frame, scaling_fit

st.set_page_config(page_title='PROTON DYNAMICS | Elektrodinamika',page_icon='⚛',layout='wide')
st.title('⚛ PROTON DYNAMICS')
st.caption('V2.0 • Laboratorium komputasi elektrodinamika • gaya Lorentz • RK4 • validasi analitik')

@st.cache_data(show_spinner=False)
def run(p): return simulate(p)
@st.cache_data(show_spinner=False)
def run_sweep(p): return sweep(p)
@st.cache_data(show_spinner=False)
def run_convergence(p): return convergence(p)

with st.sidebar:
    st.header('Parameter simulasi')
    b=st.slider('Medan magnet B (T)',0.0,2.0,0.5,0.1)
    theta=st.slider('Sudut awal (°)',0,90,45,5)
    speed=st.slider('Kecepatan awal (10⁶ m/s)',0.1,3.0,1.0,0.1)*1e6
    cycles=st.slider('Jumlah periode / faktor jumlah langkah',1,10,3)
    steps=st.select_slider('Langkah per periode',options=[12,24,48,96,192,384,768],value=192)
    zero=st.number_input('Durasi jika B = 0 (ns)',min_value=1.,max_value=10000.,value=1000.) if b==0 else 1000.
    st.caption('B searah +z; E=0; proton tunggal, tanpa tumbukan dan radiasi.')
    p=Parameters(B=b,theta=float(theta),speed=speed,cycles=float(cycles),steps_per_cycle=steps,zero_field_duration=zero*1e-9)
    page=st.radio('Navigasi',['Ringkasan','Lintasan 2D & 3D','Animasi','Variasi parameter','Kekekalan energi','Validasi numerik','Konvergensi','Vektor & gaya Lorentz','Stabilitas RK4','Ekspor data'])

with st.spinner('Mengintegrasikan enam persamaan gerak...'):
    r=run(p)
d=derived(p); m=measure(r)
def fmt(v,factor=1,unit=''):
    return f'{v*factor:.5g} {unit}' if np.isfinite(v) else 'N/A'
cols=st.columns(5)
for c,l,v in zip(cols,['Gerak','Radius analitik','Periode analitik','Pitch analitik','Energi awal'],[d['motion'],fmt(d['radius'],100,'cm'),fmt(d['period'],1e9,'ns'),fmt(d['pitch'],100,'cm'),fmt(d['energy_keV'],1,'keV')]): c.metric(l,v)
st.caption(f'Jumlah langkah: {p.nsteps:,} | Δt = {p.duration/p.nsteps*1e9:.4g} ns | durasi = {p.duration*1e9:.4g} ns')
if p.B==0 or p.theta==0: st.info('Tidak terdapat putaran aktual; periode/pitch terukur tidak tersedia. Pada B=0 semua besaran siklotron tidak didefinisikan.')
if steps<=24 and p.B>0: st.warning('Resolusi waktu kasar: galat RK4 dapat signifikan. Periksa menu Konvergensi.')

if page=='Ringkasan':
    st.subheader('Model fisika')
    st.latex(r'm_p\dot{\mathbf v}=q_p\mathbf v\times\mathbf B,\quad \dot{\mathbf r}=\mathbf v')
    st.markdown('Aplikasi mengintegrasikan enam komponen keadaan menggunakan RK4 eksplisit, lalu membandingkan setiap titik waktu dengan solusi analitik. Medan magnet tidak melakukan usaha; deviasi energi mengukur galat numerik.')
    st.plotly_chart(vis.trajectory(r),use_container_width=True)
    st.markdown('**Alur:** parameter → RK4 → solusi eksak → validasi → analisis → ekspor. Seluruh nilai merupakan hasil model, bukan pengukuran eksperimen.')
elif page=='Lintasan 2D & 3D':
    compare=st.checkbox('Tampilkan solusi analitik',True)
    a,c=st.columns(2);a.plotly_chart(vis.trajectory(r,2,compare),use_container_width=True);c.plotly_chart(vis.trajectory(r,3,compare),use_container_width=True)
    st.plotly_chart(vis.components(r),use_container_width=True)
elif page=='Animasi':
    st.plotly_chart(vis.animation(r),use_container_width=True)
    st.caption('Animasi diperlambat untuk visualisasi, bukan waktu nyata.')
elif page=='Variasi parameter':
    st.subheader('Studi faktorial: 4 medan × 5 sudut')
    st.caption('Kecepatan dan resolusi per periode mengikuti sidebar; setiap kasus menggunakan jumlah periode yang sama, sehingga durasi fisiknya berbeda.')
    df=run_sweep(p)
    a,c=st.columns(2);a.plotly_chart(vis.heatmap(df,'radius_rk4_m','Radius RK4 (cm)',100),use_container_width=True);c.plotly_chart(vis.heatmap(df,'pitch_rk4_m','Pitch RK4 (cm)',100),use_container_width=True)
    st.dataframe(df[['B','theta','motion','radius_rk4_m','radius_exact_m','period_rk4_s','pitch_rk4_m','max_energy_drift_pct']],use_container_width=True)
    st.subheader('Regresi hukum pangkat (sudut 90°)')
    st.dataframe(scaling_fit(df),use_container_width=True)
    st.caption('Eksponen log-log radius dan periode terhadap B diprediksi −1. R² dihitung dalam ruang logaritmik.')
    st.download_button('Unduh data variasi CSV',df.to_csv(index=False),'parameter_sweep.csv','text/csv')
elif page=='Kekekalan energi':
    st.metric('Deviasi maksimum (%)',f"{m['max_energy_drift_pct']:.6e}")
    st.plotly_chart(vis.energy(r),use_container_width=True)
elif page=='Validasi numerik':
    rows=[['Radius (m)',m['radius_rk4_m'],m['radius_exact_m'],m['radius_error_pct']],['Periode (s)',m['period_rk4_s'],m['period_exact_s'],m['period_error_pct']],['Pitch (m)',m['pitch_rk4_m'],m['pitch_exact_m'],m['pitch_error_pct']]]
    st.dataframe(pd.DataFrame(rows,columns=['Besaran','RK4','Analitik','Galat (%)']),use_container_width=True)
    st.caption('N/A: besaran tidak terukur atau pembagi galat relatif nol. Radius diperoleh dari fitting lingkaran, periode dari kemiringan fase kecepatan, pitch dari perpindahan aksial per periode.')
    a,c=st.columns(2);a.metric('RMSE posisi (m)',f"{m['position_rmse_m']:.5e}");c.metric('Galat posisi maksimum (m)',f"{m['max_position_error_m']:.5e}")
    st.plotly_chart(vis.errors(r),use_container_width=True)
elif page=='Konvergensi':
    if p.B==0 or p.theta==0: st.info('Pilih B > 0 dan sudut > 0 untuk menguji konvergensi nontrivial.')
    else:
        df=run_convergence(p);st.plotly_chart(vis.convergence_plot(df),use_container_width=True);st.dataframe(df,use_container_width=True)
        st.caption('Durasi fisik tetap; galat posisi akhir dinormalisasi oleh v₀T. Orde dihitung dari rasio galat berturut-turut.')
        st.download_button('Unduh data konvergensi',df.to_csv(index=False),'convergence.csv','text/csv')
elif page=='Vektor & gaya Lorentz':
    st.subheader('Geometri gaya Lorentz')
    i=st.slider('Indeks waktu',0,len(r.t)-1,0)
    f=force_frame(r)
    a,c,e=st.columns(3)
    a.metric('Waktu (ns)',f'{r.t[i]*1e9:.3f}')
    c.metric('|F| (fN)',f'{f.F_N.iloc[i]*1e15:.5g}')
    e.metric('F · v (W)',f'{f.power_W.iloc[i]:.3e}')
    st.plotly_chart(adv.vector_scene(r,i),use_container_width=True)
    st.caption('Panah menunjukkan arah saja dengan panjang visual yang sama. Panah nol tidak digambar. Daya magnetik eksak nol.')
    st.plotly_chart(adv.force_plot(r),use_container_width=True)
    st.download_button('Unduh data gaya (CSV)',f.to_csv(index=False),'force.csv','text/csv')
elif page=='Stabilitas RK4':
    st.subheader('Stabilitas dan disipasi numerik RK4')
    st.latex(r'|R(ia)|^2=1-a^6/72+a^8/576,\quad a=\omega_c h')
    st.markdown('Pada sumbu imajiner, batas stabilitas RK4 adalah ωh ≤ √8. Stabilitas tidak menjamin akurasi maupun konservasi energi eksak. Model diskret memprediksi peredaman kecil komponen kecepatan melintang.')
    st.plotly_chart(adv.stability_plot(r),use_container_width=True)
    st.download_button('Unduh data stabilitas',stability_frame(r).to_csv(index=False),'stability.csv','text/csv')
else:
    st.subheader('Ekspor simulasi aktif')
    buffer=io.BytesIO()
    with zipfile.ZipFile(buffer,'w',compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr('parameters.json',json.dumps(asdict(p),indent=2))
        z.writestr('environment.json',json.dumps({'python':platform.python_version(),**{x:version(x) for x in ['numpy','pandas','plotly','streamlit']}},indent=2))
        z.writestr('trajectory.csv',trajectory_frame(r).to_csv(index=False))
        z.writestr('summary.csv',pd.DataFrame([m]).to_csv(index=False))
        z.writestr('force.csv',force_frame(r).to_csv(index=False))
        z.writestr('stability.csv',stability_frame(r).to_csv(index=False))
        z.writestr('parameter_sweep.csv',run_sweep(p).to_csv(index=False))
        if p.B>0 and p.theta>0: z.writestr('convergence.csv',run_convergence(p).to_csv(index=False))
    st.download_button('Unduh paket data penelitian (ZIP)',buffer.getvalue(),'proton_research_data.zip','application/zip')
    st.download_button('Lintasan lengkap (CSV)',trajectory_frame(r).to_csv(index=False),'trajectory.csv','text/csv')
    st.download_button('Ringkasan numerik (CSV)',pd.DataFrame([m]).to_csv(index=False),'summary.csv','text/csv')
    st.download_button('Konfigurasi (JSON)',json.dumps(asdict(p),indent=2),'parameters.json','application/json')
    st.download_button('Grafik 3D interaktif (HTML)',vis.trajectory(r).to_html(include_plotlyjs=True),'trajectory.html','text/html')
    st.download_button('Animasi (HTML)',vis.animation(r).to_html(include_plotlyjs=True),'animation.html','text/html')
    st.info('Untuk grafik PNG ilmiah dan seluruh data penelitian, jalankan python run_study.py dari terminal VS Code.')
