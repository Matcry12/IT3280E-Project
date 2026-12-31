# Đề tài 17: Game Ping-Pong

**Chương trình làm gì:** hai vợt, một quả bóng. W/S điều khiển vợt trái, I/K điều khiển vợt phải. Trượt bóng thì đối phương được điểm. Ai được 5 điểm trước thì thắng.

**Cách học:** làm lần lượt từng nhiệm vụ. Code mẫu chỉ là phần khó nhất, phần **Tự viết** là của bạn.

| Nhiệm vụ | Học được gì |
|---|---|
| 1. Vẽ một ô | Địa chỉ pixel |
| 2. Vẽ vợt và bóng | Vòng lặp lồng nhau |
| 3. Bóng di chuyển | Game loop |
| 4. Điều khiển vợt | MMIO, polling |
| 5. Va chạm vợt | Xét trước khi di chuyển |
| 6. Hiện tỉ số | Ghi ký tự ra Display |
| 7. Thắng, chơi lại, thoát | Đặt lại trạng thái |

## Chuẩn bị công cụ (đúng thứ tự)
1. **Assemble** (F3).
2. Tools → **Bitmap Display**: unit 8 × 8, display 512 × 256, base `0x10010000`. Bấm Connect.
3. Tools → **Keyboard and Display MMIO Simulator**. Bấm Connect, rồi bấm **Reset**.
4. Run (F5), nhấp chuột vào ô KEYBOARD rồi mới gõ.

Kết nối trước khi Assemble thì chương trình chờ mãi mãi, vì Assemble xóa các bit ready.

## Bảng trạng thái
| Thanh ghi | Ý nghĩa | Ban đầu |
|---|---|---|
| `s0`, `s1` | x, y của bóng | 32, 16 |
| `s2`, `s3` | hướng dx, dy | +1, +1 |
| `s4`, `s5` | y của vợt trái, vợt phải | 13, 13 |
| `s6`, `s7` | điểm trái, phải | 0, 0 |

Dùng thanh ghi `s` vì chúng không bị mất khi gọi thủ tục khác.

---

## Nhiệm vụ 1. Vẽ một ô

**Ý tưởng:** màn hình có 512/8 = 64 cột và 256/8 = 32 hàng. Mỗi ô là một word chứa màu `0x00RRGGBB`. Ghi màu vào bộ nhớ là ô đổi màu.

Địa chỉ ô (x, y) = base + (y × 64 + x) × 4

```asm
draw_pixel:               # a0 = x, a1 = y, a2 = màu
    slli t0, a1, 6
    add  t0, t0, a0
    slli t0, t0, 2
    la   t1, screen
    add  t0, t0, t1
    sw   a2, 0(t0)
    ret
```

**Giải thích**
- `slli t0, a1, 6`: y × 64, vì 2⁶ = 64. Mỗi hàng có 64 ô nên phải bỏ qua y hàng.
- `add t0, t0, a0`: cộng x, được số thứ tự của ô.
- `slli t0, t0, 2`: nhân 4, vì mỗi ô dài 4 byte.
- `la` rồi `add`: cộng địa chỉ đầu màn hình.
- `sw a2, 0(t0)`: ghi màu, ô sáng lên.

**Tự viết:** khai báo `screen: .space 8192` **đầu tiên** trong `.data`. Đặt sau các chuỗi thì chuỗi sẽ hiện thành chấm màu.

✅ Vẽ được 4 góc: (0,0), (63,0), (0,31), (63,31).

---

## Nhiệm vụ 2. Vẽ vợt và bóng

**Ý tưởng:** mọi thứ là hình chữ nhật. Vợt 1 × 6, bóng 1 × 1. Xóa = vẽ bằng màu đen. Nên chỉ cần một thủ tục `draw_rect`.

Vẽ một hàng ngang (`t0` = địa chỉ ô đầu, `t1` = số ô còn lại):
```asm
row_loop:
    sw   a4, 0(t0)
    addi t0, t0, 4
    addi t1, t1, -1
    bnez t1, row_loop
```

**Giải thích**
- `sw a4`: `a4` là màu.
- `addi t0, t0, 4`: sang ô bên phải, cách 4 byte.
- `addi t1, t1, -1` và `bnez`: đếm lùi, hết ô thì dừng.
- Muốn xuống một hàng, cộng 64 × 4 = **256** byte vào địa chỉ đầu hàng.

**Tự viết:** `draw_rect(a0 = x, a1 = y, a2 = rộng, a3 = cao, a4 = màu)` bằng cách thêm vòng lặp theo hàng ở ngoài. Xem lại `src9/a5_rectangle.asm`.
Vẽ vợt trái ở cột 1, vợt phải ở cột 62 (`0x0000FF00`), bóng `0x00FF0000`.

✅ Thấy hai vợt xanh và một bóng đỏ.

---

## Nhiệm vụ 3. Bóng di chuyển

**Ý tưởng:** game loop. Mỗi vòng là một khung hình: tính vị trí mới → xóa bóng cũ → vẽ bóng mới → nghỉ.

Bật lại ở tường trên và tường dưới:
```asm
    add  t1, s1, s3
    li   t2, 31
    blt  t1, zero, flip_y
    ble  t1, t2, y_ok
flip_y:
    neg  s3, s3
    add  t1, s1, s3
y_ok:
```

**Giải thích**
- `add t1, s1, s3`: y **sắp tới** = y + dy. Chưa sửa `s1`.
- `blt t1, zero`: nhỏ hơn 0 là vượt tường trên.
- `ble t1, t2`: từ 0 đến 31 là hợp lệ, bỏ qua phần đổi hướng.
- `neg s3, s3`: đổi hướng, +1 thành −1 và ngược lại.
- `add t1, s1, s3`: tính lại y theo hướng mới.

Nghỉ giữa hai khung hình:
```asm
    li   a7, 32
    li   a0, 50           # 50 ms; nhỏ hơn thì bóng nhanh hơn
    ecall
```

**Tự viết:** vòng lặp chính. Tạm thời cho bóng bật cả ở tường trái và phải, cách làm giống hệt với `s0`, `s2`, giới hạn 0 đến 63.

✅ Bóng chạy một phút, không để lại vết, không ra ngoài màn hình.

---

## Nhiệm vụ 4. Điều khiển vợt

**Ý tưởng:** MMIO: thiết bị có địa chỉ như bộ nhớ, đọc bằng `lw`. Lab 9 **đứng chờ** phím. Game thì không được chờ, nếu không bóng sẽ đứng yên.

| Địa chỉ | Ý nghĩa |
|---|---|
| `0xFFFF0000` | bit 0 = 1: có phím mới |
| `0xFFFF0004` | mã ASCII của phím |
| `0xFFFF0008` | bit 0 = 1: Display sẵn sàng |
| `0xFFFF000C` | ghi ký tự ra Display |

```asm
read_key:
    li   t0, 0xFFFF0000
    lw   t1, 0(t0)
    andi t1, t1, 1
    li   a0, 0
    beq  t1, zero, read_key_end
    lw   a0, 4(t0)
read_key_end:
    ret
```

**Giải thích**
- `andi t1, t1, 1`: chỉ giữ lại bit 0, bit ready.
- `li a0, 0`: mặc định trả về 0, nghĩa là không có phím.
- `beq t1, zero, read_key_end`: không có phím thì về ngay, **không lặp lại để chờ**.
- `lw a0, 4(t0)`: đọc mã phím. Đọc xong, bit ready tự về 0.

Giữ vợt trong màn hình (vợt trái đi xuống):
```asm
    addi t0, s4, 2
    li   t1, 26
    ble  t0, t1, s_ok
    mv   t0, t1
s_ok:
```
- Vợt cao 6 ô, màn hình 32 hàng, nên y lớn nhất là 32 − 6 = **26**.
- Vượt quá 26 thì lấy đúng 26.

**Tự viết:** `move_paddle`: so sánh `w s i k` và cả chữ hoa; đi lên thì giới hạn ở 0; xóa vợt cũ, cập nhật `s4` hoặc `s5`, vẽ vợt mới.

✅ Đúng phím, đúng vợt. Vợt dừng ở mép. Bóng vẫn chạy khi không bấm gì.

---

## Nhiệm vụ 5. Va chạm vợt

**Ý tưởng:** xét vị trí **sắp tới** trước khi di chuyển. Nếu di chuyển trước, bóng đi vào vợt, và khi xóa bóng thì vợt bị thủng.

Kiểm tra trúng vợt trái (`t1` = y sắp tới, từ nhiệm vụ 3):
```asm
    sub  t3, t1, s4
    blt  t3, zero, miss
    li   t4, 5
    blt  t4, t3, miss
    # trúng vợt
    neg  s2, s2
```

**Giải thích**
- `sub t3, t1, s4`: bóng cách đầu trên của vợt mấy ô.
- `blt t3, zero`: âm là bóng nằm **trên** vợt, trượt.
- `blt t4, t3`: tức `t3 > t4`, lớn hơn 5 là nằm **dưới** vợt, trượt.
- Từ 0 đến 5 là đúng 6 ô của vợt.
- `neg s2, s2`: đổi hướng ngang.

**Tự viết `move_ball` theo thứ tự này:**
```
1. ny = y + dy, xử lý tường trên/dưới          (nhiệm vụ 3)
2. nx = x + dx
3. nx = 1  → kiểm tra vợt trái;   nx = 62 → kiểm tra vợt phải
      trúng: dx = -dx, tính lại nx
      trượt: đối phương +1, xóa bóng, đưa bóng về (32,16),
             cho bóng đi về phía người vừa thua
4. xóa bóng cũ, cập nhật s0 s1, vẽ bóng mới
```
Nhớ bỏ phần bật tường trái và phải của nhiệm vụ 3.

**Vì sao xét tường trước?** Ở góc sân, `ny` phải được sửa về trong màn hình rồi mới so với vợt.

✅ Bóng trúng đầu trên, giữa, đầu dưới của vợt đều bật lại. Lệch một ô là mất điểm. Vợt không bị thủng.

---

## Nhiệm vụ 6. Hiện tỉ số

```asm
put_char:                 # a0 = ký tự
    li   t0, 0xFFFF0008
wait_display:
    lw   t1, 0(t0)
    andi t1, t1, 1
    beq  t1, zero, wait_display
    sw   a0, 4(t0)
    ret
```

**Giải thích**
- `wait_display`: ở đây **phải chờ**, vì ghi khi Display chưa sẵn sàng thì ký tự có thể bị mất.
- `sw a0, 4(t0)`: `0xFFFF0008 + 4 = 0xFFFF000C`, là nơi nhận ký tự.
- Ghi ký tự `'\n'` trước mỗi tỉ số để tỉ số mới xuống một dòng mới.
- Điểm từ 0 đến 5: đổi sang ký tự bằng cách cộng `'0'`.

**Tự viết**
- `put_string(a0 = địa chỉ chuỗi)`: gọi `put_char` cho từng byte đến khi gặp 0. Thủ tục này gọi thủ tục khác, nên phải lưu `ra` và con trỏ chuỗi.
- `show_score`: xuống dòng, in `LEFT 2 - 3 RIGHT`. Chỉ gọi khi có người ghi điểm.

✅ Tỉ số đúng cho cả hai bên, game không bị chậm.

---

## Nhiệm vụ 7. Thắng, chơi lại, thoát

```asm
    li   t0, 5
    beq  s6, t0, left_wins
    beq  s7, t0, right_wins
```

**Giải thích:** kiểm tra sau mỗi lần ghi điểm. Đặt số 5 thành hằng `.eqv WIN_SCORE 5` để dễ sửa khi thầy cô yêu cầu.

**Tự viết**
- `init_game`: đặt lại **tất cả** thanh ghi trong bảng trạng thái, xóa màn hình, vẽ lại, in 0 - 0.
- `game_over`: in người thắng, lặp `read_key`: R → `init_game`, Q → ecall 10. Trong vòng lặp này nhớ có sleep.

✅ Chơi hai trận liên tiếp. Trận hai bắt đầu từ 0 - 0, màn hình sạch.

---

## Câu hỏi vấn đáp
Tự trả lời thành tiếng trước, rồi mới xem đáp án.

1. **Tính địa chỉ một ô thế nào?** base + (y × 64 + x) × 4.
2. **MMIO là gì?** Thanh ghi của thiết bị có địa chỉ bộ nhớ, điều khiển bằng `lw` và `sw`.
3. **Polling khác ngắt thế nào?** Polling: chương trình tự hỏi liên tục. Ngắt: thiết bị báo, CPU nhảy tới chương trình xử lý.
4. **Vì sao đọc phím không chờ, mà ghi Display lại chờ?** Người chơi có thể không bấm gì, chờ thì bóng dừng. Display thì sẵn sàng lại rất nhanh, và không chờ sẽ mất ký tự.
5. **Vì sao không vẽ lại cả màn hình?** 2048 ô mỗi khung hình thì chậm và nhấp nháy. Chỉ vài ô thay đổi.
6. **Vì sao xét va chạm trước khi di chuyển?** Để bóng không đi vào vợt và xóa mất một phần vợt.
7. **Hai người bấm cùng lúc?** Thanh ghi chỉ giữ phím mới nhất, một phím có thể bị mất.
8. **Làm bóng nhanh hơn?** Giảm sleep. Tăng dx lên 2 thì bóng có thể nhảy qua cột vợt.
9. **Vì sao y của vợt tối đa là 26?** 32 hàng − 6 ô chiều cao.
10. **Muốn vợt dài 8 ô thì sửa gì?** Chiều cao khi vẽ, giới hạn 26 → 24, và số 5 trong va chạm → 7.
