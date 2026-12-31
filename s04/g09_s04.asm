# Đề tài 4: Kiểm thử các thuật toán sắp xếp (RV32, RARS 1.6)
# Đọc file số -> chọn thuật toán -> sắp xếp -> in thời gian -> ghi result.txt

.data
original:    .space 40000      # mảng gốc: 10000 word, không bao giờ sửa
work:        .space 40000      # bản sao để sắp xếp
read_buf:    .space 4096       # chứa từng khối đọc từ file
write_buf:   .space 4096       # gom ký tự trước khi ghi file
num_buf:     .space 16         # chỗ đổi một số thành chữ
file_name:   .space 256        # tên file người dùng gõ
choice:      .space 16         # lựa chọn menu người dùng gõ
result_name: .asciz "result.txt"

msg_name:    .asciz "\nNhap ten file: "
msg_open:    .asciz "Loi: khong mo duoc file.\n"
msg_read:    .asciz "Loi: khong doc duoc file.\n"
msg_format:  .asciz "Loi: file sai dinh dang.\n"
msg_empty:   .asciz "Loi: file khong co so nao.\n"
msg_many:    .asciz "Canh bao: qua 10000 so, chi lay 10000 so dau.\n"
msg_count:   .asciz "So phan tu da doc: "
msg_menu1:   .asciz "\n1 Bubble  2 Insertion  3 Selection  4 Quick  5 Heap"
msg_menu2:   .asciz "\n6 Mo file khac  0 Thoat\nChon: "
msg_choice:  .asciz "Loi: lua chon khong hop le.\n"
msg_time:    .asciz "Thoi gian sap xep (ms): "
msg_wrong:   .asciz "Loi: mang chua dung thu tu.\n"
msg_saved:   .asciz "Da ghi ket qua vao result.txt\n"
msg_save:    .asciz "Loi: khong ghi duoc result.txt\n"
newline:     .asciz "\n"

.text

# === main: nhập file, hiện menu, gọi các thủ tục khác ===
# Vào: không có.  Ra: không có (thoát bằng ecall 10)
# s1 = số phần tử, s7 = lựa chọn, s8 = thời gian
main:
open_new_file:
    jal  read_name             # hỏi tên file
    la   a0, file_name
    jal  load_file             # a0 = tên file; trả về a0 = số phần tử, hoặc -1
    blt  a0, zero, open_new_file  # a0 < 0 (-1): lỗi thì hỏi lại
    mv   s1, a0                # s1 = số phần tử

    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, msg_count
    ecall
    li   a7, 1                 # syscall 1: in số nguyên
    mv   a0, s1                # a0 = s1 = số phần tử cần in
    ecall
    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, newline
    ecall

# -- hiện menu và đọc lựa chọn
menu:
    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, msg_menu1
    ecall
    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, msg_menu2
    ecall
    li   a7, 8                 # syscall 8: đọc chuỗi gõ từ bàn phím
    la   a0, choice
    li   a1, 16
    ecall

# -- kiểm tra lựa chọn: đúng một ký tự từ '0' đến '6'
    la   t1, choice            # t1 = địa chỉ chuỗi vừa gõ
    lb   t2, 1(t1)             # t2 = ký tự thứ hai, phải là Enter
    li   t3, '\n'              # t3 = ký tự Enter
    bne  t2, t3, bad_choice    # t2 khác t3 (Enter): gõ thừa, báo lỗi
    lb   s7, 0(t1)             # s7 = lựa chọn (ký tự đầu người dùng gõ)
    li   t2, '0'
    beq  s7, t2, exit_program  # s7 = lựa chọn, t2 = '0': bằng thì thoát
    blt  s7, t2, bad_choice    # s7 < '0': không hợp lệ
    li   t2, '6'
    beq  s7, t2, open_new_file # s7 = lựa chọn, t2 = '6': mở file khác
    blt  t2, s7, bad_choice    # t2 = '6' < s7 = lựa chọn: không hợp lệ

# -- chép mảng gốc rồi bắt đầu bấm giờ
    la   a0, original          # a0 = mảng nguồn
    la   a1, work              # a1 = mảng đích
    mv   a2, s1                # a2 = n (số phần tử)
    jal  copy_array

    li   a7, 30                # syscall 30: lấy giờ hiện tại (ms)
    ecall
    mv   s8, a0                # s8 = thời điểm bắt đầu

    la   a0, work              # a0 = mảng; tham số chung cho cả 5 thuật toán
    mv   a1, s1                # a1 = n = s1
    li   t2, '1'
    beq  s7, t2, run_bubble    # s7 = lựa chọn, t2 = '1': bubble
    li   t2, '2'
    beq  s7, t2, run_insertion # s7 = lựa chọn, t2 = '2': insertion
    li   t2, '3'
    beq  s7, t2, run_selection # s7 = lựa chọn, t2 = '3': selection
    li   t2, '4'
    beq  s7, t2, run_quick     # s7 = lựa chọn, t2 = '4': quick
    j    run_heap              # còn lại là '5': heap

run_bubble:
    jal  bubble_sort
    j    sort_done
run_insertion:
    jal  insertion_sort
    j    sort_done
run_selection:
    jal  selection_sort
    j    sort_done
run_quick:
    jal  quick_sort
    j    sort_done
run_heap:
    jal  heap_sort

# -- dừng giờ, kiểm tra, in thời gian, ghi file
sort_done:
    li   a7, 30                # syscall 30: lấy giờ hiện tại (ms)
    ecall
    sub  s8, a0, s8            # s8 = lúc sau (a0) - lúc trước (s8)

    la   a0, work              # a0 = mảng đã sắp xếp
    mv   a1, s1                # a1 = n
    jal  check_sorted
    beq  a0, zero, not_sorted  # a0 = 1 đúng thứ tự, 0 sai

    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, msg_time
    ecall
    li   a7, 1                 # syscall 1: in số nguyên
    mv   a0, s8                # a0 = s8 = thời gian (ms)
    ecall
    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, newline
    ecall

    la   a0, work              # a0 = mảng cần ghi
    mv   a1, s1                # a1 = n
    jal  save_file
    j    menu

# -- các nhánh báo lỗi và thoát
not_sorted:
    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, msg_wrong
    ecall
    j    menu
bad_choice:
    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, msg_choice
    ecall
    j    menu
exit_program:
    li   a7, 10                # syscall 10: kết thúc chương trình
    ecall

# === read_name: hỏi tên file và bỏ ký tự xuống dòng ===
# Vào: không có.  Ra: chuỗi tên file nằm trong file_name
read_name:
    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, msg_name
    ecall

    li   a7, 8                 # syscall 8: đọc chuỗi gõ từ bàn phím
    la   a0, file_name
    li   a1, 256
    ecall

    la   t0, file_name         # t0 = địa chỉ ký tự đang xét
strip:
    lb   t1, 0(t0)             # t1 = ký tự đang xét
    beq  t1, zero, strip_end   # t1 = 0: hết chuỗi
    li   t2, '\n'              # t2 = ký tự Enter
    beq  t1, t2, cut           # t1 = ký tự, t2 = Enter: gặp thì cắt
    addi t0, t0, 1             # t0 sang ký tự kế
    j    strip
cut:
    sb   zero, 0(t0)           # ghi 0 đè lên Enter (t0 = chỗ Enter)
strip_end:
    ret

# === load_file: đọc file theo khối 4096 byte, tách số vào original ===
# Vào: a0 = tên file.  Ra: a0 = số phần tử, hoặc -1 nếu lỗi
# s0 = fd        s1 = số phần tử    s2 = value       s3 = cờ số âm
# s4 = đang trong số   s5 = byte còn lại   s6 = ký tự đang xét
# s7 = cờ báo có hơn 10000 số
load_file:
    addi sp, sp, -32           # cất các thanh ghi s sẽ dùng
    sw   s0, 0(sp)             # cất s0 cũ (sắp dùng s0 = fd)
    sw   s1, 4(sp)             # cất s1 cũ (sắp dùng s1 = số phần tử)
    sw   s2, 8(sp)             # cất s2 cũ (sắp dùng s2 = value)
    sw   s3, 12(sp)            # cất s3 cũ (sắp dùng s3 = cờ số âm)
    sw   s4, 16(sp)            # cất s4 cũ (sắp dùng s4 = đang trong số)
    sw   s5, 20(sp)            # cất s5 cũ (sắp dùng s5 = byte còn lại)
    sw   s6, 24(sp)            # cất s6 cũ (sắp dùng s6 = địa chỉ ký tự)
    sw   s7, 28(sp)            # cất s7 cũ (sắp dùng s7 = cờ quá 10000)

# -- mở file và đặt trạng thái ban đầu (chỉ đặt một lần)
    li   a7, 1024              # syscall 1024: mở file
    li   a1, 0                 # a1 = 0: mở để đọc (a0 đã là tên file)
    ecall
    mv   s0, a0                # s0 = fd (số hiệu file)
    blt  s0, zero, open_error  # s0 = fd < 0: mở thất bại
    li   s1, 0                 # s1 = số phần tử
    li   s2, 0                 # s2 = value (số đang đọc dở)
    li   s3, 0                 # s3 = cờ số âm
    li   s4, 0                 # s4 = cờ đang trong số
    li   s7, 0                 # s7 = cờ có hơn 10000 số

# -- đọc một khối
read_block:
    li   a7, 63                # syscall 63: đọc file
    mv   a0, s0                # a0 = fd
    la   a1, read_buf          # a1 = nơi chứa khối đọc được
    li   a2, 4096              # a2 = số byte tối đa một lần đọc
    ecall
    blt  a0, zero, read_error  # a0 = số byte đọc được, âm là lỗi
    beq  a0, zero, read_done   # a0 = số byte đọc được, 0 = hết file
    mv   s5, a0                # s5 = số byte còn lại trong khối
    la   s6, read_buf          # s6 = địa chỉ ký tự đang xét

# -- xét từng ký tự: chữ số thì cộng dồn vào value
next_char:
    beq  s5, zero, read_block  # s5 = 0: hết khối, giữ nguyên s2, s3, s4
    lb   t0, 0(s6)             # t0 = ký tự đang xét
    li   t1, '0'               # t1 = '0'
    blt  t0, t1, not_digit     # t0 = ký tự < '0': không phải chữ số
    li   t1, '9'               # t1 = '9'
    blt  t1, t0, not_digit     # t1 = '9' < t0 = ký tự: không phải chữ số

    addi t0, t0, -48           # t0 = giá trị chữ số (48 = '0')
    li   t1, 10                # t1 = 10
    mul  s2, s2, t1            # s2 = value * 10
    add  s2, s2, t0            # value (s2) += chữ số (t0)
    li   s4, 1                 # s4 = 1: đang trong số
    j    advance

# -- không phải chữ số: dấu '-', dấu phân cách hoặc ký tự lạ
not_digit:
    li   t1, '-'
    beq  t0, t1, minus_sign    # t0 = ký tự, t1 = '-': dấu âm
    li   t1, ' '
    beq  t0, t1, separator     # t0 = ký tự, t1 = dấu cách: phân cách
    li   t1, '\n'
    beq  t0, t1, separator     # t0 = ký tự, t1 = xuống dòng: phân cách
    li   t1, 13                # 13 = ký tự CR (file Windows)
    beq  t0, t1, separator     # t0 = ký tự, t1 = CR: phân cách
    li   t1, 9                 # 9 = ký tự tab
    beq  t0, t1, separator     # t0 = ký tự, t1 = tab: phân cách
    j    format_error          # ký tự lạ: file sai định dạng

minus_sign:
    bnez s4, format_error      # s4 = 1: '-' nằm sau chữ số là sai
    bnez s3, format_error      # s3 = 1: hai dấu '-' là sai
    li   s3, 1                 # s3 = 1: số này âm
    j    advance

# -- gặp dấu phân cách: lưu số vừa đọc xong
separator:
    bnez s4, store             # s4 = 1: có số vừa đọc xong, lưu lại
    bnez s3, format_error      # s3 = 1 mà không có số: '-' đứng một mình
    j    advance
store:
    li   t1, 10000             # t1 = 10000 = giới hạn số phần tử
    bge  s1, t1, too_many      # s1 = số phần tử, t1 = 10000: đầy thì bỏ
    beq  s3, zero, store_value # s3 = 0: số dương, khỏi đổi dấu
    neg  s2, s2                # s2 = -value
store_value:
    slli t2, s1, 2             # t2 = s1 * 4 (s1 = số phần tử đã lưu)
    la   t3, original          # t3 = địa chỉ mảng original
    add  t2, t3, t2            # t2 = địa chỉ original[s1]
    sw   s2, 0(t2)             # original[s1] = s2 (value)
    addi s1, s1, 1             # s1 = số phần tử + 1
    j    reset
too_many:
    li   s7, 1                 # s7 = 1: nhớ để cảnh báo, bỏ số này
reset:
    li   s2, 0                 # value (s2) = 0 cho số mới
    li   s3, 0                 # s3 = 0: xóa cờ âm
    li   s4, 0                 # s4 = 0: không còn trong số

advance:
    addi s6, s6, 1             # s6 = địa chỉ: sang ký tự kế tiếp
    addi s5, s5, -1            # s5 = byte còn lại, bớt 1
    j    next_char

# -- hết file: lưu nốt số cuối (file không có dấu cách ở cuối)
read_done:
    bnez s4, store_last        # s4 = 1: còn số cuối chưa lưu
    bnez s3, format_error      # s3 = 1 mà không có số: '-' đứng một mình
    j    finish
store_last:
    li   t1, 10000             # t1 = 10000 = giới hạn số phần tử
    bge  s1, t1, last_too_many # s1 = số phần tử, t1 = 10000: đầy thì bỏ
    beq  s3, zero, store_last_value  # s3 = 0: số dương, khỏi đổi dấu
    neg  s2, s2                # s2 = -value
store_last_value:
    slli t2, s1, 2             # t2 = s1 * 4 (s1 = số phần tử đã lưu)
    la   t3, original          # t3 = địa chỉ mảng original
    add  t2, t3, t2            # t2 = địa chỉ original[s1]
    sw   s2, 0(t2)             # original[s1] = s2 (value)
    addi s1, s1, 1             # s1 = số phần tử + 1
    j    finish
last_too_many:
    li   s7, 1                 # s7 = 1: nhớ để cảnh báo

# -- đóng file, kiểm tra file rỗng, cảnh báo
finish:
    li   a7, 57                # syscall 57: đóng file
    mv   a0, s0                # a0 = s0 = fd
    ecall
    beq  s1, zero, empty_error # s1 = số phần tử = 0: file rỗng
    beq  s7, zero, load_ok     # s7 = 0: không quá 10000, khỏi cảnh báo
    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, msg_many
    ecall
load_ok:
    mv   a0, s1                # trả về a0 = s1 = số phần tử
    j    load_return

# -- các lỗi: in thông báo, trả về -1
open_error:
    la   a0, msg_open
    j    load_fail
read_error:
    la   t4, msg_read          # t4 = câu báo lỗi, in sau khi đóng file
    j    close_and_fail
format_error:
    la   t4, msg_format        # t4 = câu báo lỗi, in sau khi đóng file
close_and_fail:
    li   a7, 57                # syscall 57: đóng file (có lỗi vẫn phải đóng)
    mv   a0, s0                # a0 = s0 = fd
    ecall
    mv   a0, t4                # a0 = t4 = câu báo lỗi
    j    load_fail
empty_error:
    la   a0, msg_empty
load_fail:
    li   a7, 4                 # syscall 4: in chuỗi
    ecall
    li   a0, -1                # trả về a0 = -1: lỗi

# -- trả lại các thanh ghi s
load_return:
    lw   s0, 0(sp)             # trả lại s0 cũ
    lw   s1, 4(sp)             # trả lại s1 cũ (số phần tử đã nằm ở a0)
    lw   s2, 8(sp)             # trả lại s2 cũ
    lw   s3, 12(sp)            # trả lại s3 cũ
    lw   s4, 16(sp)            # trả lại s4 cũ
    lw   s5, 20(sp)            # trả lại s5 cũ
    lw   s6, 24(sp)            # trả lại s6 cũ
    lw   s7, 28(sp)            # trả lại s7 cũ
    addi sp, sp, 32
    ret

# === copy_array: chép n số từ mảng nguồn sang mảng đích ===
# Vào: a0 = nguồn, a1 = đích, a2 = n.  Ra: không có
copy_array:
    beq  a2, zero, copy_end    # a2 = số phần tử còn phải chép, 0 thì xong
    lw   t0, 0(a0)             # t0 = số đang chép, lấy từ nguồn (a0)
    sw   t0, 0(a1)             # ghi t0 vào đích (a1)
    addi a0, a0, 4             # a0 = địa chỉ nguồn, mỗi số 4 byte
    addi a1, a1, 4             # a1 = địa chỉ đích
    addi a2, a2, -1            # a2 = còn lại, bớt 1
    j    copy_array
copy_end:
    ret

# === bubble_sort: đổi chỗ hai số kề nhau nếu sai thứ tự ===
# Vào: a0 = mảng, a1 = n.  Ra: mảng tăng dần
# t3 = end, t4 = j, t5 = cờ swapped, t0 = địa chỉ a[j]
bubble_sort:
    addi t3, a1, -1            # t3 = end = n - 1 (a1 = n)
bubble_outer:
    bge  zero, t3, bubble_end  # t3 = end <= 0: đã xong
    li   t5, 0                 # t5 = cờ swapped = 0: lượt này chưa đổi
    li   t4, 0                 # t4 = j = 0
    mv   t0, a0                # t0 = địa chỉ a[j] (a0 = mảng)
bubble_inner:
    bge  t4, t3, bubble_next   # t4 = j, t3 = end: hết lượt
    lw   t1, 0(t0)             # t1 = a[j]
    lw   t2, 4(t0)             # t2 = a[j+1]
    ble  t1, t2, no_swap       # t1 = a[j], t2 = a[j+1]: đúng thứ tự thì thôi
    sw   t2, 0(t0)             # a[j] = t2
    sw   t1, 4(t0)             # a[j+1] = t1
    li   t5, 1                 # t5 = 1: có đổi chỗ
no_swap:
    addi t4, t4, 1             # t4 = j + 1
    addi t0, t0, 4             # t0 = địa chỉ a[j] kế tiếp
    j    bubble_inner
bubble_next:
    beq  t5, zero, bubble_end  # t5 = swapped = 0, không đổi lần nào: đã xong
    addi t3, t3, -1            # t3 = end - 1
    j    bubble_outer
bubble_end:
    ret

# === insertion_sort: chèn từng số vào phần bên trái đã sắp xếp ===
# Vào: a0 = mảng, a1 = n.  Ra: mảng tăng dần
# t0 = i, t1 = j, t2 = key, t3 = địa chỉ, t4 = a[j]
insertion_sort:
    li   t0, 1                 # t0 = i = 1
insert_outer:
    bge  t0, a1, insert_end    # t0 = i, a1 = n: hết mảng thì xong
    slli t3, t0, 2             # t3 = i * 4
    add  t3, a0, t3            # t3 = địa chỉ a[i]
    lw   t2, 0(t3)             # t2 = key = a[i]
    addi t1, t0, -1            # t1 = j = i - 1
insert_shift:
    blt  t1, zero, insert_key  # t1 = j < 0: hết chỗ dời (không đọc a[j])
    slli t3, t1, 2             # t3 = j * 4
    add  t3, a0, t3            # t3 = địa chỉ a[j]
    lw   t4, 0(t3)             # t4 = a[j]
    ble  t4, t2, insert_key    # t4 = a[j], t2 = key: không lớn hơn thì chèn
    sw   t4, 4(t3)             # a[j+1] = t4: dời a[j] sang phải một ô
    addi t1, t1, -1            # t1 = j - 1
    j    insert_shift
insert_key:
    addi t3, t1, 1             # t3 = j + 1 = chỗ trống (t1 = j)
    slli t3, t3, 2             # t3 = (j + 1) * 4
    add  t3, a0, t3            # t3 = địa chỉ a[j+1]
    sw   t2, 0(t3)             # a[j+1] = t2 (key)
    addi t0, t0, 1             # t0 = i + 1
    j    insert_outer
insert_end:
    ret

# === selection_sort: tìm số nhỏ nhất, đưa về đầu đoạn còn lại ===
# Vào: a0 = mảng, a1 = n.  Ra: mảng tăng dần
# t0 = i, t1 = min, t2 = j, t3 = a[min], t4 = địa chỉ, t5 = a[j]
selection_sort:
    li   t0, 0                 # t0 = i = 0
    addi t6, a1, -1            # t6 = n - 1
select_outer:
    bge  t0, t6, select_end    # t0 = i, t6 = n - 1: xong
    mv   t1, t0                # t1 = min = i
    slli t4, t0, 2             # t4 = i * 4
    add  t4, a0, t4            # t4 = địa chỉ a[i]
    lw   t3, 0(t4)             # t3 = a[min]
    addi t2, t0, 1             # t2 = j = i + 1
select_inner:
    bge  t2, a1, select_swap   # t2 = j, a1 = n: tìm hết thì đổi chỗ
    slli t4, t2, 2             # t4 = j * 4
    add  t4, a0, t4            # t4 = địa chỉ a[j]
    lw   t5, 0(t4)             # t5 = a[j]
    bge  t5, t3, select_next   # t5 = a[j], t3 = a[min]: không nhỏ hơn thì bỏ qua
    mv   t1, t2                # t1 = min = j: tìm được số nhỏ hơn
    mv   t3, t5                # t3 = a[min] mới
select_next:
    addi t2, t2, 1             # t2 = j + 1
    j    select_inner

# -- đổi chỗ a[i] với số nhỏ nhất
select_swap:
    slli t4, t0, 2             # t4 = i * 4 (t0 = i)
    add  t4, a0, t4            # t4 = địa chỉ a[i]
    lw   t5, 0(t4)             # t5 = a[i]
    sw   t3, 0(t4)             # a[i] = t3 = số nhỏ nhất
    slli t4, t1, 2             # t4 = min * 4 (t1 = min)
    add  t4, a0, t4            # t4 = địa chỉ a[min]
    sw   t5, 0(t4)             # a[min] = t5 = a[i] cũ
    addi t0, t0, 1             # t0 = i + 1
    j    select_outer
select_end:
    ret

# === quick_sort: sắp xếp nhanh, gọi thủ tục đệ quy quick ===
# Vào: a0 = mảng, a1 = n.  Ra: mảng tăng dần
# s0 = địa chỉ mảng (giữ suốt quá trình đệ quy)
quick_sort:
    addi sp, sp, -16
    sw   ra, 12(sp)            # cất địa chỉ quay về
    sw   s0, 8(sp)             # cất s0 cũ
    mv   s0, a0                # s0 = địa chỉ mảng
    li   a0, 0                 # a0 = lo = 0
    addi a1, a1, -1            # a1 = hi = n - 1
    jal  quick
    lw   ra, 12(sp)            # lấy lại ra
    lw   s0, 8(sp)             # trả lại s0 cũ
    addi sp, sp, 16
    ret

# === quick: sắp xếp đoạn a[lo..hi] bằng đệ quy ===
# Vào: a0 = lo, a1 = hi, s0 = địa chỉ mảng.  Ra: đoạn tăng dần
quick:
    bge  a0, a1, quick_ret     # a0 = lo, a1 = hi: còn <= 1 số thì dừng
    addi sp, sp, -16
    sw   ra, 12(sp)            # cất ra
    sw   a0, 8(sp)             # cất lo
    sw   a1, 4(sp)             # cất hi

    mv   a2, a1                # a2 = hi; chuẩn bị partition(mảng, lo, hi)
    mv   a1, a0                # a1 = lo
    mv   a0, s0                # a0 = s0 = mảng
    jal  partition             # trả về a0 = p (vị trí pivot)
    sw   a0, 0(sp)             # cất p

    addi a1, a0, -1            # a1 = p - 1 (a0 đang là p) = hi mới
    lw   a0, 8(sp)             # a0 = lo
    jal  quick                 # quick(lo, p-1)

    lw   a0, 0(sp)             # a0 = p
    addi a0, a0, 1             # a0 = p + 1 = lo mới
    lw   a1, 4(sp)             # a1 = hi
    jal  quick                 # quick(p+1, hi)

    lw   ra, 12(sp)            # lấy lại ra
    addi sp, sp, 16
quick_ret:
    ret

# === partition: chia đoạn quanh pivot (Lomuto, pivot ở giữa) ===
# Vào: a0 = mảng, a1 = lo, a2 = hi.  Ra: a0 = vị trí cuối của pivot
# t2 = pivot, t3 = i, t4 = j
partition:
    sub  t0, a2, a1            # t0 = hi - lo (mid = lo + (hi - lo) / 2)
    srli t0, t0, 1             # t0 = (hi - lo) / 2
    add  t0, a1, t0            # t0 = mid
    slli t0, t0, 2             # t0 = mid * 4
    add  t0, a0, t0            # t0 = địa chỉ a[mid]
    slli t1, a2, 2             # t1 = hi * 4
    add  t1, a0, t1            # t1 = địa chỉ a[hi]
    lw   t2, 0(t0)             # t2 = pivot = a[mid]
    lw   t3, 0(t1)             # t3 = a[hi] (giữ tạm)
    sw   t3, 0(t0)             # đổi chỗ a[mid] và a[hi]: a[mid] = t3
    sw   t2, 0(t1)             # a[hi] = t2 (pivot)

    mv   t3, a1                # t3 = i = lo
    mv   t4, a1                # t4 = j = lo
part_loop:
    bge  t4, a2, part_end      # t4 = j, a2 = hi: duyệt xong
    slli t0, t4, 2             # t0 = j * 4
    add  t0, a0, t0            # t0 = địa chỉ a[j]
    lw   t5, 0(t0)             # t5 = a[j]
    bge  t5, t2, part_next     # t5 = a[j], t2 = pivot: không nhỏ hơn thì bỏ qua
    slli t1, t3, 2             # t1 = i * 4 (t3 = i)
    add  t1, a0, t1            # t1 = địa chỉ a[i]
    lw   t6, 0(t1)             # t6 = a[i]; đổi chỗ a[i] và a[j]
    sw   t5, 0(t1)             # a[i] = t5 (a[j] cũ)
    sw   t6, 0(t0)             # a[j] = t6 (a[i] cũ)
    addi t3, t3, 1             # t3 = i + 1
part_next:
    addi t4, t4, 1             # t4 = j + 1
    j    part_loop

# -- đưa pivot vào giữa hai phần
part_end:
    slli t0, t3, 2             # t0 = i * 4 (t3 = i)
    add  t0, a0, t0            # t0 = địa chỉ a[i]
    slli t1, a2, 2             # t1 = hi * 4
    add  t1, a0, t1            # t1 = địa chỉ a[hi]
    lw   t5, 0(t0)             # t5 = a[i]; đổi chỗ: pivot về đúng chỗ
    sw   t2, 0(t0)             # a[i] = t2 (pivot)
    sw   t5, 0(t1)             # a[hi] = t5 (a[i] cũ)
    mv   a0, t3                # trả về a0 = i = vị trí pivot
    ret

# === heap_sort: dựng max-heap rồi lần lượt đưa số lớn nhất về cuối ===
# Vào: a0 = mảng, a1 = n.  Ra: mảng tăng dần
# s0 = mảng, s1 = n, s2 = i (dựng heap) hoặc end (rút số)
heap_sort:
    addi sp, sp, -16
    sw   ra, 12(sp)            # cất ra
    sw   s0, 8(sp)             # cất s0 cũ
    sw   s1, 4(sp)             # cất s1 cũ
    sw   s2, 0(sp)             # cất s2 cũ
    mv   s0, a0                # s0 = mảng
    mv   s1, a1                # s1 = n

    srli s2, s1, 1             # s2 = n / 2
    addi s2, s2, -1            # s2 = i = n/2 - 1
build_heap:
    blt  s2, zero, build_done  # s2 = i < 0: dựng heap xong
    mv   a0, s0                # a0 = mảng
    mv   a1, s2                # a1 = i
    mv   a2, s1                # a2 = size = n
    jal  sift_down             # sift_down(i, n)
    addi s2, s2, -1            # s2 = i - 1
    j    build_heap

# -- rút số lớn nhất về cuối, lặp lại
build_done:
    addi s2, s1, -1            # s2 = end = n - 1
extract_max:
    bge  zero, s2, heap_end    # s2 = end <= 0: xong
    lw   t0, 0(s0)             # t0 = a[0], số lớn nhất
    slli t1, s2, 2             # t1 = end * 4
    add  t1, s0, t1            # t1 = địa chỉ a[end]
    lw   t2, 0(t1)             # t2 = a[end]
    sw   t2, 0(s0)             # đổi chỗ a[0] và a[end]: a[0] = t2
    sw   t0, 0(t1)             # a[end] = t0 (số lớn nhất)
    mv   a0, s0                # a0 = mảng
    li   a1, 0                 # a1 = i = 0
    mv   a2, s2                # a2 = size = end
    jal  sift_down             # sift_down(0, end)
    addi s2, s2, -1            # s2 = end - 1
    j    extract_max

heap_end:
    lw   ra, 12(sp)            # lấy lại ra
    lw   s0, 8(sp)             # trả lại s0 cũ
    lw   s1, 4(sp)             # trả lại s1 cũ
    lw   s2, 0(sp)             # trả lại s2 cũ
    addi sp, sp, 16
    ret

# === sift_down: đẩy a[i] xuống cho đúng max-heap ===
# Vào: a0 = mảng, a1 = i, a2 = size.  Ra: khôi phục max-heap
# t0 = i, t1 = c (con lớn hơn), t2 = địa chỉ a[c], t3 = a[c]
sift_down:
    mv   t0, a1                # t0 = i (a1 = i)
sift_loop:
    slli t1, t0, 1             # t1 = 2 * i (t0 = i)
    addi t1, t1, 1             # t1 = c = con trái = 2i + 1
    bge  t1, a2, sift_end      # t1 = c, a2 = size: ngoài heap, i là lá, dừng
    slli t2, t1, 2             # t2 = c * 4
    add  t2, a0, t2            # t2 = địa chỉ a[c]
    lw   t3, 0(t2)             # t3 = a[c]

    addi t4, t1, 1             # t4 = con phải = c + 1
    bge  t4, a2, compare       # t4 = con phải, a2 = size: không có con phải
    lw   t5, 4(t2)             # t5 = a[con phải]
    ble  t5, t3, compare       # t5 = con phải, t3 = con trái: phải <= trái thì giữ trái
    mv   t1, t4                # t1 = c = con phải vì lớn hơn
    addi t2, t2, 4             # t2 = địa chỉ a[c] mới
    mv   t3, t5                # t3 = a[c] mới

compare:
    slli t4, t0, 2             # t4 = i * 4 (t0 = i)
    add  t4, a0, t4            # t4 = địa chỉ a[i]
    lw   t5, 0(t4)             # t5 = a[i]
    bge  t5, t3, sift_end      # t5 = a[i] (cha), t3 = a[c] (con): cha >= con: xong
    sw   t3, 0(t4)             # a[i] = t3: đổi chỗ cha và con
    sw   t5, 0(t2)             # a[c] = t5
    mv   t0, t1                # t0 = i = c: đi xuống con
    j    sift_loop
sift_end:
    ret

# === check_sorted: kiểm tra mảng đã tăng dần chưa ===
# Vào: a0 = mảng, a1 = n.  Ra: a0 = 1 nếu đúng, 0 nếu sai
check_sorted:
    li   t0, 1                 # t0 = chỉ số phần tử sau của cặp
check_loop:
    bge  t0, a1, check_yes     # t0 >= a1 = n: đã xét hết các cặp
    lw   t1, 0(a0)             # t1 = số đứng trước (a0 = địa chỉ)
    lw   t2, 4(a0)             # t2 = số đứng sau
    blt  t2, t1, check_no      # t2 = số sau < t1 = số trước: sai thứ tự
    addi a0, a0, 4             # a0 sang cặp kế
    addi t0, t0, 1             # t0 + 1
    j    check_loop
check_yes:
    li   a0, 1                 # trả về a0 = 1: đúng
    ret
check_no:
    li   a0, 0                 # trả về a0 = 0: sai
    ret

# === int_to_text: đổi một số thành chuỗi ký tự ===
# Vào: a0 = số, a1 = cuối buffer.  Ra: a0 = địa chỉ đầu chuỗi
int_to_text:
    mv   t0, a0                # t0 = số cần đổi
    mv   t1, a1                # t1 = cuối buffer
    addi t1, t1, -1            # t1 lùi 1 ô (ghi chữ từ phải sang trái)
    sb   zero, 0(t1)           # ghi 0 kết thúc chuỗi
    mv   t2, t0                # t2 = phần còn phải chia
digit_loop:
    li   t3, 10                # t3 = 10
    rem  t4, t2, t3            # t4 = chữ số cuối, âm nếu số âm
    div  t2, t2, t3            # t2 = thương, bỏ chữ số cuối
    bge  t4, zero, put_digit   # t4 = chữ số >= 0: ghi luôn
    neg  t4, t4                # t4 đổi chữ số âm thành dương
put_digit:
    addi t4, t4, '0'           # t4 = mã ký tự của chữ số
    addi t1, t1, -1            # t1 lùi 1 ô
    sb   t4, 0(t1)             # ghi ký tự t4 vào t1
    bnez t2, digit_loop        # t2 = thương, khác 0 thì chia tiếp

    bge  t0, zero, text_done   # t0 = số gốc >= 0: không cần dấu '-'
    addi t1, t1, -1            # t1 lùi 1: số âm, thêm dấu '-' phía trước
    li   t3, '-'               # t3 = ký tự '-'
    sb   t3, 0(t1)             # ghi '-' vào t1
text_done:
    mv   a0, t1                # trả về a0 = t1 = đầu chuỗi
    ret

# === save_file: ghi mảng ra result.txt ===
# Vào: a0 = mảng, a1 = n.  Ra: không có (báo lỗi nếu không mở được)
# s0 = địa chỉ số đang ghi, s1 = số còn lại, s2 = fd
# s3 = số byte đang có trong write_buf
save_file:
    addi sp, sp, -32
    sw   ra, 16(sp)            # cất ra
    sw   s0, 0(sp)             # cất s0 cũ
    sw   s1, 4(sp)             # cất s1 cũ
    sw   s2, 8(sp)             # cất s2 cũ
    sw   s3, 12(sp)            # cất s3 cũ
    mv   s0, a0                # s0 = địa chỉ số đang ghi (đầu mảng)
    mv   s1, a1                # s1 = số còn lại = n

    li   a7, 1024              # syscall 1024: mở file
    la   a0, result_name
    li   a1, 1                 # a1 = 1: mở để ghi
    ecall
    mv   s2, a0                # s2 = fd
    blt  s2, zero, save_error  # s2 = fd < 0: không mở được
    li   s3, 0                 # s3 = số byte đang có trong write_buf

# -- đổi từng số thành chữ
save_next:
    beq  s1, zero, save_rest   # s1 = số còn lại = 0: ghi nốt rồi đóng
    lw   a0, 0(s0)             # a0 = số cần ghi (s0 = địa chỉ)
    la   a1, num_buf           # a1 = num_buf
    addi a1, a1, 16            # a1 = cuối num_buf
    jal  int_to_text           # a0 = đầu chuỗi

    la   t0, write_buf         # t0 = địa chỉ write_buf
    add  t0, t0, s3            # t0 = chỗ trống trong write_buf (s3 byte)
append:
    lb   t1, 0(a0)             # t1 = ký tự (a0 = chỗ đang đọc chuỗi)
    beq  t1, zero, append_space  # t1 = 0: hết chuỗi
    sb   t1, 0(t0)             # chép ký tự t1 vào write_buf (t0)
    addi a0, a0, 1             # a0 sang ký tự kế
    addi t0, t0, 1             # t0 sang ô trống kế
    addi s3, s3, 1             # s3 = số byte + 1
    j    append
append_space:
    li   t1, ' '               # t1 = dấu cách
    sb   t1, 0(t0)             # ghi dấu cách sau số
    addi s3, s3, 1             # s3 = số byte + 1
    addi s0, s0, 4             # s0 sang số kế
    addi s1, s1, -1            # s1 = số còn lại - 1

# -- gần đầy thì ghi ra file
    li   t1, 4080              # t1 = 4080; một số dài nhất 12 byte
    blt  s3, t1, save_next     # s3 = số byte < t1 = 4080: chưa đầy
    li   a7, 64                # syscall 64: ghi file
    mv   a0, s2                # a0 = s2 = fd
    la   a1, write_buf         # a1 = dữ liệu cần ghi
    mv   a2, s3                # a2 = s3 = số byte cần ghi
    ecall
    li   s3, 0                 # s3 = 0: write_buf trống lại
    j    save_next

# -- ghi phần còn lại rồi đóng file
save_rest:
    li   a7, 64                # syscall 64: ghi file
    mv   a0, s2                # a0 = s2 = fd
    la   a1, write_buf         # a1 = dữ liệu cần ghi
    mv   a2, s3                # a2 = s3 = số byte còn lại
    ecall
    li   a7, 57                # syscall 57: đóng file
    mv   a0, s2                # a0 = s2 = fd
    ecall
    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, msg_saved
    ecall
    j    save_return
save_error:
    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, msg_save
    ecall

save_return:
    lw   ra, 16(sp)            # lấy lại ra
    lw   s0, 0(sp)             # trả lại s0 cũ
    lw   s1, 4(sp)             # trả lại s1 cũ
    lw   s2, 8(sp)             # trả lại s2 cũ
    lw   s3, 12(sp)            # trả lại s3 cũ
    addi sp, sp, 32
    ret
