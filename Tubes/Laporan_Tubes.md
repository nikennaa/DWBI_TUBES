# TUGAS BESAR DWBI 2026

## Data Warehouse, Data Mining, dan Dashboard KPI Keuangan Hotel

Mata Kuliah BBK3BAB3 Data Warehouse dan Business Intelligence

Kelas: [KelasXX]  
Kelompok: [KelompokXX]  
Anggota: [Nama 1 / NIM], [Nama 2 / NIM], [Nama 3 / NIM], [Nama 4 / NIM]  
Tautan dashboard online: [diisi setelah dashboard dipublikasikan]

---

## 1. Perumusan Objective, Balanced Scorecard, dan KPI

Studi kasus yang dipilih adalah Pariwisata dan Perhotelan, dengan data reservasi dua hotel di Portugal (City Hotel dan Resort Hotel). Perspektif Balanced Scorecard yang dipakai adalah Keuangan. Objective yang ditetapkan adalah meningkatkan pendapatan kamar secara berkelanjutan sekaligus menekan kerugian akibat pembatalan reservasi pada periode Januari sampai Agustus 2017, dibandingkan dengan periode yang sama pada 2016 sebagai baseline.

Periode dipilih Januari sampai Agustus karena data 2017 berakhir pada Agustus, sehingga perbandingan antartahun tetap sebanding. Pendapatan kamar (*room revenue*) dihitung sebagai ADR dikalikan jumlah malam menginap, dan hanya reservasi yang tidak dibatalkan yang dihitung sebagai pendapatan terealisasi. Berikut adalah enam KPI yang diturunkan dari objective tersebut beserta target dan hasil pengukurannya.

| Kode | KPI | Rumus | Target | Aktual 2017 | Pencapaian | Status |
|---|---|---|---|---|---|---|
| F1 | Room revenue reservasi terkonfirmasi | SUM(adr x malam), is_canceled = 0 | naik 15% dari baseline € 7.172.670,84 menjadi € 8.248.571,47 | € 8.822.381,23 | 107,0% | Tercapai |
| F2 | Average Daily Rate (ADR) | room revenue dibagi room-nights | minimal € 110,00 (baseline € 101,95) | € 115,66 | 105,1% | Tercapai |
| F3 | Room-nights terjual | SUM(malam), is_canceled = 0 | naik 10% dari baseline 70.353 menjadi 77.388 | 76.280 | 98,6% | Tidak tercapai |
| F4 | Tingkat pembatalan | pembatalan dibagi seluruh reservasi | maksimal 25,00% (baseline 25,72%) | 32,04% | 78,0% | Tidak tercapai |
| F5 | Revenue hilang akibat pembatalan | revenue reservasi batal dibagi seluruh revenue | maksimal 30,00% (baseline 31,60%) | 38,23% | 78,5% | Tidak tercapai |
| F6 | Porsi revenue kanal Direct dan Corporate | revenue kedua segmen dibagi revenue terkonfirmasi | minimal 20,00% (baseline 18,20%) | 19,43% | 97,1% | Tidak tercapai |

Aturan status mengikuti materi KPI: pencapaian untuk KPI yang semakin besar semakin baik adalah aktual dibagi target, sedangkan untuk KPI yang semakin kecil semakin baik (F4 dan F5) adalah target dibagi aktual. KPI dinyatakan tercapai bila pencapaian mencapai 100% atau lebih. Target ditetapkan dari baseline 2016 ditambah asumsi perbaikan yang eksplisit, bukan dari angka aktual 2017, sehingga status bukan hasil hitung mundur.

## 2. Analisis Sumber Data

### 2.1 Sumber data

Data utama adalah *Hotel Booking Demand* (Antonio, Almeida, dan Nunes, 2019) yang tersedia di Kaggle dan dipakai pula dalam proyek TidyTuesday. Berkas `hotels.csv` berisi 119.390 reservasi dan 32 kolom, dengan tanggal kedatangan dari Juli 2015 sampai Agustus 2017. Data pendukung adalah tabel kode negara ISO 3166 (`country-codes.csv`, 249 negara) dari repositori `datasets/country-codes`, yang menambahkan nama negara, wilayah (*region*), dan subwilayah. Kolom `country` pada data utama berisi kode tiga huruf, sehingga kedua data digabungkan melalui kunci kode ISO3.

### 2.2 Exploratory data analysis

Pemeriksaan awal pada data utama menghasilkan temuan berikut.

| Temuan | Jumlah | Penanganan |
|---|---|---|
| Baris duplikat penuh | 31.994 | dibuang (hash seluruh kolom) |
| `country` kosong | 488 | diisi kode `UNK` |
| Kode negara tidak baku (`CN`, `TMP`) | beberapa baris | dipetakan ke `CHN` dan `TLS` |
| `children` kosong | 4 | diisi 0 |
| `adr` negatif atau di atas 1.000 | 2 baris ekstrem (min -6,38; maks 5.400) | dibuang |
| Reservasi tanpa tamu (adults, children, babies = 0) | 403 sebelum dedup | dibuang |
| Reservasi 0 malam | beberapa baris | dibuang |
| `agent` dan `company` kosong | 16.340 dan 112.593 | kolom tidak dimuat ke DW |

Setelah pembersihan tersisa 86.636 reservasi. Selisih satu baris dibanding perhitungan pembanding di Python (86.637) belum ditelusuri sebabnya, tetapi tidak memengaruhi KPI karena seluruh nilai KPI di DW sama dengan nilai pembanding sampai dua desimal.

Pola awal yang terlihat adalah sebagai berikut. Tingkat pembatalan City Hotel (30,2%) lebih tinggi dibanding Resort Hotel (23,7%). Segmen *Online TA* memiliki 51.284 reservasi dengan pembatalan 35,5%, sedangkan *Groups* 27,2% dan *Aviation* 19,8%. Reservasi dengan deposit *Non Refund* justru dibatalkan 94,7% (1.037 reservasi), jauh di atas *No Deposit* 26,9% (85.492 reservasi). Pola ini sudah dikenal pada dataset ini dan diduga terkait pemesanan kelompok atau agen yang tidak menginap, sehingga variabel ini dipakai sebagai fitur model dan bukan dianggap sebagai pencegah pembatalan.

## 3. Star Schema

Star schema dirancang dengan satu tabel fakta berbutir (*grain*) satu baris per reservasi setelah deduplikasi. Berikut adalah elemen-elemen yang dirancang, dan DDL lengkapnya tersedia pada `sql/01_ddl_star_schema.sql`.

| Tabel | Jenis | Isi |
|---|---|---|
| `fact_booking` | fakta | measures: `lead_time`, `total_nights`, `adr`, `room_revenue`, `adults`, `children`, `babies`, `is_canceled`, `is_repeated_guest`, `previous_cancellations`, `booking_changes`, `days_in_waiting_list`, `parking_spaces`, `special_requests` |
| `dim_date` | dimensi | kunci `yyyymmdd`, tahun, kuartal, bulan, minggu, hari, penanda akhir pekan, musim; dipakai dua kali (kedatangan dan tanggal status) |
| `dim_hotel` | dimensi | jenis hotel (2 baris) |
| `dim_country` | dimensi | ISO3, nama negara, region, subregion (data pendukung, 250 baris termasuk `UNK`) |
| `dim_channel` | dimensi | segmen pasar, kanal distribusi, penanda direct (26 baris) |
| `dim_room` | dimensi | tipe kamar yang dipesan (9 baris) |
| `dim_booking_terms` | dimensi | jenis makanan, deposit, tipe pelanggan (36 baris) |
| `fact_cancel_prediction` | fakta hasil model | probabilitas batal, label prediksi, penanda data uji |
| `dim_kpi_target` | referensi | baseline dan target setiap KPI |

Skema diimplementasikan pada MySQL (diuji pada MariaDB 11.4 lokal dan siap dipindahkan ke Aiven). Seluruh kunci asing dipasang secara eksplisit, dan `room_revenue` disimpan sebagai measure turunan agar kueri KPI tidak mengulang perkalian. Status KPI dihitung di DW melalui view `v_kpi_status` (`sql/03_kpi_views.sql`), sehingga dashboard hanya menampilkan hasil.

[Sisipkan: diagram star schema dari Visual Paradigm / DBML dan tangkapan layar daftar tabel di Aiven]

## 4. Implementasi ETL

ETL dibangun di Pentaho Data Integration 10.2 sebagai satu *job* (`etl/job_etl_hotel_dw.kjb`) dengan lima entri berurutan. Berikut adalah urutan kerjanya.

| Urutan | Entri | Fungsi |
|---|---|---|
| 1 | Hapus tabel lama | menjalankan `00_drop_all.sql` agar job dapat diulang |
| 2 | Buat skema DW | menjalankan DDL star schema |
| 3 | `tr_dim_country` | membaca `country_codes.csv`, menyusun nama negara, region, subregion, lalu memuat `dim_country` (249 baris) |
| 4 | Isi dim_date dan target KPI | membangkitkan 1.461 tanggal (2014 sampai 2017), baris negara `UNK`, dan enam target KPI |
| 5 | `tr_fact_booking` | membaca `hotels.csv`, membuang duplikat, membersihkan dan menurunkan atribut, mengisi dimensi, lalu memuat fakta |

Transformasi `tr_fact_booking` memakai langkah *CSV file input*, *Unique rows (HashSet)* untuk membuang 31.995 duplikat, *Modified JavaScript Value* untuk membersihkan nilai, menghitung total malam, `room_revenue`, kunci tanggal, dan penanda direct, *Filter rows* untuk menyaring baris tidak valid, *Add sequence* untuk `booking_id`, empat langkah *Combination lookup/update* yang mengisi dimensi hotel, kanal, kamar, dan ketentuan pemesanan beserta kunci pengganti, satu *Database lookup* untuk `dim_country`, dan *Table output* ke `fact_booking`. Job dijalankan melalui `Kitchen` (skrip `etl/run_etl.ps1`) dan menghasilkan 86.636 baris pada `fact_booking` dengan total `room_revenue` € 34.446.141.

Dua kendala ditemukan dan diperbaiki selama pengujian. Pertama, tanggal status reservasi dimulai sejak Oktober 2014, lebih awal dari tanggal kedatangan pertama, sehingga `dim_date` harus dimulai dari 2014. Kedua, fungsi `parseInt` pada JavaScript Pentaho membaca "08" dan "09" sebagai oktal bila tanpa radix, sehingga kunci tanggal bulan Agustus dan September salah dan melanggar kunci asing; perbaikannya adalah memakai radix 10. Kredensial database dikirim lewat berkas `.env` sehingga job yang sama berjalan terhadap Aiven tanpa mengubah berkas `.ktr`.

[Sisipkan: tangkapan layar kanvas Spoon untuk `tr_fact_booking` dan `tr_dim_country`, serta hasil `SELECT COUNT(*)` tiap tabel di Aiven]

## 5. Implementasi Data Mining

Metode yang dipakai adalah klasifikasi biner untuk memprediksi pembatalan reservasi (`is_canceled`), yang mendukung pengukuran KPI F4 dan F5. Fitur diambil langsung dari DW melalui gabungan fakta dan dimensi, dan hanya memuat informasi yang sudah diketahui pada saat reservasi dibuat: hotel, negara, segmen pasar, kanal, deposit, tipe pelanggan, tipe kamar, jenis makanan, *lead time*, bulan dan minggu kedatangan, jumlah malam dan tamu, ADR, riwayat tamu, perubahan pemesanan, daftar tunggu, permintaan parkir, dan permintaan khusus. Kolom `reservation_status`, tanggal status, dan `assigned_room_type` sengaja dikeluarkan karena baru diketahui setelah kejadian dan akan menimbulkan kebocoran data (*data leakage*).

Data dibagi 80% latih dan 20% uji secara berstrata (17.328 reservasi uji). Dua model dibandingkan, yaitu regresi logistik dan *HistGradientBoosting*.

| Model | Akurasi | Presisi | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Regresi logistik | 78,6% | 67,0% | 44,9% | 0,538 | 0,829 |
| HistGradientBoosting (dipilih) | 83,3% | 73,7% | 61,6% | 0,671 | 0,894 |

Matriks konfusi model terpilih pada data uji adalah 11.474 benar tidak batal, 1.057 salah diprediksi batal, 1.841 batal yang terlewat, dan 2.956 benar batal. Kalibrasi skor cukup baik: reservasi dengan skor di bawah 20% dibatalkan 5,2%, sedangkan skor 80% ke atas dibatalkan 90,2%. Faktor terpenting menurut *permutation importance* adalah segmen pasar, negara, *lead time*, permintaan parkir, dan jumlah permintaan khusus. Probabilitas seluruh reservasi ditulis ke tabel `fact_cancel_prediction` dengan penanda `is_test_set` agar dashboard hanya menilai kualitas model pada data uji. Penulisan tabel prediksi ke DW ini perlu dikonfirmasi kepada dosen karena aturan Tugas Besar belum menyebutkannya.

## 6. Perancangan Dashboard KPI

Dashboard menampilkan enam kartu KPI beserta status tercapai atau tidak tercapai, tren revenue dan pembatalan bulanan 2016 dibanding 2017, pembatalan per segmen pasar dan jenis deposit, kalibrasi prediksi model, ringkasan kinerja model, dan rekomendasi. Seluruh angka berasal dari kueri ke DW; kueri untuk setiap kartu tersedia pada `sql/04_dashboard_queries.sql` sehingga dapat dipindahkan ke Metabase, Power BI, atau Tableau. Versi pratinjau (`dashboard/index.html`) dibangun dari DW dan dipakai untuk memeriksa angka sebelum dashboard dipublikasikan pada alat yang dipersyaratkan.

Tautan dashboard online: [diisi setelah publikasi]

Hasil pengukuran menunjukkan dua dari enam KPI tercapai. Revenue (F1) dan ADR (F2) melampaui target, sedangkan room-nights (F3), pembatalan (F4), revenue hilang (F5), dan porsi kanal langsung (F6) belum tercapai.

Rekomendasi bagi tim eksekutif adalah sebagai berikut.

1. Pembatalan 32,04% (F4) dan revenue hilang 38,23% (F5) adalah masalah utama. Terapkan deposit atau jaminan kartu pada segmen berisiko tinggi, dan gunakan skor model untuk konfirmasi ulang serta overbooking terukur pada reservasi baru.
2. Pertumbuhan revenue datang dari kenaikan tarif (ADR € 115,66), bukan volume (room-nights 98,6% dari target). Uji promosi pada jendela pemesanan pendek untuk menaikkan jumlah malam terjual.
3. Porsi Direct dan Corporate 19,43% hanya kurang 0,57 poin dari target 20%. Insentif pemesanan langsung dapat menutup selisih tersebut dan mengurangi ketergantungan pada *Online TA* yang pembatalannya 35,5%.

## 7. Pembagian Tugas Anggota Tim

| Anggota | Tanggung jawab |
|---|---|
| [Nama 1] | [diisi] |
| [Nama 2] | [diisi] |
| [Nama 3] | [diisi] |
| [Nama 4] | [diisi] |

## 8. Lampiran Bukti Penggunaan AI

AI (Claude) dipakai pada tahap berikut: pemilihan domain dan dataset, EDA dan penetapan target KPI, penulisan DDL star schema, pembangkitan dan pengujian transformasi serta job Pentaho, pemodelan klasifikasi pembatalan, pembuatan dashboard, dan penyusunan draf laporan. Seluruh angka pada laporan diperiksa ulang terhadap hasil kueri pada DW.

Bukti: [tautan percakapan atau berkas HTML ekspor percakapan diisi oleh kelompok]
