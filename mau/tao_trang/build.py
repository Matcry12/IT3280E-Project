#!/usr/bin/env python3
"""Tạo ../hoc.html. Chạy: python3 build.py
Code trên trang đọc thẳng từ file .asm, nên không bao giờ lệch với code đã test."""
import html, importlib, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import art  # noqa: E402
import vandap  # noqa: E402

MAU = HERE.parent
OUT = MAU / "hoc.html"
MAX_LINES = 4  # số dòng code (không tính dòng trống) trong 1 nhóm


class BuildError(Exception):
    pass


# ---------- tô màu cú pháp ----------
REGS = set("zero ra sp gp tp fp".split()) | {f"t{i}" for i in range(7)} | \
    {f"s{i}" for i in range(12)} | {f"a{i}" for i in range(8)} | {f"x{i}" for i in range(32)}
TOKEN = re.compile(r"""
    (?P<c>\#.*) | (?P<s>"(?:\\.|[^"\\])*"?) | (?P<n>'(?:\\.|[^'\\])'|-?\b(?:0x[0-9a-fA-F]+|\d+)\b)
  | (?P<w>\.?[A-Za-z_][\w.]*:?) | (?P<o>\s+|.)""", re.X)


def highlight(line):
    out, first = [], True
    for m in TOKEN.finditer(line):
        kind, text = m.lastgroup, m.group()
        if kind == "w":
            if first and text.endswith(":"):
                cls = "l"
            elif first:
                cls, first = ("d" if text.startswith(".") else "i"), False
            elif text in REGS:
                cls = "r"
            elif text.startswith("."):
                cls = "d"
            else:
                cls = "l"
        elif kind == "o":
            cls = None
        else:
            cls = "c sys" if kind == "c" and text.startswith("# syscall") else kind
        esc = html.escape(text, quote=False)
        out.append(f'<span class="h{cls}">{esc}</span>' if cls else esc)
    return "".join(out)


def inline(text):
    """`code` và **đậm** trong lời giải thích."""
    s = html.escape(text, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)


# ---------- thẻ ----------
ARROW = ('<div class="arrow" aria-hidden="true">'
         '<svg class="ar-l" viewBox="0 0 56 20"><path d="M54 10H12"/><path class="head" d="M2 10l13-7v14z"/></svg>'
         '<svg class="ar-d" viewBox="0 0 20 30"><path d="M10 2v18"/><path class="head" d="M10 29l-7-13h14z"/></svg></div>')


def code_box(numbered):
    lines = "".join(
        f'<span class="ln"><span class="no">{n if n else ""}</span>{highlight(t)}\n</span>'
        for n, t in numbered)
    return f'<div class="code" tabindex="0"><pre>{lines}</pre></div>'


def row(numbered, text):
    return f'<div class="row">{code_box(numbered)}{ARROW}<div class="say"><p>{inline(text)}</p></div></div>'


def figure(name):
    if name not in art.ART:
        raise BuildError(f"Không có hình tên '{name}'. Có: {', '.join(art.ART)}")
    return art.ART[name]()


def card(title, story, art_names, rows_html, extra="", example=None):
    if isinstance(art_names, str):
        art_names = [art_names]
    figs = "".join(figure(n) for n in (art_names or []))
    return (f'<article class="card"><h3>{inline(title)}</h3>'
            f'<p class="story">{inline(story)}</p>{example_box(example)}{figs}{"".join(rows_html)}{extra}</article>')


def example_box(lines):
    if not lines:
        return ""
    return '<div class="example"><b>Ví dụ bằng số thật</b>' + "".join(f"<p>{inline(l)}</p>" for l in lines) + "</div>"


def parse_range(r):
    if isinstance(r, int):
        return r, r
    if isinstance(r, str):
        parts = r.split("-")
        return int(parts[0]), int(parts[-1])
    return r[0], r[1]


def asm_cards(asm_path, cards):
    """Thẻ của một chương trình. Lỗi nếu có dòng không trống bị sót hoặc lặp."""
    src = Path(asm_path).read_text(encoding="utf-8").split("\n")
    lines = [l.rstrip("\r").expandtabs(4).rstrip() for l in src]
    used, errors, out = {}, [], []
    for c in cards:
        rows = []
        for rng, text in c["rows"]:
            a, b = parse_range(rng)
            where = f"thẻ '{c['title']}' dòng {a}-{b}"
            if not 1 <= a <= b <= len(lines):
                errors.append(f"{where}: ngoài file ({len(lines)} dòng)")
                continue
            for n in range(a, b + 1):
                if not lines[n - 1]:
                    continue
                if n in used:
                    errors.append(f"dòng {n} được giải thích 2 lần: '{used[n]}' và '{c['title']}'")
                used[n] = c["title"]
            group = [(n, lines[n - 1]) for n in range(a, b + 1)]
            while group and not group[0][1]:
                group.pop(0)
            while group and not group[-1][1]:
                group.pop()
            count = sum(1 for _, t in group if t)
            if not 1 <= count <= MAX_LINES:
                errors.append(f"{where}: {count} dòng code (cần 1-{MAX_LINES})")
                continue
            rows.append(row(group, text))
        out.append((c.get("task"), card(c["title"], c["story"], c.get("art"), rows, example=c.get("example"))))
    missing = [n for n, t in enumerate(lines, 1) if t and n not in used]
    if missing:
        errors.append("dòng chưa được giải thích: " + ", ".join(map(str, missing)))
    if errors:
        raise BuildError(f"{Path(asm_path).name}:\n  " + "\n  ".join(errors))
    total = sum(1 for l in lines if l)
    print(f"ĐỦ: {Path(asm_path).name} {len(used)}/{total} dòng không trống được giải thích đúng 1 lần")
    return out


def task_id(asm_name, task):
    return f"{Path(asm_name).stem}-nv{task}"


def by_task(mod, cards):
    """Gom thẻ dưới tiêu đề nhiệm vụ; trong mỗi nhiệm vụ giữ thứ tự file."""
    tasks = getattr(mod, "TASKS", None)
    if not tasks:
        return "".join(h for _, h in cards)
    unknown = {t for t, _ in cards} - set(tasks)
    if unknown:
        raise BuildError(f"{mod.ASM}: thẻ có task lạ {unknown}")
    after = getattr(mod, "AFTER", {})
    return "".join(
        f'<h3 class="task" id="{task_id(mod.ASM, k)}">{html.escape(name)}</h3>'
        + "".join(h for t, h in cards if t == k) + after.get(k, "")
        for k, (_, name) in tasks.items())


def copy_box(label, button, text, rows):
    return (f'<div class="copy"><b>{label}</b><textarea readonly spellcheck="false" wrap="{"soft" if rows == 3 else "off"}" rows="{rows}" aria-label="{label}">'
            f'{html.escape(text)}</textarea><button type="button" class="copybtn">{button}</button>'
            '<span class="copied" aria-live="polite"></span></div>')


def top_card(mod, asm):
    if not getattr(mod, "TOP_ART", None):
        return f'<p class="story">{inline(mod.INTRO)}</p>'
    source = asm.read_text(encoding="utf-8")
    return ('<article class="card"><h3>Bản đồ chương trình</h3>'
            f'<p class="story">{inline(mod.INTRO)}</p>'
            + "".join(figure(n) for n in ([mod.TOP_ART] if isinstance(mod.TOP_ART, str) else mod.TOP_ART))
            + getattr(mod, "TOP_EXTRA", "")
            + copy_box("Lệnh chạy", "Sao chép lệnh", mod.RUN, 3)
            + copy_box(f"Toàn bộ code ({asm.name})", "Sao chép toàn bộ code", source, 8) + "</article>")


def check_table(asm_path, table):
    """Cảnh báo lệnh có trong .asm mà chưa có trong bảng ở Bài 0."""
    known = {name for name, *_ in table}
    used = set()
    for line in Path(asm_path).read_text(encoding="utf-8").split("\n"):
        code = line.split("#")[0].strip()
        code = re.sub(r"^[A-Za-z_]\w*:\s*", "", code)
        if code and not code.startswith("."):
            used.add(code.split()[0])
    for name in sorted(used - known):
        print(f"CẢNH BÁO: lệnh '{name}' ({Path(asm_path).name}) chưa có trong bảng Bài 0")


def program_section(mod, table):
    asm = MAU / mod.ASM
    if not mod.CARDS:
        print(f"CHƯA CHÚ THÍCH: {mod.ASM} (trang chỉ có hình minh họa)")
        figs = "".join(f'<article class="card"><h3>{inline(t)}</h3>{figure(n)}</article>'
                       for n, t in mod.PREVIEW)
        return '<p class="story">Phần giải thích code đang được viết.</p>' + figs
    check_table(asm, table)
    return top_card(mod, asm) + by_task(mod, asm_cards(asm, mod.CARDS))


def subnav(mod, label, cls):
    tasks = getattr(mod, "TASKS", None)
    if not mod.CARDS or not tasks:
        return ""
    links = "".join(f'<a href="#{task_id(mod.ASM, k)}" title="{html.escape(name)}" aria-label="{html.escape(name)}">{short}</a>'
                    for k, (short, name) in tasks.items())
    return f'<div class="sub {cls}"><span>{label}:</span>{links}</div>'


def lesson_section(mod):
    out = []
    for c in mod.CARDS:
        rows = [row([(i, l) for i, l in enumerate(code.split("\n"), 1)], text)
                for code, text in c["rows"]]
        out.append(card(c["title"], c["story"], c.get("art"), rows))
    body = "".join(
        f'<tr><th scope="row"><code>{n}</code></th><td><code>{highlight(ex)}</code></td><td>{inline(m)}</td></tr>'
        for n, ex, m in mod.TABLE)
    out.append('<article class="card"><h3>Bảng tra: mọi lệnh được dùng</h3><p class="story">Quên lệnh nào thì tra ở đây.</p>'
               '<div class="scroll" tabindex="0"><table><thead><tr><th>Lệnh</th><th>Ví dụ</th><th>Nghĩa</th></tr></thead>'
               f'<tbody>{body}</tbody></table></div></article>')
    out.append(syscall_card(mod.SYSCALLS))
    return "".join(out)


def syscall_card(syscalls):
    """Bảng ôn syscall. Số dòng lấy thẳng từ file .asm."""
    where = {}
    for label, name in (("Bài 4", "bai04.asm"), ("Bài 17", "bai17.asm")):
        for n, l in enumerate((MAU / name).read_text(encoding="utf-8").split("\n"), 1):
            m = re.match(r"\s*li\s+a7,\s*(\d+)", l)
            if m:
                where.setdefault(int(m[1]), {}).setdefault(label, []).append(str(n))
    if set(where) != {s[0] for s in syscalls}:
        raise BuildError(f"Bảng syscall lệch với code: {sorted(where)}")
    body = "".join(
        f'<tr><th scope="row"><code>{n}</code></th><td>{inline(job)}</td><td>{inline(give)}</td><td>{inline(get)}</td>'
        f'<td>{"<br>".join(f"{k}: dòng " + ", ".join(v) for k, v in where[n].items())}</td></tr>'
        for n, job, give, get in syscalls)
    return ('<article class="card" id="syscall"><h3>Bảng ôn: mọi syscall được dùng</h3>'
            '<p class="story">Trong code, chỗ nào có nhãn tô vàng <span class="hc sys"># syscall</span> là chỗ nhờ hệ điều hành. '
            'Bỏ số vào <code>a7</code>, đồ đưa kèm vào <code>a0</code>, <code>a1</code>, <code>a2</code>, rồi gọi <code>ecall</code>.</p>'
            '<div class="scroll" tabindex="0"><table class="sysc"><thead><tr><th>a7</th><th>Việc</th><th>Đưa vào</th>'
            f'<th>Nhận lại</th><th>Dùng ở đâu</th></tr></thead><tbody>{body}</tbody></table></div></article>')


def questions(guide):
    text = Path(guide).read_text(encoding="utf-8")
    part = text.split("## Câu hỏi vấn đáp", 1)[1]
    found = re.findall(r"^\d+\. \*\*(.+?)\*\*\s*(.+)$", part, re.M)
    if not found:
        raise BuildError(f"{guide}: không đọc được câu hỏi vấn đáp")
    return found


# ---------- vấn đáp ----------
def match(needle, line):
    """So phần lệnh, bỏ qua chú thích cuối dòng, để sửa chú thích không làm lạc code."""
    head = needle.split("  #")[0].rstrip()
    if not head or needle.lstrip().startswith("#"):
        return needle in line
    return head in line.split("  #")[0].rstrip()


def find_ref(ref):
    """(tên file, dòng đầu, dòng cuối, dòng code) của một REF trong vandap.py."""
    stem, proc, *rest = ref
    lines = [l.expandtabs(4).rstrip() for l in (MAU / f"{stem}.asm").read_text(encoding="utf-8").split("\n")]

    def seek(start, stop, test):
        for i in range(start, stop):
            if test(lines[i]):
                return i
        raise BuildError(f"Vấn đáp: không tìm thấy {ref} trong {stem}.asm")

    top = seek(0, len(lines), lambda l: l == f"{proc}:") if proc else 0
    end = next((i for i in range(top + 1, len(lines)) if lines[i].startswith("# ===")), len(lines))
    if rest:
        a = seek(top, end, lambda l: match(rest[0], l))
        b = seek(a, end, lambda l: match(rest[1], l)) + (rest[2] if len(rest) > 2 else 0)
    else:
        a, b = top, end - 1
        while not lines[b]:
            b -= 1
    return f"{stem}.asm", a + 1, b + 1, [(n + 1, lines[n]) for n in range(a, b + 1)]


def point(ref):
    name, a, b, _ = find_ref(ref)
    where = f"<code>{ref[1]}</code>" if ref[1] else "đầu file"
    return f"{where} ({name}, dòng {a}" + (f"-{b}" if b > a else "") + ")"


def small_table(rows):
    head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
    return f'<div class="scroll" tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def question(qid, q):
    star = '<span class="star" role="img" aria-label="hay hỏi">★</span> ' if q["sao"] else ""
    out = [f'<details class="qa" id="{qid}"><summary>{star}{inline(q["q"])}</summary>',
           f'<p><b>Nói:</b> {inline(q["noi"])}</p>']
    out += [f'<p>{"<b>Chi tiết:</b> " if i == 0 else ""}{inline(t)}</p>' for i, t in enumerate(q["ct"])]
    if q["bang"]:
        out.append(small_table(q["bang"]))
    if q["code"]:
        out.append(f'<p class="point"><b>Code:</b> {point(q["code"])}</p>' + code_box(find_ref(q["code"])[3]))
    if q["chi"]:
        out.append(f'<p class="point"><b>Chỉ vào:</b> {"; ".join(point(r) for r in q["chi"])}</p>')
    return "".join(out) + "</details>"


def vandap_section(mod, old):
    """old: các câu hỏi đã có ở HUONG_DAN.md và EXTRA_QA; mỗi câu phải còn đúng 1 lần."""
    all_q = [q["q"] for _, groups in mod.CARDS for _, qs in groups for q in qs]
    twice = sorted({q for q in all_q if all_q.count(q) > 1})
    lost = [q for q, _ in old if q not in all_q]
    if twice or lost:
        raise BuildError(f"Vấn đáp: câu bị lặp {twice}, câu cũ bị mất {lost}")
    ids, cards, n = {}, [], 0
    for title, groups in mod.CARDS:
        body = []
        for name, qs in groups:
            body.append(f"<h4>{html.escape(name)}</h4>" if name else "")
            for q in qs:
                n += 1
                ids[q["q"]] = f"vd{n}"
                body.append(question(f"vd{n}", q))
        cards.append(f'<article class="card"><h3>{html.escape(title)}</h3>{"".join(body)}</article>')

    def steps(items):
        return "<ol>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ol>"

    intro = ('<article class="card"><h3>Mở đầu 1 phút</h3>'
             + "".join(f"<h4>{html.escape(t)}: nói to</h4>{steps(say)}<h4>Thứ tự demo</h4>{steps(demo)}"
                       for t, say, demo in mod.INTRO) + "</article>")
    try:
        top = "".join(f'<li><a href="#{ids[q]}">{inline(q)}</a></li>' for q in mod.TOP10)
    except KeyError as e:
        raise BuildError(f"Vấn đáp: TOP10 có câu lạ {e}")
    top = f'<article class="card"><h3>{len(mod.TOP10)} câu dễ gặp nhất</h3><ol>{top}</ol></article>'
    stars = sum(q["sao"] for _, groups in mod.CARDS for _, qs in groups for q in qs)
    print(f"Vấn đáp: {n} câu, {stars} câu gắn sao")
    lead = (f'<article class="card"><p class="story">Tự trả lời thành tiếng trước, rồi mới bấm mở đáp án. '
            f'Câu có <span class="star">★</span> là câu hay hỏi.</p><p>{inline(mod.METHOD)}</p></article>')
    buttons = ('<div class="qabtns"><button type="button" id="qa-all">Mở tất cả đáp án</button>'
               '<button type="button" id="qa-rand">Câu ngẫu nhiên</button></div>')
    return lead + intro + top + "".join(cards) + buttons


def page(sections, extra_nav=""):
    nav = "".join(f'<a class="{cls}" href="#{sid}">{label}</a>' for sid, cls, label, _, _ in sections)
    body = "".join(f'<section id="{sid}" class="{cls}"><h2>{title}</h2>{content}</section>'
                   for sid, cls, _, title, content in sections)
    css = (HERE / "style.css").read_text(encoding="utf-8")
    js = (HERE / "app.js").read_text(encoding="utf-8")
    return f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Học Assembly RISC-V: Sắp xếp và Ping-Pong</title>
<style>{css}</style>
</head>
<body>
{art.DEFS}
<header><h1>Học Assembly RISC-V, từ con số 0</h1>
<p>Đọc code bên trái, mũi tên chỉ từ lời giải thích sang đúng đoạn code đó.</p></header>
<nav aria-label="Mục lục">{nav}{extra_nav}</nav>
<main>{body}</main>
<script>{js}</script>
</body>
</html>
"""


def main():
    bai0, bai04, bai17 = (importlib.import_module(n) for n in ("bai0", "bai04", "bai17"))
    old = (questions(MAU.parent / "s04/HUONG_DAN.md") + bai04.EXTRA_QA
           + questions(MAU.parent / "s17/HUONG_DAN.md") + bai17.EXTRA_QA)
    OUT.write_text(page([
        ("bai0", "p0", "Bài 0 Cú pháp", "Bài 0: Cú pháp cho người mới", lesson_section(bai0)),
        ("bai4", "p4", "Bài 4", "Bài 4: Kiểm thử các thuật toán sắp xếp", program_section(bai04, bai0.TABLE)),
        ("bai17", "p17", "Bài 17", "Bài 17: Game Ping-Pong", program_section(bai17, bai0.TABLE)),
        ("vandap", "pq", "Vấn đáp", "Vấn đáp", vandap_section(vandap, old)),
    ], subnav(bai04, "B4", "p4") + subnav(bai17, "B17", "p17")), encoding="utf-8")
    print(f"OK: {OUT} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    try:
        main()
    except (BuildError, FileNotFoundError) as e:
        sys.exit(f"LỖI: {e}")
