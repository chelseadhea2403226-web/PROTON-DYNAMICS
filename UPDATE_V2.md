# PROTON DYNAMICS V2.0 — panduan pembaruan

Ekstrak isi ZIP patch ini langsung ke folder PROTON_DYNAMICS yang sudah ada (bukan ke subfolder baru). Pilih replace/overwrite untuk app.py dan run_study.py. Folder .venv dan requirements.txt tidak diubah. Tutup Streamlit dahulu (Ctrl+C).

Windows PowerShell:

    .\.venv\Scripts\python.exe -m pytest -q
    .\.venv\Scripts\python.exe -m streamlit run app.py

Target 14 pengujian lulus. Jalankan ` .\.venv\Scripts\python.exe run_study.py ` di terminal terpisah untuk meregenerasi data dan 14 grafik. Menu Ekspor data juga menyediakan ZIP data penelitian.

Tambahan: vektor gaya Lorentz (arah panah dinormalisasi; besaran gaya diukur dalam fN), F dot v, regresi log-log pada sudut 90°, prediksi diskret deviasi energi RK4, batas stabilitas sumbu imajiner, ekspor ZIP dengan konfigurasi dan versi perangkat lunak. Prediksi diskret berlaku untuk RK4 langkah tetap, medan homogen dan E=0. Batas stabilitas bukan jaminan akurasi. Model, parameter utama, dan metode RK4 V1 dipertahankan.

Uji otomatis lokal: 14 lulus. Streamlit tidak tersedia pada lingkungan pengujian pengembang, sehingga dashboard V2 masih perlu diperiksa di komputer pengguna. Pengujian model bukan validasi eksperimen. AI digunakan sebagai pendukung pengembangan kode dan dokumentasi; mahasiswa harus memahami kode dan mencantumkan penggunaan AI dalam Metode.
