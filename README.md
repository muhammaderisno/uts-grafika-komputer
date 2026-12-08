# Village Life - Kehidupan Pedesaan

Proyek animasi 2D bertema suasana desa, dibuat dengan Python untuk mata kuliah Grafika Komputer.

**Nama:** [M.ERISNO] | **NIM:** [2455201004] | **Prodi:** [Ilmu komputer Universitas Nahdlatul Ulama Blitar]

## Deskripsi dan Tujuan

Animasi menampilkan kehidupan desa di pagi hari: petani berjalan membawa cangkul, traktor menarik gerobak jerami, sapi dan ayam di padang ternak, rumah dengan cerobong berasap, pohon dan padi yang bergoyang tertiup angin, serta sungai dengan perahu dan bebek. Kekuatan angin berubah-ubah dan memengaruhi pohon, padi, awan, daun, dan asap.

Tujuan proyek:
- Menerapkan konsep dasar grafika komputer secara langsung tanpa fungsi gambar siap pakai untuk bentuk utamanya.
- Membuat animasi dengan banyak objek bergerak yang tersusun rapi.
- Menunjukkan penggunaan transformasi geometri, algoritma garis dan lingkaran, serta Z-order dalam satu adegan.

## Konsep Grafika Komputer yang Digunakan

| Konsep | Penerapan |
|---|---|
| Sistem koordinat dan representasi objek 2D | Semua objek digambar sebagai titik/piksel pada layar 960 x 600 |
| Algoritma garis Bresenham | Sinar matahari, sayap burung, jari-jari roda, gelombang sungai, tepi poligon |
| Algoritma lingkaran Midpoint dan poligon | Matahari, awan, roda, tajuk pohon, asap; poligon untuk rumah, traktor, petani, sapi |
| Transformasi geometri 2D | Lihat bagian berikutnya |
| Animasi 2D | Loop frame, pengaturan FPS, pergerakan objek |
| Pemodelan dan komposisi objek 2D | Petani, traktor, sapi, dan rumah disusun dari bentuk dasar (persegi, segitiga, lingkaran, garis) |
| Layering, scene composition, dan Z-order | Langit, matahari, awan, burung, tanah, pohon/rumah, padi, sungai, tokoh/hewan, ilalang, asap, HUD |

## Transformasi dan Teknik Animasi

**Transformasi geometri**
- **Translasi:** gerak utama traktor, petani, sapi, ayam, awan, dan burung.
- **Rotasi:** pohon bergoyang, roda berputar, kaki petani melangkah, perahu oleng.
- **Scaling:** matahari berdenyut, rumah dan sapi kedua dibuat lebih kecil.
- **Refleksi:** hewan dan petani berbalik arah, sayap kanan burung dari cermin sayap kiri, tombol `M` membalik arah traktor.

**Teknik animasi**
- Loop animasi berbasis frame: perbarui posisi, gambar ulang dari belakang ke depan, lalu tunggu sesuai FPS. Mengubah FPS langsung mengubah kecepatan animasi.
- Gerak bolak-balik berkecepatan tetap untuk petani, sapi, ayam, dan bebek.
- Gelombang sinus untuk goyangan angin dan aliran sungai.
- Sistem partikel sederhana untuk asap dan daun yang melayang.
- Putaran roda dihitung dari jarak tempuh dibagi jari-jari, sehingga menggelinding tanpa selip.

## Library yang Digunakan

- **Python** 3.8 atau lebih baru
- **pygame**, hanya untuk membuat jendela, loop utama, dan menampilkan piksel
- Modul bawaan Python: `math`, `random`, `sys`

Algoritma Bresenham, Midpoint Circle, dan semua fungsi transformasi ditulis sendiri di dalam `village_life.py`. Ratusan batang padi dan sebagian latar statis memakai primitif pygame agar FPS tetap lancar.

## Cara Menjalankan

1. Pastikan Python sudah terpasang.
2. Pasang library:
   ```
   pip install -r requirements.txt
   ```
   atau `pip install pygame`
3. Jalankan program:
   ```
   python village_life.py
   ```

**Menjalankan lewat Thonny**
1. Buka Thonny, lalu pilih menu **Tools → Manage packages**.
2. Cari `pygame`, klik **Install**, tunggu sampai selesai.
3. Buka file `village_life.py`, lalu klik tombol **Run** (ikon segitiga hijau) atau tekan `F5`.

**Catatan aset:** proyek ini tidak memakai file gambar atau aset eksternal. Semua objek digambar lewat kode, sehingga program langsung berjalan tanpa folder aset.

**Kontrol**

| Tombol | Fungsi |
|---|---|
| Panah atas / bawah | Naikkan / turunkan FPS |
| Panah kiri / kanan | Kurangi / tambah kekuatan angin |
| Spasi | Jeda / lanjut |
| M | Balik arah traktor (refleksi) |
| Esc | Keluar |

## Video Presentasi

[Tautan video YouTube]
