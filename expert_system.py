"""
expert_system.py
Mesin inferensi yang membaca aturan dari database SQLite.
Jalankan: python expert_system.py
"""

import sqlite3


def cari_rekomendasi(fakta):
    """
    fakta: dict input pengguna, misal {"cuaca": "panas", "suasana_hati": "santai"}
    return: list of dict {nama, alasan}
    """
    conn = sqlite3.connect("minuman.db")
    cursor = conn.cursor()

    # ---------- LANGKAH 1: Ubah fakta menjadi daftar id_syarat ----------
    # Misalnya fakta {"cuaca": "panas", "suasana_hati": "santai"}
    # akan dicari id_syarat-nya di database, hasilnya misal [1, 4]

    id_syarat_list = []
    for atribut, nilai in fakta.items():
        cursor.execute(
            "SELECT id_syarat FROM syarat WHERE atribut = ? AND nilai = ?",
            (atribut, nilai),
        )
        row = cursor.fetchone()
        if row is not None:
            id_syarat_list.append(row[0])

    # Jika fakta tidak ada di database sama sekali, hentikan
    if not id_syarat_list:
        conn.close()
        return []

    # ---------- LANGKAH 2: Cari minuman yang punya SEMUA id_syarat tersebut ----------
    # Inilah inti dari operator AND di SQL.
    #
    # Penjelasan query:
    # - WHERE id_syarat IN (?, ?) → ambil semua relasi yang cocok dengan salah satu syarat
    # - GROUP BY id_minuman → kelompokkan per minuman
    # - HAVING COUNT(*) = N → minuman tersebut HARUS punya semua N syarat (bukan sebagian)
    #
    # Contoh: jika user input cuaca=panas DAN suasana=santai (2 syarat),
    # query mencari minuman yang muncul TEPAT 2 kali di hasil.
    # Cola Dingin muncul 2x (punya cuaca panas + santai) → cocok.
    # Es Teh Manis muncul 1x (cuaca panas saja, suasana lelah tidak cocok) → dicoret.

    placeholders = ",".join("?" for _ in id_syarat_list)
    jumlah_syarat = len(id_syarat_list)

    query = f"""
        SELECT m.nama, m.alasan
        FROM minuman m
        JOIN minuman_syarat ms ON m.id_minuman = ms.id_minuman
        WHERE ms.id_syarat IN ({placeholders})
        GROUP BY m.id_minuman, m.nama, m.alasan
        HAVING COUNT(*) = ?
    """

    # Parameter: id_syarat_list dilanjutkan dengan jumlah_syarat untuk klausa HAVING
    parameters = id_syarat_list + [jumlah_syarat]
    cursor.execute(query, parameters)

    hasil = [{"nama": row[0], "alasan": row[1]} for row in cursor.fetchall()]
    conn.close()
    return hasil


def ambil_pilihan_dari_db(atribut):
    """
    Ambil daftar pilihan untuk satu atribut langsung dari database.
    Jadi jika admin tambah nilai baru di tabel syarat, menu otomatis ikut update.
    """
    conn = sqlite3.connect("minuman.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT nilai FROM syarat WHERE atribut = ? ORDER BY id_syarat",
        (atribut,),
    )
    pilihan = [row[0] for row in cursor.fetchall()]
    conn.close()
    return pilihan


def tanya(pertanyaan, pilihan):
    print(f"\n{pertanyaan}")
    for i, p in enumerate(pilihan, 1):
        print(f"  {i}. {p}")
    while True:
        jawab = input("Pilih nomor: ").strip()
        if jawab.isdigit() and 1 <= int(jawab) <= len(pilihan):
            return pilihan[int(jawab) - 1]
        print("Input tidak valid, coba lagi.")


def main():
    print("=== Expert System Rekomendasi Minuman (versi database) ===")

    # Ambil pilihan dari database, bukan hard code
    cuaca = tanya("Bagaimana cuaca saat ini?", ambil_pilihan_dari_db("cuaca"))
    suasana = tanya("Bagaimana suasana hati Anda?", ambil_pilihan_dari_db("suasana_hati"))

    fakta = {"cuaca": cuaca, "suasana_hati": suasana}
    rekomendasi = cari_rekomendasi(fakta)

    print("\n--- HASIL ---")
    if rekomendasi:
        for r in rekomendasi:
            print(f"\nRekomendasi: {r['nama']}")
            print(f"Alasan     : {r['alasan']}")
    else:
        print("Maaf, belum ada rekomendasi untuk kombinasi tersebut.")


if __name__ == "__main__":
    main()
