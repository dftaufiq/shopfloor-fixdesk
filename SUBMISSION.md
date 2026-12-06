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
Catatan: `demo/results.json` di repo adalah hasil run **live SIE Serverless**
(6 Des 2026). Menjalankan ulang tanpa `SIE_API_KEY` memakai backend lokal
TF-IDF dan tetap 5/5, tapi akan menimpa results.json dengan record backend
lokal — backend aktif selalu tercantum di setiap record.

Checklist demo wajib Track 1 — semua terpenuhi:
- [x] 5 kasus melintasi 3 format input (teks WhatsApp, voice note, foto OCR) + 2 bahasa (Inggris, Hinglish)
- [x] 1 referensi berantakan tercocokkan benar (kasus 2: "teesri wali badi machine jo plastic ke part banati hai" → INJ-1 → fix F-103)
- [x] 1 kasus tidak jelas di mana agen bertanya, bukan menebak (kasus 4 → ASK)
- [x] 1 kasus ditahan karena aturan (kasus 5 → HOLD, baterai Rs 14.500 > batas wewenang teknisi Rs 10.000)
- [x] Output akhir terstruktur (JSON per kasus di demo/results.json) + pesan balasan dalam bahasa pengirim
- [x] Produk terdekat disebutkan + celahnya (UpKeep / Fracttal One — lihat README)
- [x] README dibuka 4 baris Workflow/Input/Action/Proof + baris izin republish Superlinked
- [x] Lisensi MIT, repo publik

## Status SIE live — SELESAI (6 Des 2026)
- [x] Dias terdaftar di console.superlinked.com (kredit peserta $20, 1 API key aktif region US); key tersimpan aman, tidak pernah ditulis ke repo/chat.
- [x] Kredensial terverifikasi: panggilan encode `BAAI/bge-m3` ke SIE Serverless → HTTP 200, embedding 1024 dimensi.
- [x] Demo 5 kasus dijalankan ulang dengan backend **SIE Serverless live** — 5/5 PASS, `demo/results.json` sekarang berisi record dengan backend "SIE Serverless (sie-sdk)" (transkrip lengkap: `demo/live-run.log`).
- [x] Primitive `score` (reranker `Qwen/Qwen3-Reranker-0.6B`) juga terverifikasi live: fix yang cocok peringkat pertama (skor 1.0 vs ~0.0001).
- [x] Test suite tetap 9/9 lulus.

Perbaikan kode selama proses live (sudah ter-push): ID model SIE penuh
(`BAAI/bge-m3`, `Qwen/Qwen3-Reranker-0.6B` — katalog serverless tidak
menyediakan bge-reranker) dan parsing hasil SDK memakai helper resmi
`sie_sdk.dense_embedding`.

## Sisa langkah untuk submit final (7 Des 2026)
- Submit final ke halaman GeekRoom/Infer-a-thon memakai teks form di bawah — belum dilakukan, sesuai rencana submit 7 Des.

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
