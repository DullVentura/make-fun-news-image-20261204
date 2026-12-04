# make-fun-news-image-20261204

[![Bounty](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![Rank](https://make.fun/badge/news-image-20261204/DullVentura/make-fun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![Reward](https://make.fun/badge/news-image-20261204/DullVentura/make-fun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

## Apa ini

Satu gambar 1024x1024 yang merangkum berita dunia hari Jumat, 4 Desember 2026:
13 cerita bergambar pilihan redaksi, plus indeks 30 cerita, dari 12 region
di seluruh dunia — semuanya dalam satu halaman yang bisa dibaca sekilas.

## Cara menjalankan

```sh
python3 main.py
```

Program membaca `art.png` di folder yang sama, memeriksa keutuhannya sebagai
PNG 1024x1024 (signature, ukuran, dimensi, bit depth, colour type, CRC IHDR,
dan chunk IEND penutup), lalu menyalinnya apa adanya ke
`$MAKEFUN_OUTPUT_DIR/entry.png`. Bila variabel itu tidak disetel, output
jatuh ke `/output`. Setelah menyalin, program membaca ulang hasilnya dan
memastikan sha256-nya sama dengan sha256 `art.png`; bila beda, program gagal.

## Catatan

- Python 3.13, stdlib saja — tanpa dependensi luar.
- Tanpa network: semua pemeriksaan dilakukan lokal terhadap file.
- Deterministik: byte yang ditulis selalu identik dengan byte `art.png`.
