# Update otomatis Master SPKRT dari pusat

Server pusat hanya bisa diakses dari jaringan BPS. Karena itu pengambilan data
dilakukan dari browser petugas pengelola (1 klik), lalu sisanya otomatis di GitHub.

## Alur

1. Bookmarklet membaca database dari OPFS browser (file SQLite, sekitar 9,7 MB).
2. Bookmarklet mengunggah hasil gzip (sekitar 3 MB) ke repo **kotak masuk** `khusenali/spkrt-inbox`
   (berkas `spkrt.db.gz`). Token hanya berlaku untuk repo ini, bukan untuk repo aplikasi.
3. GitHub Actions di repo `masterkode-spkrt` (`update-master.yml`) mengambil berkas itu tiap hari
   sekitar 05.00 WIB, atau saat tombol Run workflow ditekan. Konverter mengubahnya menjadi
   `data/master.json` dan `data/versi.json`, lalu commit.
4. GitHub Pages deploy ulang. Aplikasi mengunduh data baru saat dibuka (perlu internet),
   menampilkan ringkasan perubahan, dan memakainya setelah muat ulang.

## Mengapa memakai kotak masuk

Token untuk repo aplikasi memberi hak menulis ke kode aplikasi, jadi harus berumur pendek.
Token untuk kotak masuk hanya bisa mengganti satu berkas database. Kalau bocor, kode aplikasi
tidak terkena, dan konverter masih menolak data yang janggal. Karena itu masa berlaku token boleh 1 tahun.

## Pasang sekali

1. Buat repo baru `spkrt-inbox` di akun `khusenali`. Pilih **Public**, centang
   "Add a README file" supaya branch `main` langsung ada. Jangan simpan apa pun selain `spkrt.db.gz`.
2. Di repo `masterkode-spkrt`, ganti `.github/workflows/update-master.yml` dan seluruh isi
   folder `tools/` dengan versi baru. Folder `sumber/` dan berkas `sumber/spkrt.db.gz` boleh dihapus
   (tidak dipakai lagi).
3. Repo `masterkode-spkrt` > Settings > Actions > General > Workflow permissions:
   pilih "Read and write permissions" (sudah diatur sebelumnya, cukup dipastikan).
4. Buat token: GitHub > Settings > Developer settings > Fine-grained tokens > Generate new token.
   - Repository access: Only select repositories > `spkrt-inbox`
   - Permissions: Contents = Read and write (yang lain No access)
   - Expiration: Custom, 1 tahun. Catat tanggal berakhirnya di kalender untuk dibuat ulang.
   Token TIDAK disimpan oleh bookmarklet. Simpan di pengelola kata sandi, lalu tempel setiap kali mengunggah.
5. Buat bookmark baru di Chrome. Nama: `Update Master SPKRT`.
   URL: seluruh isi `tools/bookmarklet.txt`. (Bookmark lama diganti, karena tujuan unggahnya berbeda.)
6. Uji sekali: lakukan langkah "Setiap kali mau update" di bawah, lalu di repo
   `masterkode-spkrt` buka tab Actions > Perbarui master SPKRT > Run workflow.
7. Setelah uji berhasil, hapus token lama (yang berlaku untuk `masterkode-spkrt`) di
   GitHub > Settings > Developer settings > Fine-grained tokens.

## Setiap kali mau update

1. Sambung ke jaringan BPS.
2. Buka https://spkrt.web.bps.go.id/master/ sampai data tampil, lalu TUTUP tab itu.
3. Buka https://spkrt.web.bps.go.id/master/config.js
4. Klik bookmark `Update Master SPKRT`, tempel token saat diminta.
5. Data masuk ke aplikasi pada jadwal berikutnya (sekitar 05.00 WIB). Untuk langsung:
   repo `masterkode-spkrt` > Actions > Perbarui master SPKRT > Run workflow, tunggu 1-3 menit.
6. Buka aplikasi (atau Pengaturan > Periksa data pusat) untuk melihat ringkasan perubahan.

Kalau bookmark tidak jalan (diblokir browser atau situs), buka DevTools > Console
di halaman config.js, lalu tempel isi `tools/bookmarklet-sumber.js`.

## Kalau workflow berwarna merah

Buka run-nya dan baca pesan di langkah "Ubah database ke data app".
- `DITAHAN: komoditas/kualitas berubah dari X menjadi Y`: jumlah berubah lebih dari 10% (komoditas)
  atau 20% (kualitas) dari data sekarang. Periksa dulu apakah perubahan itu memang benar
  (misalnya pusat menambah banyak kualitas). Kalau benar: Run workflow, centang
  "Terima perubahan besar", lalu jalankan.
- `GAGAL: kualitas hanya N baris`: database terpotong atau kosong. Unggah ulang dari BPS.
- Gagal mengambil berkas: pastikan repo `spkrt-inbox` publik dan berisi `spkrt.db.gz`.

## Keamanan

- Token tidak disimpan di browser. Perlakukan seperti kata sandi, dan jangan pakai bookmarklet
  di komputer bersama.
- Kalau token bocor: hapus di GitHub > Fine-grained tokens, lalu buat yang baru. Periksa riwayat
  commit repo `spkrt-inbox` dan, bila ada unggahan yang tidak dikenal, unggah ulang database yang benar.
- Isi `spkrt-inbox` bersifat publik. Isinya sama dengan data master yang sudah publik di aplikasi.
- GitHub menonaktifkan workflow terjadwal bila repo tidak ada aktivitas selama 60 hari. Kalau jadwal
  berhenti, buka tab Actions lalu aktifkan lagi, atau jalankan lewat Run workflow.

## Pengaman data

- Konversi gagal (data aplikasi tidak berubah) kalau kualitas kurang dari 30.000 baris,
  database lebih dari 60 MB setelah dibuka, atau jumlah komoditas/kualitas berubah jauh (lihat di atas).
- Kalau data pusat sama, tidak ada commit.
- Aplikasi hanya memakai data unduhan bila lolos pemeriksaan: format kode,
  kualitas minimal 30.000, komoditas minimal 90% dari data bawaan. Jika tidak, data lama dipakai.
- Komoditas baru dari pusat yang belum ada di kuesioner LK tampil "Belum ada satuan standar".

## Format data

`data/master.json`: kelompok [kd, nama]; subkelompok [kd, kd_kelompok, nama];
kelas [kd, kd_subkel, nama]; komoditas [kd, kd_kelas, nama];
kualitas [kd 10 digit, kd_komoditas, nama, satuan].
`data/versi.json`: master_versi_pusat, sinkron_pusat, diperbarui, diperbarui_teks, hash, jumlah.
