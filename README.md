# Animal Crossing: New Horizons — Mod Bahasa Indonesia (100% Full)

Terjemahan **Bahasa Indonesia 100% penuh** bergaya santai/casual untuk *Animal Crossing: New Horizons* (**v3.0.3**, Title ID `01006F8002326000`).  
*(Full 100% casual Indonesian localization for Animal Crossing: New Horizons v3.0.3, supporting Project Dodo / ACNHRecomp, Nintendo Switch CFW, and Emulators.)*

> **Catatan Transparansi / AI Disclosure:** Mod terjemahan ini dibuat menggunakan **bantuan AI & terjemahan otomatis (*AI-assisted / machine translation*)** yang kemudian diproses ulang ke gaya bahasa santai, diproteksi glosarium istilah khas ACNH, serta dipoles dan direvisi secara bertahap.  
> *(This translation mod was created with AI-assisted / machine translation, followed by automated casual-tone post-processing, glossary protection, and ongoing manual revisions.)*

👉 **Unduh paket siap pakai:**
- **[GitHub Releases](https://github.com/kagefortysix/acnh-bahasa-indonesia/releases/latest)**
- **[GameBanana](https://gamebanana.com/mods/750664)**

---

## ✨ Fitur & Cakupan

- **100% Terjemahan Penuh (11 arsip `*_USen.sarc.zs` — 3.086 file `.msbt` / 120.498 baris pesan):**
  - **UI, Menu & Sistem:** Seluruh menu utama, tombol, NookPhone, Nook Miles, Paspor, Peta, Kamera, Pengaturan, Inventaris, Dialog Sistem, dan Interaksi Objek/Furnitur (`LayoutMsg`, `System`, `Dialog`, `TalkSys`, `TalkObj`, `TalkFtr`).
  - **Prologue & Tutorial:** Seluruh intro awal (konter *check-in* Timmy & Tommy, pemilihan belahan bumi, kedatangan di pulau, sambutan Tom Nook, pasang tenda, kumpul ranting & buah, penamaan pulau, api unggun, hingga kasur lipat) sudah dipoles khusus agar hangat dan natural (`Tutorials`).
  - **Item, Makhluk & Surat:** Nama furnitur, pakaian, ikan, serangga, makhluk laut, fosil, karya seni, peralatan, bahan, hingga seluruh isi surat dalam game (`String`, `Mail`).
  - **Seluruh Dialog NPC Spesial & Villager:** 100% dialog Tom Nook, Isabelle, Timmy & Tommy, Blathers, Orville, Wilbur, Brewster, Lottie, hingga seluruh kepribadian villager (`TalkSNpc`, `TalkNNpc`).
- **Gaya Bahasa Alami & Santai (Casual):** Memakai Bahasa Indonesia akrab (*aku/kamu, nggak, mau, kalau, gimana, aja, ... banget, makasih*) yang cocok dengan suasana santai *Animal Crossing*, bukan terjemahan baku.
- **Nama Karakter & Istilah Khas ACNH Dipertahankan:**
  - Seluruh nama **villager**, **NPC spesial**, **catchphrase**, **gyroid**, **judul lagu K.K.**, **foto karakter (`Foto <Nama>`)**, dan **poster (`Poster <Nama>`)** dijaga tetap asli.
  - Istilah ikonik (*Bells, Poki, NookPhone, Nook Miles, Nook Miles Ticket, Nook Stop, Nook Shopping, Nook's Cranny, Able Sisters, Dodo Airlines, Dodo Code, Resident Services, Resident Representative, Critterpedia, Custom Design, PRO Design, Island Designer, Dream Address, DIY Recipe, Reactions, Campsite, The Roost, Photopia, Bug-Off, Fishing Tourney, Festivale, Bunny Day, Toy Day, Turkey Day, May Day, Stalk Market*, dll.) tetap dipertahankan agar familiar.
- **Tata Letak Baris Percakapan Rapi (*Hybrid Auto-Wrap & Reflow*):** Baris tengah kalimat yang patah terlalu dini di balon percakapan (`TalkSNpc`, `TalkNNpc`, `Tutorials`, `TalkObj`, `TalkFtr`) dirapikan agar mengalir penuh menggunakan *auto-wrap* native ACNH, sementara kotak sistem, dialog, & surat (`TalkSys`, `Dialog`, `System`, `Mail`) di-*reflow* ulang dengan bobot lebar huruf proporsional.
- **Validasi Biner Otomatis (`0` Error):** Seluruh tag kontrol MSBT (`0x000E` / `0x000F`), urutan hash SARC, artikel bahasa Inggris (`STR_Article.msbt` dibersihkan agar tidak muncul teks dempet), format tanggal (`STR_Day.msbt`), serta **`ResourceSizeTable.srsizetable`** sudah divalidasi ketat (`3.086/3.086` MSBT & `120.498/120.498` pesan lulus uji biner tanpa error).

---

## 📦 Paket Unduhan (Releases)

> ⚠️ **PENTING:** Mod ini khusus untuk **ACNH v3.0.3** (harus sama persis agar `ResourceSizeTable.srsizetable` dan struktur MSBT cocok), dan pastikan bahasa sistem/game disetel ke **English (US / Americas)** (`en-US`).

| Versi Game | Paket Universal (Project Dodo + Switch CFW + Emulator) | Isi |
|---|---|---|
| **v3.0.3** | `ACNH-Bahasa-Indonesia-v3.0.3.zip` (~4,5 MB) | 11 arsip `*_USen.sarc.zs` + `ResourceSizeTable.srsizetable` + `README.txt` |

---

## 🛠️ Cara Pasang

1. **Project Dodo / ACNHRecomp (PC Native Port & Android):**
   - Buka **ACNHRecomp Launcher** → klik tombol **Mods** *(ikon puzzle, bukan Add-ons)*.
   - Pilih **Import (.zip)** lalu langsung pilih file `ACNH-Bahasa-Indonesia-v3.0.3.zip`.
   - Pastikan mod aktif (dicentang), dan **Game Language** di *Settings* berada pada **System language** atau **English (US)**, lalu klik **Play**.
2. **Nintendo Switch CFW (Atmosphère):**
   - Ekstrak folder `atmosphere` dari dalam ZIP langsung ke root SD Card (`sdmc:/`), sehingga menjadi:
     `sdmc:/atmosphere/contents/01006F8002326000/romfs/...`
   - Pastikan bahasa sistem Switch adalah **English (The Americas)** dan game berada di **v3.0.3**.
3. **Ryujinx / Ryubing:**
   - Ekstrak ZIP → klik kanan game → **Open Mods Directory** → buat folder `Bahasa Indonesia` → salin folder `romfs` dari `atmosphere/contents/01006F8002326000/romfs` ke sana (`.../mods/contents/01006f8002326000/Bahasa Indonesia/romfs/...`) → centang di **Manage Mods**.
4. **Emulator yuzu / Eden / Sudachi / Citron:**
   - Ekstrak ZIP → klik kanan game → **Open Mod Data Location** → buat folder `Bahasa Indonesia` → salin folder `romfs` ke sana (`.../load/01006F8002326000/Bahasa Indonesia/romfs/...`) → aktifkan di **Properties**.

> **Catatan Mod Lain:** Paket ini menyertakan `romfs/System/Resource/ResourceSizeTable.srsizetable` yang sudah diperbarui agar alokasi memori arsip teks aman. Hindari mengaktifkan mod RomFS lain secara bersamaan yang juga menimpa file `ResourceSizeTable.srsizetable`.

---

## 🔧 Build Ulang dari Source (Untuk Kontributor / Edit Teks)

Repo ini **tidak menyertakan file asli Nintendo** (`romfs`, `.sarc.zs`, atau `ResourceSizeTable.srsizetable`). Untuk membangun ulang atau memoles teks menggunakan salinan game **v3.0.3** milikmu sendiri (membutuhkan **Python 3.14+** dengan `compression.zstd` bawaan):

1. Sesuaikan path `GAME_ROOT` di `translate_pipeline.py` ke folder ekstraksi ACNH v3.0.3 milikmu.
2. Jalankan pipeline terjemahan bertahap:
   ```bash
   python translate_pipeline.py --stage 1
   python translate_pipeline.py --stage 2
   python translate_pipeline.py --stage 3
   python translate_pipeline.py --stage 4
   ```
3. Terapkan gaya santai, perbaikan glosarium, dan polesan UI/intro:
   ```bash
   python casualize_id.py
   python fix_terms_and_names.py
   python polish_ui_intro.py
   python translate_pipeline.py --build-only --line-mode hybrid
   ```
4. Kemas ulang menjadi paket `.zip` universal:
   ```bash
   python package_release_zip.py
   ```

---

## 🙏 Credits & Disclaimer

- **Pembuat Mod & Pengarah Lokalisasi:** [kage46 (`kagefortysix`)](https://github.com/kagefortysix)
- **Tools & Bantuan Terjemahan:** Dibangun menggunakan pipeline SARC/MSBT/RSTB kustom dengan bantuan AI (*AI-assisted translation*), glosarium istilah ACNH, dan validasi tag biner otomatis.
- **PC Native Port & Ekosistem:** Terima kasih kepada [Nycolazs](https://github.com/Nycolazs/ProjectDodo) & seluruh kontributor **Project Dodo (ACNHRecomp)**, komunitas modding ACNH / [NookKit](https://github.com/acnhmodding/nookkit), serta tim **Atmosphère CFW**.
- **Disclaimer:** Ini adalah proyek lokalisasi penggemar (*fan-made*) tidak resmi, gratis, dan tidak berafiliasi dengan atau didukung oleh Nintendo. *Animal Crossing* adalah merek dagang milik Nintendo. Selalu backup save data pulau kamu sebelum memasang mod apa pun.
