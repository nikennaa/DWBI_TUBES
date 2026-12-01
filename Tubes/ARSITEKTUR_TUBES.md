# Arsitektur Tugas Besar DWBI 2026

Dokumen ini merangkum arsitektur yang dipakai kelompok untuk Tugas Besar DWBI 2026, sesuai `Tugas_Besar_DWBI_2026.pdf`. Arsitektur ini dipakai tetap untuk seluruh pengerjaan tubes.

## 1. Alur Besar

```
Sumber data (utama + pendukung)
        │
        ▼
   EDA (Python / Excel)
        │
        ▼
Star schema (Visual Paradigm → DDL)
        │
        ▼
 MySQL di Aiven  ◄──── ETL Pentaho (.ktr)
        │
        ├──► Data mining prediktif (Python) ──► tabel hasil prediksi
        │                                              │
        ▼                                              ▼
   Dashboard (Power BI / Tableau / Data Studio / Metabase)
        │
        ▼
 Laporan PDF + bukti penggunaan AI
```

Setiap tahap menghasilkan input untuk tahap berikutnya. Semua tahap berujung pada satu tujuan: setiap KPI terjawab dengan status **tercapai / tidak tercapai**.

## 2. Tahap, Tool, dan Output

| No | Tahap | Tool | Output | Mendukung goal |
|---|---|---|---|---|
| 1 | Objective + BSC | Dokumen | 1 objective, minimal 5 KPI | Dasar seluruh tahap |
| 2 | Sumber data | Kaggle / BPS (utama) + data pendukung | CSV / tabel mentah | Input ETL |
| 3 | EDA | Python notebook atau Excel | Temuan kualitas data dan pola awal | Masukan desain ETL dan star schema |
| 4 | Star schema | Visual Paradigm → DDL | Tabel fakta, tabel dimensi, measures | Struktur data warehouse |
| 5 | Implementasi DW | MySQL di Aiven | Database online yang bisa diakses internet | Wajib RDBMS, bukan localhost |
| 6 | ETL | Pentaho PDI (.ktr) | Data bersih di tabel DW | Wajib memakai Pentaho |
| 7 | Data mining prediktif | Python (scikit-learn) | Model klasifikasi atau regresi untuk satu atau lebih KPI | Prediksi mendukung pengukuran KPI |
| 8 | Dashboard | Power BI / Tableau / Data Studio / Metabase | KPI dengan status tercapai / tidak, plus hasil prediksi | Menjawab KPI, bobot 10% |
| 9 | Laporan + bukti AI | PDF + link atau ekspor HTML percakapan AI | Dokumen final | Wajib dilampirkan |

## 3. Komponen Penilaian

| No | Komponen | Bobot |
|---|---|---|
| 1 | Objective, BSC, KPI | 5% |
| 2 | Star schema di RDBMS | 5% |
| 3 | ETL (Pentaho) | 5% |
| 4 | Data mining prediktif | 5% |
| 5 | Dashboard KPI + rekomendasi | 10% |

## 4. Aturan Penting

- **Bukti penggunaan AI wajib** dilampirkan di laporan. Sebutkan tahap yang dibantu AI (EDA, DDL, ETL, pemodelan, dashboard). Simpan link percakapan atau ekspor HTML per tahap sejak awal.
- **Dashboard harus online** dan tautannya dicantumkan di laporan.
- **Struktur laporan** mengikuti urutan: sampul, objective/BSC/KPI, analisis sumber data (dengan EDA), star schema, implementasi ETL, implementasi data mining, perancangan dashboard, pembagian tugas tim, lampiran bukti AI.
- **Format file**: `TugasBesar-KelasXX-KelompokXX.pdf`, dikumpulkan lewat LMS paling lambat akhir minggu ke-14.
- **Demo** dilaksanakan pekan ke-15 dan ke-16 sesuai jadwal dosen.

## 5. Keputusan yang Masih Terbuka

- [ ] **Domain studi kasus** (ditentukan dosen): Retail & E-commerce / Kesehatan / Pendidikan / Logistik / Pariwisata.
- [ ] **Sumber data**: apakah data Olist dari Tugas 2 boleh dipakai ulang (jika domain Retail & E-commerce).
- [ ] **Objective BSC dan 5 KPI** (perspektif Keuangan, Pelanggan, Proses Internal, atau Pembelajaran & Pertumbuhan).
- [ ] **KPI yang diprediksi** dan jenis model (klasifikasi atau regresi).
- [ ] **Penulisan tabel prediksi ke DW**: tanyakan ke dosen apakah boleh menulis tabel hasil prediksi ke Aiven. Di Tugas 2 hal ini dilarang, tapi aturan Tubes belum menyebutkannya.
- [ ] **Pilihan dashboard**: Power BI, Tableau, Data Studio, atau Metabase.

## 6. Catatan dari Tugas 2

- Pemakaian Aiven dan MySQL online sama seperti Tugas 2. Dashboard juga bisa tersambung langsung ke Aiven.
- Bila memakai dump Olist, kelompok sebaiknya mengacu pada `Tugas 2 Kelompok/02_desain_kpi.md` dan `sql/` agar tidak mengulang eksplorasi.
- Pelajaran dari Tugas 2: pisahkan grain fact table, dan jelaskan definisi revenue serta status pesanan di laporan.
