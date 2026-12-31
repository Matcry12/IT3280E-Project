"""Hình minh họa. Mỗi hàm trả về 1 <figure>. Tên dùng trong thẻ = tên hàm.
Mọi hình rộng 360 đơn vị để vẫn đọc được trên điện thoại."""
import base64, html
from pathlib import Path

W = 360
ART = {}

DEFS = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
        '<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
        '<path d="M0 0L10 5L0 10z" style="fill:context-stroke"/></marker></defs></svg>')


def T(x, y, s, cls="", anchor="middle"):
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{html.escape(str(s))}</text>'


def R(x, y, w, h, cls="", rx=4):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="box {cls}"/>'


def B(x, y, w, h, label="", cls="", tcls="", rx=4):
    """Hộp có chữ ở giữa."""
    return R(x, y, w, h, cls, rx) + (T(x + w / 2, y + h / 2 + 5, label, tcls) if label != "" else "")


def A(d):
    return f'<path d="{d}" class="ln2" marker-end="url(#ah)"/>'


def cells(x, y, values, w=40, h=32, hi=(), ok=(), off=(), tcls="b"):
    out = ""
    for i, v in enumerate(values):
        cls = "hi" if i in hi else "ok" if i in ok else "off" if i in off else ""
        out += B(x + i * w, y, w, h, v, cls, tcls, 0)
    return out


def fig(title, h, body, caption=""):
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return (f'<figure><svg viewBox="0 0 {W} {h}" style="max-width:520px" role="img"><title>{html.escape(title)}</title>'
            f'{body}</svg>{cap}</figure>')


def art(fn):
    ART[fn.__name__] = fn
    return fn


# ================= Bài 0 =================
@art
def anatomy():
    b = B(20, 66, 70, 38, "add", "hi", "big m") + B(120, 66, 50, 38, "t0", "ok", "big m") + \
        T(180, 92, ",", "big m") + B(190, 66, 50, 38, "t1", "tint", "big m") + T(250, 92, ",", "big m") + \
        B(260, 66, 50, 38, "t2", "tint", "big m")
    b += T(55, 18, "tên lệnh", "a") + T(55, 34, "(làm việc gì)", "s") + A("M55 40V62")
    b += T(145, 18, "nơi cất", "a") + T(145, 34, "kết quả (rd)", "s") + A("M145 40V62")
    b += T(215, 150, "nguồn 1 (rs1)", "a") + A("M215 134V108")
    b += T(305, 18, "nguồn 2 (rs2)", "a") + A("M290 24L286 62")
    b += T(180, 182, "Đọc là: t0 = t1 + t2", "big")
    return fig("Giải phẫu lệnh add t0, t1, t2", 194, b)


@art
def registers_memory():
    b = T(70, 18, "Thanh ghi", "a") + T(70, 34, "(hộp trên mặt bàn)", "s")
    for i, (n, v) in enumerate([("t0", 5), ("t1", 7), ("t2", 12)]):
        y = 44 + i * 42
        b += T(20, y + 22, n, "m b") + B(36, y, 76, 32, v)
    b += R(8, 172, 124, 8, "off", 2) + R(20, 180, 8, 26, "off", 0) + R(112, 180, 8, 26, "off", 0)
    b += T(268, 18, "Bộ nhớ (memory)", "a") + T(268, 34, "(tủ dài có đánh số)", "s")
    for i, (addr, v) in enumerate([("0x10010000", 40), ("0x10010004", 25), ("0x10010008", 99), ("0x1001000C", 3)]):
        y = 44 + i * 38
        b += T(236, y + 23, addr, "m s", "end") + B(244, y, 90, 36, v, "tint") + R(326, y + 14, 4, 8, "solid", 1)
    b += T(289, 212, "... còn rất dài", "s") + T(70, 224, "ít, rất nhanh", "s") + T(268, 232, "nhiều, chậm hơn", "s")
    return fig("Thanh ghi là hộp trên bàn, bộ nhớ là tủ dài có ngăn đánh số", 240, b)


@art
def lw_sw():
    b = T(60, 18, "Thanh ghi", "a") + T(290, 18, "Ngăn tủ", "a")
    b += B(20, 44, 80, 40, "t1", "ok", "m b") + B(250, 44, 80, 40, 25, "tint") + T(290, 100, "địa chỉ trong t0", "s")
    b += A("M246 56H106") + T(176, 48, "lw t1, 0(t0)", "m b") + T(176, 74, "lấy ra (đọc)", "s")
    b += B(20, 120, 80, 40, "t1", "ok", "m b") + B(250, 120, 80, 40, 25, "tint")
    b += A("M104 140H244") + T(176, 132, "sw t1, 0(t0)", "m b") + T(176, 158, "cất vào (ghi)", "s")
    return fig("lw lấy từ ngăn tủ ra thanh ghi, sw cất từ thanh ghi vào ngăn tủ", 174, b)


@art
def lb_lw():
    b = T(180, 18, "4 ngăn nhỏ liền nhau, mỗi ngăn 1 byte", "a")
    b += cells(60, 40, ["0x41", "0x42", "0x43", "0x44"], 60, 36, tcls="m")
    for i in range(4):
        b += T(90 + i * 60, 94, f"+{i}", "s m")
    b += '<path d="M62 30V26H118V30" class="ln2"/>'
    b += '<path d="M62 102V108H298V102" class="ln2"/>'
    b += T(180, 128, "lw: lấy cả 4 byte (1 word)", "b") + T(180, 148, "lb: lấy đúng 1 byte (1 chữ cái)", "b")
    b += T(180, 170, "Vì thế: chữ cái đi +1, số int đi +4", "a")
    return fig("lb đọc 1 byte, lw đọc 4 byte", 182, b)


@art
def li_la_mv():
    rows = [("li t0, 5", "số 5", "t0 = 5", "bỏ thẳng con số vào hộp"),
            ("la t1, arr", "arr ở đâu?", "t1 = địa chỉ", "ghi số nhà của arr vào hộp"),
            ("mv t2, t0", "hộp t0", "t2 = 5", "chép sang hộp khác, t0 vẫn còn")]
    b = ""
    for i, (code, src, dst, say) in enumerate(rows):
        y = 8 + i * 70
        b += T(10, y + 25, code, "m b", "start") + B(112, y + 4, 92, 34, src, "tint") + \
            A(f"M208 {y+21}H236") + B(240, y + 4, 112, 34, dst, "ok") + T(232, y + 56, say, "s")
    return fig("li, la, mv bỏ giá trị vào thanh ghi", 214, b)


@art
def math_ops():
    rows = [("add", "7", "+", "2", "9", "cộng"), ("sub", "7", "−", "2", "5", "trừ"),
            ("mul", "7", "×", "2", "14", "nhân"), ("div", "7", "÷", "2", "3", "chia, bỏ phần lẻ"),
            ("rem", "7", "%", "2", "1", "số dư"), ("slli", "7", "<<", "2", "28", "dịch trái 2 = × 4")]
    b = ""
    for i, (n, x, op, y_, res, say) in enumerate(rows):
        y = 6 + i * 36
        b += T(10, y + 20, n, "m b", "start") + B(52, y, 34, 30, x) + T(100, y + 20, op, "b") + \
            B(114, y, 34, 30, y_) + T(162, y + 20, "=", "b") + B(176, y, 44, 30, res, "ok", "b") + \
            T(234, y + 20, say, "s", "start")
    return fig("Các phép tính với 7 và 2", 222, b)


@art
def signpost():
    b = B(110, 8, 140, 34, "blt t0, t1, nho", "hi", "m b")
    b += T(180, 64, "Hỏi: t0 < t1 ?", "a")
    b += A("M120 46L66 92") + A("M240 46L294 92")
    b += T(52, 74, "Đúng") + T(308, 74, "Sai")
    b += B(12, 96, 116, 38, "nhảy tới nho:", "ok") + B(224, 96, 128, 38, "đi dòng kế tiếp", "off")
    b += T(180, 160, "Nhãn (label) là tấm biển tên đặt ở một dòng code.", "s")
    return fig("Lệnh rẽ nhánh giống biển chỉ đường", 170, b)


@art
def loop_circle():
    b = B(110, 10, 150, 34, "loop:", "hi", "m b") + B(110, 68, 150, 34, "còn việc không?", "tint") + \
        B(110, 126, 150, 34, "làm 1 việc", "")
    b += A("M185 46V64") + A("M185 104V122") + T(196, 118, "còn", "s", "start")
    b += A("M108 143H66V27H104") + T(56, 89, "j loop", "m b", "end")
    b += A("M262 85H290V182H262") + T(298, 130, "hết", "s", "start")
    b += B(110, 166, 150, 32, "done:", "ok", "m b")
    return fig("Vòng lặp: làm, quay lại, đến khi hết việc", 206, b)


@art
def call_return():
    b = B(8, 30, 130, 110, "", "tint") + T(73, 52, "Nhà mình", "a") + T(73, 80, "jal ham", "m b") + T(73, 120, "dòng kế tiếp", "s")
    b += B(222, 30, 130, 110, "", "ok") + T(287, 52, "Nhà bạn (ham:)", "a") + T(287, 90, "làm việc giúp", "s") + T(287, 122, "ret", "m b")
    b += A("M142 62C172 40 190 40 218 62") + T(180, 34, "đi", "b")
    b += A("M218 118C190 140 172 140 142 118") + T(180, 156, "về", "b")
    b += B(60, 172, 240, 30, "ra = địa chỉ dòng kế tiếp", "hi")
    b += T(180, 220, "ra là tờ giấy ghi đường về nhà.", "s")
    return fig("jal đi sang nhà bạn, ghi đường về vào ra, ret đi về", 228, b)


@art
def stack_plates():
    b = T(85, 18, "Chồng đĩa", "a")
    for i, s in enumerate(["đĩa cũ", "đĩa cũ", "ra", "s0"]):
        y = 140 - i * 34
        b += B(30, y, 110, 28, s, "ok" if i > 1 else "off", "m" if i > 1 else "", 14)
    b += A("M162 52H146") + T(170, 57, "sp = đỉnh chồng", "b", "start")
    b += T(170, 90, "Cất thêm: sp − 4", "", "start") + T(170, 112, "Lấy ra: sp + 4", "", "start")
    b += T(170, 140, "Stack mọc về địa chỉ", "s", "start") + T(170, 156, "nhỏ hơn.", "s", "start")
    b += T(180, 196, "Đặt lên sau cùng thì lấy ra trước tiên.", "s")
    return fig("Stack giống chồng đĩa, sp chỉ đỉnh", 206, b)


@art
def ecall_bell():
    b = B(8, 50, 110, 60, "", "tint") + T(63, 76, "Chương trình", "b") + T(63, 96, "của bạn", "s")
    b += B(242, 50, 110, 60, "", "ok") + T(297, 76, "Hệ điều hành", "b") + T(297, 96, "(RARS)", "s")
    b += '<path d="M180 46c-18 0-20 22-26 34h52c-6-12-8-34-26-34z" class="box hi"/><circle cx="180" cy="88" r="6" class="solid"/>'
    b += T(180, 36, "ecall: reng!", "m b") + A("M122 80H150") + A("M210 80H238")
    b += T(180, 134, "a7 = muốn nhờ việc gì", "a") + T(180, 156, "a0, a1, a2 = đồ đưa kèm, a0 = đồ trả về", "s")
    return fig("ecall là rung chuông gọi hệ điều hành", 166, b)


@art
def segments():
    b = B(10, 8, 160, 172, "", "tint") + T(90, 30, ".data", "big m") + T(90, 50, "kho đồ (dữ liệu)", "s")
    for i, s in enumerate([".word 5, 3", ".space 16", '.asciz "Hi"']):
        b += B(24, 62 + i * 38, 132, 30, s, "", "m")
    b += B(190, 8, 160, 172, "", "ok") + T(270, 30, ".text", "big m") + T(270, 50, "tờ việc phải làm", "s")
    for i, s in enumerate(["li a7, 4", "la a0, msg", "ecall"]):
        b += B(204, 62 + i * 38, 132, 30, s, "", "m")
    return fig(".data chứa dữ liệu, .text chứa lệnh", 188, b)


# ================= Bài 4 =================
@art
def file_to_chars():
    b = B(8, 30, 76, 90, "", "tint") + T(46, 60, "in.txt", "b") + T(46, 90, "42 -7", "m")
    b += A("M88 74H112") + T(236, 26, "Máy chỉ thấy từng ký tự (mã ASCII)", "a")
    b += cells(116, 54, ["'4'", "'2'", "' '", "'-'", "'7'"], 46, 36, tcls="m")
    for i, v in enumerate([52, 50, 32, 45, 55]):
        b += T(139 + i * 46, 108, v, "s m")
    b += T(180, 148, "Ghép lại thành 2 số: 42 và −7")
    return fig("File văn bản là một dãy ký tự", 158, b)


@art
def digits_407():
    b = T(180, 18, "value = value × 10 + chữ số", "a")
    for i, (ch, code, calc, res) in enumerate([("'4'", "52 − 48 = 4", "0 × 10 + 4", 4),
                                              ("'0'", "48 − 48 = 0", "4 × 10 + 0", 40),
                                              ("'7'", "55 − 48 = 7", "40 × 10 + 7", 407)]):
        y = 34 + i * 46
        b += B(8, y, 40, 34, ch, "tint", "m b") + T(102, y + 22, code, "s") + T(210, y + 22, calc) + \
            A(f"M262 {y+17}H282") + B(286, y, 62, 34, res, "ok", "b")
    b += T(180, 188, "Mã của '0' là 48, nên trừ 48.", "s")
    return fig("Đọc chuỗi 407 thành số, từng chữ số một", 198, b)


@art
def split_block():
    b = T(90, 18, "Khối 1", "a") + T(270, 18, "Khối 2", "a")
    b += cells(18, 30, ["...", "' '", "'1'", "'2'"], 36, 34, hi=(2, 3), tcls="m")
    b += cells(198, 30, ["'3'", "'4'", "' '", "..."], 36, 34, hi=(0, 1), tcls="m")
    b += A("M162 72C162 100 190 100 198 72")
    b += T(180, 122, "value đi theo: 1 → 12 → 123 → 1234", "b")
    b += T(180, 146, "Đọc khối mới thì KHÔNG đặt lại value.", "s")
    return fig("Một số bị cắt giữa hai khối đọc file", 156, b)


@art
def copy_array():
    b = T(8, 24, "original (bản gốc)", "a", "start") + cells(8, 34, [5, 3, 8, 1], 44)
    b += T(268, 56, "giữ nguyên", "s", "start")
    b += A("M96 70V98") + T(108, 89, "chép (copy)", "", "start")
    b += T(8, 122, "work (bản nháp)", "a", "start") + cells(8, 132, [1, 3, 5, 8], 44, ok=(0, 1, 2, 3))
    b += T(268, 154, "sắp xếp ở đây", "s", "start")
    return fig("Giữ bản gốc, sắp xếp trên bản sao", 172, b)


@art
def bubble_swap():
    b = T(180, 18, "So hai bạn đứng cạnh nhau", "a")
    b += B(100, 32, 60, 44, 8, "hi", "big") + B(200, 32, 60, 44, 3, "hi", "big")
    b += A("M140 80L212 110") + A("M220 80L148 110")
    b += B(100, 114, 60, 44, 3, "ok", "big") + B(200, 114, 60, 44, 8, "ok", "big")
    b += T(180, 184, "8 > 3, bạn lớn đứng trước là sai: đổi chỗ (swap).", "s")
    return fig("Bubble sort đổi chỗ hai số kề nhau", 194, b)


@art
def insertion_sort():
    b = T(8, 20, "Cầm lá bài key = 3", "a", "start") + cells(8, 30, [2, 5, 8, 3], 44, hi=(3,), ok=(0, 1, 2))
    b += T(196, 51, "trái đã xếp", "s", "start")
    b += T(8, 92, "8 và 5 lớn hơn 3: dời sang phải", "a", "start") + cells(8, 102, [2, "", 5, 8], 44, off=(1,))
    b += B(240, 102, 40, 32, 3, "hi", "b") + A("M236 118H200") + T(260, 154, "key", "s")
    b += T(8, 164, "Chèn 3 vào chỗ trống", "a", "start") + cells(8, 174, [2, 3, 5, 8], 44, ok=(0, 1, 2, 3))
    return fig("Insertion sort chèn lá bài vào đúng chỗ", 214, b)


@art
def selection_sort():
    b = T(8, 20, "Tìm số nhỏ nhất trong phần chưa xếp", "a", "start") + cells(8, 30, [1, 7, 4, 2, 9], 44, hi=(3,), ok=(0,))
    b += T(162, 82, "nhỏ nhất", "s")
    b += A("M140 90C130 116 80 116 74 90") + T(176, 112, "đổi lên đầu phần đó", "", "start")
    b += T(8, 144, "Sau khi đổi", "a", "start") + cells(8, 154, [1, 2, 4, 7, 9], 44, ok=(0, 1))
    return fig("Selection sort chọn số nhỏ nhất đưa lên đầu", 194, b)


@art
def quick_partition():
    def line(y, title, values, **kw):
        return T(8, y, title, "a", "start") + cells(8, y + 8, values, 44, **kw)
    b = line(18, "Đầu vào: lo = 0, hi = 4, mid = 2", [8, 3, 5, 9, 1], hi=(2,))
    b += line(76, "1. Đổi a[mid] ra cuối, pivot = 5", [8, 3, 1, 9, 5], hi=(4,))
    b += line(134, "2. Số nhỏ hơn 5 dồn sang trái", [3, 1, 8, 9, 5], ok=(0, 1), hi=(4,))
    b += T(118, 196, "i = 2", "b") + A("M118 184V176")
    b += line(220, "3. Đổi a[i] với a[hi]", [3, 1, 5, 9, 8], ok=(0, 1), hi=(2,))
    for i in range(5):
        b += T(30 + i * 44, 276, i, "s m")
    b += T(240, 249, "trả về p = 2", "b", "start")
    return fig("Partition kiểu Lomuto trên mảng 8 3 5 9 1", 286, b)


@art
def quick_stack():
    b = T(180, 18, "Mỗi lần gọi quick có khung 16 byte riêng", "a")
    for i, (off, name) in enumerate([("12(sp)", "ra: đường về"), ("8(sp)", "lo: chỉ số đầu"),
                                     ("4(sp)", "hi: chỉ số cuối"), ("0(sp)", "p: chỗ của pivot")]):
        y = 34 + i * 34
        b += T(96, y + 21, off, "m", "end") + B(104, y, 180, 34, name, "tint", "", 0)
    b += A("M322 154H290") + T(338, 159, "sp", "m b")
    b += T(180, 196, "p được cất sau khi partition trả về.", "s")
    b += T(180, 216, "Về: lw ra, addi sp, sp, 16.", "s")
    return fig("Khung stack của một lần gọi quick", 226, b)


@art
def heap_tree():
    pos = [(180, 46), (100, 98), (260, 98), (56, 150), (144, 150)]
    b = T(180, 16, "Vẽ thành cây: cha ≥ con", "a")
    for c, p in [(1, 0), (2, 0), (3, 1), (4, 1)]:
        b += f'<path d="M{pos[p][0]} {pos[p][1]}L{pos[c][0]} {pos[c][1]}" class="ln2"/>'
    vals = [9, 7, 8, 5, 3]
    for i, (x, y) in enumerate(pos):
        b += f'<circle cx="{x}" cy="{y}" r="18" class="box {"hi" if i == 0 else "tint"}"/>' + T(x, y + 5, vals[i], "b")
        b += T(x + 22, y - 10, f"[{i}]", "s m", "start")
    b += T(180, 196, "Thật ra vẫn là 1 mảng:", "a") + cells(70, 206, vals, 44, hi=(0,))
    for i in range(5):
        b += T(92 + i * 44, 254, i, "s m")
    b += T(180, 276, "Con của i là 2i+1 và 2i+2", "b")
    return fig("Max-heap vừa là cây vừa là mảng", 286, b)


@art
def stopwatch():
    b = '<circle cx="180" cy="70" r="44" class="box tint"/><path d="M180 70V38M180 70l22 12" class="ln2"/>'
    b += R(172, 14, 16, 12, "solid", 2)
    b += B(8, 52, 100, 36, "t1 = 1000", "", "m") + B(252, 52, 100, 36, "t2 = 1250", "", "m")
    b += T(58, 106, "bấm lúc đầu", "s") + T(302, 106, "bấm lúc cuối", "s")
    b += T(180, 142, "thời gian = t2 − t1 = 250 ms", "big")
    b += T(180, 166, "ecall 30 cho biết “bây giờ là mấy” (ms).", "s")
    return fig("Đo thời gian bằng hai lần bấm đồng hồ", 176, b)


@art
def num_to_text():
    b = T(180, 18, "407 ÷ 10: số dư là chữ số CUỐI", "a")
    for i, (s, d) in enumerate([("407 % 10 = 7", "rồi 407 / 10 = 40"), ("40 % 10 = 0", "rồi 40 / 10 = 4"),
                                ("4 % 10 = 4", "rồi 4 / 10 = 0: dừng")]):
        y = 44 + i * 24
        b += T(30, y, f"{i+1}. {s}", "m", "start") + T(214, y, d, "s", "start")
    b += T(180, 130, "Ghi vào buffer từ CUỐI lùi về đầu", "b")
    b += cells(88, 142, ["", "'4'", "'0'", "'7'", "0"], 40, ok=(1, 2, 3), off=(4,), tcls="m")
    for x, n in [(148, "3"), (188, "2"), (228, "1")]:
        b += T(x, 192, n, "a")
    b += A("M250 204H128")
    return fig("Đổi số 407 thành chữ, viết ngược từ cuối", 214, b)


@art
def program_map():
    b = B(90, 4, 180, 30, "main: người chỉ huy", "hi", "b")
    steps = [(48, "read_name: hỏi tên file"), (96, "load_file: file → original"),
             (144, "menu: bạn chọn 0 đến 6"), (192, "copy_array: original → work")]
    for y, s in steps:
        b += B(60, y, 240, 32, s, "tint") + A(f"M180 {y-14}V{y-2}")
    b += A("M180 224V240") + T(180, 258, "chọn 1 trong 5, bấm giờ trước và sau", "s")
    for i, s in enumerate(["Bubble", "Insertion", "Selection", "Quick", "Heap"]):
        b += B(8 + i * 69, 266, 68, 34, s, "ok")
    b += A("M180 302V320") + B(60, 322, 240, 32, "check_sorted: đúng chưa?", "tint")
    b += A("M180 356V370") + B(60, 372, 240, 32, "save_file → result.txt", "tint")
    b += A("M58 388H4V160H56")
    b += T(180, 426, "Xong thì quay lại menu. Chọn 6: mở file khác.", "s")
    return fig("Bản đồ chương trình bài 4", 436, b)


# ================= Bài 17 =================
@art
def grid_address():
    x0, y0, c = 40, 40, 4.75
    b = R(x0, y0, 64 * c, 32 * c, "off", 0)
    for i in range(0, 65, 8):
        b += f'<path d="M{x0+i*c} {y0}v{32*c}" class="thin"/>'
    for j in range(0, 33, 8):
        b += f'<path d="M{x0} {y0+j*c}h{64*c}" class="thin"/>'
    px, py = x0 + 62 * c, y0 + 26 * c
    b += f'<rect x="{px}" y="{py}" width="{c}" height="{c}" class="solid"/>'
    b += T(x0, 30, "(0,0)", "s m", "start") + T(x0 + 64 * c, 30, "x đến 63", "s", "end")
    b += T(32, y0 + 32 * c, "31", "s m", "end") + T(32, y0 + 14, "y", "s m", "end")
    b += T(180, 218, "ô đậm: x = 62, y = 26", "a") + A(f"M268 212L{px-1} {py+c+2}")
    b += T(180, 244, "số thứ tự ô = y × 64 + x = 1726")
    b += T(180, 266, "địa chỉ = 0x10010000 + 1726 × 4")
    b += T(180, 290, "= 0x10011AF8", "big m")
    return fig("Màn hình 64 x 32 ô và công thức địa chỉ", 300, b, "Mỗi ô là 1 word (4 byte) chứa màu 0x00RRGGBB.")


@art
def game_loop():
    b = B(110, 8, 140, 40, "1. đọc phím", "tint") + B(220, 90, 134, 40, "2. tính chỗ mới", "tint") + \
        B(110, 172, 140, 40, "3. xóa, vẽ lại", "tint") + B(6, 90, 134, 40, "4. ngủ một tí", "tint")
    b += A("M252 30Q300 40 292 86") + A("M292 134Q298 190 254 192") + A("M106 192Q62 188 68 134") + A("M68 86Q60 30 106 28")
    b += T(180, 106, "game loop", "a") + T(180, 126, "lặp mãi", "s")
    b += T(180, 236, "Mỗi vòng = 1 khung hình, giống lật một trang truyện tranh.", "s")
    return fig("Vòng lặp của game", 246, b)


@art
def kbd_ready():
    b = B(8, 40, 100, 60, "", "tint") + T(58, 66, "Bàn phím", "b") + T(58, 88, "bấm 'w'")
    b += A("M112 70H136")
    b += '<circle cx="164" cy="70" r="18" class="box ok"/>' + T(164, 75, "1", "b")
    b += T(164, 26, "đèn ready", "a") + T(164, 114, "0xFFFF0000", "s m")
    b += B(222, 50, 120, 40, "'w' = 119", "", "m") + T(282, 26, "phím (data)", "a") + T(282, 114, "0xFFFF0004", "s m")
    b += T(180, 148, "Đèn 1: có thư mới, đọc đi. Đọc xong đèn tự tắt.", "s")
    b += T(180, 170, "Đèn 0: không có gì, đi tiếp, không đứng chờ.", "s")
    return fig("Thanh ghi bàn phím có đèn báo ready", 180, b)


@art
def bounce():
    b = T(180, 18, "Nhìn trước một bước rồi mới đi", "a")
    b += R(20, 130, 320, 14, "off", 0) + T(180, 162, "tường dưới (dưới hàng y = 31)", "s")
    b += '<circle cx="150" cy="116" r="11" class="box hi"/>' + T(132, 108, "y = 31", "m", "end")
    b += '<path d="M160 122L186 138" class="ln2" stroke-dasharray="4 4"/>'
    b += '<circle cx="230" cy="68" r="11" class="box tint"/>' + A("M160 108L220 76") + T(248, 72, "y = 30", "m", "start")
    b += T(180, 188, "y + dy = 32 > 31: đổi dy = −1, đi lên y = 30", "b")
    return fig("Bóng sắp đụng tường thì đổi hướng", 198, b)


@art
def paddle_hit():
    b = T(180, 18, "t = y bóng sắp tới − y đầu vợt", "a")
    y = 34
    for i, t in enumerate(range(-1, 7)):
        hit = 0 <= t <= 5
        if hit:
            b += B(60, y + i * 24, 24, 24, "", "ok", rx=0)
        b += T(110, y + i * 24 + 17, f"t = {t}", "m", "start")
        b += T(180, y + i * 24 + 17, "trúng: bật lại" if hit else "trượt: mất điểm", "b" if hit else "s", "start")
    b += T(48, 126, "vợt", "s", "end")
    b += T(180, 248, "Vợt cao 6 ô: chỉ t từ 0 đến 5 là trúng.", "s")
    return fig("Vùng trúng của vợt là t từ 0 đến 5", 258, b)


@art
def corner_order():
    b = T(180, 18, "Ở góc sân, làm đúng thứ tự", "a")
    for i, s in enumerate(["1. sửa y (tường trên, dưới)", "2. tính x mới", "3. so với vợt (dùng y đã sửa)", "4. xóa bóng cũ, vẽ bóng mới"]):
        y = 34 + i * 54
        b += B(60, y, 240, 34, s, "hi" if i == 0 else "tint")
        if i < 3:
            b += A(f"M180 {y+36}V{y+50}")
    return fig("Thứ tự xử lý: tường trước, vợt sau", 240, b)


@art
def score_display():
    b = T(180, 18, "Ghi từng chữ cái ra cửa sổ Display", "a")
    b += B(40, 30, 280, 46, "LEFT 2 - 3 RIGHT", "tint", "big m")
    b += B(20, 110, 130, 36, "điểm: 2") + A("M154 128H200") + B(204, 110, 136, 36, "'0' + 2 = '2'", "ok", "m")
    b += T(180, 174, "Đợi đèn Display sẵn sàng (0xFFFF0008),", "s")
    b += T(180, 194, "rồi mới ghi chữ vào 0xFFFF000C.", "s")
    return fig("Hiện tỉ số lên Display", 204, b)


@art
def pingpong_map():
    b = B(100, 4, 160, 30, "main", "hi", "b") + T(92, 18, "đầu tiên:", "s", "end") + T(92, 34, "init_game", "s", "end")
    b += A("M180 36V48") + B(100, 50, 160, 30, "game_loop", "hi", "m")
    for x, s in [(8, "read_key"), (126, "move_paddle"), (244, "move_ball")]:
        b += B(x, 112, 108, 34, s, "tint", "m")
    b += A("M140 82L64 110") + A("M180 82V110") + A("M220 82L296 110")
    b += T(290, 174, "khi có điểm", "s", "end") + A("M298 148V196")
    b += B(244, 198, 108, 34, "show_score", "tint", "m") + A("M298 234V252")
    b += B(244, 254, 108, 34, "put_string", "tint", "m") + A("M298 290V308")
    b += B(244, 310, 108, 34, "put_char", "tint", "m")
    b += B(8, 198, 130, 34, "game_over", "ok", "m") + T(12, 184, "khi đủ 5 điểm", "s", "start")
    b += A("M73 234V252") + B(8, 254, 130, 34, "init_game", "ok", "m")
    b += A("M140 215H190V271H242")
    b += T(116, 366, "Các hàm vẽ đều dùng draw_rect.", "s")
    return fig("Bản đồ chương trình Ping-Pong", 376, b)


def png(name):
    data = (Path(__file__).resolve().parent.parent / "hinh" / name).read_bytes()
    return "data:image/png;base64," + base64.b64encode(data).decode()


@art
def shot_bitmap():
    b = f'<image href="{png("s17_bitmap.png")}" x="20" y="50" width="320" height="160"/>'
    b += T(232, 20, "bóng (đỏ)", "a") + A("M262 26L288 68")
    b += T(70, 240, "vợt trái, cột 1", "a") + A("M40 224L29 149")
    b += T(286, 240, "vợt phải, cột 62", "a") + A("M320 224L332 149")
    return fig("Ảnh thật màn hình Bitmap Display", 250, b, "Ảnh thật chụp từ chương trình: Bitmap Display.")


def shot(name, w, h, alt, caption):
    return (f'<figure><img src="{png(name)}" width="{w}" height="{h}" alt="{alt}">'
            f'<figcaption>{caption}</figcaption></figure>')


@art
def shot_score():
    return shot("s17_score.png", 380, 72, "Display hiện các dòng tỉ số, dòng cuối là LEFT 1 - 2 RIGHT", "Ảnh thật: mỗi tỉ số một dòng, dòng dưới cùng là mới nhất.")


@art
def shot_win():
    return shot("s17_win.png", 380, 104, "Display hiện các dòng tỉ số, cuối cùng là LEFT 4 - 5 RIGHT, RIGHT WINS, R: play again, Q: quit",
                "Ảnh thật: khi có người thắng.")


# ================= Tương tác =================
@art
def sim_bubble():
    b = "".join(f'<rect x="{40+i*56}" y="6" width="56" height="44" class="cell box"/>'
                f'<text x="{68+i*56}" y="35" class="val big" text-anchor="middle"></text>' for i in range(5))
    return ('<figure class="sim sim-bubble"><figcaption><b>Thử tay: Bubble sort từng bước</b></figcaption>'
            f'<svg viewBox="0 0 {W} 56" style="max-width:460px" role="img"><title>Mảng 5 số đang được sắp xếp</title>{b}</svg>'
            '<output aria-live="polite"></output><div class="btns"><button type="button" class="next">Bước tiếp</button>'
            '<button type="button" class="reset">Làm lại</button></div></figure>')


@art
def sim_pixel():
    return ('<figure class="sim sim-pixel"><figcaption><b>Thử tay: tính địa chỉ một ô</b></figcaption>'
            '<label>x <input name="x" type="number" min="0" max="63" value="62"></label>'
            '<label>y <input name="y" type="number" min="0" max="31" value="26"></label>'
            '<output aria-live="polite"></output></figure>')
