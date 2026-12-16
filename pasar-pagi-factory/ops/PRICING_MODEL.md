# Pricing Model — Morning Market (konservatif, bukan janji pendapatan)
Asumsi fee dari MARKET_RESEARCH.md §4. Semua angka USD, sebelum pajak penghasilan pribadi & sebelum withholding (lihat catatan). Biaya produksi Rp0; satu-satunya biaya platform potensial: fee verifikasi pajak itch satu kali $3 (dipotong dari earnings, bukan kartu di muka — verifikasi saat onboarding).

## Net per penjualan
### itch.io (share default 10%, prosesor $0.30 + 2.9%)
Rumus: net = harga − 10% − $0.30 − 2.9%×harga
| Harga | itch 10% | Prosesor | Net |
|---|---|---|---|
| $3.99 (game supporter) | $0.40 | $0.42 | **$3.18** |
| $4.99 (pack launch) | $0.50 | $0.44 | **$4.05** |
| $7.99 (pack reguler) | $0.80 | $0.53 | **$6.66** |
| $9.99 (bundle) | $1.00 | $0.59 | **$8.40** |
Catatan: share bisa diturunkan seller (0–100%); model memakai default 10% agar konservatif. Withholding 30% berlaku bila tax interview/TIN tidak valid — pada skenario itu net $4.05 menjadi ~$2.83 sebelum payout. Urus tax interview dulu (OWNER_ACTIONS).

### Gumroad bundle $9.99 / launch $7.99
Direct: fee 10%+$0.50, prosesor 2.9%+$0.30 di atasnya. Discover: 30% flat (termasuk prosesor), tapi Discover baru terbuka setelah saldo $100 dari penjualan asli + review risiko.
| Harga | Direct net | Discover net |
|---|---|---|
| $7.99 | 7.99−0.80−0.50−0.53 = **$6.16** | **$5.59** |
| $9.99 | 9.99−1.00−0.50−0.59 = **$7.90** | **$6.99** |
Payout Gumroad min $100, hold 7 hari, payout PayPal kena 2% bila bank tidak tersedia.

### Fab Personal $14.99 / Professional $29.99
88% dari jumlah setelah pajak penjualan, fee prosesor, diskon, fraud. Net riil bukan 88% harga stiker. Contoh seller retrospective: $49.99 → $40.50–42.80 diterima (≈81–86%). Model konservatif memakai **83% harga stiker** sebagai estimasi: Personal ≈ **$12.44**, Professional ≈ **$24.89**, sale 30% ($10.49) ≈ **$8.71**. Ini estimasi, bukan tarif resmi. Payout min $100, ~30 hari setelah akhir bulan.

## Berapa penjualan untuk $50 / $100 pertama (net, sebelum withholding)
| Kanal/harga | Net/unit | Unit ke $50 | Unit ke $100 |
|---|---|---|---|
| itch pack launch $4.99 | $4.05 | 13 | 25 |
| itch pack reguler $7.99 | $6.66 | 8 | 16 |
| itch bundle $9.99 | $8.40 | 6 | 12 |
| Gumroad bundle direct $9.99 | $7.90 | 7 | 13 |
| Gumroad Discover $9.99 | $6.99 | 8 | 15 |
| Fab Personal $14.99 (est.) | $12.44 | 5 | 9 |
| Game supporter $3.99 | $3.18 | 16 | 32 |

Ambang payout: itch $5 tercapai pada penjualan launch ke-2; Gumroad/Fab $100 butuh ±9–13 penjualan di kanal itu saja — jangan andalkan Fab/Gumroad untuk uang pertama.

## Skenario konservatif (ilustrasi perencanaan, BUKAN forecast)
- Skenario nol: 0 penjualan dalam 60 hari. Biaya Rp0, kerugian = waktu. Tindakan: evaluasi thumbnail/sampler/SEO sekali, jangan produksi pack #2 sebelum diagnosis (sesuai loop RESEARCH→…→OPTIMIZE).
- Skenario lambat: 1–3 penjualan/bulan campuran launch/bundle → $4–$25/bulan net itch. Payout itch mungkin, Gumroad/Fab belum.
- Skenario katalog bekerja: sampler + demo game membawa trafik stabil, 10 penjualan/bulan di harga reguler/bundle → ±$67–84/bulan net itch sebelum pajak. Ini mensyaratkan katalog >1 pack dan update devlog; bukan hasil satu listing.
Tidak ada skenario di atas yang dijanjikan. Pendapatan hanya dicatat saat transaksi terkonfirmasi & payout diterima.
