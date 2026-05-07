"""
setup_db.py
Membuat database SQLite dengan 3 tabel dan mengisi data awal.
Jalankan sekali saja di awal: python setup_db.py
"""

import sqlite3

# Buat koneksi ke file database (akan dibuat jika belum ada)
conn = sqlite3.connect("minuman.db")
cursor = conn.cursor()

# ---------- BUAT TABEL ----------

# Hapus tabel lama jika ada (supaya bisa dijalankan ulang dari nol)
cursor.execute("DROP TABLE IF EXISTS minuman_syarat")
cursor.execute("DROP TABLE IF EXISTS minuman")
cursor.execute("DROP TABLE IF EXISTS syarat")

# Tabel 1: minuman
cursor.execute("""
    CREATE TABLE minuman (
        id_minuman INTEGER PRIMARY KEY AUTOINCREMENT,
        nama TEXT NOT NULL UNIQUE,
        alasan TEXT NOT NULL
    )
""")

# Tabel 2: syarat
# UNIQUE pada (atribut, nilai) supaya tidak ada duplikat seperti dua kali "cuaca panas"
cursor.execute("""
    CREATE TABLE syarat (
        id_syarat INTEGER PRIMARY KEY AUTOINCREMENT,
        atribut TEXT NOT NULL,
        nilai TEXT NOT NULL,
        UNIQUE(atribut, nilai)
    )
""")

# Tabel 3: tabel konektor (many-to-many)
# FOREIGN KEY memastikan id_minuman dan id_syarat benar-benar ada di tabel masing-masing
cursor.execute("""
    CREATE TABLE minuman_syarat (
        id_minuman INTEGER NOT NULL,
        id_syarat INTEGER NOT NULL,
        PRIMARY KEY (id_minuman, id_syarat),
        FOREIGN KEY (id_minuman) REFERENCES minuman(id_minuman) ON DELETE CASCADE,
        FOREIGN KEY (id_syarat) REFERENCES syarat(id_syarat) ON DELETE CASCADE
    )
""")

# ---------- ISI DATA AWAL ----------

# Data syarat (atribut + nilai)
daftar_syarat = [
    ("cuaca", "panas"),
    ("cuaca", "dingin"),
    ("cuaca", "hujan"),
    ("suasana_hati", "santai"),
    ("suasana_hati", "lelah"),
    ("suasana_hati", "sedih"),
]
cursor.executemany("INSERT INTO syarat (atribut, nilai) VALUES (?, ?)", daftar_syarat)

# Data minuman + syaratnya
# Format: (nama, alasan, [list pasangan syarat])
daftar_minuman = [
    (
        "Cola Dingin",
        "Cuaca panas ditemani suasana santai cocok dengan minuman bersoda yang dingin.",
        [("cuaca", "panas"), ("suasana_hati", "santai")],
    ),
    (
        "Es Teh Manis",
        "Es teh manis memberi kesegaran dan tambahan gula untuk mengembalikan energi.",
        [("cuaca", "panas"), ("suasana_hati", "lelah")],
    ),
    (
        "Cokelat Panas",
        "Cokelat panas memberi kehangatan dan efek menenangkan saat sedih di cuaca dingin.",
        [("cuaca", "dingin"), ("suasana_hati", "sedih")],
    ),
    (
        "Kopi Hitam",
        "Kopi hitam memberi kehangatan dan kafein untuk meningkatkan fokus.",
        [("cuaca", "dingin"), ("suasana_hati", "lelah")],
    ),
    (
        "Teh Hangat Madu",
        "Teh hangat dengan madu menenangkan tenggorokan dan suasana hati saat hujan.",
        [("cuaca", "hujan"), ("suasana_hati", "sedih")],
    ),
    (
        "Wedang Jahe",
        "Wedang jahe menghangatkan tubuh dan cocok dinikmati santai saat hujan.",
        [("cuaca", "hujan"), ("suasana_hati", "santai")],
    ),
]

for nama, alasan, syarat_list in daftar_minuman:
    # Insert ke tabel minuman
    cursor.execute(
        "INSERT INTO minuman (nama, alasan) VALUES (?, ?)",
        (nama, alasan),
    )
    id_minuman_baru = cursor.lastrowid

    # Untuk setiap syarat, cari id_syarat-nya lalu insert ke tabel konektor
    for atribut, nilai in syarat_list:
        cursor.execute(
            "SELECT id_syarat FROM syarat WHERE atribut = ? AND nilai = ?",
            (atribut, nilai),
        )
        id_syarat = cursor.fetchone()[0]

        cursor.execute(
            "INSERT INTO minuman_syarat (id_minuman, id_syarat) VALUES (?, ?)",
            (id_minuman_baru, id_syarat),
        )

# Simpan semua perubahan
conn.commit()
conn.close()

print("Database 'minuman.db' berhasil dibuat dan diisi data awal.")
print(f"Total minuman: {len(daftar_minuman)}")
print(f"Total syarat: {len(daftar_syarat)}")
