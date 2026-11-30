"""Ubah database Master SPKRT pusat (sumber/spkrt.db.gz) menjadi data app.

Hasil:
  data/master.json  -> tabel hierarki dalam bentuk array ringkas
  data/versi.json   -> info versi dan waktu pembaruan (WIB)

versi.json hanya diubah kalau isi master.json berubah.

Pengaman: database yang terlalu besar, terlalu sedikit isinya, atau jumlah komoditas
dan kualitasnya berubah jauh dari data sekarang ditolak. Perubahan besar yang memang
benar bisa diterima dengan menjalankan workflow dengan opsi "paksa" (PAKSA=1).
"""
import gzip
import hashlib
import json
import os
import sqlite3
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

MIN_KUALITAS = 30000  # pengaman: tolak database yang terpotong atau kosong
MAKS_DB = 60 * 1024 * 1024  # pengaman: ukuran database setelah dibuka (aslinya sekitar 10 MB)
BATAS_UBAH = {"komoditas": 0.10, "kualitas": 0.20}  # perubahan jumlah maksimum tanpa persetujuan

TABEL = {
    "kelompok": "SELECT kd_kelompok, nama FROM kelompok ORDER BY kd_kelompok",
    "subkelompok": "SELECT kd_subkel, kd_kelompok, nama FROM subkelompok ORDER BY kd_subkel",
    "kelas": "SELECT kd_kelas, kd_subkel, nama FROM kelas ORDER BY kd_kelas",
    "komoditas": "SELECT kd_komoditas, kd_kelas, nama FROM komoditas ORDER BY kd_komoditas",
    "kualitas": "SELECT kd_kualitas, kd_komoditas, nama, satuan FROM kualitas ORDER BY kd_kualitas",
}


def main(sumber: str, folder_keluar: str) -> None:
    keluar = Path(folder_keluar)
    keluar.mkdir(parents=True, exist_ok=True)

    with tempfile.NamedTemporaryFile(suffix=".db") as tmp:
        with gzip.open(sumber, "rb") as g:
            isi_db = g.read(MAKS_DB + 1)
        if len(isi_db) > MAKS_DB:
            sys.exit(f"GAGAL: database lebih dari {MAKS_DB // 1048576} MB setelah dibuka. Data tidak diubah.")
        tmp.write(isi_db)
        tmp.flush()
        con = sqlite3.connect(f"file:{tmp.name}?mode=ro", uri=True)
        data = {nama: [list(r) for r in con.execute(q)] for nama, q in TABEL.items()}
        meta = dict(con.execute("SELECT key, last_sync FROM sync_meta").fetchall())
        con.close()

    n = len(data["kualitas"])
    if n < MIN_KUALITAS:
        sys.exit(f"GAGAL: kualitas hanya {n} baris (minimal {MIN_KUALITAS}). Data tidak diubah.")

    isi = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    file_master = keluar / "master.json"
    if file_master.exists() and os.environ.get("PAKSA") != "1":
        lama = json.loads(file_master.read_text(encoding="utf-8"))
        for k, batas in BATAS_UBAH.items():
            a, b = len(lama[k]), len(data[k])
            if a and abs(b - a) / a > batas:
                sys.exit(f"DITAHAN: {k} berubah dari {a} menjadi {b} (lebih dari {batas:.0%}). "
                         "Periksa database di kotak masuk. Bila benar, jalankan ulang workflow dengan opsi paksa.")
    if file_master.exists() and file_master.read_text(encoding="utf-8") == isi:
        print("Data sama dengan versi sebelumnya. Tidak ada perubahan.")
        return

    file_master.write_text(isi, encoding="utf-8")
    wib = datetime.now(timezone(timedelta(hours=7)))
    versi = {
        "master_versi_pusat": meta.get("master_versi"),
        "sinkron_pusat": meta.get("last_sync"),
        "diperbarui": wib.isoformat(timespec="seconds"),
        "diperbarui_teks": wib.strftime("%d-%m-%Y %H.%M WIB"),
        "hash": hashlib.sha256(isi.encode("utf-8")).hexdigest()[:16],
        "jumlah": {k: len(v) for k, v in data.items()},
    }
    (keluar / "versi.json").write_text(json.dumps(versi, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Diperbarui:", json.dumps(versi["jumlah"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
