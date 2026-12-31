# Đề tài 4: Kiểm thử các thuật toán sắp xếp

**Chương trình làm gì:** đọc file số → chọn thuật toán → sắp xếp → in thời gian → ghi `result.txt`.

**Cách học:** làm lần lượt từng nhiệm vụ. Code mẫu chỉ là phần khó nhất của mỗi nhiệm vụ. Phần **Tự viết** là của bạn. Qua được mục ✅ thì mới làm tiếp.

| Nhiệm vụ | Học được gì |
|---|---|
| 1. Nhập tên file | Chuỗi, vòng lặp theo byte |
| 2. Đọc file | Mở, đọc, đóng file |
| 3. Tách số | Đổi ký tự thành số |
| 4. Chép mảng và Bubble sort | Truy cập mảng, đổi chỗ |
| 5. Đo thời gian | ecall 30, thanh ghi s |
| 6. Ghi kết quả | Đổi số thành ký tự |
| 7. Bốn thuật toán còn lại | Đệ quy, stack, heap |
| 8. Menu và kiểm tra lỗi | Ghép chương trình |

**Quy ước thanh ghi (hay bị hỏi)**
- `a0`–`a7`: tham số. `a0`: kết quả trả về. `a7`: số hiệu ecall.
- `t0`–`t6`: tạm. Sau `jal`, coi như đã mất.
- `s0`–`s11`: phải giữ nguyên sau `jal`. Thủ tục nào dùng thì phải lưu vào stack rồi trả lại.
- `ra`: địa chỉ quay về. `jal` ghi đè `ra`.

---

## Nhiệm vụ 1. Nhập tên file

**Ý tưởng:** ecall 8 đọc cả phím Enter (`\n`) vào chuỗi. Phải thay nó bằng 0, nếu không file sẽ không mở được.

```asm
    li   a7, 8
    la   a0, file_name
    li   a1, 256
    ecall

    la   t0, file_name
strip:
    lb   t1, 0(t0)
    beq  t1, zero, strip_end
    li   t2, '\n'
    beq  t1, t2, cut
    addi t0, t0, 1
    j    strip
cut:
    sb   zero, 0(t0)
strip_end:
```

**Giải thích**
- `li a1, 256`: đọc tối đa 256 byte, tránh ghi tràn ra ngoài `file_name`.
- `lb t1, 0(t0)`: lấy **một** ký tự. Ký tự dài 1 byte nên dùng `lb`, không dùng `lw`.
- `beq t1, zero, strip_end`: gặp byte 0 là hết chuỗi.
- `beq t1, t2, cut`: gặp `\n` thì nhảy tới `cut`.
- `addi t0, t0, 1`: sang ký tự kế tiếp. Cộng 1, không phải 4.
- `sb zero, 0(t0)`: ghi 0 đè lên `\n`, chuỗi kết thúc tại đây.

**Tự viết:** in câu hỏi (ecall 4), khai báo `file_name: .space 256`.

✅ In lại tên file: không bị xuống dòng thừa.

---

## Nhiệm vụ 2. Mở, đọc, đóng file

**Ý tưởng:** mở file để lấy **fd** (số đại diện cho file đang mở), đọc từng khối 4096 byte cho đến khi hết.

```asm
    li   a7, 1024
    la   a0, file_name
    li   a1, 0
    ecall
    mv   s0, a0
    blt  s0, zero, open_error

read_block:
    li   a7, 63
    mv   a0, s0
    la   a1, read_buf
    li   a2, 4096
    ecall
    bge  zero, a0, read_done
    # xử lý a0 byte trong read_buf
    j    read_block
read_done:
    li   a7, 57
    mv   a0, s0
    ecall
```

**Giải thích**
- `li a1, 0`: 0 = mở để đọc, 1 = mở để ghi.
- `mv s0, a0`: cất fd vào `s0`, vì `a0` sẽ bị ecall sau ghi đè.
- `blt s0, zero, open_error`: mở lỗi thì fd = −1, tức nhỏ hơn 0.
- ecall 63 trả về số byte **thật sự** đọc được. Khối cuối thường ít hơn 4096.
- `bge zero, a0, read_done`: nghĩa là `a0 <= 0`. 0 là hết file, số âm là lỗi.
- `j read_block`: đọc khối tiếp theo, ghi đè lên khối cũ. Vì vậy buffer nhỏ vẫn đọc được file lớn.

**Tự viết:** cộng dồn số byte vào `s1`; nhãn `open_error` báo lỗi rồi hỏi lại tên file.

✅ `in20.txt` cho **130** byte. Tên file sai thì được hỏi lại.

> RARS tìm file trong thư mục nơi RARS được **khởi động**. Không thấy thì gõ đường dẫn đầy đủ.

---

## Nhiệm vụ 3. Tách số từ văn bản

**Ý tưởng:** file chứa ký tự. Số 42 là hai byte 52 và 50. Mỗi khi gặp chữ số: `value = value × 10 + chữ số`.

Ví dụ "407": 0 → 4 → 40 → 407.

```asm
    lb   t0, 0(s6)
    li   t1, '0'
    blt  t0, t1, not_digit
    li   t1, '9'
    blt  t1, t0, not_digit

    addi t0, t0, -48
    li   t1, 10
    mul  s2, s2, t1
    add  s2, s2, t0
    li   s4, 1
```

**Giải thích**
- `s6`: con trỏ tới ký tự đang xét.
- Hai lệnh `blt`: chỉ đi tiếp nếu `'0' <= ký tự <= '9'`. Lệnh sau đổi chỗ hai thanh ghi để hỏi "lớn hơn '9'?".
- `addi t0, t0, -48`: mã của `'0'` là 48, nên trừ 48 ra giá trị chữ số.
- `mul` rồi `add`: đẩy số cũ sang trái một hàng, rồi thêm chữ số mới.
- `li s4, 1`: cờ báo "đang ở trong một số".

**Trạng thái cần nhớ:** `s1` số phần tử, `s2` value, `s3` cờ âm, `s4` cờ đang trong số, `s5` số byte còn lại của khối.

**Tự viết,** tại `not_digit`:
1. Là `'-'`, chưa có chữ số và chưa có dấu âm: đặt `s3 = 1`.
2. Là dấu cách, `\n`, `\r` hoặc tab: nếu `s4 = 1` thì lưu số vào `original`, tăng `s1`, đặt lại `s2, s3, s4` về 0. Nếu chỉ có dấu `-` mà không có chữ số thì báo lỗi.
3. Ký tự khác: báo lỗi file.
4. Hết file mà `s4 = 1`: lưu nốt số cuối.
5. Quá 10000 số: in cảnh báo, bỏ phần thừa.

**Bẫy:** một số có thể bị cắt giữa hai khối ("12" rồi "34"). Đừng đặt lại `s2, s3, s4` khi đọc khối mới.

✅ Ba file mẫu cho đúng 20, 1000 và 10000 số. In thử 5 số đầu, so với file.

---

## Nhiệm vụ 4. Chép mảng và Bubble sort

**Ý tưởng:** giữ `original` nguyên vẹn, chỉ sắp xếp trên bản sao `work`. Nếu không, thuật toán thứ hai sẽ nhận mảng đã sắp xếp và thời gian đo không còn ý nghĩa.

**Lấy a[i]:** mỗi số 4 byte, nên địa chỉ = base + i × 4.
```asm
    slli t2, t1, 2        # t2 = i * 4
    add  t2, t0, t2       # t2 = địa chỉ a[i]
    lw   t3, 0(t2)        # t3 = a[i]
```

**So sánh và đổi chỗ hai số kề nhau** (`t0` trỏ tới a[j]):
```asm
    lw   t1, 0(t0)
    lw   t2, 4(t0)
    ble  t1, t2, no_swap
    sw   t2, 0(t0)
    sw   t1, 4(t0)
no_swap:
```

**Giải thích**
- `4(t0)`: phần tử kế tiếp, cách 4 byte.
- `ble t1, t2, no_swap`: đã đúng thứ tự thì bỏ qua. Muốn sắp xếp **giảm dần**, đổi thành `bge` **và** đổi cả `check_sorted`.
- Hai lệnh `sw` ghi chéo nhau. Không cần biến tạm vì cả hai số đã nằm trong thanh ghi.

**Tự viết**
- `copy_array(a0 = nguồn, a1 = đích, a2 = n)`.
- `bubble_sort(a0 = mảng, a1 = n)`: hai vòng lặp bao quanh đoạn trên. Thêm cờ `swapped`: cả lượt không đổi chỗ lần nào thì dừng. Xem lại `src6/a3_bubble.asm`.
- `check_sorted`: trả về 1 nếu mọi `a[i] <= a[i+1]`.

✅ Năm số đầu của `in20.txt`: -94805 -84573 -82563 -76380 -72955.

---

## Nhiệm vụ 5. Đo thời gian

```asm
    li   a7, 30
    ecall
    mv   s8, a0

    la   a0, work
    mv   a1, s1
    jal  bubble_sort

    li   a7, 30
    ecall
    sub  s8, a0, s8
```

**Giải thích**
- ecall 30 trả về thời gian hiện tại tính bằng ms (32 bit thấp ở `a0`).
- `mv s8, a0`: phải cất vào thanh ghi `s`. Để trong `t` thì `bubble_sort` có thể ghi đè.
- `sub s8, a0, s8`: lúc sau − lúc trước = thời gian chạy.
- Không để việc đọc file, chép mảng hay in ấn nằm giữa hai lần đo.

✅ Chạy với 1000 số. RARS trên máy này chạy khoảng 2 triệu lệnh/giây, nên Bubble với 10000 số có thể mất **vài phút**. Đó không phải lỗi.

---

## Nhiệm vụ 6. Đổi số thành ký tự và ghi file

**Ý tưởng:** chia cho 10 lấy số dư được chữ số **cuối**. Các chữ số ra theo thứ tự ngược, nên ghi từ cuối buffer về đầu.

```asm
    # t0 = số cần đổi, t1 = cuối buffer
    addi t1, t1, -1
    sb   zero, 0(t1)
    mv   t2, t0
digit_loop:
    li   t3, 10
    rem  t4, t2, t3
    div  t2, t2, t3
    bge  t4, zero, put_digit
    neg  t4, t4
put_digit:
    addi t4, t4, '0'
    addi t1, t1, -1
    sb   t4, 0(t1)
    bnez t2, digit_loop
```

**Giải thích**
- `sb zero`: đặt byte 0 kết thúc chuỗi trước.
- `t2` là bản chép để chia. `t0` vẫn giữ số gốc để biết có cần dấu `-`.
- `rem`: số dư, là chữ số cuối. `div`: bỏ chữ số đó đi.
- Số âm thì số dư cũng âm (−407 chia 10 dư −7). `neg t4` đổi nó thành 7.
- `addi t4, t4, '0'`: chữ số → ký tự, ngược với nhiệm vụ 3.
- `addi t1, t1, -1`: lùi con trỏ rồi mới ghi.
- `bnez` nằm ở **cuối** vòng lặp, nên số 0 vẫn in ra "0".
- Chỉ đổi dấu từng chữ số, không đổi dấu cả số, nên đúng cả với −2147483648.

**Tự viết**
- Nếu `t0 < 0`: lùi thêm 1 và ghi `'-'`.
- `save_file`: mở `result.txt` với `a1 = 1`; ghép từng số và một dấu cách vào `write_buf`; gần đầy thì ghi bằng ecall 64; cuối cùng ghi phần còn lại rồi đóng file.

✅ So `result.txt` với lệnh này:
```bash
cd ~/Documents/Assembly/Project/s04 && tr ' ' '\n' < in20.txt | sort -n
```

---

## Nhiệm vụ 7. Bốn thuật toán còn lại

Tất cả dùng chung giao diện: `a0 = mảng, a1 = n`.

### 7a. Insertion sort
Bên trái luôn đã sắp xếp. Lấy `key = a[i]`, dời các số lớn hơn sang phải, rồi chèn `key` vào.
**Nhớ:** kiểm tra `j >= 0` **trước** khi đọc `a[j]`. Xem `src6/a4_insertion.asm`.

### 7b. Selection sort
Tìm vị trí số nhỏ nhất trong phần còn lại, đổi chỗ với phần tử đầu phần đó. Bài Lab 6 của bạn tìm số lớn nhất; ở đây làm ngược lại.

### 7c. Quick sort
Chọn pivot, đưa số nhỏ hơn sang trái, rồi đệ quy hai bên. Phần khó là stack:

```asm
quick:                        # a0 = lo, a1 = hi
    bge  a0, a1, quick_ret
    addi sp, sp, -16
    sw   ra, 12(sp)
    sw   a0, 8(sp)
    sw   a1, 4(sp)
    jal  partition            # trả về a0 = p
    sw   a0, 0(sp)

    addi a1, a0, -1
    lw   a0, 8(sp)
    jal  quick                # quick(lo, p-1)

    lw   a0, 0(sp)
    addi a0, a0, 1
    lw   a1, 4(sp)
    jal  quick                # quick(p+1, hi)

    lw   ra, 12(sp)
    addi sp, sp, 16
quick_ret:
    ret
```

**Giải thích**
- `bge a0, a1`: đoạn có 0 hoặc 1 phần tử thì dừng. Thiếu dòng này, đệ quy không bao giờ dừng.
- `addi sp, sp, -16`: xin 4 ô nhớ cho `ra`, `lo`, `hi`, `p`.
- Phải lưu `p` và `hi`, vì lời gọi `quick` thứ nhất sẽ ghi đè `a0`, `a1`.
- `lw ra` rồi `addi sp, sp, 16`: trả stack đúng như lúc vào.
- Nhảy tới `quick_ret` từ dòng đầu là an toàn, vì lúc đó chưa lấy stack.

**Tự viết `partition(lo, hi)`:**
```
đổi chỗ a[(lo+hi)/2] và a[hi];  pivot = a[hi];  i = lo
với j = lo .. hi-1:  nếu a[j] < pivot: đổi chỗ a[i], a[j];  i++
đổi chỗ a[i], a[hi];  trả về i
```
`lo`, `hi` là **chỉ số**. `quick_sort` cất địa chỉ mảng vào một thanh ghi `s` để `partition` dùng; nhớ lưu và trả lại thanh ghi `s` đó.

### 7d. Heap sort
Coi mảng là cây: con của `i` là `2i+1` và `2i+2`. Trong max-heap, cha không nhỏ hơn con, nên `a[0]` lớn nhất.
```asm
    slli t1, t0, 1        # 2 * i
    addi t1, t1, 1        # con trái = 2i + 1
    bge  t1, a2, sift_end # ngoài heap: i là lá, dừng
```
**Tự viết `sift_down(a0 = mảng, a1 = i, a2 = size)`:** chọn con lớn hơn; nếu cha nhỏ hơn con thì đổi chỗ và đi xuống. Sau đó:
1. Dựng heap: gọi `sift_down` với i từ `n/2 - 1` về 0.
2. Đổi `a[0]` với phần tử cuối, giảm `size`, gọi `sift_down(0)`. Lặp lại.

| Thuật toán | Trung bình | Xấu nhất |
|---|---|---|
| Bubble, Insertion, Selection | n² | n² |
| Quick | n log n | n² |
| Heap | n log n | n log n |

✅ Cả 5 thuật toán cho cùng một `result.txt`. Thử thêm: 1 số, đã tăng dần, giảm dần, tất cả bằng nhau.

---

## Nhiệm vụ 8. Menu và kiểm tra lỗi

```
1 Bubble  2 Insertion  3 Selection  4 Quick  5 Heap  6 Mở file khác  0 Thoát
```

**Ý tưởng:** đọc lựa chọn bằng **ecall 8** (chuỗi), không dùng ecall 5. Với ecall 5, gõ chữ sẽ làm chương trình dừng vì lỗi.

```asm
    lb   t0, 0(t1)            # ký tự đầu người dùng gõ
    li   t2, '1'
    beq  t0, t2, run_bubble
```

**Tự viết:** các nhánh còn lại; ký tự thứ hai phải là `\n` (để "12" không bị hiểu là 1); chọn sai thì báo lỗi và hiện lại menu.

✅ Thử: 9, chữ `a`, "12", Enter không. Chương trình không được dừng đột ngột.

---

## Câu hỏi vấn đáp
Tự trả lời thành tiếng trước, rồi mới xem đáp án.

1. **Vì sao trừ 48?** File chứa mã ASCII, `'0'` là 48.
2. **Vì sao đọc theo khối?** Buffer nhỏ vẫn đọc được file lớn.
3. **Số bị cắt giữa hai khối thì sao?** `value` và các cờ nằm trong thanh ghi `s`, không đặt lại khi đọc khối mới.
4. **Vì sao cần hai mảng?** Để mọi thuật toán nhận cùng dữ liệu ban đầu.
5. **Vì sao Quick nhanh hơn Bubble?** Khoảng n log n so với n². Với n = 10000: cỡ trăm nghìn so với 50 triệu phép so sánh.
6. **Khi nào Quick chậm?** Khi pivot luôn nhỏ nhất hoặc lớn nhất, hoặc khi rất nhiều số bằng nhau.
7. **Vì sao phải lưu `ra`?** `jal` ghi đè `ra`. Mất nó thì không quay về được.
8. **Vì sao mỗi lần đo một khác?** ecall 30 đo thời gian thật, máy còn chạy việc khác.
9. **Vì sao hai mảng word đặt đầu `.data`?** Đầu `.data` là địa chỉ chia hết cho 4, nên `lw`/`sw` đọc ghi được.
10. **Sửa thành sắp xếp giảm dần?** Đảo điều kiện so sánh trong thuật toán (ví dụ `ble` → `bge` trong Bubble) **và** trong `check_sorted`, nếu không máy báo mảng chưa đúng thứ tự.
