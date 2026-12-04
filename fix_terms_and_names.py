"""Targeted re-translator for strings where ACNH terms or NPC names got translated away.

Only re-translates the small subset of rows (~1-2% of DB) that lost a protected term/name,
then runs casualize_id on them so everything stays casual and consistent.
"""
from __future__ import annotations

import concurrent.futures
import re
import sqlite3
import time
from typing import List, Set, Tuple

import casualize_id as cid
import glossary
import translate_pipeline as tp


def find_affected_rows() -> Tuple[List[Tuple[str, str]], List[str]]:
    """Return (exact_updates, to_retranslate_sources)."""
    conn = sqlite3.connect(tp.DB_PATH)
    rows = conn.execute("SELECT source, target, method FROM translations").fetchall()
    conn.close()

    string_only = cid.get_string_only_sources()
    exact_updates: List[Tuple[str, str]] = []
    to_retranslate: List[str] = []

    for src, tgt, meth in rows:
        if meth in ("gemini", "manual"):
            continue
        if src in glossary.EXACT_OVERRIDES:
            want = glossary.EXACT_OVERRIDES[src]
            if tgt != want:
                exact_updates.append((src, want))
            continue

        # Check if any protected ACNH term or NPC name appears in source (even across \n)
        # and is missing from target!
        matches = list(glossary.TERM_REGEX.finditer(src))
        if not matches:
            continue
        tgt_flat = re.sub(r"\s+", " ", tgt).lower()
        lost_term = False
        for m in matches:
            term = re.sub(r"\s+", " ", m.group(0)).strip()
            # Normalize plural/case check
            if term.lower() not in tgt_flat:
                lost_term = True
                break
        if lost_term:
            # Skip String-only photo/poster items (handled deterministically at build time)
            if src in string_only and re.search(r"(?:'s|')\s+(?:photo|poster)$", src, re.I):
                continue
            to_retranslate.append(src)

    return exact_updates, to_retranslate


def main() -> None:
    exact_updates, to_retranslate = find_affected_rows()
    print(f"Found {len(exact_updates)} exact overrides to apply, {len(to_retranslate)} strings with lost ACNH terms/names to re-translate.")

    db = tp.TranslationDB(tp.DB_PATH)
    try:
        if exact_updates:
            db.put_many([(s, t, "exact") for s, t in exact_updates], overwrite_priority=False)
            print(f"Applied {len(exact_updates)} exact glossary overrides.")

        if to_retranslate:
            string_only = cid.get_string_only_sources()
            batches = tp.make_batches(to_retranslate, max_chars=5200, max_items=70)
            print(f"Re-translating {len(to_retranslate)} strings in {len(batches)} batches (3 workers)...", flush=True)
            done = 0
            t0 = time.time()
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
                futs = [ex.submit(tp.translate_batch, b) for b in batches]
                for idx, fut in enumerate(concurrent.futures.as_completed(futs), 1):
                    res = fut.result()
                    casual_rows = []
                    for src, tr, meth in res:
                        if meth != "exact" and src not in string_only:
                            tr = cid.casualize_text(src, tr)
                        elif meth != "exact" and re.search(r"\b([Aa]nda|[Ss]aya)\b", tr):
                            tr = cid.casualize_text(src, tr)
                        casual_rows.append((src, tr, meth))
                    db.put_many(casual_rows, overwrite_priority=False)
                    done += len(casual_rows)
                    if idx % 5 == 0 or idx == len(batches):
                        rate = done / max(time.time() - t0, 0.1)
                        print(f"  [{idx}/{len(batches)}] {done}/{len(to_retranslate)} ({rate:.1f} str/s)", flush=True)

        # Also apply the new awkward-idiom cleanup rules across remaining non-gemini rows
        print("Applying updated casual & awkward-idiom cleanup across DB...", flush=True)
        conn = sqlite3.connect(tp.DB_PATH)
        all_rows = conn.execute("SELECT source, target, method FROM translations").fetchall()
        conn.close()
        string_only = cid.get_string_only_sources()
        cleanup_rows = []
        for src, tgt, meth in all_rows:
            if meth in ("gemini", "manual", "exact"):
                continue
            if src in string_only and not re.search(r"\b([Aa]nda|[Ss]aya|Desain|Alamat|Hari\s+Turki|Hari\s+Kelinci|Hari\s+Mainan|Penghapusan\s+Bug|Turnamen\s+Memancing|Pasar\s+Tangkai)\b", tgt, re.I):
                continue
            new_t = cid.casualize_text(src, tgt)
            if new_t != tgt:
                cleanup_rows.append((src, new_t, meth))
        if cleanup_rows:
            db.put_many(cleanup_rows, overwrite_priority=False)
        print(f"Cleaned up {len(cleanup_rows)} additional rows.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
