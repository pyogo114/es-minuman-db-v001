"""
admin.py
Tool untuk pakar/admin menambah minuman atau syarat baru ke database.
Programmer tidak perlu mengubah kode untuk menambah aturan baru.
Jalankan: python admin.py
"""

import sqlite3


def tampilkan_semua():
    """Tampilkan isi database sekarang."""
    conn = sqlite3.connect("minuman.db")
    cursor = conn.cursor()

    print("\n--- Daftar Minuman ---")
    cursor.execute("""
        SELECT m.nama, GROUP_CONCAT(s.atribut || '=' || s.nilai, ', ')
        FROM minuman m
        LEFT JOIN minuman_syarat ms ON m.id_minuman = ms.id_minuman
        LEFT JOIN syarat s ON ms.id_syarat = s.id_syarat
        GROUP BY m.id_minuman, m.nama
    """)
    for nama, syarat in cursor.fetchall():
        print(f"  - {nama}: [{syarat}]")

    print("\n--- Daftar Syarat ---")
    cursor.execute("SELECT atribut, nilai FROM syarat ORDER BY atribut, nilai")
    for atribut, nilai in cursor.fetchall():
        print(f"  - {atribut} = {nilai}")

    conn.close()


def tambah_syarat():
    atribut = input("Nama atribut (misal: cuaca, suasana_hati, waktu): ").strip()
    nilai = input(f"Nilai untuk '{atribut}' (misal: panas, malam): ").strip()

    conn = sqlite3.connect("minuman.db")
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO syarat (atribut, nilai) VALUES (?, ?)",
            (atribut, nilai),
        )
        conn.commit()
        print(f"Syarat '{atribut} = {nilai}' berhasil ditambahkan.")
    except sqlite3.IntegrityError:
        print("Syarat tersebut sudah ada di database.")
    conn.close()


def tambah_minuman():
    nama = input("Nama minuman: ").strip()
    alasan = input("Alasan rekomendasi: ").strip()

    conn = sqlite3.connect("minuman.db")
    cursor = conn.cursor()

    # Tampilkan syarat yang tersedia agar admin tahu apa yang bisa dipilih
    cursor.execute("SELECT id_syarat, atribut, nilai FROM syarat ORDER BY atribut, nilai")
    semua_syarat = cursor.fetchall()

    print("\nSyarat yang tersedia:")
    for id_s, atr, nil in semua_syarat:
        print(f"  {id_s}. {atr} = {nil}")

    input_ids = input("\nMasukkan id syarat yang berlaku, pisah dengan koma (misal 1,4): ")
    try:
        id_syarat_dipilih = [int(x.strip()) for x in input_ids.split(",")]
    except ValueError:
        print("Input tidak valid.")
        conn.close()
        return

    # Insert minuman baru
    try:
        cursor.execute(
            "INSERT INTO minuman (nama, alasan) VALUES (?, ?)",
            (nama, alasan),
        )
        id_minuman_baru = cursor.lastrowid

        # Hubungkan dengan syarat-syaratnya
        for id_s in id_syarat_dipilih:
            cursor.execute(
                "INSERT INTO minuman_syarat (id_minuman, id_syarat) VALUES (?, ?)",
                (id_minuman_baru, id_s),
            )

        conn.commit()
        print(f"Minuman '{nama}' berhasil ditambahkan dengan {len(id_syarat_dipilih)} syarat.")
    except sqlite3.IntegrityError as e:
        print(f"Gagal: {e}")

    conn.close()


def menu():
    while True:
        print("\n=== ADMIN PANEL ===")
        print("1. Lihat semua data")
        print("2. Tambah syarat baru")
        print("3. Tambah minuman baru")
        print("4. Keluar")
        pilih = input("Pilih: ").strip()

        if pilih == "1":
            tampilkan_semua()
        elif pilih == "2":
            tambah_syarat()
        elif pilih == "3":
            tambah_minuman()
        elif pilih == "4":
            break
        else:
            print("Pilihan tidak valid.")


if __name__ == "__main__":
    menu()
