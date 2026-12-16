# QA Report — Pasar Pagi: Market Rush

Tanggal uji: 2026-12-17 (WIB). Semua hasil di bawah adalah hasil nyata dari perintah yang dijalankan, bukan klaim.

## Cara uji

1. **Sintaks JS**: ekstrak blok `<script>` dari `index.html` ke file temp, lalu `node --check`.
2. **Harness logika** (`qa_test.js`, Node v24): memuat script asli dari `index.html` di bawah fake-DOM minimal, lalu menjalankan jalur kode asli lewat handler klik yang tertangkap (tombol Start, Serve, Pause, Resume) serta fungsi murni (`basketMatches`, `computeReward`, `makeOrder`, `freshState`). Jalankan ulang dengan `node qa_test.js`.
3. **Server lokal**: `python3 -m http.server` + `curl`, bandingkan file tersaji dengan file asli (`cmp`).
4. **Cover**: dibuat prosedural dengan PIL (`make_cover.py`), dimensi diverifikasi dengan PIL, dan gambar dibaca/diperiksa visual (2x iterasi: glyph bintang tofu dan pill tagline yang menyempit diperbaiki).
5. **Self-contained**: harness memeriksa tidak ada URL `http(s)://`, tidak ada `<script src>`, `<link href>`, atau `<img>` di `index.html`.

## Hasil nyata

```
SYNTAX OK
PASS self-contained: no external URLs/tags
PASS script loads under fake DOM, 10 items: chili,tomato,banana,egg,fish,bread,coffee,melon,mango,corn
PASS basketMatches: exact/missing/over/extra/empty
PASS computeReward math: {"base":24,"patienceBonus":12,"comboBonus":6,"coins":42,"score":495}
PASS makeOrder bounds: 1000 seeded orders across days 1-8
PASS difficulty scaling: day1 target=300 time=92s -> day3 target=440 time=84s
PASS start button -> day 1, first order generated, customer assigned
PASS perfect serve: coins>0 score>0 combo=1, +2s time bonus
PASS wrong serve: combo reset, -5s penalty, coins unchanged
PASS empty-basket serve: no penalty
PASS pause/resume overlay
PASS balance sim: day-1 target 300 reached in 7 perfect serves (326 coins) — feasible in 92s
ALL QA CHECKS PASSED

HTTP 200, 29555 bytes; served file identical to index.html (cmp)
cover.png     1260x630 RGB
thumbnail.png  630x500 RGB
```

Catatan balance: simulasi awal menunjukkan target hari-1 lama (155 koin) tercapai hanya dalam 4 serve sempurna — terlalu mudah. Target dinaikkan menjadi `230 + 70*hari` (hari-1 = 300 koin ≈ 7 serve sempurna dalam 92 detik), lalu harness dijalankan ulang dan lolos.

## Yang TIDAK teruji / kendala jujur

- **Tidak ada screenshot browser**: mesin ini tidak punya Chromium/Chrome/Playwright yang terpasang (`which` kosong), jadi tampilan game di browser sungguhan dan console browser tidak bisa diverifikasi langsung. Sebagai gantinya: sintaks dicek, seluruh jalur logika utama dieksekusi di Node, dan cover diperiksa visual. Disarankan membuka `index.html` sekali di browser/HP sebelum listing untuk cek visual final (terutama rendering emoji per platform).
- Audio WebAudio tidak bisa didengar di lingkungan ini; kode audio defensif (try/catch, mute tersimpan) dan tidak menghalangi gameplay bila AudioContext tidak tersedia — jalur ini ikut teruji karena harness berjalan tanpa AudioContext.
- `localStorage` diuji lewat stub di harness; di browser nyata dipakai untuk best score + preferensi mute, dengan try/catch bila diblokir (mis. mode privat).
- Belum dipublikasikan ke marketplace mana pun; tidak ada klaim penjualan/pendapatan.

## File

| File | Ukuran | Isi |
|---|---|---|
| `index.html` | 29.555 B | Game lengkap single-file (CSS+JS inline, offline) |
| `README.md` | 3.159 B | Cara main, kontrol, fitur, lisensi MIT, disclosure AI |
| `cover.png` | 116.756 B | Cover 1260×630 untuk itch.io |
| `thumbnail.png` | 60.117 B | Thumbnail 630×500 |
| `qa_test.js` | 6.639 B | Harness QA Node (tidak masuk zip) |
| `make_cover.py` | 6.090 B | Generator cover PIL (tidak masuk zip) |
| `../pasar-pagi-game.zip` | lihat laporan | `index.html` + `README.md` + `cover.png` |
