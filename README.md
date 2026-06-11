# Dashboard Sebaran Isu Parameter Kualitas Air berdasarkan Wilayah

Dashboard ini merupakan versi advanced untuk menyajikan analisis deskriptif sebaran isu parameter kualitas air berdasarkan wilayah, parameter, dan tahun.

## Fokus Dashboard
- Menampilkan jumlah catatan lokasi kualitas air.
- Menunjukkan parameter dominan dan wilayah dengan catatan terbanyak.
- Menyajikan tren tahunan dan komposisi parameter.
- Menyediakan deep dive per parameter.
- Menyediakan rekomendasi edukatif per parameter dan **rekomendasi berbasis wilayah** sesuai filter yang dipilih.

## Fitur Utama
1. **Ringkasan** — KPI utama, komposisi parameter, top state, tren total, top district.
2. **Tren Tahunan** — tren parameter per tahun dan komposisi persentase.
3. **Analisis Wilayah** — heatmap state × parameter, komposisi state utama, top village, top habitation.
4. **Deep Dive Parameter** — analisis lebih fokus untuk parameter yang dipilih.
5. **Detail & Rekomendasi** — insight wilayah terfilter, matriks prioritas wilayah, rekomendasi berbasis wilayah, rekomendasi per parameter, dan tabel detail lokasi.

## Rekomendasi Berbasis Wilayah
Rekomendasi mengikuti filter dashboard:
- Jika tidak ada filter wilayah, rekomendasi dibandingkan pada tingkat **State**.
- Jika memilih satu State, rekomendasi otomatis turun ke tingkat **District**.
- Jika memilih satu District, rekomendasi otomatis turun ke tingkat **Village**.
- Pengguna juga dapat memilih tingkat wilayah secara manual: State, District, Block, Village, atau Habitation.

Kategori rekomendasi bersifat edukatif, terdiri dari:
- Prioritas edukasi & pemeriksaan lanjutan.
- Pemantauan berkala.
- Pemantauan dasar.

## Catatan Penting
- Dashboard ini bukan dashboard Indeks Kualitas Air.
- Dataset tidak memiliki nilai kadar pencemar, baku mutu, atau koordinat geografis.
- Jumlah catatan lokasi yang tinggi tidak otomatis berarti wilayah paling tercemar.
- Rekomendasi bersifat edukatif dan perlu validasi lanjutan jika digunakan untuk pengambilan keputusan teknis.

## Cara Menjalankan
```bash
pip install -r requirements.txt
streamlit run app.py
```
