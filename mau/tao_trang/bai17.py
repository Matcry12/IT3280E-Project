# Chú thích cho ../bai17.asm (cùng định dạng với bai04.py)
ASM = "bai17.asm"
PREVIEW = []


def c(task, title, story, rows, art=None, example=None):
    return {"task": task, "title": title, "story": story, "rows": rows, "art": art, "example": example}


INTRO = ("**Cả câu chuyện:** đây là một sân bóng bàn tí hon rộng 64 ô, cao 32 ô. Hai cái vợt xanh đứng hai bên, "
         "một quả bóng đỏ chạy chéo. Cứ 50 ms chương trình làm một **khung hình**: hỏi xem có ai bấm phím không, "
         "dời vợt, cho bóng đi một bước (đụng tường hay vợt thì bật lại, trượt vợt thì đối phương được điểm và "
         "tỉ số được in lại), xem đã ai đủ 5 điểm chưa, rồi ngủ một chút và lặp lại. Có người thắng thì bấm R "
         "để chơi lại, Q để thoát.")
TOP_ART = ["pingpong_map", "shot_bitmap", "shot_score", "shot_win"]
RUN = "./run.sh 17"

_STATE = [("s0, s1", "x, y của bóng", "32, 16"), ("s2, s3", "hướng dx, dy (+1 hoặc -1)", "+1, +1"),
          ("s4, s5", "y ô trên cùng của vợt trái, vợt phải", "13, 13"), ("s6, s7", "điểm trái, phải", "0, 0")]

TOP_EXTRA = (
    '<h4>Bảng trạng thái (s0..s7)</h4><div class="scroll" tabindex="0"><table><thead><tr><th>Thanh ghi</th><th>Ý nghĩa</th><th>Ban đầu</th></tr></thead><tbody>'
    + "".join(f'<tr><th scope="row"><code>{r}</code></th><td>{m}</td><td>{v}</td></tr>' for r, m, v in _STATE)
    + '</tbody></table></div>'
    '<div class="example"><b>Nói thật cho rõ (thầy cô có thể hỏi)</b>'
    '<p><code>s0..s7</code> ở đây là <b>biến chung</b> của cả game. <code>init_game</code>, <code>move_paddle</code>, '
    '<code>move_ball</code> <b>cố ý</b> thay đổi chúng. Cách này khác luật thường lệ (callee-saved: thủ tục dùng '
    'thanh ghi <code>s</code> thì phải trả lại như cũ).</p>'
    '<p>Bàn phím chỉ giữ <b>phím mới nhất</b>: hai người bấm cùng lúc thì một phím có thể bị mất.</p>'
    '<p>Không có hàm vẽ riêng một ô: phép tính địa chỉ nằm ngay trong <code>draw_rect</code>.</p>'
    '<p>Trượt bóng có hai nhãn riêng: <code>left_miss</code> và <code>right_miss</code>.</p>'
    '<p>Nếu không ai bấm gì, game tự kết thúc sau khoảng một phút.</p></div>'
    '<h4>Chuẩn bị công cụ, đúng thứ tự</h4><ol>'
    '<li><b>Assemble</b> (F3).</li>'
    '<li>Tools → <b>Bitmap Display</b>: unit 8 × 8, display 512 × 256, base <code>0x10010000</code>. Bấm <b>Connect</b>.</li>'
    '<li>Tools → <b>Keyboard and Display MMIO Simulator</b>. Bấm <b>Connect</b>, rồi bấm <b>Reset</b>.</li>'
    '<li><b>Run</b> (F5).</li>'
    '<li>Nhấp chuột vào ô <b>KEYBOARD</b> rồi gõ.</li></ol>'
    '<p><b>Vì sao thứ tự này quan trọng:</b> công cụ bật đèn "ready" khi được nối (Connect / Reset). Assemble lại '
    'thì bộ nhớ được làm mới và đèn ready bị tắt. Nếu nối trước rồi mới Assemble, <code>put_char</code> đứng chờ '
    'đèn mãi mãi.</p>')

TASKS = {
    0: ("Chung", "Phần chung: hằng số và dữ liệu"),
    1: ("1", "Nhiệm vụ 1. Vẽ một ô"),
    2: ("2", "Nhiệm vụ 2. Vẽ vợt và bóng"),
    3: ("3", "Nhiệm vụ 3. Bóng di chuyển"),
    4: ("4", "Nhiệm vụ 4. Điều khiển vợt"),
    5: ("5", "Nhiệm vụ 5. Va chạm vợt"),
    6: ("6", "Nhiệm vụ 6. Hiện tỉ số"),
    7: ("7", "Nhiệm vụ 7. Thắng, chơi lại, thoát"),
}

EXTRA_QA = [("`s0..s7` được thủ tục thay đổi, có sai quy ước không?",
             "Theo quy ước thường lệ, thủ tục phải giữ nguyên thanh ghi `s`. Ở game này ta cố ý dùng `s0..s7` làm "
             "biến trạng thái chung, nên `init_game`, `move_paddle`, `move_ball` được phép đổi chúng. Cần nói rõ "
             "đó là lựa chọn thiết kế; muốn đúng quy ước hoàn toàn thì cất trạng thái trong bộ nhớ (`.data`).")]

CARDS = [
    # ===== chung =====
    c(0, "Lời giới thiệu trong file",
      "Đầu file là tờ hướng dẫn cho người đọc. Máy bỏ qua mọi thứ sau dấu `#`.",
      [("1-4", "Tên đề tài, phím điều khiển, luật 5 điểm, và cài đặt Bitmap Display."),
       ("5-7", "Thứ tự chạy công cụ, và lời báo: trạng thái game nằm trong thanh ghi `s`."),
       ("8-10", "Bảng: thanh ghi nào giữ gì.")]),
    c(0, "Hằng số: đặt tên cho con số",
      "Thay vì nhớ \"62 là gì\", ta gọi nó là `RIGHT_X`. Muốn đổi luật chỉ sửa một chỗ.",
      [("12-15", "Cú pháp `.eqv TÊN giá_trị`: chỗ nào viết TÊN thì máy thay bằng giá trị. Màu viết dạng `0x00RRGGBB`: đen, xanh lá, đỏ."),
       ("17-20", "Cột của hai vợt, chiều cao vợt 6 ô, và 5 = chỉ số ô cuối của vợt."),
       ("21-24", "`26 = 32 - 6`: y lớn nhất của vợt. Vợt bắt đầu ở 13, mỗi lần đi 2 ô (đi lên là -2)."),
       ("26-27", "Bóng bắt đầu ở giữa sân: x = 32, y = 16."),
       ("29-30", "Đủ 5 điểm thì thắng. Mỗi khung hình nghỉ 50 ms."),
       ("32-34", "**MMIO**: thiết bị có địa chỉ giống bộ nhớ. `0xFFFF0000` là đèn báo bàn phím, `0xFFFF0008` là đèn báo Display. Chữ viết vào `0xFFFF000C` sẽ hiện trên Display.")]),
    c(0, "Dữ liệu và chỗ bắt đầu",
      "`screen` là 2048 ô màu (64 × 32). Ghi màu vào đây thì màn hình sáng lên.",
      [("36-37", "`.data`: phần dữ liệu. `screen: .space 8192`: chừa 8192 byte = 2048 word. Nó đứng đầu nên trùng địa chỉ `0x10010000` mà Bitmap Display đọc."),
       ("38-40", "Cú pháp `.asciz`: chuỗi kết thúc bằng byte 0. Ba mảnh của dòng tỉ số."),
       ("41-43", "Câu báo bên trái thắng, bên phải thắng, và hỏi chơi tiếp."),
       ("45", "`.text`: từ đây là lệnh. `main:` nằm ngay đầu nên máy chạy từ `main`.")]),

    # ===== main =====
    c(3, "main: chuẩn bị trận đấu",
      "Trước vòng lặp, dọn sân một lần.",
      [("47-49", "Chú thích về `main`."),
       ("50-51", "Cú pháp `jal nhãn` (jump and link): nhảy tới `init_game` và ghi đường về vào `ra`.")]),
    c(3, "Vòng lặp game",
      "Mỗi vòng là **một khung hình**, giống lật một trang truyện tranh.",
      [("53-54", "`game_loop:` nhãn đầu vòng. `jal read_key`: hỏi bàn phím, `a0` = mã phím hoặc 0. Nó **không chờ**."),
       ("55-56", "`beq a0, zero, ...`: nếu `a0` bằng 0 (không bấm) thì nhảy tới `no_key`, nếu không thì đi tiếp và `jal move_paddle` (mã phím vẫn ở `a0`)."),
       ("57-58", "Dù có bấm hay không, bóng vẫn đi 1 bước.")],
      art="game_loop"),
    c(7, "Đã ai thắng chưa?",
      "Sau mỗi bước bóng, đếm điểm hai bên.",
      [("60-61", "`t0 = 5`. Cú pháp `li rd, số`: bỏ số vào thanh ghi."),
       ("62", "Cú pháp `beq a, b, nhãn`: nếu `s6 == 5` thì nhảy tới `left_wins`, nếu không thì đi tiếp."),
       ("63", "Nếu `s7 == 5` thì nhảy tới `right_wins`, nếu không thì đi tiếp xuống `frame_sleep`.")]),
    c(3, "Nghỉ giữa hai khung hình",
      "Không nghỉ thì bóng bay nhanh đến mức không nhìn thấy.",
      [("65-68", "`ecall` 32 = ngủ, `a0` = số mili giây (50)."),
       ("69", "Cú pháp `j nhãn`: nhảy luôn về `game_loop`.")]),
    c(7, "Có người thắng",
      "Báo cho `game_over` biết ai thắng bằng một con số.",
      [("71-74", "`left_wins`: `a0 = 0`, gọi `game_over`. Nó chỉ trở về nếu bấm R, khi đó `j frame_sleep` chơi tiếp trận mới."),
       ("76-79", "`right_wins`: giống vậy với `a0 = 1`.")]),

    # ===== init_game =====
    c(7, "init_game: đặt lại mọi thứ",
      "Trận mới thì bóng về giữa, vợt về giữa, điểm về 0.",
      [("81-83", "Chú thích: thủ tục này đặt lại `s0..s7` (cố ý, vì đó là trạng thái chung)."),
       ("84-86", "`addi sp, sp, -16`: xin chỗ trên stack. Cú pháp `sw rs, offset(rd)`: cất `ra` vì bên trong còn `jal`, `ra` sẽ bị ghi đè."),
       ("88-90", "Bóng về (32, 16)."),
       ("91-92", "`dx = +1`, `dy = +1`: đi sang phải, đi xuống."),
       ("93-94", "Hai vợt ở y = 13."),
       ("95-96", "Tỉ số 0 - 0.")]),
    c(2, "init_game: xóa sân, vẽ vợt và bóng",
      "Mọi thứ đều là **hình chữ nhật**. Xóa = vẽ màu đen. `draw_rect(a0 = x, a1 = y, a2 = rộng, a3 = cao, a4 = màu)`.",
      [("98-101", "Hình chữ nhật to bằng cả sân: góc (0, 0), rộng 64."),
       ("102-104", "Cao 32, màu đen, gọi `draw_rect`: xóa cả màn hình."),
       ("106-108", "Vợt trái: x = 1, y = `s4`. Cú pháp `mv rd, rs`: chép thanh ghi."),
       ("109-112", "Rộng 1, cao 6, màu xanh, rồi vẽ."),
       ("114-116", "Vợt phải: x = 62, y = `s5`."),
       ("117-120", "Cùng kích thước 1 × 6, màu xanh."),
       ("122-124", "Bóng: vị trí (`s0`, `s1`)."),
       ("125-128", "Rộng 1, cao 1, màu đỏ."),
       ("129", "`jal show_score`: in 0 - 0 ra Display."),
       ("131-133", "Cú pháp `lw rd, offset(rs)`: lấy lại `ra`, trả 16 byte stack, `ret` quay về.")]),

    # ===== draw_rect =====
    c(1, "draw_rect: tìm địa chỉ ô góc",
      "Màn hình là một dãy ô dài. Muốn tới ô (x, y): bỏ qua `y` hàng (mỗi hàng 64 ô), rồi đi thêm `x` ô, mỗi ô 4 byte.",
      [("135-138", "Chú thích và nhãn `draw_rect`. Nó chỉ dùng thanh ghi `t`."),
       ("139-140", "Cú pháp `slli rd, rs, k` (dịch trái k bit = nhân 2ᵏ): `t0 = y × 64`."),
       ("141-142", "`add`: cộng `x` thành số thứ tự ô. `slli ..., 2`: nhân 4 thành số byte."),
       ("143-144", "Cú pháp `la rd, nhãn`: lấy địa chỉ `screen`, cộng vào. `t0` là địa chỉ ô góc trên trái.")],
      art=["grid_address", "sim_pixel"],
      example=["Ô (62, 26): 26 × 64 = 1664, cộng 62 = 1726, nhân 4 = 6904 = `0x1AF8`.",
               "Địa chỉ = `0x10010000 + 0x1AF8 = 0x10011AF8`."]),
    c(2, "draw_rect: tô từng hàng, từng ô",
      "Hai vòng lặp lồng nhau: vòng ngoài đi **xuống** từng hàng, vòng trong đi **ngang** từng ô.",
      [("146-147", "`t3` = địa chỉ đầu hàng, `t2` = số hàng còn lại."),
       ("149-151", "`column_loop`: đầu một hàng. `t0` = ô đang vẽ, `t1` = số ô còn lại."),
       ("153-154", "`row_loop`: `sw a4, 0(t0)` ghi màu vào ô, ô sáng lên ngay."),
       ("155-156", "`addi rd, rs, số`: sang ô bên phải (+4 byte), còn lại bớt 1."),
       ("157", "Cú pháp `bnez rs, nhãn` (not equal zero): nếu `t1 != 0` thì nhảy tới `row_loop`, nếu không thì đi tiếp."),
       ("159-160", "Xuống một hàng: +256 byte (64 ô × 4). Số hàng bớt 1."),
       ("161-162", "Nếu `t2 != 0` thì nhảy tới `column_loop`, nếu không thì đi tiếp tới `ret`.")]),

    # ===== bàn phím, vợt =====
    c(4, "read_key: hỏi bàn phím, không chờ",
      "Như ngó hộp thư: đèn bật thì lấy thư, đèn tắt thì đi luôn. Cách tự hỏi liên tục này gọi là **polling**.",
      [("164-167", "Chú thích và nhãn `read_key`: trả mã ASCII của phím, hoặc 0."),
       ("168-169", "`t0` = `0xFFFF0000`, đọc thanh ghi điều khiển bàn phím bằng `lw`."),
       ("170-171", "Cú pháp `andi rd, rs, số` (AND từng bit): `& 1` chỉ giữ bit ready. `a0 = 0`: mặc định là không có phím."),
       ("172", "Nếu `t1 == 0` (chưa có phím) thì nhảy tới `read_key_end`, nếu không thì đi tiếp."),
       ("173-175", "Đọc mã phím ở `0xFFFF0004` (đèn ready tự tắt). `ret` quay về.")],
      art="kbd_ready"),
    c(4, "move_paddle: phím nào?",
      "So mã phím với từng chữ, cả chữ thường và chữ HOA (khi bật Caps Lock).",
      [("177-179", "Chú thích: `a0` là mã phím."),
       ("180-182", "Cất `ra` vì sắp gọi `draw_rect`."),
       ("184-186", "`t0 = 'w'`. Nếu `a0 == 'w'` thì nhảy tới `left_up`, nếu không thì đi tiếp."),
       ("187-188", "Nếu `a0 == 'W'` thì nhảy tới `left_up`, nếu không thì đi tiếp."),
       ("189-192", "Nếu `a0` là `'s'` hoặc `'S'` thì nhảy tới `left_down`, nếu không thì đi tiếp."),
       ("193-196", "Nếu `a0` là `'i'` hoặc `'I'` thì nhảy tới `right_up`, nếu không thì đi tiếp."),
       ("197-200", "Nếu `a0` là `'k'` hoặc `'K'` thì nhảy tới `right_down`, nếu không thì đi tiếp."),
       ("201", "Phím khác: `j paddle_done`, không làm gì.")]),
    c(4, "Tính chỗ mới cho vợt trái",
      "Vợt không được chui ra khỏi sân: y chỉ từ 0 đến 26.",
      [("203-205", "`left_up`: `t0 = s4 - 2`, chỗ mới nếu đi lên."),
       ("206", "`bge t0, zero, ...` hỏi: \"`t0` có lớn hơn hoặc bằng 0 không?\". `zero` là cái hộp luôn bằng 0. Đúng thì nhảy tới `update_left`, không thì đi tiếp."),
       ("207-208", "Quá mép trên: lấy 0."),
       ("209-211", "`left_down`: `t0 = s4 + 2`, `t1 = 26`."),
       ("212", "Cú pháp `ble a, b, nhãn` (<=): nếu `t0 <= 26` thì nhảy tới `update_left`, nếu không thì đi tiếp."),
       ("213-214", "Quá mép dưới: lấy 26.")],
      example=["`s4 = 25`, bấm S: 25 + 2 = 27 > 26, nên lấy 26.", "`s4 = 1`, bấm W: 1 - 2 = -1 < 0, nên lấy 0."]),
    c(4, "Tính chỗ mới cho vợt phải",
      "Y hệt vợt trái, chỉ khác dùng `s5`.",
      [("216-218", "`right_up`: `t0 = s5 - 2`."),
       ("219-221", "Nếu `t0 >= 0` thì nhảy tới `update_right`, nếu không thì đi tiếp, lấy 0 rồi nhảy tới đó."),
       ("222-224", "`right_down`: `t0 = s5 + 2`, `t1 = 26`."),
       ("225", "Nếu `t0 <= 26` thì nhảy tới `update_right`, nếu không thì đi tiếp."),
       ("226-227", "Lấy 26 rồi `j update_right`.")]),
    c(4, "Xóa vợt cũ, vẽ vợt mới",
      "Không vẽ lại cả sân: chỉ tô đen chỗ cũ rồi tô xanh chỗ mới.",
      [("229-230", "Chú thích và nhãn `update_left`."),
       ("231", "Nếu `t0 == s4` (đang sát mép, không đổi) thì nhảy tới `paddle_done`, nếu không thì đi tiếp."),
       ("232", "Cất y mới lên stack, vì `draw_rect` sẽ ghi đè `t0`."),
       ("233-235", "Chuẩn bị hình vợt cũ: x = 1, y = `s4`, rộng 1."),
       ("236-238", "Cao 6, màu đen: vẽ đen tức là xóa."),
       ("239-241", "`lw s4, 8(sp)`: giờ `s4` = y mới. Đặt x, y."),
       ("242-245", "Vẽ vợt 1 × 6 màu xanh ở chỗ mới."),
       ("246", "`j paddle_done`: xong, khỏi chạy xuống phần vợt phải.")]),
    c(4, "Vợt phải: xóa và vẽ",
      "Cùng các bước, cho cột 62.",
      [("248-249", "Chú thích và nhãn `update_right`."),
       ("250-251", "Nếu `t0 == s5` thì nhảy tới `paddle_done`, nếu không thì đi tiếp và cất y mới."),
       ("252-255", "Vợt cũ: x = 62, y = `s5`, 1 × 6."),
       ("256-257", "Tô đen để xóa."),
       ("258-261", "`s5` = y mới, chuẩn bị hình."),
       ("262-264", "Tô xanh vợt mới.")]),
    c(4, "move_paddle: ra về",
      "Mọi nhánh đều ra bằng một cửa.",
      [("266-269", "`paddle_done`: lấy lại `ra`, trả stack, `ret`.")]),

    # ===== move_ball =====
    c(3, "move_ball: nhìn trước, tường trên và dưới",
      "Trước khi bước, hỏi: **bước này** có đâm vào tường không? Có thì quay đầu rồi mới bước.",
      [("271-274", "Chú thích: xét vị trí **sắp tới** trước, rồi mới di chuyển."),
       ("275-277", "Nhãn `move_ball`, cất `ra`."),
       ("279-281", "`t1 = s1 + s3`: y sắp tới. `t2 = 31`: hàng cuối. `s1` chưa đổi."),
       ("282", "`blt t1, zero, ...`: nếu `t1` nhỏ hơn 0 thì nhảy tới `flip_y`, nếu không thì đi tiếp."),
       ("283", "Nếu `t1 <= 31` thì nhảy tới `y_ok`, nếu không thì đi tiếp xuống `flip_y`."),
       ("284-287", "Cú pháp `neg rd, rs`: đổi dấu, +1 thành -1. Tính lại y theo hướng mới.")],
      art="bounce",
      example=["Bóng ở `s1 = 31`, `s3 = +1`: y sắp tới = 32 > 31.",
               "Đổi `s3 = -1`, tính lại: y = 31 + (-1) = 30."]),
    c(5, "Bóng có tới cột vợt không?",
      "Chỉ khi x sắp tới là cột 1 hoặc cột 62 mới cần xem vợt. Góc sân đã an toàn vì y được sửa **trước**.",
      [("289-291", "`t0 = s0 + s2`: x sắp tới. `t2 = 1`: cột vợt trái."),
       ("292", "Nếu `t0 == 1` thì nhảy tới `check_left`, nếu không thì đi tiếp."),
       ("293-294", "Nếu `t0 == 62` thì nhảy tới `check_right`, nếu không thì đi tiếp."),
       ("295", "Đang giữa sân: `j ball_go`.")],
      art="corner_order",
      example=["Góc sân: bóng ở (2, 31), dx = -1, dy = +1, vợt trái `s4 = 26`.",
               "y sắp tới = 32 → đổi dy, y = 30. x sắp tới = 1 → xét vợt: 30 - 26 = 4, trúng.",
               "Đổi dx = +1, x = 3. Bóng đi tới (3, 30)."]),
    c(5, "Trúng hay trượt vợt?",
      "Đo xem bóng cách **đầu vợt** mấy ô. Từ 0 đến 5 là trúng.",
      [("297-299", "`check_left`: cú pháp `sub rd, a, b`: `t3 = y sắp tới - s4`."),
       ("300", "Nếu `t3 < 0` (bóng ở trên vợt) thì nhảy tới `left_miss`, nếu không thì đi tiếp."),
       ("301-302", "`blt t4, t3, ...` hỏi: \"5 có nhỏ hơn `t3` không?\", tức là `t3 > 5` (bóng ở dưới vợt) không. Đúng thì nhảy tới `left_miss`, không thì đi tiếp."),
       ("303", "Trúng: `j bounce`."),
       ("305-307", "`check_right`: làm tương tự với `s5`."),
       ("308", "Nếu `t3 < 0` thì nhảy tới `right_miss`, nếu không thì đi tiếp."),
       ("309-310", "Nếu `t3 > 5` thì nhảy tới `right_miss`, nếu không thì đi tiếp xuống `bounce`."),
       ("312-315", "`bounce`: `neg s2` đổi hướng ngang, tính lại x sắp tới.")],
      art="paddle_hit",
      example=["`s4 = 13`, y sắp tới = 16: 16 - 13 = 3, nằm trong 0..5, **trúng**.",
               "y sắp tới = 19: 19 - 13 = 6 > 5, **trượt**."]),
    c(3, "ball_go: bước đi",
      "Xóa bóng cũ, ghi nhớ chỗ mới, rồi sang phần vẽ.",
      [("317-320", "Cất x, y mới (`t0`, `t1`) lên stack, vì `draw_rect` sẽ làm mất chúng."),
       ("321-323", "Bóng cũ ở (`s0`, `s1`), rộng 1."),
       ("324-326", "Cao 1, màu đen: xóa."),
       ("327-329", "`lw`: `s0`, `s1` = vị trí mới. `j draw_ball`.")]),
    c(5, "Trượt bóng: ai được điểm",
      "Trượt bên nào thì bên kia được 1 điểm, bóng được giao về phía người vừa trượt.",
      [("331-332", "Chú thích và nhãn `left_miss`: bóng lọt qua vợt trái."),
       ("333-335", "`s7 + 1` (bên phải được điểm), `s2 = -1` giao bóng sang trái, `j new_round`."),
       ("336-338", "`right_miss`: `s6 + 1` (bên trái được điểm), `s2 = +1` giao sang phải.")]),
    c(6, "new_round: giao bóng lại, in tỉ số",
      "Chỉ khi có điểm mới in lại tỉ số, nên game không bị chậm.",
      [("340-341", "Chú thích và nhãn `new_round`."),
       ("342-344", "Lấy vị trí bóng cũ để xóa."),
       ("345-347", "Vẽ ô đen 1 × 1: xóa bóng."),
       ("348-350", "Đưa bóng về (32, 16), rồi `jal show_score`.")]),
    c(3, "draw_ball: vẽ bóng",
      "Cả hai đường (đi bình thường và giao bóng) đều tới đây.",
      [("352-353", "Chú thích và nhãn `draw_ball`."),
       ("354-356", "x = `s0`, y = `s1`, rộng 1."),
       ("357-359", "Cao 1, màu đỏ, vẽ."),
       ("361-363", "Lấy lại `ra`, trả stack, `ret`.")]),

    # ===== Display =====
    c(6, "put_char: in một chữ",
      "Màn chữ chỉ nhận chữ khi đèn ready bật. Ở đây **phải chờ**, không thì mất chữ.",
      [("365-368", "Chú thích và nhãn `put_char`: `a0` = mã ký tự."),
       ("369-371", "`t0` = `0xFFFF0008`, đọc đèn ready của Display."),
       ("372-373", "`andi ..., 1` giữ bit ready. Nếu `t1 == 0` (chưa sẵn sàng) thì nhảy tới `wait_display`, nếu không thì đi tiếp."),
       ("374-375", "`sw a0, 4(t0)`: ghi chữ vào `0xFFFF000C`, chữ hiện ra. `ret`.")]),
    c(6, "put_string: in cả chuỗi",
      "Gọi `put_char` cho từng chữ cho tới khi gặp số 0.",
      [("377-380", "Chú thích và nhãn `put_string`: `a0` = địa chỉ chuỗi."),
       ("381-384", "Cất `ra` và `s8` cũ, rồi `s8` = con trỏ chuỗi. `s8` mượn đúng luật: trả lại sau."),
       ("385-386", "`string_loop`: cú pháp `lb rd, offset(rs)`: bốc 1 byte, tức 1 chữ."),
       ("387", "Nếu `a0 == 0` (hết chuỗi) thì nhảy tới `string_end`, nếu không thì đi tiếp."),
       ("388-390", "In chữ đó, con trỏ +1, `j string_loop`."),
       ("391-393", "`string_end`: lấy lại `s8` và `ra`."), ("394-395", "Trả stack, `ret`.")]),
    c(6, "show_score: in LEFT a - b RIGHT",
      "Xuống dòng mới rồi ghép dòng tỉ số từ từng mảnh. Điểm 0..5 chỉ có một chữ số.",
      [("397-400", "Chú thích và nhãn: điểm nằm ở `s6`, `s7`."),
       ("401-402", "Cất `ra` vì sắp `jal` nhiều lần."),
       ("404-405", "In ký tự `'\\n'`: xuống dòng, để tỉ số mới nằm riêng một dòng bên dưới."),
       ("406-407", "In \"LEFT \"."),
       ("408-409", "`addi a0, s6, '0'`: đổi số thành chữ (2 thành `'2'`), rồi in."),
       ("410-411", "In \" - \"."),
       ("412-413", "In điểm bên phải."),
       ("414-415", "In \" RIGHT\"."),
       ("417-419", "Lấy lại `ra`, trả stack, `ret`.")],
      art="score_display"),

    # ===== game over =====
    c(7, "game_over: báo người thắng",
      "In tên bên thắng và hỏi muốn làm gì tiếp.",
      [("421-424", "Chú thích và nhãn: `a0` = 0 là trái thắng, 1 là phải thắng."),
       ("425-426", "Cất `ra`."),
       ("428-429", "Cú pháp `bnez rs, nhãn`: nếu `a0 != 0` thì nhảy tới `say_right`, nếu không thì đi tiếp."),
       ("430-431", "Chọn câu LEFT WINS rồi `j say_winner`."),
       ("432-434", "`say_right`: chọn câu RIGHT WINS. `say_winner`: chỗ gặp nhau."),
       ("435-437", "In câu thắng, rồi in \"R: play again, Q: quit\".")]),
    c(7, "Chờ R hoặc Q",
      "Hỏi phím liên tục, phím khác bỏ qua.",
      [("439-441", "`wait_choice`: `jal read_key`."),
       ("442-445", "Nếu `a0` là `'r'` hoặc `'R'` thì nhảy tới `play_again`, nếu không thì đi tiếp."),
       ("446-449", "Nếu `a0` là `'q'` hoặc `'Q'` thì nhảy tới `quit_game`, nếu không thì đi tiếp."),
       ("450-453", "Ngủ 50 ms cho máy đỡ bận, rồi `j wait_choice`.")]),
    c(7, "Chơi lại hoặc thoát",
      "R: dọn sân mới. Q: tắt chương trình.",
      [("455-456", "`play_again`: `jal init_game`."),
       ("457-459", "Lấy lại `ra`, trả stack, `ret` về vòng lặp game."),
       ("461-463", "`quit_game`: `ecall` 10 = kết thúc chương trình.")]),
]
