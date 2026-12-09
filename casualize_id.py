"""Casual Indonesian post-processor for Animal Crossing: New Horizons (Project Dodo).

Transforms stiff/formal machine-translated Indonesian (Anda/Saya/tidak dapat/jika/sangat/apakah/tersebut)
into warm, friendly, casual Indonesian (kamu/aku/nggak bisa/kalau/... banget/apa/itu) suitable for
Animal Crossing's cozy slice-of-life tone, while strictly preserving:
  - All MSBT control tags (⟦0⟧, ⟦1⟧, ...)
  - Sentence capitalization
  - Clean item/critter names in String_USen.sarc.zs
  - Line-wrapping for ACNH dialogue bubbles
"""
from __future__ import annotations

import os
import re
import shutil
import sqlite3
from typing import Callable, List, Set, Tuple

import acnh_formats as af
import translate_pipeline as tp

BACKUP_DB_PATH = os.path.join(tp.WORK_DIR, "translations_formal_backup.db")


def _match_case(orig: str, repl: str) -> str:
    """Match capitalization of orig onto repl (ALL CAPS, Capitalized, or lowercase)."""
    if not orig or not repl:
        return repl
    if orig.isupper() and len(orig) > 1:
        return repl.upper()
    if orig[0].isupper():
        return repl[0].upper() + repl[1:]
    return repl[0].lower() + repl[1:]


def _sub_case(pattern: str, repl: str, flags: int = re.IGNORECASE) -> Tuple[re.Pattern[str], Callable[[re.Match[str]], str]]:
    rx = re.compile(pattern, flags)

    def _fn(m: re.Match[str]) -> str:
        return _match_case(m.group(0), repl)

    return rx, _fn


# Sentence-start check for "Anda"/"Saya" (strip MSBT tags before checking so ",⟦1⟧ Saya" stays lowercase!)
_SENT_START_RE = re.compile(r'(?:^|[.!?\n"“(]\s*)$')


def _is_sent_start(text: str, pos: int) -> bool:
    before = tp.TAG_RE.sub("", text[:pos])
    return bool(_SENT_START_RE.search(before))


def _replace_anda(text: str) -> str:
    """Replace standalone 'Anda'/'ANDA' -> 'Kamu'/'KAMU' at sentence start, 'kamu' mid-sentence."""
    def _fn(m: re.Match[str]) -> str:
        orig = m.group(0)
        if orig.isupper() and len(orig) > 1:
            return "KAMU"
        if _is_sent_start(text, m.start()):
            return "Kamu"
        return "kamu"
    return re.sub(r"\banda\b", _fn, text, flags=re.IGNORECASE)


def _replace_saya(text: str) -> str:
    """Replace standalone 'Saya'/'SAYA'/'saya' -> 'Aku'/'AKU' at sentence start, 'aku' mid-sentence."""
    def _fn(m: re.Match[str]) -> str:
        orig = m.group(0)
        if orig.isupper() and len(orig) > 1:
            return "AKU"
        if orig[0].isupper() and _is_sent_start(text, m.start()):
            return "Aku"
        return "aku"
    return re.sub(r"\bsaya\b", _fn, text, flags=re.IGNORECASE)


# Common nouns that pair naturally with -mu / -ku (instead of "rumah kamu" -> "rumahmu")
POSSESSIVE_NOUNS = (
    "rumah", "pulau", "nama", "teman", "teman-teman", "tenda", "kantong", "bantuan",
    "penerbangan", "perhatian", "kunjungan", "waktu", "pilihan", "gaya", "barang",
    "surat", "uang", "desain", "foto", "ruangan", "kamar", "tangan", "wajah", "mata",
    "rambut", "baju", "pakaian", "hidup", "hati", "hari", "kepala", "kaki", "suara",
    "favorit", "ide", "semangat", "halaman", "keluarga", "tetangga", "pekerjaan",
    "tugas", "rencana", "impian", "harapan", "perasaan", "pikiran", "masalah",
    "pertanyaan", "jawaban", "cerita", "lagu", "musik", "karya", "koleksi", "hadiah",
    "pesanan", "paket", "tiket", "paspor", "peta", "kotak", "tas", "sepatu", "topi",
    "kacamata", "jaket", "celana", "gaun", "kursi", "meja", "tempat tidur", "lantai",
    "dinding", "atap", "pintu", "jembatan", "taman", "kebun", "bunga", "pohon",
    "buah", "ikan", "serangga", "fosil", "resep", "alat", "peralatan", "kamera",
    "ulang tahun", "kerja keras", "diri", "sisi", "belakang", "depan", "sekitar",
    "sekeliling", "samping", "dekat", "hadapan", "dukungan", "pendapat", "saran",
    "usulan", "kemampuan", "bakat", "keahlian", "hobi", "selera", "suasana",
)
_POSS_ALT = "|".join(sorted(POSSESSIVE_NOUNS, key=len, reverse=True))

# Adjectives / states that sound super natural as "<adj> banget" instead of "sangat <adj>"
BANGET_MAP = {
    "senang": "senang banget",
    "bersemangat": "semangat banget",
    "bagus": "bagus banget",
    "menyenangkan": "seru banget",
    "keren": "keren banget",
    "baik": "baik banget",
    "bahagia": "senang banget",
    "penting": "penting banget",
    "besar": "gede banget",
    "menarik": "menarik banget",
    "suka": "suka banget",
    "keras": "keras banget",
    "nyaman": "nyaman banget",
    "membantu": "ngebantu banget",
    "mudah": "gampang banget",
    "indah": "indah banget",
    "sulit": "susah banget",
    "sibuk": "sibuk banget",
    "cepat": "cepat banget",
    "berarti": "berarti banget",
    "cantik": "cantik banget",
    "cocok": "cocok banget",
    "rapi": "rapi banget",
    "luar biasa": "keren banget",
    "buruk": "buruk banget",
    "kuat": "kuat banget",
    "beruntung": "beruntung banget",
    "menyesal": "maaf banget",
    "terkesan": "kagum banget",
    "aneh": "aneh banget",
    "bersyukur": "bersyukur banget",
    "berbeda": "beda banget",
    "bangga": "bangga banget",
    "istimewa": "spesial banget",
    "enak": "enak banget",
    "lezat": "enak banget",
    "nikmat": "enak banget",
    "gembira": "senang banget",
    "penasaran": "penasaran banget",
    "populer": "populer banget",
    "marah": "marah banget",
    "bergaya": "keren banget",
    "iri": "iri banget",
    "mahal": "mahal banget",
    "murah": "murah banget",
    "lucu": "lucu banget",
    "imut": "imut banget",
    "menggemaskan": "gemes banget",
    "lelah": "capek banget",
    "capek": "capek banget",
    "lapar": "lapar banget",
    "mengantuk": "ngantuk banget",
    "ngantuk": "ngantuk banget",
    "dingin": "dingin banget",
    "panas": "panas banget",
    "hangat": "hangat banget",
    "segar": "segar banget",
    "manis": "manis banget",
    "kecil": "kecil banget",
    "panjang": "panjang banget",
    "pendek": "pendek banget",
    "tinggi": "tinggi banget",
    "lama": "lama banget",
    "dekat": "dekat banget",
    "jauh": "jauh banget",
    "tenang": "tenang banget",
    "santai": "santai banget",
    "ramai": "ramai banget",
    "sepi": "sepi banget",
    "gelap": "gelap banget",
    "terang": "terang banget",
    "bersih": "bersih banget",
    "kotor": "kotor banget",
    "berat": "berat banget",
    "ringan": "ringan banget",
    "lembut": "lembut banget",
    "empuk": "empuk banget",
    "seru": "seru banget",
    "hebat": "hebat banget",
    "spesial": "spesial banget",
    "langka": "langka banget",
    "pintar": "pintar banget",
    "cerdas": "cerdas banget",
    "ramah": "ramah banget",
    "unik": "unik banget",
    "kreatif": "kreatif banget",
    "jelas": "jelas banget",
    "mirip": "mirip banget",
    "serius": "serius banget",
    "malu": "malu banget",
    "takut": "takut banget",
    "kaget": "kaget banget",
    "terkejut": "kaget banget",
    "sedih": "sedih banget",
    "bosan": "bosan banget",
    "bingung": "bingung banget",
    "bijaksana": "bijak banget",
    "ingin": "pengen banget",
    "menyukai": "suka banget sama",
    "menyukainya": "suka banget sama itu",
    "menghargai": "menghargai banget",
    "menghargainya": "menghargai banget",
    "berterima kasih": "makasih banget",
}
_BANGET_ALT = "|".join(sorted(BANGET_MAP.keys(), key=len, reverse=True))
_BANGET_RX = re.compile(r"\bsangat\s+(" + _BANGET_ALT + r")\b", re.IGNORECASE)


def _repl_banget(m: re.Match[str]) -> str:
    key = m.group(1).lower()
    return _match_case(m.group(0), BANGET_MAP[key])


# Words that naturally take "aja" instead of "saja"
SAJA_PRE = (
    "tentu", "baru", "baik-baik", "kapan", "begitu", "gitu", "itu", "ini", "tetap",
    "lihat", "apa", "siapa", "mana", "berapa", "anggap", "bisa", "santai", "bilang",
    "katakan", "biarkan", "biarin", "tunggu", "jujur", "bayangkan", "bayangin", "sebut",
    "serahkan", "serahin", "hampir", "langsung", "lupakan", "lupain", "tenang", "begini",
    "gini", "pilih", "coba", "ambil", "pakai", "taruh", "beli", "jual", "sama", "biasa",
    "satu", "sedikit", "dikit", "sebentar", "bentar", "diam", "jalan", "kasih", "bikin",
    "buat", "duduk", "masuk", "keluar", "pergi", "datang", "makan", "minum", "tidur",
    "main", "baca", "tulis", "tanya", "jawab", "simpan", "buka", "tutup", "tarik", "dorong",
    "pegang", "letakkan", "ganti", "ubah", "hapus", "kirim", "terima", "lanjut", "selesai",
    "mulai", "ikuti", "ikut", "lewat", "naik", "turun", "senyum", "ketawa", "tertawa",
    "nikmati", "rasakan", "pikir", "ingat", "tahu", "mau", "punya", "ada", "cuma",
)
_SAJA_RX = re.compile(r"\b(" + "|".join(sorted(SAJA_PRE, key=len, reverse=True)) + r")\s+saja\b", re.IGNORECASE)


def _repl_saja(m: re.Match[str]) -> str:
    w = m.group(1)
    # Handle formal verb right before saja too
    lw = w.lower()
    verb_map = {
        "katakan": "bilang",
        "biarkan": "biarin",
        "bayangkan": "bayangin",
        "serahkan": "serahin",
        "lupakan": "lupain",
        "begitu": "gitu",
        "begini": "gini",
    }
    if lw in verb_map:
        w = _match_case(w, verb_map[lw])
    return f"{w} aja"


# Words after "tidak" that convert cleanly to "nggak <word>"
NGGAK_POST = (
    "bisa", "dapat", "ada", "akan", "tahu", "pernah", "punya", "sabar", "ingin", "mau",
    "apa-apa", "terlalu", "perlu", "yakin", "percaya", "keberatan", "masalah", "enak",
    "mungkin", "peduli", "suka", "menyangka", "boleh", "memiliki", "banyak", "ingat",
    "seperti", "hanya", "cuma", "mengerti", "ngerti", "paham", "melakukannya", "begitu",
    "gitu", "cukup", "bermaksud", "melakukan", "melihat", "keren", "berpikir", "bertemu",
    "masuk", "menyukai", "lagi", "sengaja", "salah", "buruk", "mahal", "murah", "mudah",
    "gampang", "sulit", "susah", "jauh", "lama", "jelas", "cocok", "sempat", "heran",
    "kalah", "terasa", "berubah", "apa", "usah", "berhenti", "bagus", "baik", "benar",
    "bener", "nyaman", "aman", "biasa", "aneh", "lucu", "seru", "menarik", "penting",
    "mudah", "berat", "ringan", "cepat", "lambat", "besar", "kecil", "tinggi", "rendah",
    "panas", "dingin", "manis", "asin", "pedas", "pahit", "asam", "sehat", "sakit",
    "capek", "lelah", "lapar", "haus", "ngantuk", "sibuk", "takut", "malu", "marah",
    "sedih", "senang", "bosan", "bingung", "kaget", "ragu", "berani", "jadi", "mau",
    "pergi", "datang", "pulang", "tidur", "makan", "minum", "kerja", "main", "beli",
    "jual", "pakai", "ambil", "kasih", "buat", "bikin", "bilang", "dengar", "lihat",
    "kenal", "lupa", "berhasil", "gagal", "berfungsi", "bekerja", "bergerak", "muncul",
    "hilang", "jatuh", "rusak", "pecah", "habis", "kurang", "lebih", "sama", "beda",
    "berbeda", "terlihat", "terdengar", "terjadi", "tersedia", "ditemukan", "diketahui",
    "diperlukan", "diizinkan", "sepenuhnya", "selalu", "sering", "jarang", "pernah",
    "seharusnya", "sebaiknya", "seberapa", "sedikit", "semuanya", "semua", "satu",
)
_NGGAK_RX = re.compile(r"\btidak\s+(" + "|".join(sorted(set(NGGAK_POST), key=len, reverse=True)) + r")\b", re.IGNORECASE)


def _repl_tidak(m: re.Match[str]) -> str:
    post = m.group(1)
    lpost = post.lower()
    remap = {
        "dapat": "bisa",
        "akan": "bakal",
        "ingin": "mau",
        "memiliki": "punya",
        "mengerti": "ngerti",
        "menyukai": "suka",
        "hanya": "cuma",
        "seperti": "kayak",
        "begitu": "gitu",
        "mudah": "gampang",
        "sulit": "susah",
        "lelah": "capek",
        "berbeda": "beda",
    }
    if lpost in remap:
        post = _match_case(post, remap[lpost])
    neg = _match_case(m.group(0).split()[0], "nggak")
    return f"{neg} {post}"


# Ordered list of (compiled_regex, replacement_fn_or_str) for full casual dialogue transformation
DIALOGUE_RULES: List[Tuple[re.Pattern[str], Callable[[re.Match[str]], str]]] = [
    # 1. Multi-word stiff phrases FIRST (before single-word pronoun swaps)
    _sub_case(r"\bSaya\s+harap\s+Anda\b", "Semoga kamu"),
    _sub_case(r"\bKami\s+harap\s+Anda\b", "Semoga kamu"),
    _sub_case(r"\bSaya\s+harap\b", "Semoga"),
    _sub_case(r"\bHarap\s+Anda\b", "Semoga kamu"),
    _sub_case(r"\bTahukah\s+Anda\b", "Kamu tahu nggak"),
    _sub_case(r"\bApakah\s+Anda\s+ingin\b", "Kamu mau"),
    _sub_case(r"\bApakah\s+Anda\s+mau\b", "Kamu mau"),
    _sub_case(r"\bApakah\s+Anda\s+yakin\b", "Kamu yakin"),
    _sub_case(r"\bApakah\s+Anda\s+tahu\b", "Kamu tahu nggak"),
    _sub_case(r"\bApakah\s+Anda\s+suka\b", "Kamu suka"),
    _sub_case(r"\bApakah\s+Anda\s+punya\b", "Kamu punya"),
    _sub_case(r"\bApakah\s+Anda\s+siap\b", "Kamu siap"),
    _sub_case(r"\bApakah\s+Anda\s+bisa\b", "Kamu bisa"),
    _sub_case(r"\bApakah\s+Anda\s+sudah\b", "Kamu udah"),
    _sub_case(r"\bApakah\s+Anda\s+sedang\b", "Kamu lagi"),
    _sub_case(r"\bApakah\s+Anda\b", "Apa kamu"),
    _sub_case(r"\bBisakah\s+Anda\b", "Bisa nggak kamu"),
    _sub_case(r"\bDapatkah\s+Anda\b", "Bisa nggak kamu"),
    _sub_case(r"\bMaukah\s+Anda\b", "Mau nggak kamu"),
    _sub_case(r"\bBolehkah\s+saya\b", "Boleh nggak aku"),
    _sub_case(r"\bBisakah\s+saya\b", "Bisa nggak aku"),
    _sub_case(r"\bIzinkan\s+saya\b", "Biar aku"),
    _sub_case(r"\bSaya\s+rasa\b", "Kayaknya"),
    _sub_case(r"\bSaya\s+pikir\b", "Kupikir"),
    _sub_case(r"\bSaya\s+kira\b", "Kukira"),
    _sub_case(r"\bSaya\s+mengerti\b", "Aku ngerti"),
    _sub_case(r"\bSaya\s+paham\b", "Aku paham"),
    _sub_case(r"\bSaya\s+sudah\b", "Aku udah"),
    _sub_case(r"\bSaya\s+telah\b", "Aku udah"),
    _sub_case(r"\bSaya\s+sedang\b", "Aku lagi"),
    _sub_case(r"\bSaya\s+ingin\b", "Aku mau"),
    _sub_case(r"\bSaya\s+akan\b", "aku bakal"),
    _sub_case(r"\bSaya\s+memerlukan\b", "aku butuh"),
    _sub_case(r"\bSaya\s+dapat\b", "aku bisa"),
    _sub_case(r"\bBeri\s+tahu\s+saya\b", "Kasih tahu aku"),
    _sub_case(r"\bBeritahu\s+saya\b", "Kasih tahu aku"),
    _sub_case(r"\bMemberi\s+tahu\s+saya\b", "Ngasih tahu aku"),
    _sub_case(r"\bMemberi\s+tahu\s+Anda\b", "Ngasih tahu kamu"),
    _sub_case(r"\bMemberi\s+tahu\b", "Ngasih tahu"),
    _sub_case(r"\bBeri\s+tahu\b", "Kasih tahu"),
    _sub_case(r"\bBeritahu\b", "Kasih tahu"),
    _sub_case(r"\bMilik\s+Anda\b", "Punyamu"),
    _sub_case(r"\bMilik\s+saya\b", "Punyaku"),
    _sub_case(r"\bMenurut\s+Anda\b", "Menurutmu"),
    _sub_case(r"\bMenurut\s+saya\b", "Menurutku"),
    _sub_case(r"\bUntuk\s+Anda\b", "Buat kamu"),
    _sub_case(r"\bUntuk\s+saya\b", "Buat aku"),
    _sub_case(r"\bBagi\s+Anda\b", "Buat kamu"),
    _sub_case(r"\bBagi\s+saya\b", "Buat aku"),
    _sub_case(r"\bKepada\s+Anda\b", "Ke kamu"),
    _sub_case(r"\bKepada\s+saya\b", "Ke aku"),
    _sub_case(r"\bDengan\s+Anda\b", "Sama kamu"),
    _sub_case(r"\bDengan\s+saya\b", "Sama aku"),
    _sub_case(r"\bDari\s+Anda\b", "Dari kamu"),
    _sub_case(r"\bDari\s+saya\b", "Dari aku"),
    _sub_case(r"\bMembantu\s+Anda\b", "Bantuin kamu"),
    _sub_case(r"\bMembantu\s+saya\b", "Bantuin aku"),
    _sub_case(r"\bMengundang\s+saya\b", "Ngundang aku"),
    _sub_case(r"\bMengundang\s+Anda\b", "Ngundang kamu"),
    _sub_case(r"\bTerima\s+kasih\s+banyak\b", "Makasih banyak"),
    _sub_case(r"\bTerima\s+kasih\b", "Makasih"),
    _sub_case(r"\bMohon\s+maaf\b", "Maaf ya"),
    _sub_case(r"\bMaafkan\s+saya\b", "Maaf ya"),
    _sub_case(r"\bMohon\s+tunggu\b", "Tunggu sebentar ya"),
    _sub_case(r"\bSilakan\s+tunggu\b", "Tunggu sebentar ya"),
    _sub_case(r"\bMari\s+kita\b", "Yuk kita"),
    _sub_case(r"\bPemberitahuan\s+Sistem\b", "Info Sistem"),
    _sub_case(r"\bOleh\s+karena\s+itu\b", "Makanya"),
    _sub_case(r"\bMaka\s+dari\s+itu\b", "Makanya"),
    _sub_case(r"\bAkan\s+tetapi\b", "Tapi"),
    _sub_case(r"\bHanya\s+saja\b", "Cuma ya"),
    _sub_case(r"\bKalau\s+begitu\b", "Kalau gitu"),
    _sub_case(r"\bJika\s+begitu\b", "Kalau gitu"),
    _sub_case(r"\bJika\s+demikian\b", "Kalau gitu"),
    _sub_case(r"\bOh,\s*begitu\b", "Oh, gitu"),
    _sub_case(r"\bBegitu\s+ya\b", "Gitu ya"),
    _sub_case(r"\bBegitu\s+kah\b", "Gitu ya"),
    _sub_case(r"\bBagaimana\s+jika\b", "Gimana kalau"),
    _sub_case(r"\bBagaimana\s+kalau\b", "Gimana kalau"),
    _sub_case(r"\bBagaimana\s+dengan\b", "Gimana dengan"),
    _sub_case(r"\bSeperti\s+itu\b", "Kayak gitu"),
    _sub_case(r"\bSeperti\s+ini\b", "Kayak gini"),
    _sub_case(r"\bSeperti\s+apa\b", "Kayak gimana"),
    _sub_case(r"\bSeperti\s+biasa\b", "Kayak biasa"),
    _sub_case(r"\bBukan\s+hanya\b", "Nggak cuma"),
    _sub_case(r"\bIngin\s+tahu\b", "Penasaran"),
    _sub_case(r"\bTunggu\s+sebentar\b", "Tunggu bentar"),
    _sub_case(r"\bBaiklah\b", "Oke deh"),
    _sub_case(r"\bPerangkat\s+lunak\b", "Game"),
    _sub_case(r"\bSimpan\s+permainan\b", "Simpan game"),
    _sub_case(r"\bMulai\s+permainan\b", "Mulai game"),
    _sub_case(r"\bPermainan\s+ini\b", "Game ini"),
    _sub_case(r"\bPermainan\s+disimpan\b", "Game disimpan"),
    _sub_case(r"\bBerbicara\s+dengan\b", "ngobrol sama"),
    (
        re.compile(r"\bbermain\s+dengan\s+(teman|orang|kamu|aku|kita|mereka|dia|pemain|semua|penduduk|\u27e6)", re.IGNORECASE),
        lambda m: _match_case(m.group(0).split()[0], "main") + " bareng " + m.group(1),
    ),
    _sub_case(r"\bBertemu\s+dengan\b", "ketemu sama"),
    _sub_case(r"\bBerteman\s+dengan\b", "temenan sama"),
    _sub_case(r"\bCocok\s+dengan\b", "cocok sama"),
    _sub_case(r"\bDesain\s+khusus\b", "Custom Design"),
    _sub_case(r"\bDesain\s+kustom\b", "Custom Design"),
    _sub_case(r"\bDesainer\s+Pulau\b", "Island Designer"),
    _sub_case(r"\bAlamat\s+Impian\b", "Dream Address"),
    _sub_case(r"\bPerwakilan\s+Residen\b", "Resident Representative"),
    _sub_case(r"\bResiden\s+kami\s+Perwakilan\b", "Resident Representative kita"),
    _sub_case(r"\bTn\.\s+Sudut\b", "Mr. Nook"),
    _sub_case(r"\bTuan\s+Sudut\b", "Mr. Nook"),
    _sub_case(r"\bProgram\s+Jarak\s+Tempuh\s+Sudut\b", "Nook Mileage Program"),
    _sub_case(r"\bNook\s+Miles\s+Tiket\b", "Nook Miles Ticket"),
    _sub_case(r"\bHari\s+Turki\b", "Turkey Day"),
    _sub_case(r"\bHari\s+Kelinci\b", "Bunny Day"),
    _sub_case(r"\bHari\s+Mainan\b", "Toy Day"),
    _sub_case(r"\bPenghapusan\s+Bug\b", "Bug-Off"),
    _sub_case(r"\bTurnamen\s+Memancing\b", "Fishing Tourney"),
    _sub_case(r"\bPasar\s+Tangkai\b", "Stalk Market"),
    _sub_case(r"\bDr\.\s+Menyusut\b", "Dr. Shrunk"),
    _sub_case(r"\bMemerlukan\b", "butuh"),
    _sub_case(r"\bMembutuhkan\b", "butuh"),
    _sub_case(r"\bMempunyai\b", "punya"),
    _sub_case(r"\bMengucapkan\s+terima\s+kasih\b", "bilang makasih"),
    _sub_case(r"\bMengucapkan\s+makasih\b", "bilang makasih"),
    # Fix awkward machine-translation idioms
    _sub_case(r"\bAnimal\s+Crossing:\s*Cakrawala\s+Baru\b", "Animal Crossing: New Horizons"),
    _sub_case(r"\bCakrawala\s+Baru\b", "New Horizons"),
    _sub_case(r"\bLantai\s+punyamu\b", "Silakan, giliranmu"),
    _sub_case(r"\bCara\s+untuk\s+membantu\b", "Keren banget udah bantuin"),
    _sub_case(r"\bSiap,\s*siap,\s*ikan!\b", "Siap, mulai mancing!"),
    _sub_case(r"\bTerlalu\s+banyak\s+berpikir\b", "mikir kejauhan"),
    _sub_case(r"\bBerhenti\s+berpikir\s+terlalu\s+keras\b", "jangan mikir kejauhan"),
    _sub_case(r"\bSelesai\s+secepat\s+yang\s+aku\s+bisa\b", "langsung ke sana secepatnya"),
    _sub_case(r"\bPikiran\s+konyolku\b", "kepala konyolku"),
    _sub_case(r"\bTunggu\s+dulu\s+sebentar\b", "tunggu bentar"),
    _sub_case(r"\bYa,\s+ya,\s+dan\s+tentu\s+aja\b", "Ya, ya, pastinya"),
    _sub_case(r"\bTidak\s+heran\b", "pantesan aja"),
    _sub_case(r"\bNggak\s+heran\b", "pantesan aja"),
    _sub_case(r"\bBesar\s+\"makasih\"\s+padamu\s+memang\b", "Makasih banyak ya"),
    _sub_case(r"\bKamu\s+bisa\s+ini\b", "kamu pasti bisa"),
    _sub_case(r"\bDengan\s+segala\s+cara,\s*", "silakan, "),
    _sub_case(r"\bMembunuh\s+waktu\b", "ngisi waktu luang"),
    _sub_case(r"\bPanggilan\s+bagus\b", "ide bagus"),
    _sub_case(r"\bRanjang\s+bayi\b", "kasur lipat"),
    _sub_case(r"\bKamu\s+tahu\s+itu!\b", "Pastinya dong!"),
    _sub_case(r"\bTerlebih\s+dahulu\b", "dulu"),

    # 2. Possessive "<noun> Anda" -> "<noun>mu", "<noun> saya" -> "<noun>ku"
    (
        re.compile(r"\b(" + _POSS_ALT + r")\s+[Aa]nda\b", re.IGNORECASE),
        lambda m: f"{m.group(1)}mu",
    ),
    (
        re.compile(r"\b(" + _POSS_ALT + r")\s+[Ss]aya\b", re.IGNORECASE),
        lambda m: f"{m.group(1)}ku",
    ),
    # Branded nouns with hyphenated -mu
    (
        re.compile(r"\b(NookPhone|Bells|Nook Miles|Critterpedia)\s+[Aa]nda\b"),
        lambda m: f"{m.group(1)}-mu",
    ),
    (
        re.compile(r"\b(NookPhone|Bells|Nook Miles|Critterpedia)\s+[Ss]aya\b"),
        lambda m: f"{m.group(1)}-ku",
    ),

    # 3. Remaining pronouns handled by context-aware _replace_anda / _replace_saya below

    # 4. "sangat <adj>" -> "<adj> banget"
    (_BANGET_RX, _repl_banget),

    # 5. "tidak <word>" -> "nggak <word>" (specific remaps first, then general casual 'tidak' -> 'nggak')
    (_NGGAK_RX, _repl_tidak),
    _sub_case(r"\btidak\b(?!-)", "nggak"),

    # 6. "<word> saja" -> "<word> aja"
    (_SAJA_RX, _repl_saja),

    # 7. Stiff single/short words in casual prose
    _sub_case(r"\bJika\b", "kalau"),
    _sub_case(r"\bApabila\b", "kalau"),
    _sub_case(r"\bTetapi\b", "tapi"),
    _sub_case(r"\bNamun\b", "tapi"),
    _sub_case(r"\bBagaimana\b", "gimana"),
    _sub_case(r"\bMengapa\b", "kenapa"),
    _sub_case(r"\bSepertinya\b", "kayaknya"),
    _sub_case(r"\bHanya\b", "cuma"),
    _sub_case(r"\bIngin\b", "mau"),
    _sub_case(r"\bMenggunakan\b", "pakai"),
    _sub_case(r"\bGunakan\b", "pakai"),
    _sub_case(r"\bBenar-benar\b", "beneran"),
    _sub_case(r"\bSungguh-sungguh\b", "beneran"),
    _sub_case(r"(?<!-)\bSungguh\b(?!-)", "beneran"),
    _sub_case(r"\bBersungguh-beneran\b", "beneran"),
    _sub_case(r"\bBersungguh-sungguh\b", "beneran"),
    _sub_case(r"\bTersebut\b", "itu"),
    _sub_case(r"\bApakah\s+kamu\b", "Apa kamu"),
    _sub_case(r"\bApakah\b", "apa"),

    # 8. Modal "dapat" -> "bisa" (safe contexts only)
    (
        re.compile(
            r"\b(kamu|aku|kita|mereka|dia|ini|itu|yang|agar|biar|untuk|buat|juga|masih|sudah|udah|pasti|mungkin|cuma|belum|akan|bakal)\s+dapat\b",
            re.IGNORECASE,
        ),
        lambda m: f"{m.group(1)} bisa",
    ),
    (
        re.compile(
            r"\bdapat\s+(meng|mem|men|me|ber|di|ter|pakai|lihat|beli|jual|buat|bikin|pilih|ambil|cari|simpan|masuk|keluar|pergi|datang|main)",
            re.IGNORECASE,
        ),
        lambda m: _match_case(m.group(0).split()[0], "bisa") + " " + m.group(1),
    ),

    # 9. Natural verb/aspect casualizations after pronouns
    (
        re.compile(r"\b(aku|kamu|kita|mereka|dia)\s+sudah\b", re.IGNORECASE),
        lambda m: f"{m.group(1)} udah",
    ),
    (
        re.compile(r"\b(aku|kamu|kita|mereka|dia)\s+telah\b", re.IGNORECASE),
        lambda m: f"{m.group(1)} udah",
    ),
    (
        re.compile(r"\b(aku|kamu|kita|mereka|dia)\s+sedang\b", re.IGNORECASE),
        lambda m: f"{m.group(1)} lagi",
    ),
    (
        re.compile(r"\b(aku|kamu|kita|mereka|dia|yang|nggak|tidak|udah|sudah)\s+memiliki\b", re.IGNORECASE),
        lambda m: f"{m.group(1)} punya",
    ),
    (
        re.compile(r"\b(aku|kamu|nggak|tidak|udah|sudah)\s+mengerti\b", re.IGNORECASE),
        lambda m: f"{m.group(1)} ngerti",
    ),
    (
        re.compile(r"\b(mau|bisa|yuk|ayo|lagi|udah|sudah)\s+membuat\b", re.IGNORECASE),
        lambda m: f"{m.group(1)} bikin",
    ),
    (
        re.compile(r"\b(mau|bisa|yuk|ayo)\s+melihat\b", re.IGNORECASE),
        lambda m: f"{m.group(1)} lihat",
    ),
    (
        re.compile(r"\b(mau|bisa|untuk|buat)\s+membeli\b", re.IGNORECASE),
        lambda m: f"{m.group(1)} beli",
    ),
    (
        re.compile(r"\b(mau|bisa|untuk|buat)\s+menjual\b", re.IGNORECASE),
        lambda m: f"{m.group(1)} jual",
    ),

    # 10. Tag question ", bukan?" -> ", kan?"
    (
        re.compile(r",\s*bukan\?", re.IGNORECASE),
        lambda m: ", kan?",
    ),

    # 11. Fix minor double-spaces or punctuation artifacts from replacements
    (
        re.compile(r"\bnggak\s+apa-apa\b", re.IGNORECASE),
        lambda m: _match_case(m.group(0), "nggak apa-apa"),
    ),
]

# Index right after possessive rules (just before _BANGET_RX) where standalone Anda/Saya get replaced
_PRONOUN_SPLIT_IDX = next(i for i, (rx, _) in enumerate(DIALOGUE_RULES) if rx is _BANGET_RX) - 1


def casualize_text(source: str, target: str) -> str:
    """Apply casual Indonesian transformations to target while preserving all MSBT tags."""
    # Unwrap soft newlines inside target temporarily so multi-word patterns like "Saya\nharap Anda" match!
    had_newlines = "\n" in target
    work = re.sub(r"(?<=[A-Za-z,;—\-])\n(?=[A-Za-z])", " ", target)

    # First handle mid-sentence "Anda udah/mau/bakal/bisa/lagi/butuh" with sentence-start awareness
    def _fix_anda_phrase(pat: str, repl: str, txt: str) -> str:
        def _fn(m: re.Match[str]) -> str:
            if _is_sent_start(txt, m.start()):
                return repl[0].upper() + repl[1:]
            return repl
        return re.sub(pat, _fn, txt, flags=re.IGNORECASE)

    for pat, repl in [
        (r"\bAnda\s+sudah\b", "kamu udah"),
        (r"\bAnda\s+telah\b", "kamu udah"),
        (r"\bAnda\s+sedang\b", "kamu lagi"),
        (r"\bAnda\s+ingin\b", "kamu mau"),
        (r"\bAnda\s+akan\b", "kamu bakal"),
        (r"\bAnda\s+dapat\b", "kamu bisa"),
        (r"\bAnda\s+memerlukan\b", "kamu butuh"),
    ]:
        work = _fix_anda_phrase(pat, repl, work)

    for idx, (rx, fn) in enumerate(DIALOGUE_RULES):
        work = rx.sub(fn, work)
        # Right after possessive noun rules (before banget/nggak/modal rules), swap remaining Anda/Saya with proper case
        if idx == _PRONOUN_SPLIT_IDX:
            work = _replace_anda(work)
            work = _replace_saya(work)

    # Clean up accidental double spaces (preserve leading/trailing spaces and newlines)
    work = re.sub(r"[ ]{2,}", " ", work)

    # Re-wrap lines if original had newlines
    if had_newlines:
        work = tp.rewrap_dialogue_lines(work, max_width=40)

    # Strict MSBT tag validation — never return broken tags
    fixed, ok = tp.normalize_and_validate_tags(source, work)
    if not ok:
        return target
    return fixed


def get_string_only_sources() -> Set[str]:
    """Return strings that appear ONLY in String_USen.sarc.zs (item/critter/furniture names)."""
    string_set = set(tp.collect_unique_strings(["String_USen.sarc.zs"]))
    other_archives = [a for a in tp.ALL_ARCHIVES if a != "String_USen.sarc.zs"]
    other_set = set(tp.collect_unique_strings(other_archives))
    return string_set - other_set


def run_casualize(dry_run: bool = False) -> None:
    # Ensure raw formal backup exists so re-runs always start from clean baseline
    if not os.path.exists(BACKUP_DB_PATH):
        shutil.copy2(tp.DB_PATH, BACKUP_DB_PATH)
        print(f"Created backup: {BACKUP_DB_PATH}")

    src_conn = sqlite3.connect(BACKUP_DB_PATH)
    raw_rows = src_conn.execute("SELECT source, target, method FROM translations").fetchall()
    src_conn.close()

    # Load any manually/gemini polished rows from current DB so we NEVER overwrite them
    cur_db = tp.TranslationDB(tp.DB_PATH)
    cur_map = cur_db.load_all()

    string_only = get_string_only_sources()
    print(f"Loaded {len(raw_rows)} baseline rows ({len(string_only)} String-only item names protected)")

    updates: List[Tuple[str, str, str]] = []
    changed = 0
    for src, formal_tgt, meth in raw_rows:
        # Preserve any gemini/manual curated rows already in translations.db
        if src in cur_map and cur_map[src][1] in ("gemini", "manual"):
            continue
        if meth == "exact":
            updates.append((src, formal_tgt, meth))
            continue
        if src in string_only:
            # Keep short item/critter names clean; only casualize if it's a full sentence with Anda/Saya
            if re.search(r"\b([Aa]nda|[Ss]aya)\b", formal_tgt):
                new_tgt = casualize_text(src, formal_tgt)
            else:
                new_tgt = formal_tgt
        else:
            new_tgt = casualize_text(src, formal_tgt)

        if new_tgt != formal_tgt:
            changed += 1
        updates.append((src, new_tgt, meth))

    print(f"Casualized {changed}/{len(raw_rows)} strings ({100.0 * changed / max(len(raw_rows), 1):.1f}%)")
    if dry_run:
        # Show 15 before/after samples
        shown = 0
        for (src, formal_tgt, _), (_, new_tgt, _) in zip(raw_rows, updates):
            if new_tgt != formal_tgt and len(src) > 45:
                print(f"BEFORE: {formal_tgt!r}\nAFTER : {new_tgt!r}\n")
                shown += 1
                if shown >= 15:
                    break
        cur_db.close()
        return

    cur_db.put_many(updates, overwrite_priority=False)
    cur_db.close()
    print("Saved casualized translations to translations.db!")


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--build", action="store_true", help="Also rebuild and install mod after casualizing")
    args = ap.parse_args()

    run_casualize(dry_run=args.dry_run)
    if args.build and not args.dry_run:
        db = tp.TranslationDB(tp.DB_PATH)
        try:
            tp.build_and_install_mod(db)
        finally:
            db.close()
