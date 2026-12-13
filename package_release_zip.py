"""Package the ACNH Bahasa Indonesia mod into a single universal .zip compatible with:
  - Project Dodo (ACNHRecomp) Mod Manager (direct .zip import)
  - Nintendo Switch CFW (Atmosphere — extract directly to SD Card root)
  - Emulators: Ryujinx / Ryubing / yuzu / Eden / Sudachi / Citron
"""
from __future__ import annotations

import os
import zipfile
from datetime import datetime

import translate_pipeline as tp

TITLE_ID = "01006F8002326000"
ZIP_NAME = "ACNH-Bahasa-Indonesia-v3.0.3.zip"
ZIP_PATH = os.path.join(tp.WORK_DIR, ZIP_NAME)
README_COPY_PATH = os.path.join(tp.WORK_DIR, "README_MOD.txt")

README_TEXT = """========================================================================
  Animal Crossing: New Horizons — Mod Terjemahan Bahasa Indonesia
========================================================================

Versi Game     : 3.0.3 (Title ID: 01006F8002326000)
Pembuat Mod    : kage46 (https://github.com/kagefortysix)
Repositori     : https://github.com/kagefortysix/acnh-bahasa-indonesia
Bahasa Target  : English (US / Americas) [en-US]
Gaya Bahasa    : Bahasa Indonesia Santai / Casual (aku/kamu)
Cakupan        : 100% seluruh 11 arsip teks (3.086 file MSBT / 120.498 pesan)
                 - UI, Menu, Sistem, Tutorial, Dialog Sistem, Interaksi Objek
                 - Nama Item, Ikan, Serangga, Furnitur, Pakaian, Surat
                 - Dialog seluruh NPC Spesial & seluruh Villager
                 - Istilah khas ACNH (Bells, NookPhone, Nook Miles, DIY,
                   Resident Services, Dodo Airlines, Custom Design, dll.) serta
                   nama karakter/villager, catchphrase, gyroid, dan judul lagu
                   K.K. tetap dipertahankan dalam bahasa aslinya.
                 - Sudah termasuk pembaruan ResourceSizeTable.srsizetable agar
                   alokasi memori aman dan tidak crash.

------------------------------------------------------------------------
  SYARAT WAJIB
------------------------------------------------------------------------
1. Game HARUS berada pada versi 3.0.3.
   (Jangan dipasang pada versi lain seperti 2.0.7 atau 1.0.0 karena
   struktur MSBT dan ResourceSizeTable berbeda dan dapat menyebabkan crash.)
2. Bahasa game / sistem HARUS disetel ke English (US / Americas).
   File yang diganti oleh mod ini adalah arsip *_USen.sarc.zs.
3. Hindari mengaktifkan mod lain secara bersamaan yang juga menimpa file
   System/Resource/ResourceSizeTable.srsizetable.

------------------------------------------------------------------------
  CARA PEMASANGAN
------------------------------------------------------------------------

[1] Project Dodo (ACNHRecomp — PC / Android)
    Cara termudah (langsung impor .zip):
    1. Buka ACNHRecomp Launcher.
    2. Klik tombol "Mods" (ikon puzzle — BUKAN tombol Add-ons).
    3. Pilih Import (.zip), lalu pilih file ZIP ini langsung.
       (Project Dodo otomatis mendeteksi folder romfs di dalamnya.)
    4. Pastikan mod aktif (dicentang), dan Game Language di Settings
       berada di "System language" atau "English (US)".
    5. Klik Play.

[2] Nintendo Switch CFW (Atmosphère)
    1. Ekstrak folder "atmosphere" dari ZIP ini langsung ke root SD Card
       Switch kamu (sdmc:/), sehingga strukturnya menjadi:
         sdmc:/atmosphere/contents/01006F8002326000/romfs/Message/...
         sdmc:/atmosphere/contents/01006F8002326000/romfs/System/Resource/ResourceSizeTable.srsizetable
    2. Pastikan bahasa sistem Switch disetel ke English (The Americas)
       dan game sudah terpasang update 3.0.3.
    3. Jalankan game seperti biasa.

[3] Emulator Ryujinx / Ryubing
    1. Ekstrak file ZIP ini.
    2. Klik kanan Animal Crossing: New Horizons di Ryujinx > Open Mods Directory.
    3. Buat folder baru bernama "Bahasa Indonesia".
    4. Salin folder "romfs" dari dalam:
         atmosphere/contents/01006F8002326000/romfs
       ke dalam folder "Bahasa Indonesia" tadi sehingga menjadi:
         .../mods/contents/01006f8002326000/Bahasa Indonesia/romfs/...
    5. Klik kanan game > Manage Mods > centang "Bahasa Indonesia".
    6. Pastikan System Language di Settings emulator = American English.

[4] Emulator yuzu / Eden / Sudachi / Citron
    1. Ekstrak file ZIP ini.
    2. Klik kanan Animal Crossing: New Horizons > Open Mod Data Location.
    3. Buat folder baru bernama "Bahasa Indonesia".
    4. Salin folder "romfs" dari dalam:
         atmosphere/contents/01006F8002326000/romfs
       ke dalam folder "Bahasa Indonesia" tadi sehingga menjadi:
         .../load/01006F8002326000/Bahasa Indonesia/romfs/...
    5. Klik kanan game > Properties > centang "Bahasa Indonesia".
    6. Pastikan System Language di Settings emulator = American English.

------------------------------------------------------------------------
  STRUKTUR FILE DI DALAM ZIP
------------------------------------------------------------------------
  README.txt
  atmosphere/
    contents/
      01006F8002326000/
        romfs/
          Message/
            Dialog_USen.sarc.zs
            LayoutMsg_USen.sarc.zs
            Mail_USen.sarc.zs
            String_USen.sarc.zs
            System_USen.sarc.zs
            TalkFtr_USen.sarc.zs
            TalkNNpc_USen.sarc.zs
            TalkObj_USen.sarc.zs
            TalkSNpc_USen.sarc.zs
            TalkSys_USen.sarc.zs
            Tutorials_USen.sarc.zs
          System/
            Resource/
              ResourceSizeTable.srsizetable

------------------------------------------------------------------------
  CREDITS & DISCLAIMER
------------------------------------------------------------------------
- Pembuat & Pengarah Mod Bahasa Indonesia:
    * kage46 (https://github.com/kagefortysix)
    * Repositori: https://github.com/kagefortysix/acnh-bahasa-indonesia
    * Dibangun menggunakan pipeline MSBT/SARC/RSTB kustom dengan bantuan
      AI / terjemahan otomatis (AI-assisted) — v1.3 (Gaya Casual +
      Glosarium Istilah ACNH + Proteksi Nama Karakter + Perbaikan UI/Dialog
      + Hybrid Auto-Wrap & Reflow Baris Percakapan).
- Referensi Teknis & Ekosistem:
    * Project Dodo (ACNHRecomp) oleh Nycolazs & seluruh kontributornya
      (https://github.com/Nycolazs/ProjectDodo)
    * Format ResourceSizeTable & struktur mod ACNH oleh komunitas modding
      Animal Crossing: New Horizons & NookKit (acnhmodding)
    * Atmosphère CFW oleh SciresM & tim

DISCLAIMER:
Mod ini adalah karya penggemar (fan-made) yang tidak resmi, gratis, dan
tidak berafiliasi dengan atau didukung oleh Nintendo. Animal Crossing
adalah merek dagang terdaftar milik Nintendo. Selalu backup save data
pulau kamu sebelum memasang mod apa pun dan gunakan hanya pada salinan
game resmi yang kamu miliki.
========================================================================
"""


def build_zip() -> None:
    if not os.path.isdir(tp.MOD_ROMFS_DIR):
        raise FileNotFoundError(f"Mod romfs not found at {tp.MOD_ROMFS_DIR}")

    with open(README_COPY_PATH, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(README_TEXT.lstrip("\n"))

    prefix = f"atmosphere/contents/{TITLE_ID}/romfs"
    file_count = 0
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.writestr("README.txt", README_TEXT.lstrip("\n").encode("utf-8"))
        for root, dirs, files in os.walk(tp.MOD_ROMFS_DIR):
            dirs.sort()
            for fname in sorted(files):
                full_path = os.path.join(root, fname)
                rel = os.path.relpath(full_path, tp.MOD_ROMFS_DIR).replace("\\", "/")
                arcname = f"{prefix}/{rel}"
                # .sarc.zs files are already zstd-compressed, store them fast (or deflate lightly)
                ctype = zipfile.ZIP_STORED if fname.endswith(".zs") else zipfile.ZIP_DEFLATED
                zf.write(full_path, arcname=arcname, compress_type=ctype)
                file_count += 1

    size_mb = os.path.getsize(ZIP_PATH) / (1024 * 1024)
    print(f"Created {ZIP_PATH} ({size_mb:.2f} MB, {file_count} romfs files + README.txt)")
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        bad = zf.testzip()
        assert bad is None, f"Corrupted zip entry: {bad}"
        print("ZIP contents:")
        for info in zf.infolist():
            print(f"  {info.filename:75s}  {info.file_size:9d} B")


if __name__ == "__main__":
    build_zip()
