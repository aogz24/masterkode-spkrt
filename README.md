# Kode SPKRT 2027 (PWA)

Aplikasi web progresif (PWA) untuk mencari dan menyalin kode komoditas dan kualitas dari **Buku 5 Master Kode Komoditas dan Kualitas SPKRT 2027**, ditambah alat bantu pencacahan. Berjalan di HP tanpa instalasi dari toko aplikasi, dan hampir semua fiturnya jalan tanpa internet.

Versi saat ini: **1.1**. Alamat resmi: <https://khusenali.github.io/masterkode-spkrt/>.

Dokumen ini untuk pengelola kegiatan dan developer, termasuk satuan kerja (satker) lain yang ingin memasang salinan sendiri. Jalan pintas untuk satker lain ada di bagian [Memasang untuk satker lain](#memasang-untuk-satker-lain).

## Fitur

**Mencari dan menyalin kode**
- **Pencarian cerdas**: kode (7 digit komoditas atau 10 digit lengkap), nama komoditas, nama kualitas, atau merek, dengan autocomplete, koreksi salah ketik, dan alias kata sehari-hari.
- **Telusur hierarki**: kelompok, subkelompok, kelas, komoditas, kualitas, dengan deskripsi cakupan tiap kelompok.
- **Akses cepat**: favorit komoditas dan kualitas (bisa di-backup ke berkas), 5 pencarian dan 5 komoditas terakhir.
- **Salin kode satu ketuk**: format polos (`0111001155`) atau per komponen (`01 1 1 001 155`).
- **Satuan standar**: komoditas makanan dan minuman (kelompok 01 dan 10) diberi label satuan standar dari kolom [14] kuesioner VPKRT27-LK. Yang belum ada satuannya diberi label "Belum ada satuan standar".

**Scan daftar**
- **Daftar teks**: tempel daftar barang (maksimal 500 baris), tiap baris dicocokkan ke kode dengan label kecocokan dan rekomendasi lain. Jalan tanpa internet.
- **Baca foto** tulisan tangan atau nota (JPG, PNG, HEIC) lewat Gemini. Hasilnya masuk ke kotak teks untuk diperiksa. Butuh internet dan Worker (lihat Langkah 2).

**Alat bantu** (tiga sub menu)
- **Probing konsumsi**: petugas mencatat profil rumah tangga responden, lalu aplikasi menyusun pertanyaan lanjutan dan rekomendasi kode (sampai komoditas) untuk kuesioner VPKRT-HR dan VPKRT-BL. Data responden hanya di HP, bisa di-backup dengan berkas berkata sandi.
- **Kalkulator konversi**: mengubah harga dan jumlah dari satuan setempat ke satuan standar, sesuai contoh pengisian VPKRT27-KK dan LK.
- **Kewajaran konsumsi**: membandingkan konsumsi 1 minggu dengan nilai maksimum per kapita (Lampiran 1 Pedoman Pemeriksaan Dokumen, 206 komoditas), dengan pengingat untuk mengecek harga per satuan standar.

**Lainnya**
- **Referensi Ikan**: foto dan nama ikan serta hasil laut yang sulit dikenali, dengan saran kode SPKRT.
- **Data pusat otomatis**: data master dapat diperbarui dari server pusat BPS tanpa mengunggah ulang aplikasi, disertai ringkasan perubahan.
- **Apa yang baru**, Panduan dan FAQ, 4 tema, tombol kembali HP bekerja di dalam aplikasi.

## Arsitektur

```
HP (PWA di GitHub Pages)  ──►  Cloudflare Worker (proxy)  ──►  Gemini API
   foto diperkecil di HP         menyimpan API key sebagai        membaca foto,
   pencarian, alat bantu,        secret, membatasi permintaan     mengembalikan daftar
   dan data berjalan di browser                                   barang
```

Key Gemini **tidak pernah** ada di kode aplikasi atau di repositori. Browser hanya berbicara dengan Worker. Worker hanya melayani tiga perintah (`ocr`, `ping`, `info`), sehingga tidak bisa dipakai sebagai relay Gemini umum.

Pembaruan data pusat memakai jalur terpisah:

```
Browser petugas di jaringan BPS      Repo kotak masuk           Repo aplikasi
spkrt.web.bps.go.id/master  ──►   spkrt-inbox (publik)  ──►  GitHub Actions
(bookmarklet, 1 klik)            spkrt.db.gz                 data/master.json + data/versi.json
```

Server pusat hanya bisa dijangkau dari jaringan BPS, jadi pengambilan data dilakukan dari browser petugas. Rinciannya ada di `tools/PANDUAN-UPDATE-MASTER.md`.

## Struktur repositori

| Berkas atau folder | Fungsi |
|---|---|
| `index.html` | Kerangka halaman, memuat skrip dengan `?v=<versi>` |
| `early.js` | Skrip awal: membaca tema tersimpan agar layar muat tidak berkedip, dan memulihkan aplikasi bila cache lama tidak cocok |
| `app.js` | Antarmuka, navigasi, favorit, Panduan dan FAQ, pop-up, alur baca foto, pembaruan data |
| `core.js` | Mesin pencarian dan pencocokan baris (tanpa dependensi) |
| `probing.js` | Alat bantu (probing, kalkulator, kewajaran). Dimuat saat menu Alat bantu dibuka |
| `data.js` | Data master bawaan (`const D=...`) |
| `satuan.js` | Satuan standar per komoditas (`window.SAT`), dari kolom [14] LK |
| `desc.js` | Deskripsi kelompok (`const DESC=...`) |
| `kamus.js` | Kamus istilah lokal ke nama baku, dipakai pencocokan |
| `ikan.js`, `ikan/` | Data dan foto Referensi Ikan (satu `<ID>.webp` per entri) |
| `icons.js` | Ikon Font Awesome Free (CC BY 4.0) sebagai SVG inline, dipakai lewat `fa('nama-ikon')` |
| `heic2any.min.js` | Opsional, tidak ada di repositori bawaan. Bila ditaruh di sini, aplikasi memakainya untuk membaca foto HEIC di Android |
| `config.js` | Alamat Worker (`const CFG={proxy:'...'}`) |
| `style.css` | Tema dan gaya |
| `sw.js` | Service worker (cache untuk offline) |
| `news.json` | Teks "Apa yang baru" untuk versi yang berlaku |
| `manifest.webmanifest`, `icon-*.png`, `apple-touch-icon.png` | Manifest dan ikon PWA |
| `data/master.json`, `data/versi.json` | Data pusat terbaru. Dibuat otomatis oleh GitHub Actions, jangan diedit tangan |
| `.github/workflows/update-master.yml` | Mengambil data dari kotak masuk dan mengubahnya ke `data/` |
| `tools/konversi_master.py` | Pengubah database pusat ke `data/*.json`, dengan pengaman |
| `tools/bookmarklet.txt`, `tools/bookmarklet-sumber.js` | Bookmarklet pengambil data dari browser di jaringan BPS |
| `tools/PANDUAN-UPDATE-MASTER.md` | Panduan lengkap pembaruan data pusat |
| `tools/build_ikan.py` | Membuat `ikan.js` dari Excel daftar ikan |
| `tools/simulasi_beban.mjs` | Simulasi beban Worker (Node 22+), hanya gambaran awal |
| `tools/statistik.html` | Halaman lokal untuk statistik baca foto (jangan diunggah ke GitHub Pages) |
| `worker/worker.js` | Kode Cloudflare Worker (tidak dipakai oleh GitHub Pages) |

## Memasang untuk satker lain

Aplikasi ini statis, jadi satker lain cukup menyalinnya ke akun GitHub sendiri. Semua alamat di kode bersifat relatif, jadi tidak perlu mengubah jalur file.

**Yang pasti perlu dilakukan**

1. **Salin repositori.** Klik **Fork** di GitHub, atau clone lalu unggah ke repositori baru milik Anda:
   ```bash
   git clone https://github.com/khusenali/masterkode-spkrt.git
   cd masterkode-spkrt
   git remote set-url origin https://github.com/AKUN-ANDA/NAMA-REPO.git
   git push -u origin main
   ```
   Repositori harus **Public** agar bisa memakai GitHub Pages gratis.
2. **Aktifkan GitHub Pages.** Settings → Pages → Branch `main`, folder `/ (root)` → Save. Tunggu 1–2 menit. Alamatnya `https://AKUN-ANDA.github.io/NAMA-REPO/`.
3. **Ganti identitas instansi.** Cari teks "BPS Kabupaten Raja Ampat" di `app.js` (footer, dua tempat) dan `index.html` (layar muat), lalu ganti dengan nama satker Anda. Ganti juga logo di `icon-192.png`, `icon-512.png`, `icon-maskable-512.png`, dan `apple-touch-icon.png` bila perlu.
4. **Naikkan versi** supaya HP yang sudah memasang versi asli tidak memakai cache lama (lihat [Versi dan pembaruan aplikasi](#versi-dan-pembaruan-aplikasi)).

Dengan empat langkah itu semua fitur sudah jalan, kecuali **Baca foto** dan **pembaruan data pusat**.

**Opsional: Baca foto.** Pasang Worker Cloudflare dan API key Gemini milik sendiri (Langkah 1 sampai 3 di bawah), lalu isi `config.js`. Tanpa ini, tombol baca foto menampilkan "Layanan belum diatur", dan fitur lain tidak terpengaruh.

**Opsional: pembaruan data pusat.** Hanya relevan bila Anda punya akses ke server master pusat dari jaringan BPS.
1. Buat repositori publik `spkrt-inbox` di akun Anda (centang "Add a README file").
2. Di `.github/workflows/update-master.yml`, ubah `INBOX_URL` ke `https://raw.githubusercontent.com/AKUN-ANDA/spkrt-inbox/main/spkrt.db.gz`.
3. Di `tools/bookmarklet-sumber.js`, ubah `REPO` menjadi `AKUN-ANDA/spkrt-inbox`, lalu buat ulang `tools/bookmarklet.txt` (awali dengan `javascript:` lalu isi file sumber yang di-URL-encode).
4. Settings → Actions → General → Workflow permissions → **Read and write permissions**.
5. Ikuti `tools/PANDUAN-UPDATE-MASTER.md` untuk membuat token dan memakai bookmarklet.

Tanpa langkah ini, aplikasi memakai data bawaan di `data.js`.

**Catatan penting untuk salinan**
- Favorit, riwayat, dan data responden tersimpan per alamat situs. Mengganti alamat atau nama repositori membuat pengguna mulai dari kosong, jadi backup dulu bila sudah ada pengguna.
- Foto di `ikan/` berasal dari materi pihak lain. Pastikan Anda berhak menerbitkannya, atau hapus foto dan data ikan bila tidak.
- Aturan probing adalah usulan awal. Periksa dan sesuaikan bersama tim sebelum dipakai di lapangan.

## Prasyarat (untuk fitur Baca foto)

- Akun GitHub (untuk GitHub Pages).
- Akun Cloudflare (paket gratis cukup untuk pemakaian kecil).
- Akun Google untuk membuat API key di Google AI Studio.
- Browser Chrome di Android atau Safari di iOS untuk memasang PWA.

## Langkah 1: Siapkan API key Gemini

1. Buka [aistudio.google.com](https://aistudio.google.com) dan masuk dengan akun Google.
2. Buat API key baru. Sebaiknya **key khusus** untuk proyek ini agar mudah dicabut jika bocor.
3. Tentukan nama model. Pilih model Gemini yang mendukung input gambar dan tersedia di akun Anda. Nama model dan kuota gratisnya sering berubah, jadi cek daftar terbaru di dokumentasi Google (`ai.google.dev`) dan halaman batas penggunaan di AI Studio. Contoh pola nama: `gemini-3.5-flash-lite`.
4. Catat dua hal itu. Key hanya dipakai di langkah 2 sebagai secret. **Jangan menulis key di chat, di file, atau di repositori.**

Catatan privasi: pada tier gratis, Google dapat memakai data permintaan untuk meningkatkan produknya, dan peninjau manusia dapat membacanya. Baca ketentuan terbaru sebelum dipakai untuk data sensitif. Di aplikasi, pemberitahuan ini muncul sebelum foto pertama dikirim.

## Langkah 2: Pasang Cloudflare Worker

### Lewat dashboard

1. Masuk ke [dash.cloudflare.com](https://dash.cloudflare.com), buka **Workers & Pages**, lalu **Create**.
2. Pilih **Start with Hello World!**. Beri nama, misalnya `spkrt-gemini`, lalu **Deploy**.
3. Klik **Edit code**. Hapus semua kode contoh, tempel seluruh isi `worker/worker.js`, lalu **Deploy**.
4. Buka **Settings → Variables and Secrets** dan tambahkan variabel di bawah.
5. (Disarankan) Pasang penyimpanan hitungan pemakaian. Pilihan terbaik **D1**: buat database di **Storage & Databases → D1** (nama bebas, misalnya `spkrt-usage`), lalu di Worker buka **Settings → Bindings → Add → D1 database** dengan variable name `DB`. Tabel dibuat otomatis. Alternatif **KV** (lebih sederhana tetapi hanya perkiraan, dan batas tulis harian paket gratisnya kecil): binding KV namespace dengan variable name `KV`.
6. Salin alamat Worker, bentuknya `https://spkrt-gemini.<subdomain-anda>.workers.dev`.

Nama menu di dashboard Cloudflare bisa berubah dari waktu ke waktu.

### Variabel Worker

| Nama | Tipe | Wajib | Keterangan |
|---|---|---|---|
| `GEMINI_KEY` | Secret | Ya | API key Gemini dari langkah 1 |
| `GEMINI_MODEL` | Text | Ya | Nama model |
| `ALLOWED_ORIGIN` | Text | Disarankan | Alamat asal aplikasi, misalnya `https://username.github.io`. Hanya domain, **tanpa** nama repositori dan **tanpa** garis miring di akhir. Jika kosong, semua asal diizinkan |
| `MAX_IMAGES` | Text | Tidak | Maksimal foto per permintaan. Bawaan 5 |
| `MAX_BODY` | Text | Tidak | Batas ukuran permintaan dalam byte. Bawaan 4200000 |
| `DEVICE_LIMIT` | Text | Tidak | Maksimal proses foto per HP per hari. `0` atau kosong berarti tanpa batas (mode uji coba, hanya menghitung). Perlu `DB` atau `KV` |
| `GLOBAL_LIMIT` | Text | Tidak | Maksimal proses foto per hari untuk semua HP. Disarankan sekitar 80% dari kuota harian model. `0` atau kosong berarti tanpa batas |
| `IP_LIMIT` | Text | Tidak | Batas harian per alamat IP. Bawaan mati |
| `MIN_INTERVAL` | Text | Tidak | Jeda minimal antar proses foto per HP, dalam detik. `0` atau kosong berarti tanpa jeda |
| `ADMIN_KEY` | Secret | Tidak | Kunci pengelola untuk mengambil statistik (`tools/statistik.html`) |
| `DB` | Binding D1 | Disarankan | Penyimpanan hitungan pemakaian (akurat) |
| `KV` | Binding KV | Alternatif | Penyimpanan hitungan pemakaian (perkiraan). Dipakai jika `DB` tidak ada |
| `ACCESS_CODE` | Secret | Tidak | Kode akses yang dicek lewat header `X-Access-Code`. **Aplikasi bawaan tidak mengirim kode**, jadi biarkan kosong. Jika terisi, semua permintaan ditolak (401) |

### Alternatif: lewat Wrangler (CLI)

```bash
npm install -g wrangler
wrangler login
mkdir spkrt-gemini && cd spkrt-gemini
cp /path/ke/worker/worker.js ./worker.js
```

Buat `wrangler.toml`:

```toml
name = "spkrt-gemini"
main = "worker.js"
compatibility_date = "2026-10-25"

[vars]
GEMINI_MODEL = "NAMA-MODEL"
ALLOWED_ORIGIN = "https://username.github.io"
MAX_IMAGES = "5"
DEVICE_LIMIT = "0"        # isi setelah masa uji coba
GLOBAL_LIMIT = "0"
MIN_INTERVAL = "0"

# Opsional: hitungan pemakaian (pilih salah satu)
# [[d1_databases]]
# binding = "DB"
# database_name = "spkrt-usage"
# database_id = "ID_D1_ANDA"
#
# [[kv_namespaces]]
# binding = "KV"
# id = "ID_KV_ANDA"
```

Lalu:

```bash
wrangler secret put GEMINI_KEY   # tempel key saat diminta
wrangler deploy
```

### Uji Worker dari terminal

```bash
curl -s -X POST https://spkrt-gemini.<subdomain>.workers.dev \
  -H "Origin: https://username.github.io" \
  -H "Content-Type: application/json" \
  -d '{"mode":"ping"}'
# hasil yang benar: {"ok":true}
```

## Langkah 3: Hubungkan aplikasi ke Worker

Edit `config.js`:

```js
const CFG = { proxy: 'https://spkrt-gemini.<subdomain>.workers.dev' };
```

Selama masih berisi `GANTI-INI`, tombol baca foto menampilkan pesan "Layanan belum diatur". Pastikan `ALLOWED_ORIGIN` di Worker sama dengan `https://username.github.io`.

## Langkah 4: Uji di HP

1. Buka alamat Pages di Chrome saat ada internet.
2. Menu ⋮ → **Tambahkan ke layar utama**.
3. Buka **Scan daftar**. Kartu **Informasi layanan baca foto** menampilkan batas dan sisa kuota bila Worker terhubung.
4. Coba satu foto nota atau tulisan tangan.

### iPhone

Buka alamat aplikasi dengan **Safari** (browser lain di iPhone tidak bisa memasang), ketuk Bagikan, pilih Tambah ke Layar Utama, lalu Tambah. Selalu buka dari ikon di layar utama, karena data situs yang hanya dibuka di tab Safari bisa dihapus iOS setelah sekitar 7 hari tidak dibuka. iOS yang disarankan: 15 ke atas. Pengujian iPhone dilakukan dengan emulasi di Chromium, jadi uji di satu iPhone asli sebelum dibagikan.

## Menjalankan di komputer sendiri

Service worker hanya aktif di `localhost` atau HTTPS, jadi gunakan server lokal:

```bash
cd folder-aplikasi
python3 -m http.server 8000
# buka http://localhost:8000
```

Agar baca foto bisa diuji dari alamat lokal, ubah sementara `ALLOWED_ORIGIN` di Worker menjadi `http://localhost:8000`, atau kosongkan variabel itu selama pengujian.

## Versi dan pembaruan aplikasi

Penomoran: `1.0` rilis final, `1.x` penambahan fitur kecil, `1.x.y` perbaikan kecil.

Setiap rilis, **semua** penanda versi berikut harus dinaikkan bersama. Bila ada yang tertinggal, aplikasi menolak jalan dengan pesan "versi file tidak sama" dan mengatur ulang cache.

| Lokasi | Yang diubah |
|---|---|
| `app.js` baris awal | `const APP_VER='1.1'` |
| `app.js` baris awal | Pemeriksaan `window.__core!=='1.1'` |
| `core.js` | `window.__core='1.1'` |
| `index.html` | Semua `?v=1.1` pada tag skrip dan stylesheet |
| `sw.js` | Nama cache `spkrt-v1.1` |
| `news.json` | Kolom `"v"` harus sama dengan `APP_VER`, lalu isi daftar perubahan |

Setelah mengunggah, pengguna membuka Pengaturan → **Periksa pembaruan** → **Muat ulang**. Pemeriksaan otomatis juga berjalan beberapa detik setelah aplikasi dibuka. Pop-up "Baru di versi X" muncul sekali bila `news.json` sesuai versi. Bila HP tidak berubah: tutup aplikasi sepenuhnya lalu buka lagi, dan sebagai cara terakhir hapus data situs di pengaturan browser (ini juga menghapus favorit dan data responden, jadi backup dulu).

`sw.js` mengunduh berkas inti dengan `cache:'reload'`, dan memuat daftar berkas yang di-cache. Bila menambah berkas skrip baru, tambahkan ke daftar itu.

## Data master

### Pembaruan dari pusat (otomatis)

Aplikasi mengambil `data/versi.json` saat dibuka. Bila hash-nya berbeda, aplikasi mengunduh `data/master.json`, memeriksanya, menampilkan ringkasan perubahan, lalu memakainya setelah muat ulang. Data baru hanya dipakai bila lolos pemeriksaan: format kode benar, kualitas minimal 30.000, dan komoditas minimal 90% dari data bawaan. Bila tidak, data lama tetap dipakai.

Di sisi repositori, `tools/konversi_master.py` menolak database yang terpotong, terlalu besar (lebih dari 60 MB setelah dibuka), atau jumlah komoditas dan kualitasnya berubah jauh dari data sekarang (lebih dari 10% dan 20%). Perubahan besar yang memang benar diterima dengan menjalankan workflow dengan opsi **Terima perubahan besar**. Lihat `tools/PANDUAN-UPDATE-MASTER.md`.

Format `data/master.json`: kelompok `[kd, nama]`; subkelompok `[kd, kd_kelompok, nama]`; kelas `[kd, kd_subkel, nama]`; komoditas `[kd, kd_kelas, nama]`; kualitas `[kd 10 digit, kd_komoditas, nama, satuan]`.

### Data bawaan (`data.js`)

```js
const D = {
  G: { "01": "NAMA KELOMPOK" },            // kelompok (2 digit)
  S: { "011": "NAMA SUBKELOMPOK" },        // subkelompok (kelompok + 1 digit)
  K: { "0111": "NAMA KELAS" },             // kelas (subkelompok + 1 digit)
  C: [                                     // komoditas (kelas + 3 digit)
    ["0111001", "BERAS", [["001", "77"], ["002", "99"]]]   // [kode, nama, [[kode kualitas, nama kualitas], ...]]
  ]
};
```

Kode lengkap adalah kode komoditas (7 digit) ditambah kode kualitas (3 digit). `desc.js` berisi `const DESC = { "01": "teks cakupan", "121": "..." }`, kuncinya kode kelompok atau subkelompok. Data bawaan diekstrak dari PDF Buku 5 Master. Hasil ekstraksi bisa memuat nama panjang yang terpotong atau tergabung, jadi periksa terhadap sumber resmi sebelum dipakai untuk pekerjaan penting.

### Satuan standar (`satuan.js`)

```js
window.SAT = {};
(function(g){for(const u in g)for(const c of g[u].split(" "))SAT[c]=u})({
  "Kilogram": "0111001 0111003 ...",     // satuan: kode komoditas 7 digit dipisah spasi
  "Botol (140 ml)": "..."
});
```

Isinya dari kolom [14] kuesioner VPKRT27-LK. Label hanya ditampilkan untuk kelompok 01 dan 10. Komoditas yang tidak ada di `satuan.js` diberi label "Belum ada satuan standar". Komoditas baru dari data pusat otomatis masuk kategori itu sampai ditambahkan secara manual.

## Alat bantu

Semua kode alat bantu ada di `probing.js`, dimuat saat menu dibuka.

- **Aturan probing**: konstanta `RL0` berisi baris `[pemicu, jenis, pertanyaan, [kode komoditas], catatan]`. Jenis `H` untuk kuesioner VPKRT-HR dan `B` untuk VPKRT-BL. `pemicu` mengacu ke `TRG` (misalnya `BASE` untuk semua rumah tangga, `BAYI`, `PRP`). Catatan yang memuat "Belum ada kode" atau "Cek Buku 5" menampilkan tanda peringatan. Kode yang dipakai harus ada di master.
- **Kewajaran konsumsi**: konstanta `WJ` memuat Lampiran 1 Pedoman Pemeriksaan Dokumen. Baris berbentuk `[no, kode COICOP, nama, satuan, maksimum per kapita per minggu, huruf kelompok]`. Kelompok A (padi-padian), B (umbi-umbian), dan H (buah-buahan) punya batas gabungan sub kelompok.
- **Kalkulator konversi**: menghitung harga per satuan standar (harga ÷ konversi) dan jumlah dalam satuan standar (jumlah × konversi). Isiannya tidak disimpan.
- **Data responden** hanya di `localStorage` HP. Backup dan restore memakai berkas berkata sandi. Tidak ada data yang dikirim ke server.

## Referensi Ikan

Data dikelola di Excel (kolom ID, Habitat, Kategori, Nama Indonesia (utama), Nama Indonesia lain, Nama ilmiah, Nama Inggris, Ukuran maks, Ukuran umum, Nama lokal, Komoditas master). Setelah mengubah Excel, buat ulang `ikan.js`:

```bash
pip install openpyxl
python3 tools/build_ikan.py daftar_referensi_ikan.xlsx ikan.js
```

Ketentuan kolom:

- **ID** menghubungkan baris dengan foto `ikan/<ID>.webp`. Jangan diubah. Baris baru membutuhkan foto baru dengan ID yang sama.
- **Habitat**: kata "tawar" berarti air tawar, selain itu dianggap laut.
- **Kategori**: `ikan`, `krustasea`, atau `moluska`.
- **Nama lain** dan **Nama lokal**: pisahkan dengan titik koma. Nama lokal ikut dicari.
- **Komoditas master**: tulis kode komoditas 7 digit di awal, misalnya `0113025 IKAN KERAPU`. Beberapa dipisah titik koma.

**Saran kode SPKRT.** Halaman detail ikan menyarankan komoditas di master (kelas 0113) secara otomatis. Urutan pencocokan: nama Indonesia, nama Inggris, ikan sejenis (genus yang sama), nama lokal, lalu yang hanya mirip. Bila master punya kualitas khusus untuk jenis itu, kode kualitasnya ikut disarankan. Kolom **Komoditas master** di Excel, bila diisi, didahulukan. Logikanya ada di `core.js` (fungsi `fishSuggest`). Di Scan daftar, baris yang tidak cocok ke master tetapi dikenali sebagai ikan memakai saran yang sama.

Foto dikecilkan ke lebar 560 px (WebP) dan di-cache agar bisa dibuka tanpa internet. Setelah mengubah data atau foto, naikkan versi (lihat bagian Versi), dan perbarui daftar foto di `sw.js` bila ada foto baru.

## Kamus istilah (`kamus.js`)

`kamus.js` memuat pasangan `[istilah, nama baku]` yang dipakai `fixToks` di `core.js` sebelum pencocokan. Hasil pencocokan lewat kamus dibatasi skor 0,80 (sedang) dan ditandai "Kata dikoreksi". Entri yang sama dengan dirinya (mis. `daun singkong`) melindungi frasa dari penggantian. Nama baku harus ada di Buku 5 Master. Kamus tidak diisi pengguna, hanya diubah pengelola kode.

## Batas pemakaian Baca foto

Baca foto memakai kuota gratis Gemini yang dipakai bersama semua pengguna, jadi perlu batas. Setiap HP membuat ID acak (tanpa nama) yang disimpan di browser dan dikirim lewat header `X-Device-Id`. Worker menghitung pemakaian per HP dan total harian, memakai "hari" menurut zona waktu Pasifik karena kuota Gemini pulih pukul 00.00 waktu Pasifik.

Alur yang disarankan:

1. **Uji coba**: pasang `DB` (atau `KV`) dan `ADMIN_KEY`, biarkan `DEVICE_LIMIT`, `GLOBAL_LIMIT`, dan `MIN_INTERVAL` kosong. Worker hanya menghitung.
2. Setelah 2–3 hari, buka `tools/statistik.html` di komputer, isi alamat Worker dan `ADMIN_KEY`, lalu lihat jumlah proses, HP aktif, serta median, p90, dan maksimum pemakaian per HP. Panel kedua menghitung batas yang disarankan.
3. Isi `DEVICE_LIMIT`, `GLOBAL_LIMIT`, dan `MIN_INTERVAL` di Worker (tanpa mengubah aplikasi). Pastikan batas per HP tidak lebih kecil dari p90 hasil uji coba.
4. Setelah batas aktif, aplikasi menampilkan sisa kuota per HP, dan pesan berisi perkiraan jam pulih saat batas atau kuota habis.

Statistik lewat terminal:

```bash
curl -s -X POST https://spkrt-gemini.<subdomain>.workers.dev \
  -H "X-Admin-Key: KUNCI_PENGELOLA" -H "Content-Type: application/json" \
  -d '{"mode":"stats","days":3}'
```

ID HP tidak mengidentifikasi orang, tetapi menghapus data browser membuat HP dihitung sebagai perangkat baru. Karena itu batas global dan batas per IP tetap berguna sebagai pengaman tambahan.

## Kontrak API Worker

`POST` ke alamat Worker, `Content-Type: application/json`.

| Permintaan | Hasil sukses |
|---|---|
| `{"mode":"ping"}` | `{"ok":true}` |
| `{"mode":"info"}` | `{"ok":true,"info":{"max":5,"device":2,"interval":30},"usage":{...}}`. Tidak memakai kuota Gemini. Dipakai layar Scan untuk menampilkan informasi layanan |
| `{"mode":"ocr","images":["<base64 JPEG>", ...]}` | `{"items":["beras IR 64","minyak goreng", ...]}` |

Foto dikirim sebagai base64 JPEG (aplikasi memperkecilnya ke sisi terpanjang 1600 px di browser). Kode galat:

| Kode | Arti |
|---|---|
| 400 | Jumlah foto kosong atau melebihi `MAX_IMAGES` |
| 401 | `ACCESS_CODE` terisi dan header tidak cocok |
| 403 | Header `Origin` tidak sama dengan `ALLOWED_ORIGIN` |
| 413 | Satu foto terlalu besar |
| 429 | Batas per HP tercapai (`batas perangkat`), batas global tercapai (`kuota layanan`), terlalu cepat (`jeda`, dengan `retryAfter` detik), atau kuota Gemini habis (`gemini`). Body JSON memuat `reset` (waktu pulih, milidetik epoch) |
| 500 | `GEMINI_KEY` atau `GEMINI_MODEL` belum diatur |
| 502 | Gemini gagal atau hasilnya tidak terbaca |

## Pemecahan masalah

| Gejala | Kemungkinan penyebab dan solusi |
|---|---|
| "Layanan belum diatur" | `config.js` belum berisi alamat Worker |
| 403 Akses ditolak | `ALLOWED_ORIGIN` tidak persis sama dengan alamat asal aplikasi (periksa `https`, tanpa jalur repositori, tanpa garis miring akhir) |
| 401 Akses ditolak | Variabel `ACCESS_CODE` masih ada di Worker. Hapus |
| 429 Batas penggunaan | `DEVICE_LIMIT`, `GLOBAL_LIMIT`, jeda, atau kuota Gemini tercapai. Aplikasi menampilkan perkiraan jam pulih |
| 502 Layanan bermasalah | Nama model salah atau sudah dihapus Google, key salah, atau Gemini sedang bermasalah. Periksa `GEMINI_MODEL` |
| Galat CORS di konsol browser | Worker belum dipasang, alamat di `config.js` salah, atau `ALLOWED_ORIGIN` tidak cocok |
| Layar kosong dan pesan "versi file tidak sama" | Ada penanda versi yang belum dinaikkan bersama (lihat bagian Versi). Aplikasi mengatur ulang cache sendiri, perbaiki berkasnya lalu unggah ulang |
| Tampilan aplikasi masih versi lama | Cache belum diperbarui. Naikkan versi, unggah, lalu Periksa pembaruan atau tutup dan buka lagi |
| Workflow pembaruan data merah | Baca pesan di langkah "Ubah database ke data app" dan bagian pemecahan masalah di `tools/PANDUAN-UPDATE-MASTER.md` |
| Foto HEIC gagal diproses | Browser di HP itu tidak bisa membaca HEIC. Ubah foto ke JPG atau PNG. Untuk Android, taruh berkas `heic2any.min.js` (opsional) satu folder dengan `app.js`. Di iPhone, HEIC dikonversi sendiri oleh iOS |

## Keamanan dan privasi

- Pemeriksaan `Origin` di Worker hanya melindungi dari browser. Program di luar browser bisa memalsukan header itu. Pasang `DB` (atau `KV`) dan atur `DEVICE_LIMIT` serta `GLOBAL_LIMIT`, pantau kuota di AI Studio, dan ganti key bila dicurigai bocor.
- Semua pengguna berbagi satu kuota Gemini. Kuota gratis kecil dan bisa berubah.
- Aplikasi memakai Content-Security-Policy yang ketat (`script-src 'self'`) dan menulis ulang semua teks dinamis dengan escape. Aplikasi tidak memuat pustaka dari internet.
- Data responden (nama, SLS, profil) hanya di browser HP dan tidak dikirim ke server. Backup dikunci kata sandi, dan kata sandi yang hilang tidak bisa dipulihkan. Hapus data responden bila pendataan selesai.
- Token GitHub untuk pembaruan data hanya berlaku untuk repositori kotak masuk, bukan repositori aplikasi. Token tidak disimpan oleh bookmarklet. Bila bocor, hapus di GitHub dan buat baru.
- Repositori Public membuat semua file, termasuk data master, dapat diunduh siapa saja. Pastikan Anda berhak menerbitkan data tersebut.
- Foto responden atau data pribadi sebaiknya tidak difoto. Hasil baca foto selalu perlu diperiksa manual.

## Sumber data dan lisensi

Data berasal dari Buku 5 Master Kode Komoditas dan Kualitas SPKRT 2027, kuesioner VPKRT27-LK dan KK, dan Pedoman Pemeriksaan Dokumen (Lampiran 1). Hak atas data tetap pada penerbit aslinya. Proyek ini hanya menyajikan ulang data tersebut untuk memudahkan pencarian dan pencacahan.

Ikon berasal dari Font Awesome Free (lisensi ikon CC BY 4.0), dan aplikasi menampilkan atribusi "Icon by fontawesome.com" di menu samping. Gaya komponen meniru pola daisyUI (MIT) dengan CSS sendiri, tanpa memuat pustaka dari internet agar tetap jalan offline.
