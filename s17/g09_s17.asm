# Đề tài 17: Game Ping-Pong (RISC-V RV32, chạy trên RARS 1.6)
# Phím: W/S = vợt trái lên/xuống, I/K = vợt phải lên/xuống.
# Ai được 5 điểm trước thì thắng. Sau đó: R = chơi lại, Q = thoát.
# Bitmap Display: unit 8 x 8, display 512 x 256, base 0x10010000.
# Thứ tự: Assemble (F3) -> Connect 2 công cụ -> Run (F5).
#
# Trạng thái của game (thanh ghi s, dùng chung cho cả chương trình):
#   s0, s1 = x, y của bóng        s2, s3 = hướng dx, dy (+1 hoặc -1)
#   s4, s5 = y vợt trái, vợt phải (ô trên cùng của vợt)
#   s6, s7 = điểm bên trái, bên phải

# ----- Hằng số: đặt tên cho con số để dễ đọc, dễ sửa -----
.eqv BLACK        0x00000000    # màu nền, cũng dùng để xóa
.eqv GREEN        0x0000FF00    # màu vợt
.eqv RED          0x00FF0000    # màu bóng

.eqv LEFT_X       1             # cột của vợt trái
.eqv RIGHT_X      62            # cột của vợt phải
.eqv PADDLE_H     6             # vợt cao 6 ô
.eqv PADDLE_LAST  5             # PADDLE_H - 1: ô cuối của vợt
.eqv PADDLE_MAX   26            # 32 - PADDLE_H: y lớn nhất của vợt
.eqv PADDLE_START 13            # y ban đầu của vợt
.eqv STEP         2             # mỗi lần bấm, vợt đi 2 ô
.eqv NEG_STEP     -2            # -STEP: đi lên

.eqv BALL_X0      32            # bóng bắt đầu ở giữa sân
.eqv BALL_Y0      16

.eqv WIN_SCORE    5             # được 5 điểm thì thắng
.eqv DELAY_MS     50            # nghỉ 50 ms mỗi khung hình

# ----- Địa chỉ MMIO của bàn phím và Display -----
.eqv KEY_CTRL     0xFFFF0000    # bit 0 = 1: có phím mới (data ở +4)
.eqv DISP_CTRL    0xFFFF0008    # bit 0 = 1: Display sẵn sàng (data ở +4)

.data
screen:     .space 8192         # PHẢI đứng đầu: 64 x 32 ô x 4 byte
str_left:   .asciz "LEFT "
str_dash:   .asciz " - "
str_right:  .asciz " RIGHT"
str_lwin:   .asciz "\nLEFT WINS"
str_rwin:   .asciz "\nRIGHT WINS"
str_again:  .asciz "\nR: play again, Q: quit"

.text

# === main: khởi tạo, rồi chạy vòng lặp game mãi mãi ===
# Đầu vào: không có.
# Đầu ra: không trả về (chỉ thoát khi bấm Q trong game_over).
main:
    jal  init_game              # đặt lại mọi thứ, vẽ, in 0 - 0

game_loop:                      # mỗi vòng lặp = 1 khung hình
    jal  read_key               # a0 = phím, hoặc 0 (không chờ)
    beq  a0, zero, no_key       # không bấm gì thì bỏ qua
    jal  move_paddle            # a0 vẫn đang giữ mã phím
no_key:
    jal  move_ball              # bóng đi 1 bước

    # -- kiểm tra đã có ai thắng chưa
    li   t0, WIN_SCORE
    beq  s6, t0, left_wins
    beq  s7, t0, right_wins

frame_sleep:
    li   a7, 32                 # syscall 32: ngủ a0 mili giây
    li   a0, DELAY_MS           # nhỏ hơn thì bóng nhanh hơn
    ecall
    j    game_loop

left_wins:
    li   a0, 0                  # 0 = bên trái thắng
    jal  game_over              # chỉ quay về nếu bấm R
    j    frame_sleep

right_wins:
    li   a0, 1                  # 1 = bên phải thắng
    jal  game_over
    j    frame_sleep

# === init_game: bắt đầu một trận mới ===
# Đầu vào: không có.
# Đầu ra: đặt lại s0..s7, vẽ lại màn hình, in tỉ số 0 - 0.
init_game:
    addi sp, sp, -16
    sw   ra, 12(sp)             # có gọi thủ tục khác nên phải lưu ra

    # -- đặt lại trạng thái
    li   s0, BALL_X0            # bóng ở giữa
    li   s1, BALL_Y0
    li   s2, 1                  # đi sang phải
    li   s3, 1                  # đi xuống
    li   s4, PADDLE_START       # hai vợt ở giữa
    li   s5, PADDLE_START
    li   s6, 0                  # tỉ số 0 - 0
    li   s7, 0

    # -- xóa cả màn hình: một hình chữ nhật đen 64 x 32
    li   a0, 0
    li   a1, 0
    li   a2, 64
    li   a3, 32
    li   a4, BLACK
    jal  draw_rect

    # -- vẽ vợt trái
    li   a0, LEFT_X
    mv   a1, s4
    li   a2, 1
    li   a3, PADDLE_H
    li   a4, GREEN
    jal  draw_rect

    # -- vẽ vợt phải
    li   a0, RIGHT_X
    mv   a1, s5
    li   a2, 1
    li   a3, PADDLE_H
    li   a4, GREEN
    jal  draw_rect

    # -- vẽ bóng và in tỉ số
    mv   a0, s0
    mv   a1, s1
    li   a2, 1
    li   a3, 1
    li   a4, RED
    jal  draw_rect
    jal  show_score

    lw   ra, 12(sp)
    addi sp, sp, 16
    ret

# === draw_rect: tô một hình chữ nhật ===
# Đầu vào: a0 = x, a1 = y, a2 = rộng, a3 = cao, a4 = màu.
# Đầu ra: các ô trên màn hình đổi màu. Chỉ dùng thanh ghi t.
draw_rect:
    # -- địa chỉ ô góc trên trái = screen + (y * 64 + x) * 4
    slli t0, a1, 6              # y * 64 (vì 2^6 = 64)
    add  t0, t0, a0             # + x = số thứ tự của ô
    slli t0, t0, 2              # * 4 byte mỗi ô
    la   t1, screen
    add  t0, t0, t1

    mv   t3, t0                 # t3 = địa chỉ đầu hàng đang vẽ
    mv   t2, a3                 # t2 = số hàng còn lại

column_loop:                    # vòng ngoài: từng hàng
    mv   t0, t3                 # t0 = ô đang vẽ
    mv   t1, a2                 # t1 = số ô còn lại trong hàng

row_loop:                       # vòng trong: từng ô trong hàng
    sw   a4, 0(t0)              # ghi màu, ô sáng lên
    addi t0, t0, 4              # sang ô bên phải
    addi t1, t1, -1
    bnez t1, row_loop

    addi t3, t3, 256            # xuống 1 hàng: 64 ô * 4 byte
    addi t2, t2, -1
    bnez t2, column_loop
    ret

# === read_key: xem có phím mới không (KHÔNG chờ) ===
# Đầu vào: không có.
# Đầu ra: a0 = mã ASCII của phím, hoặc 0 nếu không có phím.
read_key:
    li   t0, KEY_CTRL
    lw   t1, 0(t0)
    andi t1, t1, 1              # chỉ giữ bit 0 (bit ready)
    li   a0, 0                  # mặc định: không có phím
    beq  t1, zero, read_key_end # chưa có phím thì về ngay
    lw   a0, 4(t0)              # đọc mã phím, bit ready tự về 0
read_key_end:
    ret

# === move_paddle: di chuyển vợt theo phím vừa bấm ===
# Đầu vào: a0 = mã ASCII của phím.
# Đầu ra: cập nhật s4 hoặc s5 và vẽ lại vợt đó.
move_paddle:
    addi sp, sp, -16
    sw   ra, 12(sp)

    # -- phím nào? (cả chữ thường và chữ hoa)
    li   t0, 'w'
    beq  a0, t0, left_up
    li   t0, 'W'
    beq  a0, t0, left_up
    li   t0, 's'
    beq  a0, t0, left_down
    li   t0, 'S'
    beq  a0, t0, left_down
    li   t0, 'i'
    beq  a0, t0, right_up
    li   t0, 'I'
    beq  a0, t0, right_up
    li   t0, 'k'
    beq  a0, t0, right_down
    li   t0, 'K'
    beq  a0, t0, right_down
    j    paddle_done            # phím khác: không làm gì

    # -- vợt trái: tính y mới vào t0, không cho ra ngoài 0..26
left_up:
    addi t0, s4, NEG_STEP
    bge  t0, zero, update_left
    li   t0, 0                  # quá mép trên thì lấy 0
    j    update_left
left_down:
    addi t0, s4, STEP
    li   t1, PADDLE_MAX
    ble  t0, t1, update_left
    mv   t0, t1                 # quá mép dưới thì lấy 26
    j    update_left

    # -- vợt phải: giống hệt, nhưng dùng s5
right_up:
    addi t0, s5, NEG_STEP
    bge  t0, zero, update_right
    li   t0, 0
    j    update_right
right_down:
    addi t0, s5, STEP
    li   t1, PADDLE_MAX
    ble  t0, t1, update_right
    mv   t0, t1
    j    update_right

    # -- xóa vợt trái cũ, vẽ vợt trái mới
update_left:
    beq  t0, s4, paddle_done    # đã ở mép, không đổi
    sw   t0, 8(sp)              # draw_rect làm mất t0 nên cất đi
    li   a0, LEFT_X
    mv   a1, s4
    li   a2, 1
    li   a3, PADDLE_H
    li   a4, BLACK              # vẽ màu đen = xóa
    jal  draw_rect
    lw   s4, 8(sp)              # s4 = y mới
    li   a0, LEFT_X
    mv   a1, s4
    li   a2, 1
    li   a3, PADDLE_H
    li   a4, GREEN
    jal  draw_rect
    j    paddle_done

    # -- xóa vợt phải cũ, vẽ vợt phải mới
update_right:
    beq  t0, s5, paddle_done
    sw   t0, 8(sp)
    li   a0, RIGHT_X
    mv   a1, s5
    li   a2, 1
    li   a3, PADDLE_H
    li   a4, BLACK
    jal  draw_rect
    lw   s5, 8(sp)
    li   a0, RIGHT_X
    mv   a1, s5
    li   a2, 1
    li   a3, PADDLE_H
    li   a4, GREEN
    jal  draw_rect

paddle_done:
    lw   ra, 12(sp)
    addi sp, sp, 16
    ret

# === move_ball: cho bóng đi 1 bước, xử lý tường, vợt, ghi điểm ===
# Đầu vào: trạng thái s0..s7.
# Đầu ra: cập nhật bóng (s0..s3), điểm (s6, s7), màn hình.
# Ý chính: xét vị trí SẮP TỚI trước, rồi mới di chuyển.
move_ball:
    addi sp, sp, -16
    sw   ra, 12(sp)

    # -- 1. tường trên và dưới: t1 = y sắp tới
    add  t1, s1, s3
    li   t2, 31
    blt  t1, zero, flip_y       # y < 0: vượt tường trên
    ble  t1, t2, y_ok           # 0..31: hợp lệ
flip_y:
    neg  s3, s3                 # đổi hướng dọc
    add  t1, s1, s3             # tính lại y
y_ok:

    # -- 2. t0 = x sắp tới, có đụng cột vợt không?
    add  t0, s0, s2
    li   t2, LEFT_X
    beq  t0, t2, check_left
    li   t2, RIGHT_X
    beq  t0, t2, check_right
    j    ball_go                # đang ở giữa sân

    # -- 3a. cột vợt trái: bóng có nằm trong 6 ô của vợt không?
check_left:
    sub  t3, t1, s4             # bóng cách đầu trên của vợt mấy ô
    blt  t3, zero, left_miss    # âm: bóng ở trên vợt
    li   t4, PADDLE_LAST
    blt  t4, t3, left_miss      # > 5: bóng ở dưới vợt
    j    bounce                 # trúng vợt

    # -- 3b. cột vợt phải: giống hệt, nhưng dùng s5
check_right:
    sub  t3, t1, s5
    blt  t3, zero, right_miss
    li   t4, PADDLE_LAST
    blt  t4, t3, right_miss

    # -- trúng vợt: bật ngược lại
bounce:
    neg  s2, s2                 # đổi hướng ngang
    add  t0, s0, s2             # tính lại x

    # -- 4. xóa bóng cũ, cập nhật vị trí, vẽ bóng mới
ball_go:
    sw   t0, 8(sp)              # cất x, y mới vì draw_rect
    sw   t1, 4(sp)              # sẽ làm mất t0, t1
    mv   a0, s0
    mv   a1, s1
    li   a2, 1
    li   a3, 1
    li   a4, BLACK
    jal  draw_rect
    lw   s0, 8(sp)
    lw   s1, 4(sp)
    j    draw_ball

    # -- trượt bóng: đối phương được điểm, bóng đi về phía người thua
left_miss:
    addi s7, s7, 1              # bên phải được 1 điểm
    li   s2, -1                 # giao bóng về bên trái
    j    new_round
right_miss:
    addi s6, s6, 1              # bên trái được 1 điểm
    li   s2, 1                  # giao bóng về bên phải

    # -- xóa bóng, đưa về giữa sân, in tỉ số mới
new_round:
    mv   a0, s0
    mv   a1, s1
    li   a2, 1
    li   a3, 1
    li   a4, BLACK
    jal  draw_rect
    li   s0, BALL_X0
    li   s1, BALL_Y0
    jal  show_score

    # -- vẽ bóng (dùng chung cho cả hai trường hợp)
draw_ball:
    mv   a0, s0
    mv   a1, s1
    li   a2, 1
    li   a3, 1
    li   a4, RED
    jal  draw_rect

    lw   ra, 12(sp)
    addi sp, sp, 16
    ret

# === put_char: in 1 ký tự ra Display MMIO ===
# Đầu vào: a0 = mã ký tự.
# Đầu ra: ký tự hiện trên Display.
put_char:
    li   t0, DISP_CTRL
wait_display:                   # ở đây PHẢI chờ, nếu không mất chữ
    lw   t1, 0(t0)
    andi t1, t1, 1
    beq  t1, zero, wait_display
    sw   a0, 4(t0)              # 0xFFFF000C: nơi nhận ký tự
    ret

# === put_string: in một chuỗi ra Display ===
# Đầu vào: a0 = địa chỉ chuỗi (kết thúc bằng byte 0).
# Đầu ra: chuỗi hiện trên Display.
put_string:
    addi sp, sp, -16
    sw   ra, 12(sp)             # gọi put_char nên phải lưu ra
    sw   s8, 8(sp)              # mượn s8 thì phải trả lại
    mv   s8, a0                 # s8 = con trỏ chuỗi
string_loop:
    lb   a0, 0(s8)              # lấy 1 ký tự
    beq  a0, zero, string_end   # gặp 0 là hết chuỗi
    jal  put_char
    addi s8, s8, 1              # sang ký tự kế
    j    string_loop
string_end:
    lw   s8, 8(sp)
    lw   ra, 12(sp)
    addi sp, sp, 16
    ret

# === show_score: xuống dòng rồi in "LEFT a - b RIGHT" ===
# Đầu vào: s6 = điểm trái, s7 = điểm phải.
# Đầu ra: tỉ số hiện trên Display.
show_score:
    addi sp, sp, -16
    sw   ra, 12(sp)

    li   a0, '\n'               # mỗi tỉ số nằm trên một dòng mới
    jal  put_char
    la   a0, str_left
    jal  put_string
    addi a0, s6, '0'            # số 0..5 -> ký tự '0'..'5'
    jal  put_char
    la   a0, str_dash
    jal  put_string
    addi a0, s7, '0'
    jal  put_char
    la   a0, str_right
    jal  put_string

    lw   ra, 12(sp)
    addi sp, sp, 16
    ret

# === game_over: báo người thắng, chờ R hoặc Q ===
# Đầu vào: a0 = bên thắng (0 = trái, 1 = phải).
# Đầu ra: bấm R thì bắt đầu trận mới rồi quay về; bấm Q thì thoát.
game_over:
    addi sp, sp, -16
    sw   ra, 12(sp)

    # -- in ai thắng và cách chơi tiếp
    bnez a0, say_right
    la   a0, str_lwin
    j    say_winner
say_right:
    la   a0, str_rwin
say_winner:
    jal  put_string
    la   a0, str_again
    jal  put_string

    # -- chờ phím R hoặc Q, phím khác bỏ qua
wait_choice:
    jal  read_key
    li   t0, 'r'
    beq  a0, t0, play_again
    li   t0, 'R'
    beq  a0, t0, play_again
    li   t0, 'q'
    beq  a0, t0, quit_game
    li   t0, 'Q'
    beq  a0, t0, quit_game
    li   a7, 32                 # syscall 32: ngủ a0 mili giây cho máy đỡ bận
    li   a0, DELAY_MS
    ecall
    j    wait_choice

play_again:
    jal  init_game
    lw   ra, 12(sp)
    addi sp, sp, 16
    ret

quit_game:
    li   a7, 10                 # syscall 10: kết thúc chương trình
    ecall
