# Expert System Rekomendasi Minuman

Sistem pakar berbasis database SQLite yang merekomendasikan minuman berdasarkan kondisi cuaca dan suasana hati pengguna. Aturan rekomendasi disimpan di database sehingga dapat diperbarui tanpa mengubah kode program.

## Riwayat Versi

Versi ini merupakan pembaruan dari versi sebelumnya yang menyimpan seluruh aturan secara hard-code di dalam kode program. Perubahan utama pada versi ini adalah **pemisahan data dari core application**: semua syarat (kondisi/atribut) dan data minuman dipindahkan ke database SQLite, sementara logika mesin inferensi tetap berada di kode Python.

Dengan pemisahan ini:
- Penambahan minuman baru atau syarat baru cukup dilakukan melalui `admin.py` atau langsung di database, **tanpa menyentuh kode program sama sekali**.
- Kombinasi syarat (root cause) yang menghasilkan rekomendasi minuman dapat diperluas secara bebas — misalnya menambah atribut baru seperti `waktu`, `aktivitas`, atau `kondisi_kesehatan` — tanpa mengubah logika inferensi.
- Sistem menjadi lebih mudah dikembangkan, dipelihara, dan didistribusikan kepada pengguna non-programmer.

## Fitur

- Mesin inferensi yang membaca aturan langsung dari database (tidak hard-code)
- Admin dapat menambah minuman dan syarat baru melalui panel interaktif
- Menu pilihan pada sistem pakar otomatis menyesuaikan dengan data di database

## Struktur Proyek

```
es-minuman-db/
├── setup_db.py       # Inisialisasi database dan data awal
├── expert_system.py  # Mesin inferensi + antarmuka pengguna
├── admin.py          # Panel admin untuk mengelola data
└── minuman.db        # File database SQLite (dibuat saat setup)
```

## Skema Database

```
minuman          syarat              minuman_syarat
-----------      ---------------     -------------------------
id_minuman PK    id_syarat PK        id_minuman FK → minuman
nama UNIQUE      atribut             id_syarat  FK → syarat
alasan           nilai
                 UNIQUE(atribut, nilai)
```

Tabel `minuman_syarat` adalah konektor many-to-many: satu minuman bisa punya banyak syarat, dan satu syarat bisa berlaku untuk banyak minuman.

## Data Awal

| Minuman         | Cuaca  | Suasana Hati |
|-----------------|--------|--------------|
| Cola Dingin     | panas  | santai       |
| Es Teh Manis    | panas  | lelah        |
| Cokelat Panas   | dingin | sedih        |
| Kopi Hitam      | dingin | lelah        |
| Teh Hangat Madu | hujan  | sedih        |
| Wedang Jahe     | hujan  | santai       |

## Cara Penggunaan

### 1. Setup database (jalankan sekali)

```bash
python setup_db.py
```

Membuat file `minuman.db` beserta tabel dan data awal. Aman dijalankan ulang — tabel akan di-reset dari awal.

### 2. Jalankan sistem pakar

```bash
python expert_system.py
```

Program akan menanyakan kondisi cuaca dan suasana hati, lalu menampilkan rekomendasi minuman beserta alasannya.

Contoh sesi:

```
=== Expert System Rekomendasi Minuman (versi database) ===

Bagaimana cuaca saat ini?
  1. panas
  2. dingin
  3. hujan
Pilih nomor: 1

Bagaimana suasana hati Anda?
  1. santai
  2. lelah
  3. sedih
Pilih nomor: 1

--- HASIL ---

Rekomendasi: Cola Dingin
Alasan     : Cuaca panas ditemani suasana santai cocok dengan minuman bersoda yang dingin.
```

### 3. Panel admin

```bash
python admin.py
```

Menu yang tersedia:

```
=== ADMIN PANEL ===
1. Lihat semua data
2. Tambah syarat baru
3. Tambah minuman baru
4. Keluar
```

- **Lihat semua data** — menampilkan seluruh minuman beserta syaratnya dan daftar semua syarat yang terdaftar.
- **Tambah syarat baru** — menambah atribut dan nilai baru (misal: `waktu = malam`). Syarat duplikat ditolak otomatis.
- **Tambah minuman baru** — menambah minuman baru dan memilih syarat yang berlaku dari daftar yang tersedia.

## Cara Kerja Mesin Inferensi

Mesin inferensi menggunakan pendekatan **AND matching**: sebuah minuman direkomendasikan hanya jika memenuhi **semua** syarat yang diberikan pengguna, bukan sebagian.

Secara teknis ini dilakukan dengan query SQL:

```sql
SELECT m.nama, m.alasan
FROM minuman m
JOIN minuman_syarat ms ON m.id_minuman = ms.id_minuman
WHERE ms.id_syarat IN (?, ?)       -- cocokkan salah satu syarat
GROUP BY m.id_minuman
HAVING COUNT(*) = 2                -- pastikan SEMUA syarat terpenuhi
```

## Persyaratan

- Python 3.x
- Tidak ada dependensi eksternal (hanya `sqlite3` dari standard library)
