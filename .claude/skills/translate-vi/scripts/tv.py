#!/usr/bin/env python3
"""Mechanical helpers for the translate-vi skill (English -> Vietnamese).

A translation project is a directory (usually translations/<slug>/) holding:
  source/          a copy of the original file
  segments/        NNN.en.md (source, never edited) and NNN.vi.md (translation)
  manifest.json    written by `init`: hashes and sizes of the source segments
  01-bible.md      the translation bible; its "## Nhân vật" and "## Thuật ngữ"
                   tables are read by `check`

A segment is a list of blocks separated by blank lines (paragraphs, dialogue
lines, headings, scene breaks). A translation must keep exactly the same blocks,
so block N of NNN.vi.md translates block N of NNN.en.md. A block is referred to
as <segment>#<block>, e.g. 003#12.

Commands:
  init   split a .md/.txt source into segments
  status show progress per segment
  check  mechanical checks of the translation (exit 1 on errors)
  show   print source and translation of some blocks side by side
  merge  join the translated segments into translation.vi.md

Standard library only. Console output is English.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys

SCENE_BREAK = re.compile(r"^\s*(\*\s*){3,}$|^\s*(#\s*){3,}$|^\s*~{3,}\s*$|^\s*-{3,}\s*$|^\s*_{3,}\s*$|^\s*(•\s*){3,}$")
HEADING = re.compile(r"^#{1,6}\s+\S")
FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.S)
OPEN_MARK = re.compile(r"\[\[\?.*?\]\]", re.S)
# English words that are not Vietnamese words written without diacritics.
EN_STOPWORDS = set("""the and of was were with that this his her hers she they them their there
you your it its is are have has had not but for from into would could should said what when
where which who whom been being than then just only about over after before because while
him himself herself myself yourself through against between""".split())
WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?")
NUMBER = re.compile(r"\d[\d.,]*\d|\d")
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def die(msg, code=2):
    print("error: " + msg, file=sys.stderr)
    sys.exit(code)


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read().replace("\r\n", "\n").replace("\r", "\n")


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def blocks_of(text):
    text = FRONTMATTER.sub("", text, count=1)
    return [b.strip("\n") for b in re.split(r"\n\s*\n", text) if b.strip()]


def kind(block):
    first = block.strip().splitlines()[0]
    if SCENE_BREAK.match(first) and len(block.strip().splitlines()) == 1:
        return "break"
    if HEADING.match(first):
        return "heading"
    return "text"


def shape(block, lang):
    """Coarse shape of a block, comparable across languages: heading, break,
    dialogue (starts with a quote or a dash) or narration."""
    k = kind(block)
    if k != "text":
        return k
    lead = "\"“‘'" if lang == "en" else "\"“‘'—–-"
    return "dialogue" if block.lstrip()[:1] in lead else "narration"


def words(text):
    return len(WORD.findall(text))


def seg_ids(d):
    sd = os.path.join(d, "segments")
    if not os.path.isdir(sd):
        die("no segments/ in %s; run init first" % d)
    return sorted(f[:-6] for f in os.listdir(sd) if f.endswith(".en.md"))


def seg_path(d, sid, lang):
    return os.path.join(d, "segments", "%s.%s.md" % (sid, lang))


# ---------------------------------------------------------------- init

def split_units(blocks):
    """Group blocks into units that must stay together: a heading starts a new
    unit (strong boundary), a scene break ends one (weak boundary)."""
    units, cur, strong = [], [], []
    for b in blocks:
        k = kind(b)
        if k == "heading" and cur:
            units.append(cur); strong.append(True); cur = []
        cur.append(b)
        if k == "break":
            units.append(cur); strong.append(False); cur = []
    if cur:
        units.append(cur); strong.append(False)
    return units, strong


def pack(blocks, max_words):
    units, strong = split_units(blocks)
    segs, cur, cur_w = [], [], 0
    for i, u in enumerate(units):
        w = sum(words(b) for b in u)
        starts_chapter = i > 0 and strong[i - 1]
        if cur and (cur_w + w > max_words or (starts_chapter and cur_w >= max_words * 0.4)):
            segs.append(cur); cur, cur_w = [], 0
        if w > max_words:  # one long scene: split between paragraphs
            for b in u:
                bw = words(b)
                if cur and cur_w + bw > max_words:
                    segs.append(cur); cur, cur_w = [], 0
                cur.append(b); cur_w += bw
        else:
            cur.extend(u); cur_w += w
    if cur:
        segs.append(cur)
    return segs


def cmd_init(a):
    src = os.path.abspath(a.source)
    if not os.path.isfile(src):
        die("source not found: %s" % src)
    ext = os.path.splitext(src)[1].lower()
    if ext not in (".md", ".txt", ".markdown"):
        die("source must be .md or .txt (convert .docx first, e.g. `textutil -convert txt file.docx` on macOS)")
    d = os.path.abspath(a.dir)
    sd = os.path.join(d, "segments")
    if os.path.isdir(sd) and os.listdir(sd) and not a.force:
        die("%s already has segments; use --force to re-split (existing .vi.md files are kept but may no longer match)" % d)
    text = read(src)
    blocks = blocks_of(text)
    if not blocks:
        die("source is empty")
    segs = pack(blocks, a.max_words)
    os.makedirs(sd, exist_ok=True)
    os.makedirs(os.path.join(d, "source"), exist_ok=True)
    shutil.copyfile(src, os.path.join(d, "source", "original" + ext))
    width = max(3, len(str(len(segs))))
    manifest = {"source": os.path.basename(src), "source_sha256": sha(text), "max_words": a.max_words, "segments": []}
    for i, s in enumerate(segs, 1):
        sid = str(i).zfill(width)
        body = "\n\n".join(s) + "\n"
        write(seg_path(d, sid, "en"), body)
        manifest["segments"].append({"id": sid, "blocks": len(s), "words": sum(words(b) for b in s), "sha256": sha(body)})
    write(os.path.join(d, "manifest.json"), json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    total = sum(x["words"] for x in manifest["segments"])
    print("project: %s" % d)
    print("source:  %s (%d words, %d blocks)" % (os.path.basename(src), total, len(blocks)))
    for x in manifest["segments"]:
        first = [b for b in segs[int(x["id"]) - 1] if kind(b) == "heading"]
        label = (" | " + first[0].lstrip("# ")[:50]) if first else ""
        print("  %s  %5d words  %3d blocks%s" % (x["id"], x["words"], x["blocks"], label))
    print("Done (init): %d segments." % len(segs))


# ---------------------------------------------------------------- bible

def bible_tables(d):
    """Return (names, terms): lists of (english, vietnamese) pairs read from the
    '## Nhân vật' and '## Thuật ngữ' tables of 01-bible.md."""
    path = os.path.join(d, "01-bible.md")
    if not os.path.isfile(path):
        return [], []
    text = read(path)
    out = {}
    for heading, src_col, dst_col in (("## Nhân vật", "Tên gốc", "Tên dịch"), ("## Thuật ngữ", "Tiếng Anh", "Tiếng Việt")):
        pairs = []
        m = re.search(r"^" + re.escape(heading) + r"\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
        if m:
            rows = [r for r in m.group(1).splitlines() if r.strip().startswith("|")]
            if rows:
                head = [c.strip() for c in rows[0].strip().strip("|").split("|")]
                if src_col in head and dst_col in head:
                    si, di = head.index(src_col), head.index(dst_col)
                    for r in rows[2:]:
                        cells = [c.strip() for c in r.strip().strip("|").split("|")]
                        if len(cells) <= max(si, di):
                            continue
                        s, t = cells[si].strip("`* "), cells[di].strip("`* ")
                        if s and t and not s.startswith("<") and t not in ("-", "—", "?"):
                            pairs.append((s, t))
        out[heading] = pairs
    return out["## Nhân vật"], out["## Thuật ngữ"]


# ---------------------------------------------------------------- checks

def load_translationese():
    rules = []
    path = os.path.join(SCRIPT_DIR, "translationese.tsv")
    if os.path.isfile(path):
        for line in read(path).splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) >= 2:
                rules.append((re.compile(parts[0], re.I), parts[1].strip()))
    return rules


def norm_num(n):
    return re.sub(r"[.,]", "", n)


def contains_term(text, term):
    alts = [t.strip() for t in re.split(r"\s*/\s*", term) if t.strip()]
    low = text.lower()
    return any(t.lower() in low for t in alts)


def check_segment(d, sid, names, terms, style_rules):
    errors, warns = [], []
    en_p, vi_p = seg_path(d, sid, "en"), seg_path(d, sid, "vi")
    if not os.path.isfile(vi_p):
        return errors, warns, False
    en, vi = blocks_of(read(en_p)), blocks_of(read(vi_p))
    if len(en) != len(vi):
        # Blocks are misaligned somewhere, so per-block checks would compare the
        # wrong pairs. Report only where the shapes (heading, break, dialogue) first differ.
        n = min(len(en), len(vi))
        first = next((i for i in range(n) if shape(en[i], "en") != shape(vi[i], "vi")), n)
        errors.append("%s: %d source blocks but %d translated blocks; a block was merged, split or dropped at or before %s#%d. Keep one translated block per source block; other checks of this segment run after that is fixed" % (sid, len(en), len(vi), sid, first + 1))
        return errors, warns, True
    for i in range(len(en)):
        ref = "%s#%d" % (sid, i + 1)
        e, v = en[i], vi[i]
        ke, kv = kind(e), kind(v)
        if ke != kv:
            errors.append("%s: source block is a %s, translation is a %s" % (ref, ke, kv))
            continue
        if ke == "break":
            continue
        if ke == "text" and len(e) >= 60:
            ratio = len(OPEN_MARK.sub("", v).strip()) / float(len(e))
            if ratio < 0.55:
                warns.append("%s: translation is much shorter than the source (%.0f%% of its length); check for omissions" % (ref, ratio * 100))
            elif ratio > 2.6:
                warns.append("%s: translation is much longer than the source (%.0f%%); check for additions" % (ref, ratio * 100))
        plain = OPEN_MARK.sub(" ", re.sub(r"`[^`]*`", " ", v))
        leftovers = [w for w in WORD.findall(plain) if w.lower() in EN_STOPWORDS]
        if len(leftovers) >= 2:
            warns.append("%s: possible untranslated English (%s)" % (ref, ", ".join(sorted(set(leftovers))[:6])))
        en_nums = {norm_num(n) for n in NUMBER.findall(e) if len(norm_num(n)) >= 2}
        vi_nums = {norm_num(n) for n in NUMBER.findall(v)}
        missing = sorted(en_nums - vi_nums)
        if missing:
            warns.append("%s: numbers in the source not found in the translation: %s" % (ref, ", ".join(missing)))
        for src, dst in names + terms:
            if re.search(r"(?<![\w])" + re.escape(src) + r"(?![\w])", e, re.I) and not contains_term(v, dst):
                warns.append("%s: source has '%s' but the translation lacks '%s' (bible)" % (ref, src, dst))
        for rx, note in style_rules:
            m = rx.search(v)
            if m:
                warns.append("%s: style: '%s': %s" % (ref, m.group(0), note))
    opens = OPEN_MARK.findall(read(vi_p))
    if opens:
        warns.append("%s: %d open [[? ...]] doubt mark(s) left" % (sid, len(opens)))
    return errors, warns, True


def manifest_drift(d):
    path = os.path.join(d, "manifest.json")
    if not os.path.isfile(path):
        return []
    out = []
    for x in json.loads(read(path)).get("segments", []):
        p = seg_path(d, x["id"], "en")
        if os.path.isfile(p) and sha(read(p)) != x["sha256"]:
            out.append("%s.en.md changed since init; source segments must not be edited" % x["id"])
    return out


def selected(d, wanted):
    ids = seg_ids(d)
    if not wanted:
        return ids
    bad = [w for w in wanted if w not in ids]
    if bad:
        die("unknown segment(s): %s (have %s..%s)" % (", ".join(bad), ids[0], ids[-1]))
    return wanted


def cmd_check(a):
    d = os.path.abspath(a.dir)
    names, terms = bible_tables(d)
    style_rules = [] if a.no_style else load_translationese()
    all_e, all_w, done = [], manifest_drift(d), 0
    ids = selected(d, a.segment)
    for sid in ids:
        e, w, has = check_segment(d, sid, names, terms, style_rules)
        all_e += e; all_w += w; done += has
    for m in all_e:
        print("error: " + m)
    shown = all_w if a.all else all_w[: a.max_warnings]
    for m in shown:
        print("warning: " + m)
    if len(shown) < len(all_w):
        print("... %d more warnings (use --all)" % (len(all_w) - len(shown)))
    print("Checked %d/%d translated segments; bible: %d names, %d terms; %d errors, %d warnings." % (done, len(ids), len(names), len(terms), len(all_e), len(all_w)))
    sys.exit(1 if all_e else 0)


# ---------------------------------------------------------------- status / show / merge

def cmd_status(a):
    d = os.path.abspath(a.dir)
    rows, tot_w, done_w = [], 0, 0
    for sid in seg_ids(d):
        en = blocks_of(read(seg_path(d, sid, "en")))
        w = sum(words(b) for b in en)
        tot_w += w
        vp = seg_path(d, sid, "vi")
        if os.path.isfile(vp):
            vt = read(vp)
            vi = blocks_of(vt)
            state = "translated" if len(vi) == len(en) else "blocks %d/%d" % (len(vi), len(en))
            opens = len(OPEN_MARK.findall(vt))
            if opens:
                state += ", %d open [[?]]" % opens
            done_w += w
        else:
            state = "todo"
        rows.append("  %s  %5d words  %s" % (sid, w, state))
    print("\n".join(rows))
    print("Translated %d of %d source words (%d%%)." % (done_w, tot_w, 100 * done_w // max(tot_w, 1)))


def parse_ref(r):
    m = re.match(r"^(\w+)#(\d+)(?:-(\d+))?$", r)
    if not m:
        die("bad block reference '%s' (use 003#12 or 003#12-15)" % r)
    a = int(m.group(2))
    return m.group(1), a, int(m.group(3) or a)


def cmd_show(a):
    d = os.path.abspath(a.dir)
    for r in a.refs:
        sid, lo, hi = parse_ref(r)
        en = blocks_of(read(seg_path(d, sid, "en"))) if os.path.isfile(seg_path(d, sid, "en")) else die("unknown segment %s" % sid)
        vp = seg_path(d, sid, "vi")
        vi = blocks_of(read(vp)) if os.path.isfile(vp) else []
        for i in range(lo, hi + 1):
            if i < 1 or i > len(en):
                die("%s#%d is out of range (1-%d)" % (sid, i, len(en)))
            print("[%s#%d] EN: %s" % (sid, i, en[i - 1]))
            print("[%s#%d] VI: %s" % (sid, i, vi[i - 1] if i <= len(vi) else "(not translated)"))
            print()


def cmd_merge(a):
    d = os.path.abspath(a.dir)
    ids = seg_ids(d)
    missing = [s for s in ids if not os.path.isfile(seg_path(d, s, "vi"))]
    if missing:
        die("not translated yet: %s" % ", ".join(missing))
    names, terms = bible_tables(d)
    errs, opens = [], 0
    for sid in ids:
        e, _, _ = check_segment(d, sid, names, terms, [])
        errs += e
        opens += len(OPEN_MARK.findall(read(seg_path(d, sid, "vi"))))
    if errs and not a.force:
        for m in errs:
            print("error: " + m)
        die("fix the errors above (or use --force)", 1)
    out = os.path.abspath(a.out or os.path.join(d, "translation.vi.md"))
    body = "\n\n".join(read(seg_path(d, s, "vi")).strip("\n") for s in ids) + "\n"
    write(out, body)
    print("Wrote %s (%d segments, %d words)." % (out, len(ids), words(body)))
    if opens:
        print("warning: %d open [[? ...]] doubt mark(s) remain in the output" % opens)


def main():
    ap = argparse.ArgumentParser(description="Helpers for the translate-vi skill (English -> Vietnamese translation projects).")
    sub = ap.add_subparsers(dest="cmd")
    sub.required = True
    p = sub.add_parser("init", help="split a .md/.txt source into segments")
    p.add_argument("source")
    p.add_argument("--dir", required=True, help="project directory, e.g. translations/<slug>")
    p.add_argument("--max-words", type=int, default=2500, help="target maximum words per segment (default 2500)")
    p.add_argument("--force", action="store_true", help="re-split even if segments exist")
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser("status", help="show progress per segment")
    p.add_argument("--dir", required=True)
    p.set_defaults(fn=cmd_status)
    p = sub.add_parser("check", help="mechanical checks; exit 1 on errors")
    p.add_argument("--dir", required=True)
    p.add_argument("--segment", action="append", help="check only this segment (repeatable)")
    p.add_argument("--no-style", action="store_true", help="skip translationese patterns")
    p.add_argument("--max-warnings", type=int, default=60)
    p.add_argument("--all", action="store_true", help="print every warning")
    p.set_defaults(fn=cmd_check)
    p = sub.add_parser("show", help="print source and translation of blocks, e.g. 003#12 or 003#12-15")
    p.add_argument("--dir", required=True)
    p.add_argument("refs", nargs="+")
    p.set_defaults(fn=cmd_show)
    p = sub.add_parser("merge", help="join translated segments into translation.vi.md")
    p.add_argument("--dir", required=True)
    p.add_argument("--out")
    p.add_argument("--force", action="store_true", help="merge even with alignment errors")
    p.set_defaults(fn=cmd_merge)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
