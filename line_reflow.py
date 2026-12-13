"""Hybrid line-break formatter for ACNH Bahasa Indonesia mod.

Fixes premature mid-sentence line breaks caused by:
1. Original English soft wraps adjacent to MSBT tags (e.g. `help\\n⟦1⟧ set up`)
2. Casualization & text polishing shortening lines after initial 40-char wrap
3. Rigid character-count wrapping ignoring ACNH's proportional font widths

Hybrid strategy (Option 1):
- Balloon dialogue archives (TalkSNpc, TalkNNpc, Tutorials, TalkObj, TalkFtr):
  Unwrap mid-sentence and artificial line breaks so ACNH's native MsgWin
  word-wrapper fills every bubble line cleanly to the exact pixel margin,
  while preserving PageBreak tags (group=0, type=4), intentional paragraph
  breaks, bullets, button-icon legends, headers, and echo lines.
- Fixed-box / system / mail archives (TalkSys, Dialog, System, Mail):
  Unwrap mid-sentence breaks and reflow cleanly using proportional character
  widths calibrated to ACNH box widths, preserving headers, button-icon lists,
  bullets, and blank lines.
- UI labels & item names (LayoutMsg, String) and aligned files (SYS_Museum_Art):
  Left untouched to protect hand-tuned button/warning/plaque layouts.
"""
from __future__ import annotations

import re
import struct
from typing import Dict, List, Optional, Sequence, Set, Tuple

import acnh_formats as af

TAG_RE = re.compile(re.escape(af.TAG_OPEN) + r"(\d+)" + re.escape(af.TAG_CLOSE))

# Archives that render in MsgWin speech balloons (native auto-word-wrap)
AUTO_WRAP_ARCHIVES: Set[str] = {
    "TalkSNpc_USen.sarc.zs",
    "TalkNNpc_USen.sarc.zs",
    "Tutorials_USen.sarc.zs",
    "TalkObj_USen.sarc.zs",
    "TalkFtr_USen.sarc.zs",
}

# Archives that benefit from proportional reflow with explicit \n
REFLOW_ARCHIVE_WIDTHS: Dict[str, float] = {
    "TalkSys_USen.sarc.zs": 36.0,
    "Dialog_USen.sarc.zs": 36.5,
    "Mail_USen.sarc.zs": 35.5,
    "System_USen.sarc.zs": 38.0,  # dynamically raised per-entry if original EN is wider
}

# Specific MSBT files with deliberate ASCII/space alignment or special layout — never reflow
SKIP_REFLOW_FILES: Set[str] = {
    "SYS_Museum_Art.msbt",
    "SYS_Museum_Fossil.msbt",
    "SYS_Museum_Insect.msbt",
    "SYS_Museum_Fish.msbt",
    "SYS_Museum_SeaCreature.msbt",
}

BULLET_START_RE = re.compile(r"^\s*(?:[•・▪▫■□●○★☆※→▶►\-–—\*]|\d+[.)])\s*")
SENT_END_RE = re.compile(r"[.!?…][\"”'’\)\]]*$")
LEADING_TAGS_RE = re.compile(r"^(?:" + re.escape(af.TAG_OPEN) + r"\d+" + re.escape(af.TAG_CLOSE) + r")+")
TRAILING_TAGS_RE = re.compile(r"(?:" + re.escape(af.TAG_OPEN) + r"\d+" + re.escape(af.TAG_CLOSE) + r")+$")


def _tag_group_type(tag_bytes: bytes) -> Tuple[int, int]:
    if len(tag_bytes) >= 6:
        _, g, ty = struct.unpack_from("<HHH", tag_bytes, 0)
        return g, ty
    return -1, -1


def _is_page_break_tag(tag_bytes: bytes) -> bool:
    return _tag_group_type(tag_bytes) == (0, 4)


def _is_visible_placeholder_tag(tag_bytes: bytes) -> bool:
    """Return True if the tag renders visible text/symbols in-game (names, items, ellipsis, numbers)."""
    g, ty = _tag_group_type(tag_bytes)
    # group 110 = player/island/catchphrase/ellipsis, 125 = item/variable, 150 = NPC/character name,
    # 50 = grammar/article/string insert, 90 = numeric/date/price insert
    return g in (50, 90, 110, 125, 150)


def _is_style_tag(tag_bytes: bytes) -> bool:
    """Return True if the tag sets font size (g=0,t=2) or color (g=0,t=3) — often wraps section headers."""
    g, ty = _tag_group_type(tag_bytes)
    return g == 0 and ty in (2, 3)


def _text_prop_width(t: str) -> float:
    w = 0.0
    for ch in t:
        o = ord(ch)
        if ch in "ilIjtf.,':;!|()[]`´‘’":
            w += 0.55
        elif ch == " ":
            w += 0.55
        elif ch in "mwMW@%":
            w += 1.45
        elif ch.isupper():
            w += 1.15
        elif 0xE000 <= o <= 0xE2FF:  # Switch button icon (PUA)
            w += 1.6
        elif ch == "\u3000":
            w += 1.5
        else:
            w += 0.98
    return w


def prop_width(s: str, tags: Optional[Sequence[bytes]] = None) -> float:
    """Estimate proportional visual width matching ACNH's UI font metrics."""
    w = 0.0
    pos = 0
    for m in TAG_RE.finditer(s):
        w += _text_prop_width(s[pos : m.start()])
        idx = int(m.group(1))
        if tags and 0 <= idx < len(tags):
            g, ty = _tag_group_type(tags[idx])
            if g == 110 and ty == 0:
                w += 2.0  # "..." pause ellipsis tag
            elif g in (110, 125, 150):
                w += 6.0  # player/villager/item/island name placeholder
            elif g == 90:
                w += 3.0  # numeric/date placeholder
        pos = m.end()
    w += _text_prop_width(s[pos:])
    return w


def _visible(s: str) -> str:
    return TAG_RE.sub("", s)


def _split_by_page_breaks(text: str, tags: Sequence[bytes]) -> List[Tuple[str, str]]:
    """Split text into [(page_text, trailing_pagebreak_tag), ...]."""
    pb_idxs = {str(i) for i, tb in enumerate(tags) if _is_page_break_tag(tb)}
    if not pb_idxs:
        return [(text, "")]
    parts: List[Tuple[str, str]] = []
    last = 0
    for m in TAG_RE.finditer(text):
        if m.group(1) in pb_idxs:
            parts.append((text[last : m.start()], m.group(0)))
            last = m.end()
    parts.append((text[last:], ""))
    return parts


def _boundary_char_right_end(s: str, tags: Sequence[bytes]) -> str:
    """Return the last visible character (or 'T' if ending with a visible placeholder tag)
    scanning backward past zero-width control tags."""
    i = len(s)
    while i > 0:
        if s[i - 1] == af.TAG_CLOSE:
            open_pos = s.rfind(af.TAG_OPEN, 0, i)
            if open_pos != -1:
                num_str = s[open_pos + 1 : i - 1]
                if num_str.isdigit():
                    idx = int(num_str)
                    if 0 <= idx < len(tags) and _is_visible_placeholder_tag(tags[idx]):
                        return "T"
                    i = open_pos
                    continue
        return s[i - 1]
    return ""


def _boundary_char_left_start(s: str, tags: Sequence[bytes]) -> str:
    """Return the first visible character (or 'T' if starting with a visible placeholder tag)
    scanning forward past zero-width control tags."""
    i = 0
    n = len(s)
    while i < n:
        if s[i] == af.TAG_OPEN:
            close_pos = s.find(af.TAG_CLOSE, i + 1)
            if close_pos != -1:
                num_str = s[i + 1 : close_pos]
                if num_str.isdigit():
                    idx = int(num_str)
                    if 0 <= idx < len(tags) and _is_visible_placeholder_tag(tags[idx]):
                        return "T"
                    i = close_pos + 1
                    continue
        return s[i]
    return ""


def _smart_join(left: str, right: str, tags: Sequence[bytes]) -> str:
    """Join two lines respecting visible placeholder tags, preventing both glued words and double spaces."""
    if not left:
        return right
    if not right:
        return left

    lc = _boundary_char_right_end(left, tags)
    rc = _boundary_char_left_start(right, tags)
    if not lc or not rc:
        return left + right

    # Prevent double spaces when BOTH sides have boundary spaces
    if lc in (" ", "\t") and rc in (" ", "\t"):
        # Strip one space from the start of right (after any leading zero-width tags)
        m = LEADING_TAGS_RE.match(right)
        prefix = m.group(0) if m else ""
        rest = right[len(prefix) :].lstrip(" \t")
        return left + prefix + rest

    # Already has a space on one side, or left ends with em-dash/en-dash
    if lc in (" ", "\t", "—", "–") or rc in (" ", "\t"):
        return left + right

    # Right starts directly with closing punctuation -> no space before punctuation
    if rc in (".", ",", "!", "?", ";", ":", ")", "]", "”", "’"):
        return left + right

    return left + " " + right


def _is_styled_header_line(line: str, tags: Sequence[bytes]) -> bool:
    """Detect section headers like `⟦0⟧Mendesain Ulang Infrastruktur⟦1⟧` wrapped in color/size tags."""
    s = line.strip()
    m_lead = LEADING_TAGS_RE.match(s)
    m_trail = TRAILING_TAGS_RE.search(s)
    if not m_lead or not m_trail or m_lead.end() >= m_trail.start():
        return False
    inner = s[m_lead.end() : m_trail.start()]
    # Whole line text has no internal tags and doesn't end with sentence punctuation
    if af.TAG_OPEN in inner:
        return False
    lead_ids = [int(x) for x in TAG_RE.findall(m_lead.group(0))]
    trail_ids = [int(x) for x in TAG_RE.findall(m_trail.group(0))]
    has_lead_style = any(0 <= i < len(tags) and _is_style_tag(tags[i]) for i in lead_ids)
    has_trail_style = any(0 <= i < len(tags) and _is_style_tag(tags[i]) for i in trail_ids)
    if has_lead_style and has_trail_style and not SENT_END_RE.search(inner.strip()):
        return True
    return False


def _is_styled_header_pair(cur: str, nxt: str, tags: Sequence[bytes]) -> bool:
    """Detect headers where style tag opens on `cur` and closes at start of `nxt`:
    e.g. `⟦0⟧Membuat Jalur\\n⟦1⟧Mau menyiapkan jalur?`
    """
    cs = cur.strip()
    ns = nxt.strip()
    m_lead = LEADING_TAGS_RE.match(cs)
    m_nxt_lead = LEADING_TAGS_RE.match(ns)
    if not m_lead or not m_nxt_lead:
        return False
    inner = cs[m_lead.end() :]
    if af.TAG_OPEN in inner or SENT_END_RE.search(inner.strip()):
        return False
    lead_ids = [int(x) for x in TAG_RE.findall(m_lead.group(0))]
    nxt_ids = [int(x) for x in TAG_RE.findall(m_nxt_lead.group(0))]
    has_lead_style = any(0 <= i < len(tags) and _is_style_tag(tags[i]) for i in lead_ids)
    has_nxt_style = any(0 <= i < len(tags) and _is_style_tag(tags[i]) for i in nxt_ids)
    return has_lead_style and has_nxt_style


def _is_special_line(line: str, tags: Sequence[bytes]) -> bool:
    vis = _visible(line)
    if not vis.strip():
        return True
    # Deliberate indentation / centering / full-width space alignment
    if vis.startswith("  ") or vis.startswith("\u3000") or vis.startswith("\t"):
        return True
    # Bullet or numbered list item
    if BULLET_START_RE.match(vis):
        return True
    # Line starts with a Switch button icon (PUA \ue000-\ue2ff), e.g. button legend lists
    vstrip = vis.lstrip()
    if vstrip and 0xE000 <= ord(vstrip[0]) <= 0xE2FF:
        return True
    # Timmy & Tommy echo lines like "...di mana?" or "...sejauh ini?"
    if vstrip.startswith("..."):
        return True
    # Styled header/title line
    if _is_styled_header_line(line, tags):
        return True
    return False


def _unwrap_balloon_page(
    page: str,
    orig_page: str,
    tags: Sequence[bytes],
) -> str:
    """Unwrap soft/premature line breaks in a single MsgWin balloon page."""
    if "\n" not in page:
        return page

    orig_sent_nls = 0
    for ol in orig_page.split("\n")[:-1]:
        ov = _visible(ol).strip()
        if ov and SENT_END_RE.search(ov):
            orig_sent_nls += 1

    lines = page.split("\n")
    out: List[str] = []
    cur = lines[0]
    kept_sent_nls = 0

    for nxt in lines[1:]:
        cur_vis = _visible(cur).strip()
        nxt_vis = _visible(nxt).strip()

        if (
            not cur_vis
            or not nxt_vis
            or _is_special_line(cur, tags)
            or _is_special_line(nxt, tags)
            or _is_styled_header_pair(cur, nxt, tags)
        ):
            out.append(cur)
            cur = nxt
            continue

        ends_sent = bool(SENT_END_RE.search(cur_vis))
        if ends_sent:
            cur_pw = prop_width(cur, tags)
            nxt_pw = prop_width(nxt, tags)
            if cur_pw >= 56.0 and nxt_pw >= 8.0:
                out.append(cur)
                cur = nxt
                kept_sent_nls += 1
                continue
            if (
                orig_sent_nls > kept_sent_nls
                and cur_pw >= 20.0
                and nxt_pw >= 12.0
                and (cur_pw + 0.6 + nxt_pw) > 34.0
            ):
                out.append(cur)
                cur = nxt
                kept_sent_nls += 1
                continue

        cur = _smart_join(cur, nxt, tags)

    out.append(cur)
    return "\n".join(out)


def _wrap_tokens_proportional(
    paragraph: str,
    max_pw: float,
    tags: Sequence[bytes],
) -> str:
    """Word-wrap a single paragraph string using proportional width (ignoring zero-width tags)."""
    if prop_width(paragraph, tags) <= max_pw:
        return paragraph

    words = paragraph.split(" ")
    lines: List[str] = []
    cur = ""
    cur_w = 0.0
    space_w = 0.55

    for w in words:
        w_pw = prop_width(w, tags)
        if not cur:
            cur = w
            cur_w = w_pw
        elif cur_w + space_w + w_pw <= max_pw:
            cur += " " + w
            cur_w += space_w + w_pw
        else:
            lines.append(cur)
            cur = w
            cur_w = w_pw
    if cur:
        lines.append(cur)
    return "\n".join(lines)


def _reflow_fixed_page(
    page: str,
    orig_page: str,
    tags: Sequence[bytes],
    max_pw: float,
) -> str:
    """Unwrap mid-sentence breaks and rewrap proportionally for fixed-width boxes."""
    if "\n" not in page and prop_width(page, tags) <= max_pw:
        return page

    lines = page.split("\n")
    paragraphs: List[Tuple[str, bool]] = []
    cur = lines[0]
    cur_special = _is_special_line(cur, tags)

    for nxt in lines[1:]:
        cur_vis = _visible(cur).strip()
        nxt_vis = _visible(nxt).strip()
        nxt_special = _is_special_line(nxt, tags)

        if (
            not cur_vis
            or not nxt_vis
            or cur_special
            or nxt_special
            or _is_styled_header_pair(cur, nxt, tags)
        ):
            paragraphs.append((cur, not cur_special and bool(cur_vis)))
            cur = nxt
            cur_special = nxt_special
            continue

        if SENT_END_RE.search(cur_vis):
            cur_pw = prop_width(cur, tags)
            if cur_pw >= 16.0:
                paragraphs.append((cur, True))
                cur = nxt
                cur_special = False
                continue

        cur = _smart_join(cur, nxt, tags)

    paragraphs.append((cur, not cur_special and bool(_visible(cur).strip())))

    out_lines: List[str] = []
    for para, do_wrap in paragraphs:
        if do_wrap:
            out_lines.append(_wrap_tokens_proportional(para, max_pw, tags))
        else:
            out_lines.append(para)
    return "\n".join(out_lines)


def format_message_lines(
    arc: str,
    msbt_name: str,
    orig_en: str,
    translated: str,
    tags: Sequence[bytes],
    mode: str = "hybrid",
) -> str:
    """Format line breaks for a translated MSBT message.

    mode:
      - "hybrid" (Option 1): auto-wrap unwrap for balloon dialogue archives,
        proportional reflow for fixed-box archives.
      - "reflow" (Option 2): proportional reflow for all dialogue & fixed-box archives.
      - "none": return translated unchanged.
    """
    if mode == "none" or not translated or msbt_name in SKIP_REFLOW_FILES:
        return translated

    is_balloon = arc in AUTO_WRAP_ARCHIVES
    is_reflow = arc in REFLOW_ARCHIVE_WIDTHS
    if not is_balloon and not is_reflow:
        return translated

    if is_balloon and mode == "hybrid" and "\n" not in translated:
        return translated

    tr_pages = _split_by_page_breaks(translated, tags)
    en_pages = _split_by_page_breaks(orig_en, tags)

    rebuilt_parts: List[str] = []
    for idx, (tr_pg, pb_tag) in enumerate(tr_pages):
        en_pg = en_pages[idx][0] if idx < len(en_pages) else ""

        if is_balloon and mode == "hybrid":
            new_pg = _unwrap_balloon_page(tr_pg, en_pg, tags)
        else:
            base_pw = REFLOW_ARCHIVE_WIDTHS.get(arc, 36.0)
            if arc == "System_USen.sarc.zs" and en_pg:
                orig_max = max((prop_width(l, tags) for l in en_pg.split("\n")), default=base_pw)
                max_pw = max(base_pw, min(orig_max + 2.0, 50.0))
            else:
                max_pw = base_pw
            new_pg = _reflow_fixed_page(tr_pg, en_pg, tags, max_pw)

        rebuilt_parts.append(new_pg + pb_tag)

    return "".join(rebuilt_parts)
