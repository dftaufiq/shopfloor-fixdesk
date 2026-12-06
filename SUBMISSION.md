# Bahan Submit — Infer-a-thon Track 1 (deadline: Senin 7 Des 2026, target submit 7 Des sore WIB)

## Yang disubmit
- **Proyek:** ShopFloor FixDesk — agen triage kerusakan mesin lantai produksi
- **Track:** 1 — Agentic Businesses in India
- **Repo (publik, MIT):** https://github.com/dftaufiq/shopfloor-fixdesk
- **Tim:** solo — dftaufiq (Dias Fajar Taufiq, teknisi maintenance mesin)

## Cara menunjukkan demo (untuk halaman submit / video)
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests   # 9 test, semua lulus
.venv/bin/python demo/run_demo.py                # 5 kasus, transkrip penuh + demo/results.json
```

Checklist demo wajib Track 1 — semua terpenuhi:
- [x] 5 kasus melintasi 3 format input (teks WhatsApp, voice note, foto OCR) + 2 bahasa (Inggris, Hinglish)
- [x] 1 referensi berantakan tercocokkan benar (kasus 2: "teesri wali badi machine jo plastic ke part banati hai" → INJ-1 → fix F-103)
- [x] 1 kasus tidak jelas di mana agen bertanya, bukan menebak (kasus 4 → ASK)
- [x] 1 kasus ditahan karena aturan (kasus 5 → HOLD, baterai Rs 14.500 > batas wewenang teknisi Rs 10.000)
- [x] Output akhir terstruktur (JSON per kasus di demo/results.json) + pesan balasan dalam bahasa pengirim
- [x] Produk terdekat disebutkan + celahnya (UpKeep / Fracttal One — lihat README)
- [x] README dibuka 4 baris Workflow/Input/Action/Proof + baris izin republish Superlinked
- [x] Lisensi MIT, repo publik

## Satu langkah yang mengangkat kualitas submit (butuh Dias, ±5 menit)
Kode sudah memakai SIE (encode bge-m3 + rerank + guard) lewat `sie-sdk`, tapi
API key SIE belum ada, jadi demo saat ini jalan dengan backend lokal
(TF-IDF) — backend aktif selalu dinyatakan terbuka di output.

Untuk mode live sebelum submit:
1. Dias daftar di https://console.superlinked.com (kredit gratis peserta $20).
2. Buat API key, lalu jalankan: `SIE_API_KEY=<key> .venv/bin/python demo/run_demo.py`
3. Output demo akan menyebut backend "SIE Serverless (sie-sdk)".

## Teks singkat untuk form submit (Inggris)
> ShopFloor FixDesk turns the way machine breakdowns are really reported on
> Indian factory floors — a hurried WhatsApp text, a Hinglish voice note, a
> photo of an alarm screen — into a completed maintenance decision. It
> extracts a typed record, matches it to the plant's past fixes using SIE
> embeddings with a stated confidence (and asks instead of guessing when
> unsure), enforces plant rules on stock, service contracts and spending
> authority, replies in the sender's language behind a guard check, and
> emits a structured JSON audit record. Built solo by a working machine
> maintenance technician. Repo: https://github.com/dftaufiq/shopfloor-fixdesk
