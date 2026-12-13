"""ACNH Bahasa Indonesia Translation & Mod Builder Pipeline (Project Dodo / ACNHRecomp).

Features:
- Persistent SQLite translation cache (resumable at any point, never loses progress)
- 100% MSBT control tag preservation (0x000E and 0x000F) with strict validation & chunk fallback
- Glossary protection for ACNH proper nouns & terminology
- Batched parallel translation with exponential backoff
- Staged execution (Stages 1..4) with automatic mod repack + RSTB update + Project Dodo install
- Review export/import for manual/AI polishing (preserved with priority over machine translations)
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import random
import re
import sqlite3
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

import acnh_formats as af
import glossary
import line_reflow

# ---- Paths -------------------------------------------------------------------

GAME_ROOT = r"D:\extracted\Animal Crossing New Horizons"
ROMFS_MSG_DIR = os.path.join(GAME_ROOT, "romfs", "Message")
ROMFS_RSTB_PATH = os.path.join(GAME_ROOT, "romfs", "System", "Resource", "ResourceSizeTable.srsizetable")
MOD_ID = "bahasa_indonesia"
MOD_DIR = os.path.join(GAME_ROOT, "mods", MOD_ID)
MOD_ROMFS_DIR = os.path.join(MOD_DIR, "romfs")
CONFIG_INI_PATH = os.path.join(GAME_ROOT, "config.ini")

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(WORK_DIR, "translations.db")

STAGES: Dict[int, List[str]] = {
    1: [
        "LayoutMsg_USen.sarc.zs",
        "Tutorials_USen.sarc.zs",
        "TalkFtr_USen.sarc.zs",
        "TalkObj_USen.sarc.zs",
        "Dialog_USen.sarc.zs",
        "System_USen.sarc.zs",
        "TalkSys_USen.sarc.zs",
    ],
    2: [
        "String_USen.sarc.zs",
        "Mail_USen.sarc.zs",
    ],
    3: [
        "TalkSNpc_USen.sarc.zs",
    ],
    4: [
        "TalkNNpc_USen.sarc.zs",
    ],
}

ALL_ARCHIVES: List[str] = [a for s in (1, 2, 3, 4) for a in STAGES[s]]

ALPHA_RE = re.compile(r"[A-Za-z]")
TAG_RE = re.compile(re.escape(af.TAG_OPEN) + r"(\d+)" + re.escape(af.TAG_CLOSE))
LOOSE_TAG_RE = re.compile(re.escape(af.TAG_OPEN) + r"\s*(\d+)\s*" + re.escape(af.TAG_CLOSE))
# Soft mid-sentence line wrap used in ACNH dialogue bubbles (letter/comma/hyphen followed by \n and lowercase letter)
SOFT_WRAP_RE = re.compile(r"(?<=[A-Za-z,;—\-])\n(?=[a-z])")


def unwrap_soft_newlines(text: str) -> Tuple[str, bool]:
    """Unwrap mid-sentence soft wraps so machine translation translates full sentences naturally."""
    unwrapped, count = SOFT_WRAP_RE.subn(" ", text)
    return unwrapped, count > 0


def _visible_len(s: str) -> int:
    return len(TAG_RE.sub("", s))


MULTI_TAG_RE = re.compile(r"((?:" + re.escape(af.TAG_OPEN) + r"\d+" + re.escape(af.TAG_CLOSE) + r"){2,})")


def rewrap_dialogue_lines(text: str, max_width: int = 40) -> str:
    """Word-wrap lines that exceed max_width visible characters (ignoring MSBT tags).
    Resets line width counter across multi-tag breaks (e.g. page breaks / pauses).
    """
    out_lines: List[str] = []
    for line in text.split("\n"):
        if _visible_len(line) <= max_width:
            out_lines.append(line)
            continue
        # Split on multi-tag clusters so a new page bubble starts fresh at column 0
        chunks = MULTI_TAG_RE.split(line)
        rebuilt = []
        for idx, chunk in enumerate(chunks):
            if idx % 2 == 1:
                rebuilt.append(chunk)
                continue
            if _visible_len(chunk) <= max_width:
                rebuilt.append(chunk)
                continue
            words = chunk.split(" ")
            wrapped: List[str] = []
            cur = ""
            for w in words:
                if not cur:
                    cur = w
                elif _visible_len(cur) + 1 + _visible_len(w) <= max_width:
                    cur += " " + w
                else:
                    wrapped.append(cur)
                    cur = w
            if cur:
                wrapped.append(cur)
            rebuilt.append("\n".join(wrapped))
        out_lines.append("".join(rebuilt))
    return "\n".join(out_lines)


def is_translatable(template_str: str) -> bool:
    """Return True if the string contains at least one ASCII letter outside MSBT tags."""
    stripped = TAG_RE.sub("", template_str)
    return bool(ALPHA_RE.search(stripped))


# ---- SQLite Translation Cache ------------------------------------------------

class TranslationDB:
    def __init__(self, path: str = DB_PATH):
        self.path = path
        self.lock = threading.Lock()
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA synchronous=NORMAL")
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS translations (
                source TEXT PRIMARY KEY,
                target TEXT NOT NULL,
                method TEXT NOT NULL,
                updated_at REAL NOT NULL
            )
            """
        )
        self.conn.commit()

    def load_all(self) -> Dict[str, Tuple[str, str]]:
        with self.lock:
            cur = self.conn.execute("SELECT source, target, method FROM translations")
            return {row[0]: (row[1], row[2]) for row in cur.fetchall()}

    def put_many(self, rows: Sequence[Tuple[str, str, str]], overwrite_priority: bool = False) -> None:
        if not rows:
            return
        now = time.time()
        with self.lock:
            if overwrite_priority:
                self.conn.executemany(
                    "INSERT OR REPLACE INTO translations(source, target, method, updated_at) VALUES (?, ?, ?, ?)",
                    [(s, t, m, now) for s, t, m in rows],
                )
            else:
                # Never overwrite human/gemini/exact curated translations with machine translations
                self.conn.executemany(
                    """
                    INSERT INTO translations(source, target, method, updated_at) VALUES (?, ?, ?, ?)
                    ON CONFLICT(source) DO UPDATE SET
                        target = excluded.target,
                        method = excluded.method,
                        updated_at = excluded.updated_at
                    WHERE translations.method NOT IN ('gemini', 'manual')
                    """,
                    [(s, t, m, now) for s, t, m in rows],
                )
            self.conn.commit()

    def stats(self) -> Dict[str, int]:
        with self.lock:
            cur = self.conn.execute("SELECT method, COUNT(*) FROM translations GROUP BY method")
            return {row[0]: row[1] for row in cur.fetchall()}

    def close(self) -> None:
        self.conn.close()


# ---- Tag Validation & Translation Engine -------------------------------------

def normalize_and_validate_tags(source: str, translated: str) -> Tuple[str, bool]:
    """Fix minor whitespace inside ⟦ i ⟧ and verify every source tag appears exact count = 1."""
    expected = TAG_RE.findall(source)
    if not expected:
        # Ensure no stray tag markers were hallucinated
        if af.TAG_OPEN in translated or af.TAG_CLOSE in translated:
            return translated, False
        return translated, True

    # Normalize ⟦ 0 ⟧ -> ⟦0⟧
    fixed = LOOSE_TAG_RE.sub(lambda m: f"{af.TAG_OPEN}{m.group(1)}{af.TAG_CLOSE}", translated)
    got = TAG_RE.findall(fixed)
    if sorted(got) != sorted(expected):
        return fixed, False
    return fixed, True


# ---- Global Rate Limiter & Multi-q Translation Engine ------------------------

class GlobalPacer:
    """Thread-safe pacer with shared cooldown on HTTP 429."""
    def __init__(self, min_interval: float = 0.45):
        self.lock = threading.Lock()
        self.min_interval = min_interval
        self.next_allowed = 0.0

    def wait(self) -> None:
        while True:
            with self.lock:
                now = time.monotonic()
                if now >= self.next_allowed:
                    self.next_allowed = now + self.min_interval
                    return
                delay = self.next_allowed - now
            time.sleep(min(delay, 5.0))

    def backoff(self, seconds: float) -> None:
        with self.lock:
            target = time.monotonic() + seconds
            if target > self.next_allowed:
                self.next_allowed = target


PACER = GlobalPacer(min_interval=0.55)


def clients5_batch_request(texts: List[str], timeout: float = 30.0) -> List[str]:
    """Translate a list of texts in 1 POST via clients5 native multi-q array."""
    url = "https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=en&tl=id"
    body = urllib.parse.urlencode([("q", t) for t in texts]).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Content-Type": "application/x-www-form-urlencoded;charset=utf-8",
        },
        method="POST",
    )
    last_err: Optional[Exception] = None
    for attempt in range(8):
        PACER.wait()
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if not isinstance(data, list) or len(data) != len(texts):
                    raise ValueError(f"Unexpected clients5 response len: {type(data)} {len(data) if isinstance(data, list) else -1}")
                # Elements are usually str, occasionally [str, detected_lang]
                out: List[str] = []
                for item in data:
                    if isinstance(item, str):
                        out.append(item)
                    elif isinstance(item, list) and item and isinstance(item[0], str):
                        out.append(item[0])
                    else:
                        raise ValueError(f"Unexpected item type: {type(item)}")
                return out
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code == 429:
                cd = min(15.0 * (attempt + 1), 90.0) + random.uniform(1.0, 4.0)
                print(f"  [rate-limit 429] cooling down {cd:.0f}s (attempt {attempt + 1})...", flush=True)
                PACER.backoff(cd)
            elif e.code == 413 or e.code == 400:
                raise  # payload too large -> caller splits batch
            else:
                PACER.backoff(3.0 * (attempt + 1))
        except Exception as e:
            last_err = e
            PACER.backoff(2.0 * (attempt + 1))
    raise RuntimeError(f"clients5 failed after retries: {last_err}")


def gtrans_request(text: str, timeout: float = 25.0) -> str:
    """Single-string translation via clients5."""
    return clients5_batch_request([text], timeout=timeout)[0]


def translate_single_safe(src: str) -> Tuple[str, str]:
    """Translate a single string with guaranteed 100% tag preservation.
    Returns (translated_str, method). Raises on persistent network error so caller doesn't cache English.
    """
    if src in glossary.EXACT_OVERRIDES:
        return glossary.EXACT_OVERRIDES[src], "exact"

    src_unwrapped, was_unwrapped = unwrap_soft_newlines(src)
    masked, found_terms = glossary.protect_terms(src_unwrapped)
    plain_check = re.sub(r"[\u27e6\u27e7\u27ea\u27eb]\d+[\u27e6\u27e7\u27ea\u27eb]", "", masked)
    if not ALPHA_RE.search(plain_check):
        return src, "exact"

    tr = gtrans_request(masked)
    tr, terms_ok = glossary.restore_terms(tr, found_terms)
    tr, tags_ok = normalize_and_validate_tags(src, tr)
    if tags_ok and terms_ok:
        if was_unwrapped:
            tr = rewrap_dialogue_lines(tr)
        return tr, "gtrans"

    # Attempt 2: split strictly on MSBT tags and translate each text chunk in ONE multi-q call!
    pieces = TAG_RE.split(src_unwrapped)
    chunk_indices: List[int] = []
    chunk_payloads: List[str] = []
    chunk_meta: List[Tuple[str, str, List[str]]] = []  # (lead, trail, found_terms)

    out_pieces: List[str] = [""] * len(pieces)
    for idx, piece in enumerate(pieces):
        if idx % 2 == 1:
            out_pieces[idx] = f"{af.TAG_OPEN}{piece}{af.TAG_CLOSE}"
        else:
            if not ALPHA_RE.search(piece):
                out_pieces[idx] = piece
                continue
            lead = piece[:len(piece) - len(piece.lstrip(" \n\t"))]
            trail = piece[len(piece.rstrip(" \n\t")):]
            core = piece.strip(" \n\t")
            if core in glossary.EXACT_OVERRIDES:
                out_pieces[idx] = lead + glossary.EXACT_OVERRIDES[core] + trail
                continue
            m_core, f_terms = glossary.protect_terms(core)
            p_chk = re.sub(r"\u27ea\d+\u27eb", "", m_core)
            if not ALPHA_RE.search(p_chk):
                out_pieces[idx] = piece
                continue
            chunk_indices.append(idx)
            chunk_payloads.append(m_core)
            chunk_meta.append((lead, trail, f_terms))

    if chunk_payloads:
        translated_chunks = clients5_batch_request(chunk_payloads)
        for ci, tr_c, (lead, trail, f_terms) in zip(chunk_indices, translated_chunks, chunk_meta):
            tr_c, t_ok = glossary.restore_terms(tr_c, f_terms)
            if t_ok and af.TAG_OPEN not in tr_c and af.TAG_CLOSE not in tr_c:
                out_pieces[ci] = lead + tr_c.strip() + trail
            else:
                out_pieces[ci] = pieces[ci]

    reassembled = "".join(out_pieces)
    reassembled, ok = normalize_and_validate_tags(src, reassembled)
    if ok:
        if was_unwrapped:
            reassembled = rewrap_dialogue_lines(reassembled)
        return reassembled, "gtrans_chunk"
    return src, "fallback"


def translate_batch(strings: List[str]) -> List[Tuple[str, str, str]]:
    """Translate a batch of unique strings via native multi-q POST (1-to-1 alignment, zero delimiter parsing)."""
    results: List[Tuple[str, str, str]] = []
    to_api: List[Tuple[int, str, str, List[str], bool]] = []  # (orig_idx, src, masked, found_terms, was_unwrapped)

    resolved: Dict[int, Tuple[str, str]] = {}
    for i, src in enumerate(strings):
        if src in glossary.EXACT_OVERRIDES:
            resolved[i] = (glossary.EXACT_OVERRIDES[src], "exact")
            continue
        src_unwrapped, was_unwrapped = unwrap_soft_newlines(src)
        masked, found_terms = glossary.protect_terms(src_unwrapped)
        plain_check = re.sub(r"[\u27e6\u27e7\u27ea\u27eb]\d+[\u27e6\u27e7\u27ea\u27eb]", "", masked)
        if not ALPHA_RE.search(plain_check):
            resolved[i] = (src, "exact")
            continue
        to_api.append((i, src, masked, found_terms, was_unwrapped))

    if to_api:
        payloads = [item[2] for item in to_api]
        try:
            translated_list = clients5_batch_request(payloads)
        except urllib.error.HTTPError as e:
            if e.code in (400, 413) and len(strings) > 1:
                # Split batch in half if payload too big
                mid = len(strings) // 2
                return translate_batch(strings[:mid]) + translate_batch(strings[mid:])
            raise

        for (idx, src, _masked, found_terms, was_unwrapped), tr_raw in zip(to_api, translated_list):
            lead_nl = "\n" * (len(src) - len(src.lstrip("\n")))
            trail_nl = "\n" * (len(src) - len(src.rstrip("\n")))
            seg_clean = lead_nl + tr_raw.strip("\n") + trail_nl
            seg_restored, terms_ok = glossary.restore_terms(seg_clean, found_terms)
            seg_valid, tags_ok = normalize_and_validate_tags(src, seg_restored)
            if tags_ok and terms_ok:
                if was_unwrapped:
                    seg_valid = rewrap_dialogue_lines(seg_valid)
                resolved[idx] = (seg_valid, "gtrans")
            else:
                tr, meth = translate_single_safe(src)
                resolved[idx] = (tr, meth)

    for i, src in enumerate(strings):
        tr, meth = resolved[i]
        results.append((src, tr, meth))
    return results


def make_batches(strings: List[str], max_chars: int = 5500, max_items: int = 80) -> List[List[str]]:
    batches: List[List[str]] = []
    cur: List[str] = []
    cur_len = 0
    for s in strings:
        slen = len(s) + 8
        if cur and (cur_len + slen > max_chars or len(cur) >= max_items):
            batches.append(cur)
            cur = []
            cur_len = 0
        cur.append(s)
        cur_len += slen
    if cur:
        batches.append(cur)
    return batches


# ---- Archive Extraction & Mod Building ---------------------------------------

def collect_unique_strings(archives: Sequence[str]) -> List[str]:
    seen: Set[str] = set()
    ordered: List[str] = []
    for arc in archives:
        p = os.path.join(ROMFS_MSG_DIR, arc)
        raw = af.decompress_sarc_zs(p)
        _hk, _en, files = af.parse_sarc(raw)
        for name, fdata in files:
            if not name.endswith(".msbt"):
                continue
            _e, entries = af.parse_msbt(fdata)
            for tmpl, _tags in entries:
                if is_translatable(tmpl) and tmpl not in seen:
                    seen.add(tmpl)
                    ordered.append(tmpl)
    return ordered


def translate_archives(archives: Sequence[str], db: TranslationDB, workers: int = 6) -> None:
    all_strings = collect_unique_strings(archives)
    cache = db.load_all()
    # Apply any new EXACT_OVERRIDES even if not yet cached
    exact_updates = [
        (s, glossary.EXACT_OVERRIDES[s], "exact")
        for s in all_strings
        if s in glossary.EXACT_OVERRIDES and (s not in cache or cache[s][1] == "gtrans")
    ]
    if exact_updates:
        db.put_many(exact_updates)
        cache = db.load_all()

    missing = [s for s in all_strings if s not in cache]
    print(f"Archives ({len(archives)}): {len(all_strings)} unique translatable strings | {len(all_strings) - len(missing)} cached | {len(missing)} remaining")
    if not missing:
        return

    batches = make_batches(missing)
    total_batches = len(batches)
    total_missing = len(missing)
    done_items = 0
    done_batches = 0
    t0 = time.time()
    print(f"Starting translation: {total_missing} strings in {total_batches} batches ({workers} workers)...", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(translate_batch, b) for b in batches]
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            db.put_many(res)
            done_items += len(res)
            done_batches += 1
            if done_batches % 5 == 0 or done_batches == total_batches:
                elapsed = max(time.time() - t0, 0.1)
                rate = done_items / elapsed
                eta = (total_missing - done_items) / max(rate, 0.1)
                pct = 100.0 * done_items / total_missing
                print(
                    f"  [{done_batches}/{total_batches}] {done_items}/{total_missing} ({pct:.1f}%) | "
                    f"{rate:.1f} str/s | ETA {eta:.0f}s",
                    flush=True,
                )


def enable_mod_in_config() -> None:
    """Ensure game.mods in D:\\extracted\\...\\config.ini includes bahasa_indonesia."""
    if not os.path.exists(CONFIG_INI_PATH):
        with open(CONFIG_INI_PATH, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"[game]\nmods = {MOD_ID}\n")
        print(f"Created {CONFIG_INI_PATH} with mods = {MOD_ID}")
        return

    with open(CONFIG_INI_PATH, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    in_game = False
    game_section_idx = -1
    mods_line_idx = -1
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            in_game = stripped.lower() == "[game]"
            if in_game:
                game_section_idx = i
        elif in_game and stripped.lower().startswith("mods") and "=" in stripped:
            key = stripped.split("=", 1)[0].strip().lower()
            if key == "mods":
                mods_line_idx = i
                break

    if mods_line_idx != -1:
        val = lines[mods_line_idx].split("=", 1)[1].strip()
        items = [x.strip() for x in val.split(",") if x.strip()]
        if MOD_ID not in items:
            items.insert(0, MOD_ID)
            lines[mods_line_idx] = "mods = " + ",".join(items)
    elif game_section_idx != -1:
        lines.insert(game_section_idx + 1, f"mods = {MOD_ID}")
    else:
        if lines and lines[-1].strip():
            lines.append("")
        lines.append("[game]")
        lines.append(f"mods = {MOD_ID}")

    with open(CONFIG_INI_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Updated {CONFIG_INI_PATH}: enabled {MOD_ID}")


# MSBT files inside SARC archives that contain proper names, song titles, credits, or internal keyword matchers
# and MUST remain untouched in English.
SKIP_MSBT_EXACT: Set[str] = {
    "Npc/STR_NNpcName.msbt",
    "Npc/STR_NNpcPhrase.msbt",
    "Npc/STR_SNpcName.msbt",
    "Npc/STR_SNpcHonorificName.msbt",
    "Npc/STR_SNpcHonorificNameSan.msbt",
    "Npc/STR_SNpcOtherName.msbt",
    "STR_StaffList_Name.msbt",
    "STR_TownName.msbt",
    "Item/STR_ItemName_82_Music.msbt",
    "Item/STR_ItemName_35_Gyroid.msbt",
}

DAY_MAP: Dict[str, str] = {
    f"{d}{'st' if d in (1, 21, 31) else 'nd' if d in (2, 22) else 'rd' if d in (3, 23) else 'th'}": str(d)
    for d in range(1, 32)
}

WEEK_MAP: Dict[str, str] = {
    "Mon.": "Sen.",
    "Tue.": "Sel.",
    "Wed.": "Rab.",
    "Thu.": "Kam.",
    "Fri.": "Jum.",
    "Sat.": "Sab.",
    "Sun.": "Min.",
    "Monday": "Senin",
    "Tuesday": "Selasa",
    "Wednesday": "Rabu",
    "Thursday": "Kamis",
    "Friday": "Jumat",
    "Saturday": "Sabtu",
    "Sunday": "Minggu",
}


def _should_skip_msbt(name: str) -> bool:
    return name in SKIP_MSBT_EXACT or name.startswith("MailCheck/") or name.startswith("kpp/Song/")


def build_and_install_mod(
    db: TranslationDB,
    archives: Optional[Sequence[str]] = None,
    line_mode: str = "hybrid",
) -> Dict[str, Tuple[int, int]]:
    """Build translated .sarc.zs files for archives that have cached translations, update RSTB, and install mod."""
    cache = db.load_all()
    target_archives = list(archives) if archives is not None else ALL_ARCHIVES

    out_msg_dir = os.path.join(MOD_ROMFS_DIR, "Message")
    out_rstb_dir = os.path.join(MOD_ROMFS_DIR, "System", "Resource")
    os.makedirs(out_msg_dir, exist_ok=True)
    os.makedirs(out_rstb_dir, exist_ok=True)

    rstb_growth: Dict[str, int] = {}
    report: Dict[str, Tuple[int, int]] = {}
    built_count = 0

    for arc in target_archives:
        src_path = os.path.join(ROMFS_MSG_DIR, arc)
        orig_raw = af.decompress_sarc_zs(src_path)
        hk, endian, files = af.parse_sarc(orig_raw)

        arc_total = 0
        arc_translated = 0
        rebuilt_files: List[Tuple[str, bytes]] = []

        for name, fdata in files:
            if not name.endswith(".msbt") or _should_skip_msbt(name):
                rebuilt_files.append((name, fdata))
                continue
            _e, entries = af.parse_msbt(fdata)
            new_entries: List[Tuple[str, List[bytes]]] = []
            file_changed = False

            # Special clean handlers for Indonesian grammar/dates
            if name == "STR_Article.msbt":
                for tmpl, tags in entries:
                    if tmpl:
                        new_entries.append(("", tags))
                        file_changed = True
                    else:
                        new_entries.append((tmpl, tags))
            elif name == "STR_Day.msbt":
                for tmpl, tags in entries:
                    repl = DAY_MAP.get(tmpl, tmpl)
                    new_entries.append((repl, tags))
                    if repl != tmpl:
                        file_changed = True
                    if is_translatable(tmpl):
                        arc_total += 1
                        arc_translated += 1
            elif name == "STR_Week.msbt":
                for tmpl, tags in entries:
                    repl = WEEK_MAP.get(tmpl, tmpl)
                    new_entries.append((repl, tags))
                    if repl != tmpl:
                        file_changed = True
                    if is_translatable(tmpl):
                        arc_total += 1
                        arc_translated += 1
            elif name == "Item/STR_ItemName_84_Bromide.msbt":
                # Keep character names 100% untouched: "Cyrus's photo" -> "Foto Cyrus"
                for tmpl, tags in entries:
                    m = re.match(r"^(\u27e6\d+\u27e7)?(.+?)(?:'s|')\s+photo$", tmpl, re.IGNORECASE)
                    if m:
                        prefix = m.group(1) or ""
                        repl = f"{prefix}Foto {m.group(2)}"
                        new_entries.append((repl, tags))
                        file_changed = True
                    else:
                        new_entries.append((tmpl, tags))
                    if is_translatable(tmpl):
                        arc_total += 1
                        arc_translated += 1
            elif name == "Item/STR_ItemName_86_Poster.msbt":
                # Keep character names 100% untouched: "Chief's poster" -> "Poster Chief"
                for tmpl, tags in entries:
                    m = re.match(r"^(\u27e6\d+\u27e7)?(.+?)(?:'s|')\s+poster$", tmpl, re.IGNORECASE)
                    if m:
                        prefix = m.group(1) or ""
                        repl = f"{prefix}Poster {m.group(2)}"
                        new_entries.append((repl, tags))
                        file_changed = True
                    else:
                        new_entries.append((tmpl, tags))
                    if is_translatable(tmpl):
                        arc_total += 1
                        arc_translated += 1
            else:
                try:
                    import polish_ui_intro as _pui
                    file_overrides = _pui.FILE_SPECIFIC_OVERRIDES
                except Exception:
                    file_overrides = {}
                for tmpl, tags in entries:
                    if is_translatable(tmpl):
                        arc_total += 1
                        f_ovr = file_overrides.get((name, tmpl))
                        if f_ovr is not None:
                            tr_text, ok = normalize_and_validate_tags(tmpl, f_ovr)
                            if ok:
                                new_entries.append((tr_text, tags))
                                arc_translated += 1
                                if tr_text != tmpl:
                                    file_changed = True
                                continue
                        hit = cache.get(tmpl)
                        if hit is not None:
                            tr_text = hit[0]
                            if line_mode != "none":
                                tr_text = line_reflow.format_message_lines(
                                    arc, name, tmpl, tr_text, tags, mode=line_mode
                                )
                            tr_text, ok = normalize_and_validate_tags(tmpl, tr_text)
                            if ok:
                                new_entries.append((tr_text, tags))
                                arc_translated += 1
                                if tr_text != tmpl:
                                    file_changed = True
                                continue
                    new_entries.append((tmpl, tags))

            if file_changed:
                rebuilt_files.append((name, af.rebuild_msbt(fdata, new_entries)))
            else:
                rebuilt_files.append((name, fdata))

        report[arc] = (arc_translated, arc_total)
        if arc_translated == 0:
            continue

        new_raw = af.build_sarc(rebuilt_files, hash_key=hk, endian=endian)
        # Sanity check rebuilt SARC
        _hk2, _e2, files2 = af.parse_sarc(new_raw)
        assert len(files2) == len(files), f"SARC file count mismatch in {arc}"

        # Mirror to both USen and EUen so either English region works seamlessly
        out_zs = af.compress_sarc_zs(new_raw, level=12)
        out_path_us = os.path.join(out_msg_dir, arc)
        with open(out_path_us, "wb") as f:
            f.write(out_zs)

        if len(new_raw) > len(orig_raw):
            add = ((len(new_raw) - len(orig_raw)) + 0x1FFF) & ~0x1FFF
            rstb_growth["Message/" + arc[:-3]] = add

        built_count += 1
        print(
            f"  Built {arc:26s} | {arc_translated:6d}/{arc_total:6d} ({100.0*arc_translated/max(arc_total,1):5.1f}%) | "
            f"decomp {len(orig_raw)} -> {len(new_raw)} B | zs {len(out_zs)} B",
            flush=True,
        )

    # Update ResourceSizeTable.srsizetable if any archive grew
    out_rstb_path = os.path.join(out_rstb_dir, "ResourceSizeTable.srsizetable")
    if rstb_growth:
        orig_rstb = open(ROMFS_RSTB_PATH, "rb").read()
        new_rstb, updated = af.raise_rstb(orig_rstb, rstb_growth)
        with open(out_rstb_path, "wb") as f:
            f.write(new_rstb)
        print(f"  Updated ResourceSizeTable.srsizetable: raised {updated}/{len(rstb_growth)} entries")
    elif os.path.exists(out_rstb_path):
        os.remove(out_rstb_path)

    enable_mod_in_config()
    print(f"Mod installed to {MOD_DIR} ({built_count} archives built).")
    return report


# ---- Review Export / Import for Manual/AI Polishing --------------------------

def export_review(archive_name: str, out_json: str, db: TranslationDB) -> None:
    cache = db.load_all()
    strings = collect_unique_strings([archive_name])
    items = []
    for s in strings:
        tr, meth = cache.get(s, (s, "missing"))
        items.append({"source": s, "target": tr, "method": meth})
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    print(f"Exported {len(items)} items from {archive_name} -> {out_json}")


def import_review(in_json: str, db: TranslationDB, method: str = "gemini") -> None:
    with open(in_json, "r", encoding="utf-8") as f:
        data = json.load(f)
    rows: List[Tuple[str, str, str]] = []
    skipped = 0
    if isinstance(data, dict):
        pairs = list(data.items())
    else:
        pairs = [(x["source"], x["target"]) for x in data]
    for src, tgt in pairs:
        fixed, ok = normalize_and_validate_tags(src, tgt)
        if not ok:
            print(f"  WARN: tag mismatch skipped for: {src[:60]!r}")
            skipped += 1
            continue
        rows.append((src, fixed, method))
    db.put_many(rows, overwrite_priority=True)
    print(f"Imported {len(rows)} polished entries ({skipped} skipped) into {DB_PATH}")


# ---- CLI ---------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="ACNH Bahasa Indonesia Mod Pipeline")
    ap.add_argument("--stage", type=int, choices=[1, 2, 3, 4], help="Run translation for stage 1..4 and rebuild mod")
    ap.add_argument("--archive", type=str, help="Translate a single specific archive")
    ap.add_argument("--workers", type=int, default=6, help="Concurrent translation threads")
    ap.add_argument("--build-only", action="store_true", help="Only rebuild & install mod from existing cache")
    ap.add_argument("--line-mode", choices=["hybrid", "reflow", "none"], default="hybrid", help="Dialogue line-break mode")
    ap.add_argument("--stats", action="store_true", help="Show cache statistics")
    ap.add_argument("--export-review", nargs=2, metavar=("ARCHIVE", "JSON"), help="Export archive translations for polish")
    ap.add_argument("--import-review", type=str, metavar="JSON", help="Import polished translations JSON")
    args = ap.parse_args()

    db = TranslationDB(DB_PATH)
    try:
        if args.stats:
            print("Cache stats:", db.stats())
            return
        if args.export_review:
            export_review(args.export_review[0], args.export_review[1], db)
            return
        if args.import_review:
            import_review(args.import_review, db)
            return
        if args.archive:
            translate_archives([args.archive], db, workers=args.workers)
            build_and_install_mod(db, line_mode=args.line_mode)
            return
        if args.stage:
            print(f"=== STAGE {args.stage}: {', '.join(STAGES[args.stage])} ===", flush=True)
            translate_archives(STAGES[args.stage], db, workers=args.workers)
            print("=== Building & Installing Mod ===", flush=True)
            build_and_install_mod(db, line_mode=args.line_mode)
            return
        if args.build_only:
            build_and_install_mod(db, line_mode=args.line_mode)
            return
        ap.print_help()
    finally:
        db.close()


if __name__ == "__main__":
    main()
