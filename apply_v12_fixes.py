"""Apply v1.2 quality audit fixes across translations.db, rebuild mod, verify, and repackage ZIP."""
from __future__ import annotations

import json
import os
import re
import sqlite3
import struct
import time
import urllib.parse
import urllib.request
import zlib
from collections import Counter
from typing import List, Tuple

import acnh_formats as af
import casualize_id as cid
import glossary
import package_release_zip
import polish_ui_intro
import translate_pipeline as tp

EN_FUNC_RE = re.compile(
    r"\b(the|and|your|with|that|this|from|have|will|been|does|not|for|are|you|can|please|when|into|they|their|would|could|should|about|there|where|which)\b",
    re.I,
)


def gtx_translate_single(text: str) -> str:
    """Use translate.googleapis.com gtx endpoint for the ~33 tricky rows clients5 left in English."""
    url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=id&dt=t"
    body = urllib.parse.urlencode({"q": text}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Content-Type": "application/x-www-form-urlencoded;charset=utf-8",
        },
        method="POST",
    )
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return "".join(seg[0] for seg in data[0] if seg and seg[0])
        except Exception:
            time.sleep(2.0 * (attempt + 1))
    # Fallback to clients5 chunked
    return tp.gtrans_request(text)


def retranslate_english_leftovers(db: tp.TranslationDB) -> int:
    conn = sqlite3.connect(tp.DB_PATH)
    rows = conn.execute("SELECT source, target, method FROM translations").fetchall()
    conn.close()

    # Collect Kapp'n song sources so we skip them
    kpp_songs = set()
    raw_snpc = af.decompress_sarc_zs(os.path.join(tp.ROMFS_MSG_DIR, "TalkSNpc_USen.sarc.zs"))
    for name, fdata in af.parse_sarc(raw_snpc)[2]:
        if name.startswith("kpp/Song/"):
            for s, _ in af.parse_msbt(fdata)[1]:
                kpp_songs.add(s)

    todo = []
    for s, t, m in rows:
        if m in ("exact", "gemini", "manual") or s in kpp_songs:
            continue
        if len(EN_FUNC_RE.findall(t)) >= 3:
            todo.append(s)

    print(f"Re-translating {len(todo)} untranslated/mixed English rows via gtx...")
    fixed = 0
    updates: List[Tuple[str, str, str]] = []
    for src in todo:
        src_u, was_u = tp.unwrap_soft_newlines(src)
        masked, fterms = glossary.protect_terms(src_u)
        try:
            tr = gtx_translate_single(masked)
            tr, t_ok = glossary.restore_terms(tr, fterms)
            tr, g_ok = tp.normalize_and_validate_tags(src, tr)
            if not (t_ok and g_ok) or len(EN_FUNC_RE.findall(tr)) >= 3:
                # Split on MSBT tags and translate each chunk via gtx!
                pieces = tp.TAG_RE.split(src_u)
                out_p = []
                for idx, p in enumerate(pieces):
                    if idx % 2 == 1:
                        out_p.append(f"{af.TAG_OPEN}{p}{af.TAG_CLOSE}")
                    elif tp.ALPHA_RE.search(p):
                        lead = p[:len(p) - len(p.lstrip(" \n\t"))]
                        trail = p[len(p.rstrip(" \n\t")):]
                        core = p.strip(" \n\t")
                        mc, ft = glossary.protect_terms(core)
                        tc = gtx_translate_single(mc)
                        tc, _ = glossary.restore_terms(tc, ft)
                        out_p.append(lead + tc.strip() + trail)
                    else:
                        out_p.append(p)
                tr = "".join(out_p)
                tr, g_ok = tp.normalize_and_validate_tags(src, tr)
            if g_ok:
                tr = cid.casualize_text(src, tr)
                if was_u and "\n" not in tr and len(tr) > 42:
                    tr = tp.rewrap_dialogue_lines(tr, max_width=40)
                updates.append((src, tr, "gtrans"))
                fixed += 1
        except Exception as e:
            print(f"  WARN failed {src[:50]!r}: {e}")
        time.sleep(0.25)

    if updates:
        db.put_many(updates, overwrite_priority=False)
    print(f"Re-translated {fixed}/{len(todo)} English/mixed rows.")
    return fixed


# Exact curated v1.2 fixes for specific Dialog/TalkSys/TalkSNpc issues found in audit
V12_CURATED = {
    "Name this Slumber Island!": "Beri nama Slumber Island ini!",
    "I should probably chat with\n⟦0⟧Tom Nook ⟦1⟧before I turn in.":
        "Kayaknya aku harus ngobrol sama\n⟦0⟧Tom Nook ⟦1⟧dulu sebelum tidur.",
    '"A Bell saved is a Bell earned."': '"Satu Bell yang ditabung adalah satu Bell yang didapat."',
    "Bell bag": "Bell Bag",
    "⟦0⟧A roommate for a customer?⟦1⟧ ⟦2⟧⟦3⟧I am so \nterribly sorry, but I simply can't.⟦4⟧\nI've already got my hands full with my\nown home, ⟦5⟧.":
        "⟦0⟧Teman sekamar buat pelanggan?⟦1⟧ ⟦2⟧⟦3⟧Aku maaf\nbanget, tapi aku beneran nggak bisa.⟦4⟧\nNgurus rumahku sendiri aja udah bikin\nrepot, ⟦5⟧.",
}


def apply_global_v12_cleanups(db: tp.TranslationDB) -> None:
    # Apply curated v1.2 rows first
    cur_rows = []
    for s, t in V12_CURATED.items():
        fixed, ok = tp.normalize_and_validate_tags(s, t)
        if ok:
            cur_rows.append((s, fixed, "gemini"))
    db.put_many(cur_rows, overwrite_priority=True)

    conn = sqlite3.connect(tp.DB_PATH)
    rows = conn.execute("SELECT source, target, method FROM translations").fetchall()
    conn.close()

    string_only = cid.get_string_only_sources()
    updates: List[Tuple[str, str, str]] = []
    stats = Counter()

    # Regexes
    STRAY_A_RE = re.compile(r"([A-Za-z\u27e7])\s+a\s+([a-zA-Z\u27e6])")
    # Indonesian words that must NOT be preceded/followed as English phrase when stripping stray ' a '
    MID_AKU_RE = re.compile(r"([a-z,])([ \t]+)Aku\b")
    MIL_NUM_RE = re.compile(r"(\b\d[\d,\.]*\s*|\u27e7\s*)mil\b", re.I)

    for src, tgt, meth in rows:
        if meth in ("exact",):
            continue
        nt = tgt

        # 1. Fix bersungguh-beneran -> beneran
        if "bersungguh-beneran" in nt.lower():
            nt = re.sub(r"\bbersungguh-beneran\b", lambda m: cid._match_case(m.group(0), "beneran"), nt, flags=re.I)
            stats["bersungguh-beneran"] += 1

        # 2. Fix dobel intensifier 'sangat ... banget'
        if re.search(r"\bsangat\s+maaf\s+banget\b", nt, re.I):
            nt = re.sub(r"\bsangat\s+maaf\s+banget\b", "maaf banget", nt, flags=re.I)
            stats["sangat_maaf_banget"] += 1

        # 3. Fix penghitung pulau -> meja konter (when source has island counter)
        if "penghitung pulau" in nt.lower() and "counter" in src.lower():
            nt = re.sub(r"\bpenghitung pulau\b", lambda m: cid._match_case(m.group(0), "meja konter"), nt, flags=re.I)
            stats["penghitung_pulau"] += 1

        # 4. Fix Nintendo Switch 'Sistem saklar' -> 'sistem Nintendo Switch'
        if re.search(r"Nintendo\s+kamu\s+Sistem\s+saklar|Sistem\s+saklar", nt, re.I) and "switch" in src.lower():
            nt = re.sub(r"Nintendo\s+kamu\s+Sistem\s+saklar", "sistem Nintendo Switch kamu", nt, flags=re.I)
            nt = re.sub(r"Sistem\s+saklar", "sistem Nintendo Switch", nt, flags=re.I)
            stats["sistem_saklar"] += 1

        # 5. Fix Popup/UI specific terms in Dialog & other archives
        if "Melepaskan Bug" in nt and "bug" in src.lower():
            nt = nt.replace("Melepaskan Bug", "Melepaskan Serangga")
            stats["melepaskan_bug"] += 1
        if "Best Friends Daftar" in nt:
            nt = nt.replace("Best Friends Daftar", "Daftar Best Friends")
            stats["best_friends_daftar"] += 1
        if "Desain Pro" in nt and "pro design" in src.lower():
            nt = nt.replace("Desain Pro", "PRO Designs")
            stats["pro_designs"] += 1
        if "Desain profesional" in nt and "pro design" in src.lower():
            nt = nt.replace("Desain profesional", "PRO Designs")
            stats["pro_designs"] += 1
        if "Hubungi Penduduk" in nt and "call resident" in src.lower():
            nt = nt.replace("Hubungi Penduduk", "Panggil Penduduk")
            stats["call_resident"] += 1
        if "Sketsa Kamar" in nt and "room sketch" in src.lower():
            nt = nt.replace("Sketsa Kamar", "Sketsa Ruangan")
            stats["room_sketch"] += 1
        if "Pulau Tidur" in nt and "slumber island" in src.lower():
            nt = nt.replace("Pulau Tidur", "Slumber Island")
            stats["slumber_island"] += 1
        if "sebelum aku menyerahkan diri" in nt.lower() and "turn in" in src.lower():
            nt = re.sub(r"sebelum aku menyerahkan diri", "sebelum aku tidur", nt, flags=re.I)
            stats["turn_in"] += 1

        # 6. Fix currency 'lonceng' -> Bell Voucher / Bell Bag / Bell (only when source is currency Bell, not real bells!)
        if "lonceng" in nt.lower():
            sl = src.lower()
            is_real_bell = any(k in sl for k in ("wedding", "church", "doorbell", "dumbbell", "cowbell", "sleigh", "jingle", "ring", "wind", "temple", "brass", "nuptial", "bellflower", "bluebell", "tinker", "alarm"))
            if not is_real_bell:
                if "bell voucher" in sl:
                    nt = re.sub(r"\bvoucher lonceng\b", "Bell Voucher", nt, flags=re.I)
                    stats["bell_voucher"] += 1
                elif "bell bag" in sl:
                    nt = re.sub(r"\btas lonceng\b", "Bell Bag", nt, flags=re.I)
                    stats["bell_bag"] += 1
                elif "bell tree" in sl:
                    nt = re.sub(r"\bpohon lonceng\b", "Pohon Bells", nt, flags=re.I)
                    stats["bell_tree"] += 1
                elif re.search(r"\bBells?\b", src):
                    nt = re.sub(r"\blonceng\b", "Bells", nt, flags=re.I)
                    stats["bell_currency"] += 1

        # 7. Fix Nook Miles 'mil' -> 'Miles' (skip real distance contexts like Cheese Rolling / miles away / miles per hour)
        if re.search(r"\bmil\b", nt, re.I) and "mile" in src.lower():
            sl = src.lower()
            is_distance = any(k in sl for k in ("cheese", "miles away", "mile away", "miles per", "for miles", "hundred miles", "thousand miles", "million miles", "extra mile", "square mile", "run a mile", "ran a mile", "walk a mile", "swim a mile", "smile"))
            if not is_distance:
                nt2 = MIL_NUM_RE.sub(r"\1Miles", nt)
                # Also replace standalone 'mil' when Nook / Nook Stop / Nook Miles / Nook Mileage / ticket / point / bonus in source
                if any(k in sl for k in ("nook", "mile+", "miles+", "redeem", "bonus", "earn", "spend", "cost", "ticket", "fee", "pay")):
                    nt2 = re.sub(r"\bmil\b", "Miles", nt2, flags=re.I)
                if nt2 != nt:
                    nt = nt2
                    stats["nook_miles"] += 1

        # 8. Remove stray English ' a ' inside Indonesian sentences (skip untouched English & String-only item names)
        if " a " in nt and src not in string_only and len(EN_FUNC_RE.findall(nt)) <= 1:
            # Avoid touching phrases like "a la", "Vitamin A", "Grup A", "Opsi A", "Kelas A", "a.m."
            nt2 = re.sub(
                r"(?<![A-Za-z])(pakai|di|dari|dengan|untuk|buat|jadi|adalah|punya|ada|sebagai|memilih|menyiapkan|membuka|menemukan|mendapatkan|membeli|membuat|bikin|kasih|beri|mengambil|ambil|melihat|lihat|menjadi|seperti|kayak)\s+a\s+",
                r"\1 ",
                nt,
                flags=re.I,
            )
            # Also catch '\n a ' or ' a Pengontrol' / ' a Resident' / ' a tenda'
            nt2 = re.sub(r"(\s)a\s+(Pengontrol|Resident|Nook|Dodo|Custom|PRO|DIY|tenda|pulau|rumah|desain|item|kartu|tiket|paket|teman|pemain|karakter|hadiah|surat|lagu|foto|poster|ikan|serangga|fosil|pohon|bunga|buah|kursi|meja|lampu|pintu|dinding|lantai|atap|ruangan|kamar|pesta|acara|turnamen|sesi|misi|tugas|proyek|resep)\b", r"\1\2", nt2)
            if nt2 != nt:
                nt = nt2
                stats["stray_a"] += 1

        # 9. Fix mid-sentence capitalized 'Aku' -> 'aku' (only after lowercase letter or comma + space, never after .!? or start)
        if " Aku" in nt and src not in string_only:
            nt2 = MID_AKU_RE.sub(r"\1\2aku", nt)
            if nt2 != nt:
                nt = nt2
                stats["mid_aku"] += 1

        # Validate tags before saving
        if nt != tgt:
            nt_fixed, ok = tp.normalize_and_validate_tags(src, nt)
            if ok:
                updates.append((src, nt_fixed, meth))

    if updates:
        db.put_many(updates, overwrite_priority=True)
    print(f"Applied v1.2 cleanups to {len(updates)} rows. Breakdown: {dict(stats)}")


def verify_built_mod() -> None:
    mod_msg_dir = os.path.join(tp.MOD_ROMFS_DIR, "Message")
    mod_rstb_raw = af.unyaz0(
        open(os.path.join(tp.MOD_ROMFS_DIR, "System", "Resource", "ResourceSizeTable.srsizetable"), "rb").read()
    )

    def lookup_rstb(table: bytes, name: str) -> int:
        unique, collided = struct.unpack_from("<II", table, 4)
        coll_base = 12 + unique * 12
        for k in range(collided):
            off = coll_base + k * 136
            rn = table[off:off + 128].split(b"\x00", 1)[0].decode("utf-8", "replace")
            if rn == name:
                return struct.unpack_from("<I", table, off + 128)[0]
        crc = zlib.crc32(name.encode("utf-8")) & 0xFFFFFFFF
        for k in range(unique):
            off = 12 + k * 12
            if struct.unpack_from("<I", table, off)[0] == crc:
                return struct.unpack_from("<I", table, off + 4)[0]
        return -1

    PUA_RE = re.compile(r"[\ue000-\uf8ff]")
    total_msbt = total_msgs = tag_err = rstb_err = pua_err = en_left = 0
    for arc in tp.ALL_ARCHIVES:
        orig_raw = af.decompress_sarc_zs(os.path.join(tp.ROMFS_MSG_DIR, arc))
        mod_raw = af.decompress_sarc_zs(os.path.join(mod_msg_dir, arc))
        f1 = dict(af.parse_sarc(orig_raw)[2])
        f2 = af.parse_sarc(mod_raw)[2]
        for name, mdata in f2:
            if not name.endswith(".msbt"):
                continue
            total_msbt += 1
            _, oe = af.parse_msbt(f1[name])
            _, me = af.parse_msbt(mdata)
            for (osrc, ot), (mtgt, mt) in zip(oe, me):
                total_msgs += 1
                if sorted(ot) != sorted(mt):
                    tag_err += 1
                if not tp._should_skip_msbt(name):
                    if Counter(PUA_RE.findall(osrc)) != Counter(PUA_RE.findall(mtgt)):
                        pua_err += 1
                    if tp.is_translatable(osrc) and len(EN_FUNC_RE.findall(mtgt)) >= 3 and mtgt != osrc:
                        en_left += 1
        if lookup_rstb(mod_rstb_raw, "Message/" + arc[:-3]) < len(mod_raw):
            rstb_err += 1

    print(
        f"\nV1.2 FINAL AUDIT: msbt={total_msbt}/3086, msgs={total_msgs}/120498, "
        f"tag_err={tag_err}, pua_err={pua_err}, rstb_err={rstb_err}, mixed_en_left={en_left}"
    )


def main() -> None:
    db = tp.TranslationDB(tp.DB_PATH)
    try:
        retranslate_english_leftovers(db)
        apply_global_v12_cleanups(db)
        polish_ui_intro.apply_polish()
        tp.build_and_install_mod(db)
    finally:
        db.close()

    verify_built_mod()
    package_release_zip.build_zip()


if __name__ == "__main__":
    main()
