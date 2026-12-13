# Metode dan hasil awal simulasi

## Model
Proton bermassa 1,67262192369e-27 kg dan bermuatan 1,602176634e-19 C dalam medan eksternal B = (0,0,B), E = 0. Persamaan gerak: dx/dt=vx, dy/dt=vy, dz/dt=vz, dvx/dt=(qB/m)vy, dvy/dt=-(qB/m)vx, dvz/dt=0. Posisi awal nol, kecepatan awal (v0 sin θ,0,v0 cos θ). RK4 klasik eksplisit mengintegrasikan enam komponen. Solusi eksak untuk omega=qB/m: x=v0 sin θ sin(omega t)/omega, y=v0 sin θ [cos(omega t)-1]/omega, z=v0 cos θ t; kondisi B=0 dihitung secara stabil sebagai limit gerak lurus. Gaya Lorentz tidak melakukan usaha karena v·(v×B)=0.

## Desain
Studi faktorial B=0,1; 0,5; 1; 2 T dan θ=0°, 30°, 45°, 60°, 90° dengan v0=1e6 m/s, 3 periode, 192 langkah per periode. Jumlah langkah 576 untuk setiap kasus. Uji konvergensi baseline B=0,5 T, θ=45° memakai 12,24,48,96,192,384 langkah per periode pada durasi fisik tetap. Kasus B=0 dan θ=0 diuji terpisah. Radius numerik diperoleh dari fitting lingkaran posisi XY; periode dari regresi fase kecepatan yang di-unwrap terhadap waktu; pitch dari kecepatan aksial rata-rata kali periode numerik. Posisi numerik dibandingkan dengan posisi eksak pada waktu yang sama; RMSE menggunakan norma Euclidean galat posisi. Galat relatif hanya dihitung ketika acuan tidak nol. Deviasi energi = (K(t)-K(0))/K(0)×100%. Galat konvergensi adalah norma galat posisi akhir dibagi v0*T. Orde dihitung dari log rasio galat dibagi log rasio langkah waktu.

## Hasil komputasi awal
Baseline: radius RK4 1,4763943957 cm, periode RK4 131,18895099 ns, pitch RK4 9,2764596862 cm, energi awal 5,21984246 keV. Galat posisi maksimum 2,6596973 nm; RMSE posisi 1,5362433 nm; deviasi energi maksimum 4,9121733e-7 persen. Orde terakhir pada uji konvergensi 3,999988 (mendekati empat). Untuk sudut 90°, radius pada B=0,1; 0,5; 1; 2 T berturut-turut sekitar 10,4397; 2,0879; 1,0440; 0,5220 cm. Ini konsisten dengan r∝1/B dan T∝1/B. Sudut awal menentukan pembagian kecepatan paralel dan tegak lurus, sehingga radius meningkat dan pitch formal menurun dengan bertambahnya sudut. Tidak ada putaran aktual pada θ=0. Deviasi energi kecil berasal dari metode numerik, bukan kerja gaya magnet. Angka di atas dihitung program, bukan pengukuran.

## Batasan
Tidak menyimulasikan interaksi material, medan nonhomogen, medan listrik, reaksi radiasi, relativitas, atau efek kolektif. Variasi B pada jumlah periode tetap mempunyai durasi fisik berbeda. Validasi terhadap solusi eksak model bukan validasi eksperimen. Data mentah dan grafik ada di outputs. Streamlit belum diuji end-to-end dalam lingkungan pengembangan.

## Rujukan untuk dipelajari dan diverifikasi
- Griffiths, D. J., Introduction to Electrodynamics (gaya Lorentz dan medan magnet).
- Purcell, E. M. & Morin, D. J., Electricity and Magnetism (gerak muatan dalam medan magnet).
- Burden, R. L. & Faires, J. D., Numerical Analysis (metode Runge-Kutta dan konvergensi).
Daftar ini merupakan usulan referensi, bukan klaim bahwa edisi/halaman telah diperiksa. Lengkapi edisi dan sitasi setelah membaca sumber.

## Penggunaan AI
ChatGPT digunakan untuk membantu merancang arsitektur, mengembangkan dan menguji kode, serta menyiapkan dokumentasi awal. Mahasiswa harus menjalankan ulang, memahami algoritma, memeriksa hasil dan menyusun interpretasi sendiri. Cantumkan penggunaan AI sesuai panduan dosen.
