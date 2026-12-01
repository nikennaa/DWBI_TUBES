BBK3BAB3  |  DATA WAREHOUSE DAN BUSINESS INTELLIGENCE | 2026

Tugas 2
Dashboard Analisis Kinerja Penjualan E-Commerce

Ringkasan

Keterangan

Bentuk pengerjaan

Berkelompok (sesuai kelompok tugas besar)

Batas pengumpulan

Paling lambat akhir pekan minggu ke-10

Studi kasus

Data penjualan e-commerce Olist yang sudah dibuat data warehousenya dengan star
schema

Data source

Data warehouse MySQL yang dapat diakses melalui internet (bukan localhost)

Tools dashboard

Tableau, Power BI, atau Looker Studio

Luaran

Laporan akhir (PDF), dashboard online yang dapat diakses publik

1. Tujuan

•  Melakukan analisis kinerja berdasarkan perhitungan KPI dari studi kasus penjualan yang

disajikan pada halaman dashboard.

•  Merancang KPI dari dua perspektif, yaitu financial dan customer, menetapkan target, lalu

menilai keberhasilan atau kegagalan pencapaian target.

•  Menggunakan data warehouse yang diberikan yang tersimpan di RDBMS online sebagai satu-

satunya sumber data dashboard.

2. Gambaran Tugas

Setiap kelompok membangun dashboard yang menampilkan pencapaian 6 KPI terhadap target,
lengkap dengan status berhasil atau gagal, kemudian menganalisis hasilnya dalam laporan. Alur
pengerjaan secara garis besar:

1.  Unduh dump database dan impor ke MySQL online (misal Aiven).

2.  Pelajari skema dan eksplorasi data menggunakan query SQL.

3.  Lakukan studi literatur, lalu rancang 6 KPI dari perspektif financial dan customer beserta

targetnya.

4.  Bangun dashboard di Tableau, Power BI, atau Looker Studio yang terhubung langsung ke

MySQL online, lalu publikasikan.

5.  Analisis pencapaian setiap KPI berdasarkan hasil pada dashboard.

6.  Susun laporan akhir (PDF), buat video dan kumpulkan sebelum batas akhir.

3. Studi Kasus dan Skema Data Warehouse

3.1 Gambaran studi kasus

Olist adalah marketplace e-commerce di Brasil yang menghubungkan penjual (seller) dengan
pelanggan. Data berisi transaksi pemesanan beserta item, pembayaran, pengiriman, dan ulasan
pelanggan. Seluruh nilai uang berada dalam Real Brasil (BRL, R$).

Tugas 2 – BBK3BAB3 Data Warehouse dan Business Intelligence   |   Halaman 1

3.2 Skema bintang

Data warehouse terdiri dari 3 fact table dan 7 dimension table. Setiap fact table terhubung ke dimensi
melalui surrogate key (kolom berakhiran _key). Tabel dim_date dipakai berulang (role-playing) pada
fact_order_items melalui lima kolom tanggal.

Fact table

Grain (1 baris =)

Measure dan atribut utama

fact_order_items

Satu item dalam satu
pesanan

fact_payments

Satu pembayaran pada satu
pesanan

fact_reviews

Satu ulasan pada satu
pesanan

Measure: price, freight_value, item_total,
delivery_days.
Kunci: order_id, order_item_id, customer_key,
seller_key, product_key, customer_geo_key,
seller_geo_key, order_status_key, serta lima kunci
tanggal (purchase_, approved_, carrier_,
delivered_date_key).

Measure: payment_value, payment_installments.
Kunci: order_id, payment_sequential,
payment_type_key, customer_key, purchase_date_key.

Measure: review_score (1–5), has_comment,
response_hours.
Kunci: review_id, order_id, customer_key,
review_creation_date_key.

Dimension table

Atribut utama

dim_date

dim_customer

date_key (format YYYYMMDD), full_date, day_of_num, day_of_week, day_name,
month_num, month_name, quarter_num, year_num, bln_thn, is_weekend

customer_key, customer_unique_id, customer_zip_code_prefix, customer_city,
customer_state (satu baris mewakili satu pelanggan unik)

dim_seller

seller_key, seller_id, seller_zip_code_prefix, seller_city, seller_state

dim_product

product_key, product_id, category_name_pt, category_name_en, photos_qty,
weight_g, length_cm, height_cm, width_cm, volume_cm3

dim_geography

geography_key, zip_code_prefix, city, state

dim_order_status

order_status_key, order_status, is_completed, is_canceled

dim_payment_type

payment_type_key, payment_type

3.3 Karakteristik data yang harus diperhatikan

Baca sebelum menulis query
Grain berbeda. fact_order_items, fact_payments, dan fact_reviews memiliki grain yang
berbeda. Menjumlahkan measure dari dua fact table lewat join order_id tanpa agregasi terlebih
dahulu akan menggandakan angka. Hitung KPI per fact table lebih dulu, baru gabungkan hasilnya
bila perlu.

Member Unknown. Setiap dimensi memiliki baris “Unknown” dengan key -1. Tanggal yang belum
terisi, misalnya pada pesanan yang belum atau tidak terkirim, bernilai -1 pada kunci dim_date.
Pertimbangkan untuk mengecualikannya saat menghitung metrik waktu seperti lama pengiriman.

Status pesanan. Tidak semua pesanan berstatus delivered. Kalian dapat menentukan sendiri
status mana yang dihitung sebagai penjualan dan mendokumentasikannya.

Definisi revenue. Revenue dapat dihitung dari price (fact_order_items) atau payment_value
(fact_payments), dengan atau tanpa freight_value. Pilih satu definisi, jelaskan alasannya, dan
gunakan secara konsisten di seluruh KPI.

Tugas 2 – BBK3BAB3 Data Warehouse dan Business Intelligence   |   Halaman 2

Rentang waktu tidak merata. Jumlah data per tahun dan per bulan tidak sama, dan ada periode
dengan data yang sangat sedikit atau tidak lengkap. Periksa dengan query sebelum menetapkan
target dan perbandingan antarperiode, misalnya dengan membandingkan periode yang sebanding.

Tidak ada data biaya. Data warehouse tidak memuat biaya atau harga pokok, sehingga profit dan
margin tidak dapat dihitung. Jangan menambahkan atau mengarang data.

Pelanggan unik. customer_key pada fact table mengacu ke pelanggan unik
(customer_unique_id), sehingga dapat dipakai untuk menghitung jumlah pelanggan unik dan
repeat purchase.

4. Persiapan Awal (Pre-Task)

•  Akses data. Unduh file dump database Olist melalui tautan berikut: [LINK DUMP DATABASE].
Impor ke MySQL yang dapat diakses melalui internet (misalnya Aiven), bukan di localhost.
Tutorial tersedia pada bagian Referensi.

•  Pahami data. Jalankan query eksplorasi, misalnya jumlah baris tiap tabel, rentang tanggal,

sebaran status pesanan, dan nilai kosong.

•  Studi literatur. Pelajari KPI e-commerce (misalnya revenue, average order value, review score,
ketepatan waktu pengiriman, repeat purchase) dan konsep Balanced Scorecard (Kaplan dan
Norton), khususnya perspektif financial dan customer.

•  Ukur kinerja. Ukur kinerja perusahaan dari financial perspective dan customer perspective, dan
buat desain 6 KPI dengan pembagian perspektif yang ditentukan kelompok, minimal 1 KPI dari
masing-masing perspektif.

5. Rincian Tugas

5.1 Desain KPI

Ketentuan desain KPI:

1.  Total 6 KPI, dengan minimal 1 KPI dari masing-masing perspektif (financial dan customer).

Pembagian selebihnya ditentukan kelompok.

2.  Setiap KPI terkait satu goal bisnis yang jelas dan dapat dihitung dari data warehouse tanpa data

lain.

3.  Setiap KPI memiliki Target dan Actual dengan rumus yang eksplisit, serta periode pengukuran

yang jelas (misalnya per tahun, kuartal, atau bulan).

4.  Target harus memiliki dasar yang dijelaskan, misalnya tren historis, rata-rata historis, benchmark

dari literatur yang dikutip, atau asumsi bisnis yang masuk akal. Target harus realistis: tidak
otomatis tercapai dan tidak mustahil dicapai.

5.  Tentukan aturan status berhasil atau gagal. Disarankan memakai tiga warna: hijau jika Actual ≥
100% Target, kuning jika 90% sampai di bawah 100%, merah jika di bawah 90%. Kelompok
boleh memakai ambang lain asalkan dijelaskan di laporan.

6.  Untuk KPI yang semakin kecil semakin baik (misalnya rata-rata lama pengiriman), definisikan

aturan status secara terbalik dan jelaskan di laporan.

7.  Hindari 6 KPI yang hanya merupakan variasi dari satu metrik yang sama (misalnya revenue per

bulan, per kuartal, dan per tahun).

Tugas 2 – BBK3BAB3 Data Warehouse dan Business Intelligence   |   Halaman 3

Gunakan format tabel berikut pada laporan. Dua contoh di bawah hanya ilustrasi format; kelompok
wajib merancang KPI dan target sendiri.

Perspektif  Goals

KPI

Financial

Meningkatkan
pendapatan
penjualan

Revenue naik
10% dibanding
periode
sebelumnya

Data (tabel →
atribut)

fact_order_items
→ price
dim_date →
year_month
dim_order_status
→ order_status

Customer  Meningkatkan

kepuasan
pelanggan

Rata-rata review
score minimal 4,0
(skala 1–5)

fact_reviews →
review_score
dim_date →
year_month

Chart

Bullet
chart

Gauge

Perhitungan

Target: revenue periode
pembanding × 1,10.
Actual: SUM(price)
pesanan berstatus
delivered pada periode
terpilih.
Status: hijau jika Actual ≥
100% Target; kuning 90%
sampai di bawah 100%;
merah di bawah 90%.

Target: 4,0.
Actual:
AVG(review_score)
pada periode terpilih.
Status: hijau jika Actual ≥
Target; kuning jika selisih
≤ 0,2; merah jika lebih
rendah.

Contoh KPI yang dapat dihitung dari data warehouse (bukan menjadi Batasan, boleh menggunakan
KPI yang lainnya) :

•  Financial: total revenue, pertumbuhan revenue (bulanan atau tahunan), average order value,
rasio ongkos kirim terhadap nilai barang, kontribusi kategori produk teratas terhadap revenue,
rata-rata nilai pembayaran per pesanan, proporsi pembayaran dengan cicilan.

•  Customer: rata-rata review score, persentase ulasan positif (skor 4 ke atas) atau negatif (skor 2
ke bawah), rata-rata lama pengiriman, repeat purchase rate, pertumbuhan jumlah pelanggan
unik, waktu respons terhadap ulasan.

5.2 Membangun dashboard

Buat dashboard yang menampilkan analisis pencapaian KPI, termasuk status keberhasilan atau
kegagalan terhadap target, dengan Tableau, Power BI, atau Looker Studio. Dashboard wajib
memenuhi hal berikut:

1.  Menampilkan 6 KPI beserta Target, Actual, persentase pencapaian, dan status berhasil atau
gagal. Status ditampilkan dengan warna disertai label teks atau ikon, tidak hanya warna.

2.  Setiap KPI memakai visualisasi yang sesuai (misalnya bullet chart, gauge, scorecard, atau teks),

ditambah minimal satu grafik tren waktu (line atau area) yang mendukung analisis.

3.  Memiliki minimal satu filter interaktif, misalnya tahun atau periode, kategori produk, atau state.

4.  Memiliki judul, satuan (R$, %, hari), dan legenda yang jelas, dengan tata letak yang rapi dan

mudah dibaca.

5.  Bersumber dari data warehouse online (bukan Excel atau CSV) dan dapat diakses secara live

melalui internet lewat tautan publik tanpa login.

Kelompok bertanggung jawab memastikan tool dan cara publikasi yang dipilih memenuhi ketentuan
online dan publik. Jika ada kendala teknis, konsultasikan lebih awal.

Tugas 2 – BBK3BAB3 Data Warehouse dan Business Intelligence   |   Halaman 4

Jika koneksi ke database gagal, periksa:
Host, port, nama database, dan kredensial. Pengaturan SSL atau CA certificate yang diminta
penyedia hosting. IP allowlist atau firewall pada database. Disarankan membuat user database
read-only khusus untuk koneksi dashboard.

5.3 Ketentuan data source

•  Data source dashboard adalah data warehouse online hasil impor dump, yang dapat diakses

melalui internet. Localhost tidak diperbolehkan.

•  Data source final tidak boleh berupa file Excel atau CSV.

•  Jika terjadi masalah koneksi atau akses data warehouse lambat saat eksplorasi, kelompok boleh
sementara memakai Excel atau CSV yang diekspor dari dump yang sama. Namun, saat demo
di video, data source yang digunakan wajib data warehouse online.

•  Tidak boleh menggunakan data selain dump yang disediakan, termasuk dataset asli Olist dari

Kaggle.

•  Kelompok boleh memakai custom SQL query atau calculated field pada tool BI, tetapi tidak boleh

mengubah atau menambah data pada tabel di data warehouse.

6. Luaran dan Pengumpulan

6.1 Laporan akhir (PDF)

Laporan memuat identitas kelompok (nama dan NIM anggota) dan wajib mencantumkan:

1.  Deskripsi proyek dashboard: latar belakang, tujuan, ruang lingkup data, definisi revenue dan

status pesanan yang dipakai, serta tool yang digunakan.

2.  Daftar KPI yang digunakan, dalam format tabel seperti contoh pada bagian 5.1, termasuk dasar

penetapan target dan aturan status.

3.  Analisis setiap KPI berdasarkan hasil pada dashboard untuk menilai pencapaian target.

Sertakan tangkapan layar visual KPI. Untuk setiap KPI, jelaskan:

–  Target dibandingkan Actual, persentase pencapaian, dan statusnya.

–  Interpretasi hasil dan faktor penyebab yang terlihat dari data, misalnya per periode, kategori

produk, atau wilayah.

–  Rekomendasi tindakan untuk perusahaan.

Tutup bagian ini dengan kesimpulan singkat tentang kinerja perusahaan secara keseluruhan.

4.  Tautan dashboard online yang dapat diakses publik.

5.  Tautan video demo yang diunggah ke YouTube.

6.  Pembagian tugas dari semua anggota kelompok.

7.  Daftar pustaka: minimal 3 sumber yang dirujuk pada studi literatur dan penetapan target.

6.2 Video demo

Buat video berdurasi sekitar 5–15 menit dan unggah ke YouTube (public atau unlisted, agar tautan
dapat dibuka tanpa login). Semua anggota kelompok tampil on-cam saat demo. Video harus
memperlihatkan proses membaca data dari MySQL hingga menampilkan grafik di dashboard, dengan
urutan:

1.  Perkenalan singkat kelompok dan tujuan dashboard.

2.  Menunjukkan database MySQL online dan tabel-tabel star schema, dengan menjalankan 1–2

query contoh.

3.  Menunjukkan koneksi data source pada tool BI ke MySQL online. Sembunyikan password dan

kredensial.

Tugas 2 – BBK3BAB3 Data Warehouse dan Business Intelligence   |   Halaman 5

4.  Membuat minimal satu visual KPI dari data warehouse hingga tampil di dashboard, termasuk

query, field, atau rumus yang dipakai.

5.  Membuka dashboard publik melalui tautan di browser, lalu menjelaskan 6 KPI beserta statusnya.

6.3 Pengumpulan

Satu kelompok mengumpulkan satu berkas PDF laporan melalui LMS dengan nama berkas
Tugas2_KelasXX-YY_Kelompok-ZZ.pdf. Batas akhir pengumpulan adalah paling lambat akhir pekan
minggu ke-10.

7. Penilaian

Komponen

Desain KPI

Dashboard

Analisis KPI

Video demo

Yang dinilai

Kesesuaian KPI dengan perspektif dan goals, kejelasan data dan
rumus Target–Actual, dasar penetapan target, aturan status, serta
keragaman KPI

Kebenaran angka terhadap data warehouse, kesesuaian visualisasi,
kejelasan status berhasil atau gagal, kerapian dan keterbacaan,
serta akses publik dengan sumber data online

Kedalaman interpretasi pencapaian, penjelasan penyebab berbasis
data, dan rekomendasi

Kelengkapan alur MySQL hingga dashboard, kejelasan penjelasan,
dan semua anggota tampil on-cam

Kelengkapan dan ketepatan
waktu

Laporan memuat seluruh bagian wajib, tautan dapat dibuka, dan
dikumpulkan sebelum batas akhir

Total

8. Ketentuan Umum

Bobot

25

30

25

15

5

100

•  Dikerjakan berkelompok sesuai kelompok tugas besar. Setiap anggota berkontribusi dan tampil

pada video.

•  Hanya data dari dump yang boleh digunakan, dan data source dashboard adalah data warehouse

online.

•  Tautan dashboard dan video harus dapat dibuka publik tanpa login dan tetap aktif hingga nilai

diumumkan.

•  Jangan mencantumkan username atau password database pada laporan, video, maupun

dashboard.

•  Desain KPI dan analisis merupakan hasil kerja kelompok sendiri. Sumber literatur wajib dikutip.

9. Referensi

•  Playlist Looker Studio: https://www.youtube.com/playlist?list=PL5I6SZqMk8fHZKCGy4AAOvHdRtKvfaYGc

•  Membuat MySQL online dengan Aiven: https://youtu.be/AjnEBFte-hc

•  Membuat dashboard Looker Studio + Aiven: https://youtu.be/twwuPvuIeq0

•  Membuat dashboard Tableau + Aiven: https://youtu.be/X2L81AzW0YA

•  Contoh dashboard (Company Profitability Status):

https://public.tableau.com/app/profile/andy.kriebel/viz/CompanyProfitabilityStatus/Dashboard1

•  Konteks bisnis dataset Olist (hanya untuk membaca, bukan sumber data):

https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Tugas 2 – BBK3BAB3 Data Warehouse dan Business Intelligence   |   Halaman 6

