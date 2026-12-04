"""Binary handlers for ACNH SARC (.sarc.zs), MSBT, and ResourceSizeTable (Yaz0/RSTC)."""
from __future__ import annotations

import struct
import zlib
from compression import zstd
from typing import Dict, List, Tuple


# ---- SARC --------------------------------------------------------------------

def sarc_hash(name: str, key: int = 0x65) -> int:
    h = 0
    for b in name.encode("utf-8"):
        h = (h * key + b) & 0xFFFFFFFF
    return h


def parse_sarc(data: bytes) -> Tuple[int, str, List[Tuple[str, bytes]]]:
    """Return (hash_key, endian, [(name, bytes), ...])."""
    if data[:4] != b"SARC":
        raise ValueError("Not a SARC archive")
    hlen, bom = struct.unpack_from("<HH", data, 4)
    endian = "<" if bom == 0xFEFF else ">"
    if endian == ">":
        hlen = struct.unpack_from(">H", data, 4)[0]
    _file_size, data_off = struct.unpack_from(endian + "II", data, 8)
    sfat_off = hlen
    if data[sfat_off:sfat_off + 4] != b"SFAT":
        raise ValueError("Missing SFAT")
    sfat_hlen, node_count, hash_key = struct.unpack_from(endian + "HHI", data, sfat_off + 4)
    pos = sfat_off + sfat_hlen
    nodes = [struct.unpack_from(endian + "IIII", data, pos + 16 * i) for i in range(node_count)]
    pos += 16 * node_count
    if data[pos:pos + 4] != b"SFNT":
        raise ValueError("Missing SFNT")
    sfnt_hlen = struct.unpack_from(endian + "H", data, pos + 4)[0]
    sfnt_start = pos + sfnt_hlen

    files: List[Tuple[str, bytes]] = []
    for nhash, attr, start, end in nodes:
        if attr & 0x01000000:
            name_off = (attr & 0x00FFFFFF) * 4
            nend = data.index(b"\x00", sfnt_start + name_off)
            name = data[sfnt_start + name_off:nend].decode("utf-8")
        else:
            raise ValueError(f"Unnamed SARC entry {nhash:08x} unsupported")
        files.append((name, data[data_off + start:data_off + end]))
    return hash_key, endian, files


def _align(n: int, a: int) -> int:
    return (n + a - 1) & ~(a - 1)


def build_sarc(files: List[Tuple[str, bytes]], hash_key: int = 0x65, endian: str = "<", file_align: int = 8) -> bytes:
    """Build a valid Nintendo SARC archive with SFAT sorted by hash ascending."""
    # Sort by (hash, original_index) for binary search compatibility
    indexed = [(sarc_hash(name, hash_key), idx, name, content) for idx, (name, content) in enumerate(files)]
    indexed.sort(key=lambda x: (x[0], x[1]))

    # Track hash collisions (bits 24..31 = collision index starting at 1)
    hash_counts: Dict[int, int] = {}
    sfnt_buf = bytearray()
    name_offsets: List[int] = []
    for nhash, _idx, name, _content in indexed:
        off = len(sfnt_buf)
        assert off % 4 == 0
        name_offsets.append(off // 4)
        enc = name.encode("utf-8") + b"\x00"
        sfnt_buf.extend(enc)
        pad = _align(len(sfnt_buf), 4) - len(sfnt_buf)
        if pad:
            sfnt_buf.extend(b"\x00" * pad)

    header_size = 0x14
    sfat_header_size = 0x0C
    sfnt_header_size = 0x08
    pre_data = header_size + sfat_header_size + 16 * len(indexed) + sfnt_header_size + len(sfnt_buf)
    data_off = _align(pre_data, max(file_align, 0x80))

    data_buf = bytearray()
    sfat_entries = bytearray()
    for i, (nhash, _idx, _name, content) in enumerate(indexed):
        c = hash_counts.get(nhash, 0) + 1
        hash_counts[nhash] = c
        attr = (c << 24) | (name_offsets[i] & 0x00FFFFFF)
        if i > 0:
            aligned_pos = _align(len(data_buf), file_align)
            if aligned_pos > len(data_buf):
                data_buf.extend(b"\x00" * (aligned_pos - len(data_buf)))
        start = len(data_buf)
        data_buf.extend(content)
        end = len(data_buf)
        sfat_entries.extend(struct.pack(endian + "IIII", nhash, attr, start, end))

    total_size = data_off + len(data_buf)
    bom = 0xFEFF
    out = bytearray()
    out.extend(b"SARC")
    out.extend(struct.pack(endian + "HHIIIHH", header_size, bom, total_size, data_off, 0x0100, 0, 0)[:16])
    # Re-pack exact 0x14-byte SARC header cleanly:
    out = bytearray(b"SARC")
    out.extend(struct.pack(endian + "HHIIHH", header_size, bom, total_size, data_off, 0x0100, 0))
    assert len(out) == 0x14
    out.extend(b"SFAT")
    out.extend(struct.pack(endian + "HHI", sfat_header_size, len(indexed), hash_key))
    out.extend(sfat_entries)
    out.extend(b"SFNT")
    out.extend(struct.pack(endian + "HH", sfnt_header_size, 0))
    out.extend(sfnt_buf)
    if len(out) < data_off:
        out.extend(b"\x00" * (data_off - len(out)))
    out.extend(data_buf)
    return bytes(out)


def decompress_sarc_zs(path: str) -> bytes:
    with open(path, "rb") as f:
        return zstd.decompress(f.read())


def compress_sarc_zs(raw_sarc: bytes, level: int = 12) -> bytes:
    return zstd.compress(raw_sarc, level=level)


# ---- MSBT --------------------------------------------------------------------

TAG_OPEN = "\u27e6"   # ⟦
TAG_CLOSE = "\u27e7"  # ⟧


def decode_msbt_entry(raw_bytes: bytes, endian: str = "<") -> Tuple[str, List[bytes]]:
    """Decode one MSBT TXT2 entry into (template_str_with_⟦i⟧, [raw_tag_bytes...])."""
    parts: List[str] = []
    tags: List[bytes] = []
    j = 0
    n = len(raw_bytes)
    while j + 2 <= n:
        ch = struct.unpack_from(endian + "H", raw_bytes, j)[0]
        if ch == 0:
            break
        if ch == 0x000E:
            if j + 8 > n:
                raise ValueError("Truncated 0x000E tag in MSBT")
            _g, _t, pl = struct.unpack_from(endian + "HHH", raw_bytes, j + 2)
            tag_end = j + 8 + pl
            if tag_end > n:
                raise ValueError("0x000E param exceeds entry bounds")
            tags.append(raw_bytes[j:tag_end])
            parts.append(f"{TAG_OPEN}{len(tags) - 1}{TAG_CLOSE}")
            j = tag_end
        elif ch == 0x000F:
            if j + 6 > n:
                raise ValueError("Truncated 0x000F tag in MSBT")
            tags.append(raw_bytes[j:j + 6])
            parts.append(f"{TAG_OPEN}{len(tags) - 1}{TAG_CLOSE}")
            j += 6
        else:
            parts.append(chr(ch))
            j += 2
    return "".join(parts), tags


def encode_msbt_entry(template_str: str, tags: List[bytes], endian: str = "<") -> bytes:
    """Re-encode a template string with ⟦i⟧ placeholders and original tag bytes into UTF-16 MSBT bytes (with NUL)."""
    out = bytearray()
    i = 0
    n = len(template_str)
    enc = "utf-16-le" if endian == "<" else "utf-16-be"
    while i < n:
        if template_str[i] == TAG_OPEN:
            close_idx = template_str.find(TAG_CLOSE, i + 1)
            if close_idx != -1:
                idx_str = template_str[i + 1:close_idx]
                if idx_str.isdigit():
                    tid = int(idx_str)
                    if 0 <= tid < len(tags):
                        out.extend(tags[tid])
                        i = close_idx + 1
                        continue
        # Encode character safely (BMP or surrogate pair)
        out.extend(template_str[i].encode(enc))
        i += 1
    out.extend(b"\x00\x00")
    return bytes(out)


def parse_msbt(data: bytes) -> Tuple[str, List[Tuple[str, List[bytes]]]]:
    """Parse MSBT TXT2 entries into (endian, [(template_str, tags), ...])."""
    if data[:8] != b"MsgStdBn":
        raise ValueError("Not an MSBT file")
    bom = struct.unpack_from("<H", data, 8)[0]
    endian = "<" if bom == 0xFEFF else ">"
    sec_count = struct.unpack_from(endian + "H", data, 14)[0]
    pos = 32
    for _ in range(sec_count):
        magic = data[pos:pos + 4]
        sz = struct.unpack_from(endian + "I", data, pos + 4)[0]
        body = data[pos + 16:pos + 16 + sz]
        if magic == b"TXT2":
            count = struct.unpack_from(endian + "I", body, 0)[0]
            offs = [struct.unpack_from(endian + "I", body, 4 + 4 * k)[0] for k in range(count)]
            entries = []
            for k, o in enumerate(offs):
                end = offs[k + 1] if k + 1 < count else len(body)
                entries.append(decode_msbt_entry(body[o:end], endian))
            return endian, entries
        pos += 16 + _align(sz, 16)
    return endian, []


def rebuild_msbt(orig_data: bytes, new_entries: List[Tuple[str, List[bytes]]]) -> bytes:
    """Rebuild MSBT replacing only TXT2 body and updating header file_size."""
    if orig_data[:8] != b"MsgStdBn":
        raise ValueError("Not an MSBT file")
    bom = struct.unpack_from("<H", orig_data, 8)[0]
    endian = "<" if bom == 0xFEFF else ">"
    sec_count = struct.unpack_from(endian + "H", orig_data, 14)[0]

    out = bytearray(orig_data[:32])
    pos = 32
    for _ in range(sec_count):
        magic = orig_data[pos:pos + 4]
        sz = struct.unpack_from(endian + "I", orig_data, pos + 4)[0]
        padded_sz = _align(sz, 16)
        if magic == b"TXT2":
            count = len(new_entries)
            encoded = [encode_msbt_entry(t, tags, endian) for t, tags in new_entries]
            body = bytearray()
            body.extend(struct.pack(endian + "I", count))
            cur_off = 4 + 4 * count
            for b in encoded:
                body.extend(struct.pack(endian + "I", cur_off))
                cur_off += len(b)
            for b in encoded:
                body.extend(b)
            new_sz = len(body)
            out.extend(b"TXT2")
            out.extend(struct.pack(endian + "I", new_sz))
            out.extend(orig_data[pos + 8:pos + 16])  # preserve reserved bytes
            out.extend(body)
            pad = _align(new_sz, 16) - new_sz
            if pad:
                out.extend(b"\xAB" * pad)
        else:
            out.extend(orig_data[pos:pos + 16 + padded_sz])
        pos += 16 + padded_sz

    # Update total file size at offset 18 (uint32)
    struct.pack_into(endian + "I", out, 18, len(out))
    return bytes(out)


# ---- Yaz0 & RSTB (ResourceSizeTable.srsizetable) -----------------------------

def unyaz0(src: bytes) -> bytes:
    if src[:4] != b"Yaz0":
        raise ValueError("Not Yaz0")
    uncomp_size = struct.unpack_from(">I", src, 4)[0]
    out = bytearray()
    pos = 16
    n = len(src)
    while len(out) < uncomp_size and pos < n:
        flags = src[pos]
        pos += 1
        for bit in range(8):
            if len(out) >= uncomp_size or pos >= n:
                break
            if flags & (0x80 >> bit):
                out.append(src[pos])
                pos += 1
            else:
                if pos + 2 > n:
                    break
                b1 = src[pos]
                b2 = src[pos + 1]
                pos += 2
                dist = ((b1 & 0x0F) << 8) | b2
                length = b1 >> 4
                if length == 0:
                    if pos >= n:
                        break
                    length = src[pos] + 0x12
                    pos += 1
                else:
                    length += 2
                copy_pos = len(out) - dist - 1
                for _ in range(length):
                    out.append(out[copy_pos])
                    copy_pos += 1
    if len(out) != uncomp_size:
        raise ValueError(f"Yaz0 size mismatch: got {len(out)}, expected {uncomp_size}")
    return bytes(out)


def yaz0_literals(raw: bytes, orig_header: bytes) -> bytes:
    """Fast literal-only Yaz0 encoder (matches Project Dodo nookkit.cpp)."""
    out = bytearray(orig_header[:16])
    struct.pack_into(">I", out, 4, len(raw))
    for p in range(0, len(raw), 8):
        out.append(0xFF)
        out.extend(raw[p:p + 8])
    return bytes(out)


def raise_rstb(orig_rstb_bytes: bytes, growth: Dict[str, int]) -> Tuple[bytes, int]:
    """Raise RSTB entries for files whose uncompressed size grew.
    growth maps resource path (e.g. 'Message/Dialog_USen.sarc') -> bytes to add (already aligned to 0x2000).
    Returns (new_rstb_bytes, updated_count).
    """
    packed = orig_rstb_bytes[:4] == b"Yaz0"
    table = bytearray(unyaz0(orig_rstb_bytes) if packed else orig_rstb_bytes)
    if len(table) < 12 or table[:4] != b"RSTC":
        raise ValueError("Invalid RSTC table")
    unique, collided = struct.unpack_from("<II", table, 4)
    if 12 + unique * 12 + collided * 136 > len(table):
        raise ValueError("Truncated RSTC table")

    # Build quick lookup maps
    crc_map: Dict[int, int] = {}
    for k in range(unique):
        off = 12 + k * 12
        crc_val = struct.unpack_from("<I", table, off)[0]
        crc_map[crc_val] = off + 4

    coll_map: Dict[str, int] = {}
    coll_base = 12 + unique * 12
    for k in range(collided):
        off = coll_base + k * 136
        raw_name = bytes(table[off:off + 128]).split(b"\x00", 1)[0].decode("utf-8", "replace")
        coll_map[raw_name] = off + 128

    updated = 0
    for name, add in growth.items():
        if add <= 0:
            continue
        at = coll_map.get(name)
        if at is None:
            crc = zlib.crc32(name.encode("utf-8")) & 0xFFFFFFFF
            at = crc_map.get(crc)
        if at is None:
            continue
        old_val = struct.unpack_from("<I", table, at)[0]
        new_val = min(old_val + add, 0xFFFFFFFF)
        struct.pack_into("<I", table, at, new_val)
        updated += 1

    result = yaz0_literals(bytes(table), orig_rstb_bytes) if packed else bytes(table)
    return result, updated
