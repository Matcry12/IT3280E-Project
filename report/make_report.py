"""Tạo báo cáo cuối kỳ: Project/report/g09.docx (đề tài 4 và 17).

    cd Project/report && ../../tools/.venv/bin/python make_report.py

CHÚ Ý: chạy lại script sẽ GHI ĐÈ mọi chỗ đã sửa tay trong file docx.
Vì vậy chỉ điền các phần [CẦN ĐIỀN] sau lần chạy cuối cùng.

Script tự đọc:
    Project/s04/g??_s04.asm, Project/s17/g??_s17.asm   -> mục "Mã nguồn"
    Project/report/shots/<tên>.png                     -> ảnh đề bài, ảnh chạy
"""
import glob, os, zipfile
from xml.sax.saxutils import escape
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
OUT = os.path.join(HERE, "g09.docx")
TODO = "[CẦN ĐIỀN]"
# A4, lề trái 3 cm, ba lề còn lại 2 cm (đơn vị twip)
PAGE_W, PAGE_H, LEFT, MARGIN = 11906, 16838, 1701, 1134
WIDTH = PAGE_W - LEFT - MARGIN
WIDTH_IN = WIDTH / 1440

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

X = []
IMAGES = []


# ------------------------------------------------------------ khối cơ bản
def run(t, b=False, i=False, size=None, color=None):
    pr = ("<w:b/><w:bCs/>" if b else "") + ("<w:i/>" if i else "")
    if color:
        pr += '<w:color w:val="%s"/>' % color
    if size:
        pr += '<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (size * 2, size * 2)
    return ('<w:r><w:rPr>%s</w:rPr><w:t xml:space="preserve">%s</w:t></w:r>'
            % (pr, escape(t)))


def rich(t, **kw):
    """Chữ nằm giữa hai dấu ** được in đậm."""
    return "".join(run(s, **dict(kw, b=kw.get("b", False) or n % 2 == 1))
                   for n, s in enumerate(t.split("**")) if s)


def para(runs, style=None, jc=None, keep=False, before=None, after=None,
         num=None, extra=""):
    pr = '<w:pStyle w:val="%s"/>' % style if style else ""
    if keep:
        pr += "<w:keepNext/>"
    pr += extra
    if num is not None:
        pr += '<w:numPr><w:ilvl w:val="%d"/><w:numId w:val="1"/></w:numPr>' % num
    if before is not None or after is not None:
        pr += '<w:spacing%s%s/>' % (
            ' w:before="%d"' % before if before is not None else "",
            ' w:after="%d"' % after if after is not None else "")
    if jc:
        pr += '<w:jc w:val="%s"/>' % jc
    return "<w:p><w:pPr>%s</w:pPr>%s</w:p>" % (pr, runs)


def A(x):
    X.append(x)


def title(t, newpage=True):
    A(para(run(t), "Heading1", extra="<w:pageBreakBefore/>" if newpage else ""))


def h2(t):
    A(para(run(t), "Heading2"))


def h3(t):
    A(para(run(t), "Heading3"))


def p(t, keep=False, b=False):
    A(para(rich(t, b=b), jc=None if b else "both", keep=keep))


def bl(items, keep_first=True):
    """Gạch đầu dòng. Phần tử là chuỗi, hoặc (chuỗi, [các ý con])."""
    for it in items:
        head, subs = it if isinstance(it, tuple) else (it, [])
        A(para(rich(head), num=0, keep=bool(subs)))
        for n, s in enumerate(subs):
            A(para(rich(s), num=1, keep=n == 0 and len(subs) > 1))


def picture(name, width_in=None, keep=False):
    path = os.path.join(HERE, "shots", name + ".png")
    w, h = Image.open(path).size
    width_in = min(width_in or WIDTH_IN, WIDTH_IN)
    cx = int(width_in * 914400)
    cy = cx * h // w
    IMAGES.append(path)
    n = len(IMAGES)
    A(para(
        '<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
        '<wp:extent cx="%d" cy="%d"/><wp:docPr id="%d" name="Picture %d"/>'
        '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:nvPicPr><pic:cNvPr id="%d" name="Picture %d"/><pic:cNvPicPr/></pic:nvPicPr>'
        '<pic:blipFill><a:blip r:embed="rIdPic%d"/><a:stretch><a:fillRect/></a:stretch>'
        '</pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/>'
        '</a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
        '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r>'
        % (cx, cy, n, n, n, n, n, cx, cy), jc="center", keep=keep, after=160))


def shot(caption, name, width_in=None):
    A(para(run(caption), keep=True))
    picture(name, width_in)


def table(caption, headers, rows, widths):
    A(para(run(caption, b=True, size=11), jc="center", keep=True, before=120, after=60))
    widths = [w * WIDTH // sum(widths) for w in widths]
    border = "".join('<w:%s w:val="single" w:sz="4" w:color="000000"/>' % s
                     for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    x = ('<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:tblBorders>%s</w:tblBorders>'
         '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="80" w:type="dxa"/>'
         '<w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'
         % (sum(widths), border)
         + "".join('<w:gridCol w:w="%d"/>' % w for w in widths) + "</w:tblGrid>")
    for n, row in enumerate([headers] + rows):
        x += "<w:tr><w:trPr><w:cantSplit/>%s</w:trPr>" % ("<w:tblHeader/>" if n == 0 else "")
        for c, w in zip(row, widths):
            x += ('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/></w:tcPr>%s</w:tc>'
                  % (w, para(run(c, b=n == 0, size=10), "Cell",
                             keep=n < len(rows) and (len(rows) <= 9 or n < 2))))
        x += "</w:tr>"
    A(x + "</w:tbl>" + para("", "Cell", after=60))


def source(topic):
    """Chèn nguyên mã nguồn (giữ chú thích) dạng chữ, chọn và copy được."""
    A(para(run("Mã nguồn (Code):", b=True), keep=True, before=120))
    found = sorted(glob.glob(os.path.join(PROJ, "s%s" % topic, "g??_s%s.asm" % topic)))
    if not found:
        A(para(run("%s Lưu mã vào Project/s%s/g09_s%s.asm rồi chạy lại script."
                   % (TODO, topic, topic), b=True, color="C00000")))
        return
    for path in found:
        with open(path, encoding="utf-8") as f:
            lines = f.read().expandtabs(4).rstrip("\n").split("\n")
        for n, line in enumerate(lines):
            # không để dòng tiêu đề "# ===" của một khối nằm lẻ ở cuối trang
            head = line.startswith("#") or (n > 0 and lines[n - 1].startswith("# ==="))
            A(para(run(line), "Code", keep=head))


# ======================================================================= BÌA
def center(t, size=13, b=False, before=0, after=120, i=False, color=None):
    A(para(run(t, b=b, i=i, size=size, color=color), jc="center",
           before=before, after=after))


center("ĐẠI HỌC BÁCH KHOA HÀ NỘI", 16, True)
center("TRƯỜNG CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG", 14, True)
center("BÁO CÁO PROJECT CUỐI KỲ", 22, True, before=2400, after=240)
center("Môn học: Thực hành Kiến trúc máy tính (IT3280E)", 14, after=500)
center("Đề tài 4: Kiểm thử các thuật toán sắp xếp", 14, True)
center("Đề tài 17: Game Ping-Pong", 14, True)
center("Sinh viên thực hiện: Nguyễn Anh Triết", 14, before=2000)
center("MSSV: 202517064", 14)
center("Nhóm: 09", 14)
center("Giảng viên hướng dẫn: Nguyễn Đình Thuận", 14)
center("Hà Nội, tháng 12 năm 2026", 13, i=True, before=2600)

# ================================================================= ĐỀ TÀI 4
title("Đề tài 4: Kiểm thử các thuật toán sắp xếp")
picture("de04")
source("04")

h2("1. Phân tích cách làm")
h3("1.1. Mục tiêu và yêu cầu bài toán")
bl([
    "Đọc file văn bản chứa các số nguyên (tối đa 10000 số) do người dùng nhập tên.",
    "Cho chọn một trong 5 thuật toán: Bubble, Insertion, Selection, Quick, Heap.",
    "In thời gian sắp xếp và ghi mảng đã sắp xếp ra file result.txt.",
    "Có menu chạy lặp lại, mở được file khác, báo lỗi khi nhập sai.",
])
h3("1.2. Cấu hình môi trường và ánh xạ bộ nhớ")
p("Chương trình chạy trên RARS 1.6 (RV32), nhập và xuất ở ô Run I/O. Các vùng nhớ được "
  "khai báo trong đoạn .data:", keep=True)
bl([
    ("**Mảng số**", [
        "original (40000 byte): mảng gốc đọc từ file, không bị sửa.",
        "work (40000 byte): bản sao dùng để sắp xếp.",
        "Phần tử a[i] ở địa chỉ base + i × 4 (tính bằng slli 2 bit rồi add).",
    ]),
    ("**Bộ đệm**", [
        "read_buf, write_buf (4096 byte): đọc file theo khối, gom ký tự trước khi ghi.",
        "num_buf (16 byte): chỗ đổi một số thành chuỗi.",
        "file_name (256 byte), choice (16 byte): tên file và lựa chọn menu.",
    ]),
    "Hai mảng khai báo đầu .data nên đúng địa chỉ word. Cả đoạn .data khoảng 90 KB, "
    "nhỏ hơn 192 KB là khoảng từ đầu .data đến heap (0x10040000).",
])
p("Lời gọi hệ thống (số hiệu đặt trong a7, rồi gọi ecall):", keep=True)
bl([
    ("**Nhập, xuất, thời gian**", [
        "4: in chuỗi; 1: in số nguyên; 8: đọc chuỗi (a0 = vùng nhớ, a1 = độ dài tối đa).",
        "30: lấy giờ hệ thống, a0 là 32 bit thấp, đơn vị ms. 10: kết thúc.",
    ]),
    ("**File**", [
        "1024: mở file (a0 = tên, a1 = 0 đọc, 1 ghi), trả về fd, hoặc -1 nếu lỗi.",
        "63: đọc (a0 = fd, a1 = vùng nhớ, a2 = số byte tối đa), trả về số byte, 0 là hết file.",
        "64: ghi (a0 = fd, a1 = vùng nhớ, a2 = số byte). 57: đóng file.",
    ]),
])
p("RARS tìm file trong thư mục nơi RARS được khởi động. Nên mở RARS từ thư mục chứa file số "
  "(Project/s04), hoặc nhập đường dẫn đầy đủ.")
h3("1.3. Giải pháp kỹ thuật và tổ chức dữ liệu")
bl([
    ("**Hai mảng**", [
        "Trước mỗi lần sắp xếp, chép original sang work. Nhờ đó thuật toán nào cũng nhận "
        "cùng một dữ liệu chưa sắp xếp.",
    ]),
    ("**Thanh ghi**", [
        "main: s1 = số phần tử, s7 = lựa chọn menu, s8 = thời gian.",
        "Giá trị cần giữ qua lời gọi hàm hoặc ecall đặt trong thanh ghi s. Thủ tục cần "
        "giữ lại ra và các thanh ghi s thì cất vào stack rồi lấy lại.",
    ]),
    ("**Chương trình con**", [
        "read_name, load_file, copy_array: nhập tên, đọc file, chép mảng.",
        "bubble_sort, insertion_sort, selection_sort, quick_sort, heap_sort: cùng nhận "
        "a0 = địa chỉ mảng, a1 = số phần tử.",
        "quick, partition, sift_down: thủ tục phụ của Quick sort và Heap sort.",
        "check_sorted, int_to_text, save_file: kiểm tra thứ tự, đổi số ra chữ, ghi file.",
    ]),
    ("**Kiểm tra dữ liệu**", [
        "Không mở được file, file không có số, ký tự lạ, dấu '-' sai chỗ: báo lỗi và hỏi "
        "lại tên file.",
        "Hơn 10000 số: lấy 10000 số đầu và in cảnh báo.",
        "Chọn menu sai: báo lỗi, hiện lại menu.",
        "Chương trình không kiểm tra số vượt quá phạm vi 32 bit có dấu.",
    ]),
])

h2("2. Thuật toán của chương trình")
bl([
    ("**Bước 1 (Nhập file):**", [
        "read_name hỏi tên file và thay ký tự xuống dòng bằng 0.",
        "load_file đọc và tách số vào original. Nếu trả về -1 thì hỏi lại.",
        "In số phần tử đã đọc.",
    ]),
    ("**Bước 2 (Menu):**", [
        "Đọc lựa chọn bằng syscall 8, chỉ nhận đúng một ký tự từ '0' đến '6' rồi Enter.",
        "'0' thoát, '6' quay lại Bước 1.",
    ]),
    ("**Bước 3 (Chuẩn bị):**", [
        "copy_array chép original sang work.",
        "Gọi syscall 30, cất giờ bắt đầu vào s8.",
    ]),
    ("**Bước 4 (Sắp xếp):**", ["Gọi thủ tục sắp xếp đã chọn trên mảng work."]),
    ("**Bước 5 (Kết quả):**", [
        "Gọi syscall 30 lần nữa; thời gian = giờ sau - giờ trước.",
        "check_sorted kiểm tra mảng đã tăng dần, rồi in thời gian và save_file ghi "
        "result.txt.",
        "Quay lại menu.",
    ]),
])
p("**Đọc file và đổi chuỗi thành số:**", keep=True)
bl([
    ("**Đọc theo khối:**", [
        "Mỗi lần đọc tối đa 4096 byte vào read_buf, lặp đến khi syscall 63 trả về 0.",
    ]),
    ("**Đổi ký tự thành số:**", [
        "Gặp chữ số: value = value × 10 + (ký tự - '0').",
        "Dấu '-' đứng trước chữ số thì bật cờ số âm.",
        "Dấu cách, xuống dòng, CR (mã 13), tab (mã 9) là dấu phân cách: đổi dấu nếu là số "
        "âm, rồi lưu số vào original.",
    ]),
    ("**Trường hợp đặc biệt:**", [
        "Số bị cắt giữa hai khối vẫn đúng vì value và các cờ không bị đặt lại khi đọc "
        "khối mới.",
        "Hết file mà còn số chưa lưu (cuối file không có dấu cách) thì lưu nốt.",
        "Đã mở được file thì luôn đóng lại, kể cả khi báo lỗi.",
    ]),
])
p("**Năm thuật toán sắp xếp:**", keep=True)
bl([
    ("**Bubble sort:**", [
        "Ý tưởng: so sánh hai phần tử kề nhau, đổi chỗ nếu sai thứ tự; số lớn dồn về cuối.",
        "Vòng lặp: end giảm từ n-1; j chạy từ 0 đến end-1. Lượt nào không đổi chỗ thì dừng.",
        "Độ phức tạp: trung bình và xấu nhất O(n²); mảng đã xếp sẵn O(n).",
    ]),
    ("**Insertion sort:**", [
        "Ý tưởng: phần bên trái luôn có thứ tự, chèn phần tử tiếp theo (key) vào đúng chỗ.",
        "Vòng lặp: i từ 1 đến n-1; khi j ≥ 0 và a[j] > key thì dời a[j] sang phải.",
        "Độ phức tạp: trung bình và xấu nhất O(n²); mảng đã xếp sẵn O(n).",
    ]),
    ("**Selection sort:**", [
        "Ý tưởng: tìm số nhỏ nhất trong đoạn còn lại, đổi về đầu đoạn.",
        "Vòng lặp: i từ 0 đến n-2; j từ i+1 đến n-1 để tìm min.",
        "Độ phức tạp: luôn O(n²) phép so sánh, chỉ n-1 lần đổi chỗ.",
    ]),
    ("**Quick sort (pivot ở giữa):**", [
        "partition đổi phần tử giữa ra cuối làm pivot, dồn các số nhỏ hơn pivot sang trái, "
        "rồi đặt pivot vào đúng chỗ.",
        "quick gọi đệ quy cho hai đoạn hai bên pivot; đoạn có 0 hoặc 1 phần tử thì dừng. "
        "Mỗi tầng cất ra, lo, hi, p vào stack (16 byte).",
        "Độ phức tạp: trung bình O(n log n); xấu nhất O(n²), ví dụ khi mọi số bằng nhau.",
    ]),
    ("**Heap sort:**", [
        "Coi mảng là cây nhị phân, con của phần tử i là 2i+1 và 2i+2.",
        "Dựng max-heap bằng sift_down từ i = n/2 - 1 về 0. Sau đó đổi a[0] (lớn nhất) với "
        "a[end] và sift_down lại trên heap còn end phần tử.",
        "Độ phức tạp: O(n log n) trong mọi trường hợp.",
    ]),
])
p("**Đổi số thành chuỗi và ghi file:**", keep=True)
bl([
    "int_to_text chia liên tiếp cho 10, ghi chữ số từ cuối num_buf về đầu; số 0 vẫn ra \"0\".",
    "Với số âm, mỗi số dư âm được đổi dấu bằng neg, rồi thêm '-' ở đầu. Cách này đúng cả "
    "với -2147483648.",
    "save_file gom các số (mỗi số kèm một dấu cách) vào write_buf, gần đầy (từ 4080 byte) "
    "thì ghi ra file, cuối cùng ghi phần còn lại và đóng file.",
])

h2("3. Chạy chương trình")
shot("Khi nhập tên file:", "s04_menu", 4.0)
shot("Chọn 4 (Quick sort) cho in20.txt:", "s04_in20", 4.0)
shot("Nội dung file result.txt sau khi sắp xếp:", "s04_result")
shot("Với in1000.txt, chạy Bubble sort rồi Quick sort:", "s04_large", 4.0)
shot("Khi nhập sai tên file:", "s04_errors", 4.0)
shot("Khi chọn sai menu:", "s04_errors2", 4.0)
table("Bảng 1.1. Thời gian sắp xếp đo được (ms)",
      ["Thuật toán", "n = 20", "n = 1000", "n = 10000", "10000 / 1000"],
      [["Bubble", "2", "2086", "210065", "101 lần"],
       ["Insertion", "1", "968", "98936", "102 lần"],
       ["Selection", "2", "1820", "174337", "96 lần"],
       ["Quick", "2", "78", "895", "11,5 lần"],
       ["Heap", "2", "99", "1262", "12,7 lần"]],
      [24, 14, 18, 22, 22])
p("Điều kiện đo: CPU Intel Core i7-10700, RARS 1.6 chạy ở chế độ dòng lệnh, trung vị của 3 "
  "lần chạy; riêng Bubble, Insertion, Selection với n = 10000 đo 1 lần, ba phép đo chạy đồng "
  "thời. Chạy trong cửa sổ RARS thì chậm hơn (các ảnh trên).")
p("Nhận xét: khi n tăng 10 lần, ba thuật toán O(n²) chậm đi khoảng 100 lần, Quick và Heap "
  "chỉ khoảng 11 đến 13 lần, đúng với độ phức tạp lý thuyết. Với n = 20 thời gian quá nhỏ "
  "nên không so sánh được.")
table("Bảng 1.2. Các trường hợp đã chạy thử (đề tài 4)",
      ["Đầu vào / thao tác", "Kết quả mong đợi", "Kết quả chạy"],
      [["in20.txt", "Đọc 20 số, xếp tăng dần", "Đạt"],
       ["in1000.txt, in10000.txt", "Đọc đủ số, đúng thứ tự", "Đạt với cả 5 thuật toán"],
       ["Cùng một file, chạy 5 thuật toán", "result.txt giống nhau", "Đạt"],
       ["Tên file không tồn tại", "Báo lỗi, hỏi lại", "Đạt: \"Loi: khong mo duoc file.\""],
       ["File rỗng", "Báo không có số", "Đạt: \"Loi: file khong co so nao.\""],
       ["5 a3 7; ký tự é", "Báo sai định dạng", "Đạt: \"Loi: file sai dinh dang.\""],
       ["-2147483648, 2147483647, -1, 0, 10, -10", "Đọc, ghi đúng", "Đạt với cả 5 thuật toán"],
       ["Xuống dòng CR LF, có tab", "Coi là dấu phân cách", "Đạt: đủ 5 số"],
       ["Số bị cắt ở byte 4096", "Ghép đúng số", "Đạt với cả 5 thuật toán"],
       ["Nhiều dấu cách, cuối file không xuống dòng", "Đọc đủ số", "Đạt: đủ 4 số"],
       ["10005 số", "Cảnh báo, lấy 10000 số đầu", "Đạt"],
       ["1 số", "Ra chính số đó", "Đạt"],
       ["200 số tăng dần; giảm dần; bằng nhau", "Kết quả tăng dần", "Đạt với cả 5 thuật toán"],
       ["0 -5 3 0 -1", "Ghi đúng số 0 và số âm", "Đạt: -5 -1 0 0 3"],
       ["Menu: 9, a, 12, chỉ bấm Enter", "Báo lỗi, hiện lại menu",
        "Đạt: \"Loi: lua chon khong hop le.\""]],
      [39, 27, 34])

# ================================================================ ĐỀ TÀI 17
title("Đề tài 17: Game Ping-Pong")
picture("de17")
source("17")

h2("1. Phân tích cách làm")
h3("1.1. Mục tiêu và yêu cầu bài toán")
bl([
    "Vẽ hai vợt ở hai bên và một bóng vuông di chuyển trên Bitmap Display.",
    "Bắt phím bằng Keyboard MMIO: W, S cho vợt trái; I, K cho vợt phải (cả chữ hoa).",
    "Bóng chạm vợt thì bật lại; tỉ số hiện trên Display MMIO.",
    "Quy tắc thêm: ai được 5 điểm trước thì thắng; bấm R chơi lại, Q thoát.",
])
h3("1.2. Cấu hình môi trường và ánh xạ bộ nhớ")
bl([
    ("**Bitmap Display**", [
        "Unit 8 × 8, display 512 × 256, base address 0x10010000 (static data).",
        "Màn hình là lưới 64 cột × 32 hàng, mỗi ô một word màu 0x00RRGGBB (2048 word).",
        "Địa chỉ ô (x, y) = base + (y × 64 + x) × 4. Nhân 64 và 4 bằng slli 6 và slli 2.",
        "Vùng screen (.space 8192) phải khai báo đầu tiên trong .data để trùng địa chỉ cơ sở.",
    ]),
    ("**Keyboard and Display MMIO Simulator**", [
        "0xFFFF0000: bit 0 = 1 là có phím mới.",
        "0xFFFF0004: mã ASCII của phím; đọc xong thì bit 0 ở trên tự về 0.",
        "0xFFFF0008: bit 0 = 1 là Display sẵn sàng.",
        "0xFFFF000C: ghi ký tự cần hiện vào đây.",
    ]),
    ("**Thứ tự chạy**", [
        "Assemble (F3).",
        "Mở Bitmap Display, cấu hình như trên, bấm Connect to Program.",
        "Mở Keyboard and Display MMIO Simulator, bấm Connect to Program, rồi Reset.",
        "Bấm Run, nhấp chuột vào ô KEYBOARD rồi mới gõ phím.",
    ]),
])
h3("1.3. Giải pháp kỹ thuật và tổ chức dữ liệu")
bl([
    ("**Trạng thái game (thanh ghi s)**", [
        "s0, s1: x, y của bóng (ban đầu 32, 16). s2, s3: hướng dx, dy (+1 hoặc -1).",
        "s4, s5: ô trên cùng của vợt trái, phải (ban đầu 13, trong khoảng 0..26).",
        "s6, s7: điểm bên trái, bên phải (0..5).",
        "Các thanh ghi này dùng như biến chung: init_game, move_paddle, move_ball được "
        "phép thay đổi chúng.",
    ]),
    ("**Hằng số**", [
        "Màu, cột vợt (1 và 62), chiều cao vợt (6), bước đi (2), điểm thắng (5), thời gian "
        "nghỉ (50 ms) đặt tên bằng .eqv.",
    ]),
    ("**Chương trình con**", [
        "init_game: đặt lại trạng thái, xóa màn hình, vẽ, in tỉ số.",
        "draw_rect: tô hình chữ nhật (a0 = x, a1 = y, a2 = rộng, a3 = cao, a4 = màu).",
        "read_key, move_paddle, move_ball: đọc phím, di chuyển vợt, di chuyển bóng.",
        "put_char, put_string, show_score: ghi ra Display.",
        "game_over: báo người thắng, chờ R hoặc Q.",
    ]),
    ("**Kỹ thuật**", [
        "Polling: mỗi khung hình kiểm tra phím một lần, không có phím thì chạy tiếp, nên "
        "bóng không bị dừng.",
        "Chỉ vẽ lại ô thay đổi: vẽ màu đen chỗ cũ, vẽ màu mới ở chỗ mới.",
        "Tốc độ: syscall 32 cho chương trình nghỉ 50 ms mỗi khung hình.",
    ]),
])

h2("2. Thuật toán của chương trình")
bl([
    ("**Bước 1 (Khởi tạo):**", [
        "init_game đặt bóng ở giữa, đi xuống phải, hai vợt ở giữa, điểm 0 - 0.",
        "Tô đen cả màn hình, vẽ hai vợt, bóng, in tỉ số.",
    ]),
    ("**Bước 2 (Đọc phím):**", [
        "read_key xem bit 0 tại 0xFFFF0000. Bằng 0 thì trả về 0, ngược lại trả về mã phím.",
        "Thanh ghi data chỉ giữ phím mới nhất, nên bấm quá nhanh có thể mất phím.",
    ]),
    ("**Bước 3 (Di chuyển vợt):**", [
        "Mỗi lần bấm, vợt đi 2 ô; giá trị mới được giữ trong khoảng 0..26.",
        "Nếu vị trí đổi: vẽ đen vợt cũ, vẽ xanh vợt mới.",
    ]),
    ("**Bước 4 (Di chuyển bóng):**", [
        "Tính y sắp tới; nếu nhỏ hơn 0 hoặc lớn hơn 31 thì đổi dấu dy.",
        "Tính x sắp tới; nếu là cột vợt (1 hoặc 62) thì xét y có nằm trong 6 ô của vợt "
        "(từ y vợt đến y vợt + 5).",
        "Trúng vợt: đổi dấu dx. Trượt: đối phương được 1 điểm, bóng về (32, 16), đi về "
        "phía người vừa thua, in tỉ số mới.",
        "Xóa bóng cũ, vẽ bóng ở vị trí mới. Vì xét trước khi đi nên bóng không đè lên vợt.",
    ]),
    ("**Bước 5 (Kiểm tra thắng):**", [
        "Nếu s6 hoặc s7 bằng 5, game_over in \"LEFT WINS\" hoặc \"RIGHT WINS\" và chờ phím.",
        "R: gọi init_game để chơi lại. Q: kết thúc bằng syscall 10.",
    ]),
    ("**Bước 6 (Chờ và lặp lại):**", ["Nghỉ 50 ms rồi nhảy về Bước 2."]),
])
p("**Ghi tỉ số ra Display:** put_char chờ đến khi bit 0 tại 0xFFFF0008 bằng 1 rồi mới ghi "
  "ký tự. put_string gọi put_char cho từng ký tự. Điểm chỉ có một chữ số nên đổi bằng cách "
  "cộng '0'. Mỗi lần ghi điểm, tỉ số được in trên một dòng mới.")

h2("3. Chạy chương trình")
shot("Cài đặt hai công cụ trước khi chạy:", "s17_setup")
shot("Khi vừa bấm chạy chương trình:", "s17_start")
shot("Khi bấm w, w, k (vợt trái lên 4 ô, vợt phải xuống 2 ô):", "s17_playing")
shot("Khi vừa có người ghi điểm:", "s17_score")
shot("Khi một bên đạt 5 điểm:", "s17_win")
table("Bảng 2.1. Các trường hợp đã chạy thử (đề tài 17)",
      ["Thao tác / tình huống", "Kết quả mong đợi", "Kết quả chạy"],
      [["Chạy chương trình", "Hai vợt, bóng từ giữa sân, tỉ số 0 - 0", "Đạt"],
       ["Không bấm phím", "Bóng vẫn chạy, không để lại vết", "Đạt"],
       ["Bấm w, s, i, k (cả chữ hoa)", "Đúng vợt, đúng hướng", "Đạt: mỗi lần đi 2 ô"],
       ["Giữ vợt đi hết cỡ", "Dừng ở mép trên, mép dưới", "Đạt: y dừng ở 0 và 26"],
       ["Bóng chạm tường trên, dưới", "Bóng bật lại", "Đạt"],
       ["Bóng trúng đầu trên, giữa, đầu dưới vợt", "Bật lại, vợt không bị thủng", "Đạt"],
       ["Bóng lệch vợt một ô", "Đối phương được 1 điểm", "Đạt"],
       ["Bóng đến góc sân đúng chỗ có vợt", "Bật chéo ra", "Đạt"],
       ["Một bên đạt 5 điểm", "Báo người thắng, game dừng", "Đạt"],
       ["Bấm R", "Chơi lại từ 0 - 0", "Đạt: vợt về giữa"],
       ["Bấm Q", "Chương trình kết thúc", "Đạt"]],
      [40, 36, 24])

# ================================================================= KẾT LUẬN
A(para(run("Kết luận"), "Heading1", before=360))
p("Đề tài 4 đọc số từ file, sắp xếp bằng 5 thuật toán, đo thời gian và ghi kết quả ra file. "
  "Số đo cho thấy Quick sort và Heap sort nhanh hơn nhiều khi dữ liệu lớn. Đề tài 17 là game "
  "Ping-Pong hai người dùng Bitmap Display và Keyboard and Display MMIO, chơi đến 5 điểm. "
  "Hạn chế: đề tài 4 không kiểm tra tràn số 32 bit, đề tài 17 có thể mất phím khi bấm quá "
  "nhanh.")


# =================================================================== GHI FILE
def style(sid, name, ppr="", rpr="", based="Normal"):
    return ('<w:style w:type="paragraph" w:styleId="%s"><w:name w:val="%s"/>'
            '<w:basedOn w:val="%s"/><w:next w:val="Normal"/><w:qFormat/>'
            '<w:pPr>%s</w:pPr><w:rPr>%s</w:rPr></w:style>' % (sid, name, based, ppr, rpr))


def font(f):
    return '<w:rFonts w:ascii="%s" w:hAnsi="%s" w:cs="%s" w:eastAsia="%s"/>' % (f, f, f, f)


def size(n):
    return '<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (n * 2, n * 2)


def heading(sid, name, level, pt, before, after, jc=""):
    return style(sid, name, '<w:keepNext/><w:keepLines/><w:spacing w:before="%d" '
                 'w:after="%d"/>%s<w:outlineLvl w:val="%d"/>' % (before, after, jc, level),
                 "<w:b/><w:bCs/>" + size(pt))


def write():
    styles = (
        '<w:styles xmlns:w="%s"><w:docDefaults><w:rPrDefault><w:rPr>%s%s'
        '<w:lang w:val="vi-VN"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr>'
        '<w:spacing w:after="80" w:line="264" w:lineRule="auto"/></w:pPr></w:pPrDefault>'
        '</w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
        '<w:name w:val="Normal"/><w:qFormat/></w:style>'
        % (W_NS, font("Times New Roman"), size(12))
        + heading("Heading1", "heading 1", 0, 14, 0, 160)
        + heading("Heading2", "heading 2", 1, 13, 240, 120)
        + heading("Heading3", "heading 3", 2, 12, 120, 80)
        + style("Code", "Code", '<w:spacing w:after="0" w:line="240" w:lineRule="auto"/>',
                font("Courier New") + size(8))
        + style("Cell", "Cell", '<w:spacing w:before="10" w:after="10" w:line="240" '
                'w:lineRule="auto"/>')
        + "</w:styles>")

    def level(n, char, f, left):
        return ('<w:lvl w:ilvl="%d"><w:start w:val="1"/><w:numFmt w:val="bullet"/>'
                '<w:lvlText w:val="%s"/><w:lvlJc w:val="left"/><w:pPr><w:spacing '
                'w:after="30"/><w:ind w:left="%d" w:hanging="360"/></w:pPr><w:rPr>%s</w:rPr>'
                '</w:lvl>' % (n, char, left, font(f)))

    numbering = ('<w:numbering xmlns:w="%s"><w:abstractNum w:abstractNumId="0">%s%s'
                 '</w:abstractNum><w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
                 '</w:numbering>' % (W_NS, level(0, "•", "Times New Roman", 714),
                                     level(1, "o", "Courier New", 1281)))
    footer = ('<w:ftr xmlns:w="%s"><w:p><w:pPr><w:jc w:val="right"/></w:pPr>'
              '<w:fldSimple w:instr=" PAGE "><w:r><w:t>1</w:t></w:r></w:fldSimple>'
              '</w:p></w:ftr>' % W_NS)
    sect = ('<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter"/>'
            '<w:pgSz w:w="%d" w:h="%d"/><w:pgMar w:top="%d" w:right="%d" w:bottom="%d" '
            'w:left="%d" w:header="567" w:footer="567" w:gutter="0"/><w:titlePg/>'
            '</w:sectPr>' % (PAGE_W, PAGE_H, MARGIN, MARGIN, MARGIN, LEFT))
    document = ('<w:document xmlns:w="%s" xmlns:r="%s" xmlns:wp="http://schemas.'
                'openxmlformats.org/drawingml/2006/wordprocessingDrawing"><w:body>%s%s'
                '</w:body></w:document>' % (W_NS, R_NS, "".join(X), sect))

    ct = "application/vnd.openxmlformats-officedocument.wordprocessingml."
    types = ('<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-'
             'package.relationships+xml"/><Default Extension="xml" '
             'ContentType="application/xml"/><Default Extension="png" '
             'ContentType="image/png"/>'
             + "".join('<Override PartName="/word/%s.xml" ContentType="%s%s+xml"/>'
                       % (n, ct, k) for n, k in (("document", "document.main"),
                                                 ("styles", "styles"),
                                                 ("numbering", "numbering"),
                                                 ("footer1", "footer")))
             + "</Types>")
    relns = "http://schemas.openxmlformats.org/package/2006/relationships"

    def rels(items):
        return '<Relationships xmlns="%s">%s</Relationships>' % (relns, "".join(
            '<Relationship Id="%s" Type="%s/%s" Target="%s"/>' % (i, R_NS, t, g)
            for i, t, g in items))

    parts = {
        "[Content_Types].xml": types,
        "_rels/.rels": rels([("rId1", "officeDocument", "word/document.xml")]),
        "word/document.xml": document,
        "word/styles.xml": styles,
        "word/numbering.xml": numbering,
        "word/footer1.xml": footer,
        "word/_rels/document.xml.rels": rels(
            [("rIdStyles", "styles", "styles.xml"),
             ("rIdNum", "numbering", "numbering.xml"),
             ("rIdFooter", "footer", "footer1.xml")]
            + [("rIdPic%d" % n, "image", "media/image%d.png" % n)
               for n in range(1, len(IMAGES) + 1)]),
    }
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in parts.items():
            z.writestr(name, '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + text)
        for n, path in enumerate(IMAGES, 1):
            z.write(path, "word/media/image%d.png" % n)
    print("wrote", OUT)


write()
