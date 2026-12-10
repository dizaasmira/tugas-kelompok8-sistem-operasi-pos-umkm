# pos-umkm-k6

Simulator terminal kasir (Point of Sale) ringan untuk UMKM, dibuat sebagai artefak **Tugas Kelompok K-6: Kajian SO Mobile dan Embedded** pada mata kuliah Sistem Operasi (USA-WP2260110), Kelas D.

Layanan ditulis dengan pustaka standar Python 3 (tanpa dependensi tambahan dan tanpa basis data eksternal), sehingga cocok untuk meniru perangkat embedded dengan sumber daya terbatas.

## Persyaratan

- Linux (diuji pada Ubuntu 26.04.1 LTS, kernel 7.0.0-44-generic, RAM 1,6 GiB)
- Python 3
- `curl` untuk mencoba endpoint

## Cara menjalankan

```bash
git clone https://github.com/dizaasmiranda/pos-umkm-k6.git
cd pos-umkm-k6
chmod 750 pos_kasir.py
nohup python3 pos_kasir.py > pos.log 2>&1 &
```

Layanan mendengarkan pada port **8090**. Untuk menghentikannya: `pkill -f pos_kasir.py`.

## Endpoint

| Metode | Path | Fungsi |
|--------|------|--------|
| GET | `/pos/status` | Informasi perangkat, kernel, host, PID, pengguna aktif, dan jumlah transaksi |
| GET | `/pos/katalog` | Daftar barang dan harga |
| POST | `/pos/beli` | Mencatat transaksi (JSON: `kode`, `qty`) |
| GET | `/pos/transaksi` | Riwayat transaksi dan omzet hari ini |

## Contoh penggunaan

```bash
curl -s http://localhost:8090/pos/status
curl -s -X POST http://localhost:8090/pos/beli \
  -H "Content-Type: application/json" -d '{"kode":"BRG01","qty":2}'
curl -s -X POST http://localhost:8090/pos/beli \
  -H "Content-Type: application/json" -d '{"kode":"BRG04","qty":3}'
curl -s http://localhost:8090/pos/transaksi
```

Hasil yang diharapkan: TRX-001 (Rp144.000), TRX-002 (Rp75.000), dan `omzet_hari_ini` Rp219.000.

## Ringkasan hasil pengukuran

Diukur pada VM srv-toko-250660121024 saat layanan idle:

| Item | Hasil |
|------|-------|
| Proses | PID 2937, pengguna `mhs` |
| RSS / VSZ | 19.940 KB (19,47 MiB) / 33.368 KB (32,59 MiB) |
| Memori sistem | total 1,6 GiB, available 1,2 GiB, swap terpakai 0 B |

Bukti lengkap ada di folder [`docs/`](docs) dan [`logs/pengujian.log`](logs/pengujian.log).

## Struktur repositori

```
pos-umkm-k6/
├── pos_kasir.py          # kode layanan POS
├── logs/pengujian.log    # log pengujian dan observasi sistem
├── docs/                 # tangkapan layar bukti (Gambar 5.1 - 5.4)
├── .gitignore
└── README.md
```

## Keterbatasan

- Server memakai `socketserver.TCPServer` sehingga melayani satu permintaan pada satu waktu.
- Transaksi hanya disimpan di memori dan hilang saat proses berhenti.
- Server mendengarkan di `0.0.0.0`; untuk penggunaan nyata batasi akses lewat firewall atau ubah ke `127.0.0.1`.

## Kelompok

Kelas D, Kelompok D-UMKM, Program Studi S1 Informatika, Universitas Sebelas April.

- Diza Asmiranda Subianto
- Naya Naira Zahra
- Muhammad Rizky Zamzami

Dosen pengampu: Muhammad Agreindra Helmiawan, S.Kom., M.T
