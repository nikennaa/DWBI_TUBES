# DUMP Rangkuman & Matriks Keputusan Dataset Supply Chain (Tubes Sistem BI & Data Mining)

Dokumen ini merangkum seluruh eksplorasi dataset transaksional dari Kaggle, pemetaan perspektif *Balanced Scorecard*, metrik KPI utama, opsi pemodelan *Data Mining Prediktif*, serta matriks keputusan kombinasi dataset utama dan pendukung untuk Tugas Besar (Tubes) Sistem Business Intelligence (BI).

---

## 1. Tabel Komprehensif 10 Dataset Transaksional Kaggle

| No | Nama Dataset | Cakupan & Skala Data | Perspektif BI yang Didukung | KPI Utama yang Dapat Dihitung | Potensi Data Mining Prediktif | Keunggulan & Catatan Arsitektur BI |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **E-Commerce Delivery, Logistics & Shipping Analytics Dataset (2026)** | 50.000 baris transaksi pesanan lintas 10 gudang & 8 kurir. | • **Pelanggan**<br>• **Proses Internal**<br>• **Finansial**<br>• **Pembelajaran/Prediksi** | • *On-Time Delivery (OTD) Rate*<br>• *Avg Shipping Cost*<br>• *Customer Rating (1–5)*<br>• *Product Return Rate* | **Klasifikasi:** Prediksi keterlambatan berdasarkan kurir & cuaca.<br>**Regresi:** Estimasi durasi pengiriman aktual. | Volume ideal (tidak terlalu berat untuk laptop standar), data bersih, siap pakai untuk *dashboard* operasional & prediktif. |
| **2** | **DataCo Smart Supply Chain for Big Data Analysis** | Ratusan ribu baris transaksi *end-to-end* (pengadaan, produksi, penjualan, distribusi) + *clickstream*. | • **Pelanggan**<br>• **Proses Internal**<br>• **Finansial**<br>• **Pembelajaran/Prediksi** | • *Late Delivery Risk (%)*<br>• *Order-to-Ship Lead Time*<br>• *Benefit per Order / Profit Margin*<br>• *Discount Impact* | **Klasifikasi:** Target biner bawaan (`Late_delivery_risk`) & deteksi risiko *fraud*.<br>**Clustering:** Segmentasi pelanggan. | Standar emas (*enterprise-grade*) dengan dimensi lengkap (Pelanggan, Produk, Geografi, Waktu). Cukup berat jika RAM terbatas. |
| **3** | **Retail Sales, Returns & Shipping Dataset** | Multi-tabel relasional terpisah (*Orders, Returns, Shipping Cost*). | • **Finansial**<br>• **Proses Internal**<br>• **Pelanggan** | • *Gross vs. Net Profit* (setelah retur & ongkir)<br>• *Avg Delivery Duration per Ship Mode*<br>• *Return Ratio per Region* | **Klasifikasi:** Prediksi probabilitas pesanan akan diretur (`Is_Returned`). | Sangat ideal jika dosen menilai pemodelan *Data Warehouse* (*Star / Snowflake Schema*) dari beberapa tabel relasional asli. |
| **4** | **Supply Chain Shipment Pricing Data** | 10.324 baris pengiriman komoditas medis/kesehatan antarnegara dengan tanggal lengkap (*PO Sent, Scheduled, Delivered*). | • **Proses Internal**<br>• **Finansial** | • *On-Time Delivery (OTD)* (selisih jadwal vs aktual)<br>• *PO Processing Time*<br>• *Freight & Insurance Cost per Weight* | **Regresi:** Estimasi biaya pengiriman (*freight cost*) berdasarkan berat, volume, dan negara tujuan. | Sangat kuat untuk analisis efisiensi biaya logistik internasional dan *vendor compliance*. |
| **5** | **Logistics and Supply Chain Dataset** | Data operasional logistik dengan variabel rute, sensor IoT, dan keandalan pemasok. | • **Proses Internal**<br>• **Finansial**<br>• **Pembelajaran/Prediksi** | • *Loading/Unloading Duration*<br>• *Customs Clearance Time*<br>• *Supplier Reliability Score*<br>• *Shipping Cost* | **Klasifikasi:** Prediksi status pemenuhan pesanan tepat waktu & klasifikasi tingkat risiko rute. | Cocok untuk studi kasus *smart logistics* / IoT dan evaluasi performa pemasok (*supplier scorecard*). |
| **6** | **High-Dimensional Supply Chain Inventory Dataset** | Simulasi operasional harian level SKU di berbagai gudang dan wilayah. | • **Proses Internal**<br>• **Finansial**<br>• **Pembelajaran/Prediksi** | • *Stockout Frequency*<br>• *Supplier Lead Time*<br>• *Reorder Point Compliance*<br>• *Forecast Accuracy (MAPE/RMSE)* | **Time-Series Forecasting:** Peramalan permintaan (*demand forecasting*) & optimalisasi stok pengaman (*safety stock*). | Sudah dilengkapi kolom *forecasted demand* untuk membandingkan akurasi prediksi vs permintaan aktual. |
| **7** | **Retail Supply Chain Sales Dataset** | 9.994 baris transaksi ritel + tabel dimensi waktu terpisah (1.826 baris). | • **Proses Internal**<br>• **Pelanggan**<br>• **Finansial** | • *Order-to-Ship Lead Time*<br>• *Customer Cohort Retention*<br>• *Return Rate*<br>• *Profitability per Category* | **Time-Series / Regresi:** Prediksi tren penjualan dan kebutuhan kapasitas pengiriman musiman. | Memudahkan pembuatan dimensi waktu (*Dim_Date*) di DWH untuk analisis tren historis & musiman. |
| **8** | **Supply Chain Analysis** | Catatan transaksi manufaktur hingga distribusi (*SKU, supplier, carrier, route, defect rates*). | • **Proses Internal**<br>• **Finansial**<br>• **Pelanggan** | • *Manufacturing Lead Time*<br>• *Shipping Time*<br>• *Defect Rate (%)* (QC pabrik)<br>• *Production & Shipping Cost per Route* | **Regresi / Klasifikasi:** Prediksi tingkat kecacatan produk (*defect rate*) & optimalisasi biaya rute. | Satu-satunya yang mencakup hulu ke hilir (manufaktur, *Quality Control*, hingga kurir distribusi akhir). |
| **9** | **Intelligent Warehouse Operations Dataset** | 15.000 baris aktivitas pemenuhan pesanan (*order fulfillment*) & inventaris gudang berbasis IoT. | • **Proses Internal**<br>• **Pelanggan** | • *Peak Hour Order Efficiency*<br>• *Warehouse Storage Utilization*<br>• *Order Processing-to-Ready Time* | **Klasifikasi / Clustering:** Pengelompokan pola pesanan & prediksi *bottleneck* jam sibuk gudang. | Spesifik untuk efisiensi operasional internal di dalam gudang (*warehouse management system*). |
| **10** | **Delivery Logistics Dataset** | Catatan pengiriman paket lintas mitra logistik (FedEx, DHL, dll.), moda kendaraan, & cuaca. | • **Pelanggan**<br>• **Proses Internal**<br>• **Finansial** | • *Actual vs. Expected Time per Vehicle*<br>• *Cost per Distance & Weight*<br>• *Customer Rating (1–5)* | **Klasifikasi:** Prediksi keterlambatan pengiriman lintas ekspedisi dan moda transportasi. | Memiliki isu format *timestamp* bawaan; cocok jika rubrik tubes memberi bobot besar pada proses **ETL / Data Cleaning**. |

---

## 2. Matriks Keputusan Berdasarkan Rubrik Penilaian Tubes

Gunakan tabel ini untuk menentukan pilihan dataset berdasarkan kriteria penilaian utama dari dosen:

| Fokus / Bobot Penilaian Utama Dosen | Dataset yang Direkomendasikan | Tingkat Kesulitan Teknis | Alasan Pemilihan & Nilai Jual Presentasi |
| :--- | :--- | :--- | :--- |
| **Paket Komplet (Dashboard Multi-Perspektif + ML Prediktif)** | **DataCo Smart Supply Chain** | Menengah – Tinggi *(Data besar)* | Langsung mendukung 4 perspektif *Balanced Scorecard* dan memiliki label target biner siap pakai (`Late_delivery_risk`) untuk model klasifikasi. |
| **Modern, Ringan, & Minim Duplikasi Teman Sekelas** | **E-Commerce Delivery & Shipping (2026)** | Rendah – Menengah *(50k baris bersih)* | Dataset baru dengan variabel lengkap (cuaca, kurir, rating 1–5, waktu janji vs aktual) tanpa membebani performa laptop. |
| **Pemodelan Data Warehouse (*ETL, Star/Snowflake Schema*)** | **Retail Sales, Returns & Shipping** *(atau Retail Supply Chain Sales)* | Menengah | Struktur file sudah terpecah menjadi beberapa tabel relasional (*Orders, Returns, Shipping*), memudahkan demonstrasi skema DWH dan *ETL pipeline*. |
| **Fokus Manufaktur, Vendor, & Kontrol Kualitas (QC)** | **Supply Chain Analysis** | Rendah – Menengah | Menampilkan metrik *defect rate* pabrik dan *manufacturing lead time* yang jarang diangkat oleh kelompok lain. |
| **Fokus Peramalan Stok & Permintaan (*Time-Series*)** | **High-Dimensional Supply Chain Inventory** | Menengah | Sangat pas jika metode *data mining* yang diwajibkan adalah *forecasting* permintaan barang dan pencegahan *stockout*. |
| **Bobot Besar di Proses *Data Cleaning / Wrangling*** | **Delivery Logistics Dataset** | Menengah – Tinggi | Memungkinkan tim mendokumentasikan masalah kualitas data mentah (*dirty timestamp*) dan solusinya pada tahap *staging/ETL*. |

---

## 3. Matriks Paket Kombinasi (Dataset Utama + Dataset Pendukung)

Untuk memenuhi kebutuhan **integrasi multi-sumber** dan **Data Mining Prediktif**, berikut adalah tiga paket kombinasi beserta strategi penggabungannya di dalam *Data Warehouse*:

| Nama Paket | Dataset Utama (Core Fact) | Dataset Pendukung (Enrichment / Benchmark) | Strategi Integrasi DWH (*Constellation Schema*) | Skenario Model Data Mining & Integrasi ke BI |
| :--- | :--- | :--- | :--- | :--- |
| **Paket A: Enterprise & Risk Analytics** *(Paling Kuat)* | **DataCo Smart Supply Chain** | **Supply Chain Shipment Pricing Data** | Hubungkan lewat *Conformed Dimensions*: `Dim_Date`, `Dim_Country/Region`, dan `Dim_Shipping_Mode` untuk membandingkan biaya kirim internal vs standar pengiriman medis global. | **Klasifikasi (XGBoost / Random Forest):** Memprediksi `Late_delivery_risk`. Hasil probabilitas dimasukkan ke tabel fakta sebagai *Early Warning System* pesanan berisiko tinggi di dashboard BI. |
| **Paket B: E-Commerce & Customer Experience** *(Paling Seimbang)* | **E-Commerce Delivery & Shipping (2026)** | **Retail Sales, Returns & Shipping** | Hubungkan lewat `Dim_Date`, `Dim_Category`, dan `Dim_Region` untuk melihat korelasi antara keterlambatan kurir (data utama) dengan tingkat retur & kerugian profit (data pendukung). | **Klasifikasi & Regresi:** Memprediksi risiko keterlambatan berdasarkan cuaca/kurir serta estimasi probabilitas retur (`Is_Returned`) untuk menghitung potensi *revenue at risk*. |
| **Paket C: Inventory & Demand Forecasting** *(Fokus Gudang & Pabrik)* | **High-Dimensional Supply Chain Inventory** | **Supply Chain Analysis** | Hubungkan lewat `Dim_SKU / Product_Category` dan `Dim_Supplier` untuk mengaitkan frekuensi *stockout* di gudang dengan *manufacturing lead time* dan *defect rate* di pabrik. | **Time-Series Forecasting (ARIMA / Prophet / LightGBM):** Memprediksi permintaan SKU 30 hari ke depan dan menampilkan rekomendasi *reorder point* otomatis di dashboard. |

---

## 4. Rancangan Arsitektur Integrasi (ETL -> DWH -> ML -> Dashboard BI)

Agar rubrik **BI** dan **Data Mining Prediktif** menyatu dalam satu alur sistem (bukan dua proyek terpisah), terapkan arsitektur berikut:

1. **Tahap 1 — Staging & ETL:**
   * Bersihkan format tanggal, nilai kosong (*missing values*), dan standarisasi nama negara/kategori pada **Dataset Utama** dan **Dataset Pendukung**.
   * Bangun tabel dimensi bersama (*Conformed Dimensions*): `Dim_Date`, `Dim_Region`, `Dim_Product`, `Dim_Shipping_Mode`.
2. **Tahap 2 — Data Warehouse (*Fact Constellation*):**
   * Muat transaksi utama ke `Fact_Transactions` dan data pendukung ke `Fact_External_Benchmark` (atau gabungkan atribut agregat per wilayah/bulan sebagai tabel referensi).
3. **Tahap 3 — Predictive Data Mining Pipeline:**
   * Latih model (Klasifikasi / Regresi / Forecasting) menggunakan data historis dari DWH.
   * Lakukan *scoring* pada data transaksi/pesanan berjalan untuk menghasilkan kolom baru: `Predicted_Delay_Prob`, `Risk_Category` (*Low/Medium/High*), atau `Forecasted_Demand`.
   * Simpan hasil prediksi tersebut kembali ke tabel fakta DWH (`Fact_Predictions`).
4. **Tahap 4 — Visualisasi Dashboard BI (4 Halaman Utama):**
   * **Halaman 1 (Executive / Financial Overview):** Total Revenue, Net Profit, Total Shipping Cost, Cost-to-Sales Ratio.
   * **Halaman 2 (Internal Process & Logistics):** On-Time Delivery Rate (%), Avg Shipping Lead Time, Performa per Kurir & Gudang, Benchmark Biaya.
   * **Halaman 3 (Customer Perspective):** Customer Rating, Return Rate (%), Analisis Keluhan/Keterlambatan per Segmen & Wilayah.
   * **Halaman 4 (Predictive & Risk Monitoring):** Daftar pesanan aktif dengan risiko keterlambatan tinggi (>70%), simulasi dampak cuaca/kurir, dan proyeksi permintaan stok.
