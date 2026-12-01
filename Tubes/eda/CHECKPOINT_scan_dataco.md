# Checkpoint: Scan DataCo + LPI (25 Nov 2026)

## Keputusan
- Data utama: DataCo Smart Supply Chain (Mendeley 8gx2fvg2k6 v5, hash SHA-256 cocok). File: `data/dataco/`.
- Data pendukung: LPI World Bank (overall, timeliness, customs, infrastructure). File: `data/lpi/*.json`. Tahun tersedia: 2007, 2010, 2012, 2014, 2016, 2018, 2022.
- Mapping negara Spanyol ke ISO3: `data/mapping_negara_dataco_iso3.csv` (164 negara, semua terpetakan, UTF-8).
- Metodologi: CRISP-DM untuk data mining. Untuk DW/BI usulannya Kimball Lifecycle (4 langkah: proses bisnis, grain, dimensi, fakta). Istilah dari dosen belum dicek; ada kandidat di `Tugas 2 Kelompok/Laporan_Tugas2_Kelompok.md` (grep cocok dengan kimball/inmon/lifecycle/crisp).

## Bentuk data DataCo
- 180.519 baris (grain = item order), 53 kolom, 65.752 order, tidak ada duplikat.
- Order date 1 Jan 2015 sampai 31 Jan 2018. Volume sekitar 5.200/bulan sampai Sep 2017, turun ke sekitar 2.100/bulan mulai Okt 2017. Tahun 2018 hanya berisi Januari. Usulan baseline: Jan–Sep 2016 vs Jan–Sep 2017.
- Encoding sumber Latin-1 (0xFA = ú). Di Pentaho, encoding setiap CSV input harus di-set eksplisit.
- Definisi resmi kolom: `Days for shipping (real)` = hari kirim aktual; `scheduled` = hari kirim dijadwalkan; `Order Country` = negara tujuan; `Customer Country` = lokasi pembelian (hanya EE. UU. dan Puerto Rico); Latitude/Longitude = lokasi toko. Join LPI memakai **Order Country**.
- Shipping date dikurangi order date sama dengan Days real pada 97,4% baris.
- Kolom yang dibuang:
  - duplikat: Benefit per order = Order Profit Per Order; Sales per customer = Order Item Total; id ganda.
  - konstan atau kosong: Email, Password, Product Description, Product Status.
  - Order Zipcode: 86% null.
- Tidak ada kolom biaya pengiriman, jadi KPI biaya per pengiriman tidak tersedia langsung.
- Profit per order minimum -4.274,98 (outlier negatif).

## Pola keterlambatan
- Late rate keseluruhan sekitar 54,8%, flat per tahun (2015: 54,9%, 2016: 55,1%, 2017: 54,5%).
- Hari terjadwal tetap per moda: Same Day 0, First 1, Second 2, Standard 4.
- First Class selalu 2 hari, jadi selalu molor 1 hari (95,3% late).
- Late rate per moda: Second Class 76,6%, Same Day 45,7%, Standard 38,1%.
- Days real untuk Standard/Second terdistribusi merata 2–6 hari, kemungkinan acak (sintetis).
- Late rate flat per Market, Segment, dan Department (54–56%).
- "Shipping canceled" (7.754 baris) tidak dihitung di penyebut on-time maupun data latih. 4.423 baris dengan risk=0 tapi hari aktual > jadwal semuanya berstatus canceled.

## LPI vs late rate: hipotesis gagal
- Korelasi late rate per negara (76 negara, ≥200 baris) dengan LPI: |r| < 0,06 untuk semua komponen.
- Late rate per kuartil LPI tetap datar di dalam setiap moda kirim.
- Framing: keterlambatan adalah masalah **proses internal** (desain SLA per moda), bukan masalah negara tujuan. LPI tetap dipakai sebagai pengayaan `Dim_Negara` dan pemecah KPI. Rubrik hanya mewajibkan data pendukung terintegrasi ke DW.
- 15 negara (0,29% baris) tidak punya LPI 2016: pakai 2018 atau tandai Unknown.

## Ekspektasi data mining
- Dengan fitur pra-kirim, akurasi maksimum sekitar 0,697 (aturan "tebak per Shipping Mode"). Menambah Market, Segment, Department, atau Type tidak menaikkan akurasi.
- Model yang akurasinya jauh di atas sekitar 0,72 hampir pasti bocor (leakage), misalnya karena memakai Days real atau Delivery Status.
- Insight untuk eksekutif: revisi janji hari per moda (First Class dijanjikan 1 hari, nyatanya selalu 2 hari).
- Uji Random Forest belum jalan karena scikit-learn belum terpasang (butuh izin pip install).

## Skrip dan output
- `eda/scan_dataco.py` menghasilkan `eda/scan_dataco_output.txt`
- `eda/scan_lpi_model.py` menghasilkan `eda/scan_lpi_model_output.txt`
- Jalankan dari folder Tubes: `python -P -E eda/<skrip>.py`

## Lanjut nanti
1. Pastikan istilah metodologi DW/BI dari materi dosen.
2. Izin install scikit-learn, lalu jalankan uji model.
3. Susun objective (perspektif Proses Internal) dan minimal 5 KPI beserta baseline dan target.
4. Rancang star schema (Kimball 4 langkah).
