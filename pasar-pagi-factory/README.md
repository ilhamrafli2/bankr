# MUSE Game & 3D Asset Factory — Autonomous Business Operator

Operator bisnis digital modal **Rp0**: riset → pilih → bangun → uji → publish → pasarkan → pantau → optimasi → ulangi.

## Aturan keras
- Tanpa kartu/saldo user, tanpa API berbayar, tanpa iklan, tanpa gas, tanpa trial yang berubah berbayar.
- Tanpa spam, trafik palsu, review palsu, atau klaim pendapatan sebelum transaksi terkonfirmasi.
- Disclosure jujur: produk dibuat dengan pipeline AI-assisted procedural, di-QA sebelum listing.
- Berhenti hanya pada tindakan pemilik akun: login/OTP, KYC/tax interview, persetujuan hukum, payout/penarikan, identitas.
- GitHub: user pernah menolak GitHub (2026-12-17). Repo lokal git disiapkan; push ke GitHub hanya bila user mengizinkan ulang secara eksplisit. Hosting situs memakai Cloudflare (sudah terhubung, free tier).

## Struktur
- `products/` — produk jadi + zip siap listing
- `ops/` — riset pasar, listing copy, rencana marketing, owner actions, operator script
- `site/` — halaman produk publik (Cloudflare Worker)
- `data/` — state bisnis (produk, penjualan, pendapatan aktual, biaya)
- `logs/` — log operasi & self-healing

## Produk
1. **Morning Market — Cozy Southeast Asian Street Market Pack** (3D low-poly, GLB/OBJ)
2. **Morning Market Rush** (game HTML5, demo funnel + produk berbayar/PWYW)
3. Bundle keduanya.

## Marketplace target
- itch.io — utama (share default 10% + processing, payout min $5, tax interview pemilik)
- Gumroad — sekunder via connector Muse (10% + $0.50 direct; 30% Discover)
- Fab — tahap lanjut (88% share, payout min $100, review)
- PlayDrop — distribusi game browser (gratis)

## Status jujur
Pendapatan aktual dicatat hanya dari transaksi terkonfirmasi di `data/state.json`.
Angka awal: penjualan 0, pendapatan $0, biaya Rp0.
