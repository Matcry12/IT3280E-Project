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
    jal  load_file             # a0 = số phần tử, hoặc -1
    blt  a0, zero, open_new_file # lỗi thì hỏi lại
    mv   s1, a0

    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, msg_count
    ecall
    li   a7, 1                 # syscall 1: in số nguyên
    mv   a0, s1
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
    la   t1, choice
    lb   t2, 1(t1)             # ký tự thứ hai phải là Enter
    li   t3, '\n'
    bne  t2, t3, bad_choice
    lb   s7, 0(t1)             # ký tự đầu người dùng gõ
    li   t2, '0'
    beq  s7, t2, exit_program
    blt  s7, t2, bad_choice
    li   t2, '6'
    beq  s7, t2, open_new_file
    blt  t2, s7, bad_choice

# -- chép mảng gốc rồi bắt đầu bấm giờ
    la   a0, original
    la   a1, work
    mv   a2, s1
    jal  copy_array

    li   a7, 30                # syscall 30: lấy giờ hiện tại (ms)
    ecall
    mv   s8, a0                # thời điểm bắt đầu

    la   a0, work              # tham số chung cho cả 5 thuật toán
    mv   a1, s1
    li   t2, '1'
    beq  s7, t2, run_bubble
    li   t2, '2'
    beq  s7, t2, run_insertion
    li   t2, '3'
    beq  s7, t2, run_selection
    li   t2, '4'
    beq  s7, t2, run_quick
    j    run_heap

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
    sub  s8, a0, s8            # lúc sau - lúc trước

    la   a0, work
    mv   a1, s1
    jal  check_sorted
    beq  a0, zero, not_sorted

    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, msg_time
    ecall
    li   a7, 1                 # syscall 1: in số nguyên
    mv   a0, s8
    ecall
    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, newline
    ecall

    la   a0, work
    mv   a1, s1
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
    ret

# === load_file: đọc file theo khối 4096 byte, tách số vào original ===
# Vào: a0 = tên file.  Ra: a0 = số phần tử, hoặc -1 nếu lỗi
# s0 = fd        s1 = số phần tử    s2 = value       s3 = cờ số âm
# s4 = đang trong số   s5 = byte còn lại   s6 = ký tự đang xét
# s7 = cờ báo có hơn 10000 số
load_file:
    addi sp, sp, -32           # cất các thanh ghi s sẽ dùng
    sw   s0, 0(sp)
    sw   s1, 4(sp)
    sw   s2, 8(sp)
    sw   s3, 12(sp)
    sw   s4, 16(sp)
    sw   s5, 20(sp)
    sw   s6, 24(sp)
    sw   s7, 28(sp)

# -- mở file và đặt trạng thái ban đầu (chỉ đặt một lần)
    li   a7, 1024              # syscall 1024: mở file
    li   a1, 0                 # 0 = mở để đọc (a0 đã là tên file)
    ecall
    mv   s0, a0
    blt  s0, zero, open_error
    li   s1, 0
    li   s2, 0
    li   s3, 0
    li   s4, 0
    li   s7, 0

# -- đọc một khối
read_block:
    li   a7, 63                # syscall 63: đọc file
    mv   a0, s0
    la   a1, read_buf
    li   a2, 4096
    ecall
    blt  a0, zero, read_error
    beq  a0, zero, read_done   # 0 = hết file
    mv   s5, a0
    la   s6, read_buf

# -- xét từng ký tự: chữ số thì cộng dồn vào value
next_char:
    beq  s5, zero, read_block  # hết khối, giữ nguyên s2, s3, s4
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
    j    advance

# -- không phải chữ số: dấu '-', dấu phân cách hoặc ký tự lạ
not_digit:
    li   t1, '-'
    beq  t0, t1, minus_sign
    li   t1, ' '
    beq  t0, t1, separator
    li   t1, '\n'
    beq  t0, t1, separator
    li   t1, 13                # 13 = ký tự CR (file Windows)
    beq  t0, t1, separator
    li   t1, 9                 # 9 = ký tự tab
    beq  t0, t1, separator
    j    format_error

minus_sign:
    bnez s4, format_error      # '-' nằm sau chữ số là sai
    bnez s3, format_error      # hai dấu '-' là sai
    li   s3, 1
    j    advance

# -- gặp dấu phân cách: lưu số vừa đọc xong
separator:
    bnez s4, store
    bnez s3, format_error      # '-' đứng một mình
    j    advance
store:
    li   t1, 10000
    bge  s1, t1, too_many
    beq  s3, zero, store_value
    neg  s2, s2
store_value:
    slli t2, s1, 2             # t2 = count * 4
    la   t3, original
    add  t2, t3, t2
    sw   s2, 0(t2)
    addi s1, s1, 1
    j    reset
too_many:
    li   s7, 1                 # nhớ để cảnh báo, bỏ số này
reset:
    li   s2, 0
    li   s3, 0
    li   s4, 0

advance:
    addi s6, s6, 1             # sang ký tự kế tiếp
    addi s5, s5, -1
    j    next_char

# -- hết file: lưu nốt số cuối (file không có dấu cách ở cuối)
read_done:
    bnez s4, store_last
    bnez s3, format_error
    j    finish
store_last:
    li   t1, 10000
    bge  s1, t1, last_too_many
    beq  s3, zero, store_last_value
    neg  s2, s2
store_last_value:
    slli t2, s1, 2
    la   t3, original
    add  t2, t3, t2
    sw   s2, 0(t2)
    addi s1, s1, 1
    j    finish
last_too_many:
    li   s7, 1

# -- đóng file, kiểm tra file rỗng, cảnh báo
finish:
    li   a7, 57                # syscall 57: đóng file
    mv   a0, s0
    ecall
    beq  s1, zero, empty_error
    beq  s7, zero, load_ok
    li   a7, 4                 # syscall 4: in chuỗi
    la   a0, msg_many
    ecall
load_ok:
    mv   a0, s1                # trả về số phần tử
    j    load_return

# -- các lỗi: in thông báo, trả về -1
open_error:
    la   a0, msg_open
    j    load_fail
read_error:
    la   t4, msg_read
    j    close_and_fail
format_error:
    la   t4, msg_format
close_and_fail:
    li   a7, 57                # syscall 57: đóng file (có lỗi vẫn phải đóng)
    mv   a0, s0
    ecall
    mv   a0, t4
    j    load_fail
empty_error:
    la   a0, msg_empty
load_fail:
    li   a7, 4                 # syscall 4: in chuỗi
    ecall
    li   a0, -1

# -- trả lại các thanh ghi s
load_return:
    lw   s0, 0(sp)
    lw   s1, 4(sp)
    lw   s2, 8(sp)
    lw   s3, 12(sp)
    lw   s4, 16(sp)
    lw   s5, 20(sp)
    lw   s6, 24(sp)
    lw   s7, 28(sp)
    addi sp, sp, 32
    ret

# === copy_array: chép n số từ mảng nguồn sang mảng đích ===
# Vào: a0 = nguồn, a1 = đích, a2 = n.  Ra: không có
copy_array:
    beq  a2, zero, copy_end
    lw   t0, 0(a0)
    sw   t0, 0(a1)
    addi a0, a0, 4             # mỗi số 4 byte
    addi a1, a1, 4
    addi a2, a2, -1
    j    copy_array
copy_end:
    ret

# === bubble_sort: đổi chỗ hai số kề nhau nếu sai thứ tự ===
# Vào: a0 = mảng, a1 = n.  Ra: mảng tăng dần
# t3 = end, t4 = j, t5 = cờ swapped, t0 = địa chỉ a[j]
bubble_sort:
    addi t3, a1, -1            # end = n - 1
bubble_outer:
    bge  zero, t3, bubble_end
    li   t5, 0                 # lượt này chưa đổi chỗ
    li   t4, 0                 # j = 0
    mv   t0, a0
bubble_inner:
    bge  t4, t3, bubble_next
    lw   t1, 0(t0)
    lw   t2, 4(t0)
    ble  t1, t2, no_swap
    sw   t2, 0(t0)
    sw   t1, 4(t0)
    li   t5, 1
no_swap:
    addi t4, t4, 1
    addi t0, t0, 4
    j    bubble_inner
bubble_next:
    beq  t5, zero, bubble_end  # không đổi lần nào: đã xong
    addi t3, t3, -1
    j    bubble_outer
bubble_end:
    ret

# === insertion_sort: chèn từng số vào phần bên trái đã sắp xếp ===
# Vào: a0 = mảng, a1 = n.  Ra: mảng tăng dần
# t0 = i, t1 = j, t2 = key, t3 = địa chỉ, t4 = a[j]
insertion_sort:
    li   t0, 1                 # i = 1
insert_outer:
    bge  t0, a1, insert_end
    slli t3, t0, 2
    add  t3, a0, t3
    lw   t2, 0(t3)             # key = a[i]
    addi t1, t0, -1            # j = i - 1
insert_shift:
    blt  t1, zero, insert_key  # kiểm tra j >= 0 trước khi đọc a[j]
    slli t3, t1, 2
    add  t3, a0, t3
    lw   t4, 0(t3)
    ble  t4, t2, insert_key
    sw   t4, 4(t3)             # dời a[j] sang phải một ô
    addi t1, t1, -1
    j    insert_shift
insert_key:
    addi t3, t1, 1             # chỗ trống là j + 1
    slli t3, t3, 2
    add  t3, a0, t3
    sw   t2, 0(t3)
    addi t0, t0, 1
    j    insert_outer
insert_end:
    ret

# === selection_sort: tìm số nhỏ nhất, đưa về đầu đoạn còn lại ===
# Vào: a0 = mảng, a1 = n.  Ra: mảng tăng dần
# t0 = i, t1 = min, t2 = j, t3 = a[min], t4 = địa chỉ, t5 = a[j]
selection_sort:
    li   t0, 0                 # i = 0
    addi t6, a1, -1            # t6 = n - 1
select_outer:
    bge  t0, t6, select_end
    mv   t1, t0                # min = i
    slli t4, t0, 2
    add  t4, a0, t4
    lw   t3, 0(t4)
    addi t2, t0, 1             # j = i + 1
select_inner:
    bge  t2, a1, select_swap
    slli t4, t2, 2
    add  t4, a0, t4
    lw   t5, 0(t4)
    bge  t5, t3, select_next
    mv   t1, t2                # tìm được số nhỏ hơn
    mv   t3, t5
select_next:
    addi t2, t2, 1
    j    select_inner

# -- đổi chỗ a[i] với số nhỏ nhất
select_swap:
    slli t4, t0, 2
    add  t4, a0, t4
    lw   t5, 0(t4)             # t5 = a[i]
    sw   t3, 0(t4)             # a[i] = số nhỏ nhất
    slli t4, t1, 2
    add  t4, a0, t4
    sw   t5, 0(t4)             # a[min] = a[i] cũ
    addi t0, t0, 1
    j    select_outer
select_end:
    ret

# === quick_sort: sắp xếp nhanh, gọi thủ tục đệ quy quick ===
# Vào: a0 = mảng, a1 = n.  Ra: mảng tăng dần
# s0 = địa chỉ mảng (giữ suốt quá trình đệ quy)
quick_sort:
    addi sp, sp, -16
    sw   ra, 12(sp)
    sw   s0, 8(sp)
    mv   s0, a0
    li   a0, 0                 # lo = 0
    addi a1, a1, -1            # hi = n - 1
    jal  quick
    lw   ra, 12(sp)
    lw   s0, 8(sp)
    addi sp, sp, 16
    ret

# === quick: sắp xếp đoạn a[lo..hi] bằng đệ quy ===
# Vào: a0 = lo, a1 = hi, s0 = địa chỉ mảng.  Ra: đoạn tăng dần
quick:
    bge  a0, a1, quick_ret
    addi sp, sp, -16
    sw   ra, 12(sp)
    sw   a0, 8(sp)
    sw   a1, 4(sp)

    mv   a2, a1                # partition(mảng, lo, hi)
    mv   a1, a0
    mv   a0, s0
    jal  partition             # trả về a0 = p
    sw   a0, 0(sp)

    addi a1, a0, -1
    lw   a0, 8(sp)
    jal  quick                 # quick(lo, p-1)

    lw   a0, 0(sp)
    addi a0, a0, 1
    lw   a1, 4(sp)
    jal  quick                 # quick(p+1, hi)

    lw   ra, 12(sp)
    addi sp, sp, 16
quick_ret:
    ret

# === partition: chia đoạn quanh pivot (Lomuto, pivot ở giữa) ===
# Vào: a0 = mảng, a1 = lo, a2 = hi.  Ra: a0 = vị trí cuối của pivot
# t2 = pivot, t3 = i, t4 = j
partition:
    sub  t0, a2, a1            # mid = lo + (hi - lo) / 2
    srli t0, t0, 1
    add  t0, a1, t0
    slli t0, t0, 2
    add  t0, a0, t0            # t0 = địa chỉ a[mid]
    slli t1, a2, 2
    add  t1, a0, t1            # t1 = địa chỉ a[hi]
    lw   t2, 0(t0)             # pivot = a[mid]
    lw   t3, 0(t1)
    sw   t3, 0(t0)             # đổi chỗ a[mid] và a[hi]
    sw   t2, 0(t1)

    mv   t3, a1                # i = lo
    mv   t4, a1                # j = lo
part_loop:
    bge  t4, a2, part_end
    slli t0, t4, 2
    add  t0, a0, t0
    lw   t5, 0(t0)             # t5 = a[j]
    bge  t5, t2, part_next
    slli t1, t3, 2
    add  t1, a0, t1
    lw   t6, 0(t1)             # đổi chỗ a[i] và a[j]
    sw   t5, 0(t1)
    sw   t6, 0(t0)
    addi t3, t3, 1
part_next:
    addi t4, t4, 1
    j    part_loop

# -- đưa pivot vào giữa hai phần
part_end:
    slli t0, t3, 2
    add  t0, a0, t0            # địa chỉ a[i]
    slli t1, a2, 2
    add  t1, a0, t1            # địa chỉ a[hi]
    lw   t5, 0(t0)             # đổi chỗ: pivot về đúng chỗ
    sw   t2, 0(t0)
    sw   t5, 0(t1)
    mv   a0, t3                # trả về i
    ret

# === heap_sort: dựng max-heap rồi lần lượt đưa số lớn nhất về cuối ===
# Vào: a0 = mảng, a1 = n.  Ra: mảng tăng dần
# s0 = mảng, s1 = n, s2 = i (dựng heap) hoặc end (rút số)
heap_sort:
    addi sp, sp, -16
    sw   ra, 12(sp)
    sw   s0, 8(sp)
    sw   s1, 4(sp)
    sw   s2, 0(sp)
    mv   s0, a0
    mv   s1, a1

    srli s2, s1, 1
    addi s2, s2, -1            # i = n/2 - 1
build_heap:
    blt  s2, zero, build_done
    mv   a0, s0
    mv   a1, s2
    mv   a2, s1
    jal  sift_down             # sift_down(i, n)
    addi s2, s2, -1
    j    build_heap

# -- rút số lớn nhất về cuối, lặp lại
build_done:
    addi s2, s1, -1            # end = n - 1
extract_max:
    bge  zero, s2, heap_end
    lw   t0, 0(s0)             # t0 = a[0], số lớn nhất
    slli t1, s2, 2
    add  t1, s0, t1
    lw   t2, 0(t1)             # t2 = a[end]
    sw   t2, 0(s0)             # đổi chỗ a[0] và a[end]
    sw   t0, 0(t1)
    mv   a0, s0
    li   a1, 0
    mv   a2, s2
    jal  sift_down             # sift_down(0, end)
    addi s2, s2, -1
    j    extract_max

heap_end:
    lw   ra, 12(sp)
    lw   s0, 8(sp)
    lw   s1, 4(sp)
    lw   s2, 0(sp)
    addi sp, sp, 16
    ret

# === sift_down: đẩy a[i] xuống cho đúng max-heap ===
# Vào: a0 = mảng, a1 = i, a2 = size.  Ra: khôi phục max-heap
# t0 = i, t1 = c (con lớn hơn), t2 = địa chỉ a[c], t3 = a[c]
sift_down:
    mv   t0, a1
sift_loop:
    slli t1, t0, 1             # 2 * i
    addi t1, t1, 1             # con trái = 2i + 1
    bge  t1, a2, sift_end      # ngoài heap: i là lá, dừng
    slli t2, t1, 2
    add  t2, a0, t2
    lw   t3, 0(t2)

    addi t4, t1, 1             # con phải = c + 1
    bge  t4, a2, compare       # không có con phải
    lw   t5, 4(t2)
    ble  t5, t3, compare
    mv   t1, t4                # chọn con phải vì lớn hơn
    addi t2, t2, 4
    mv   t3, t5

compare:
    slli t4, t0, 2
    add  t4, a0, t4
    lw   t5, 0(t4)             # t5 = a[i]
    bge  t5, t3, sift_end      # cha không nhỏ hơn con: xong
    sw   t3, 0(t4)             # đổi chỗ cha và con
    sw   t5, 0(t2)
    mv   t0, t1                # đi xuống con
    j    sift_loop
sift_end:
    ret

# === check_sorted: kiểm tra mảng đã tăng dần chưa ===
# Vào: a0 = mảng, a1 = n.  Ra: a0 = 1 nếu đúng, 0 nếu sai
check_sorted:
    li   t0, 1
check_loop:
    bge  t0, a1, check_yes     # đã xét hết các cặp
    lw   t1, 0(a0)
    lw   t2, 4(a0)
    blt  t2, t1, check_no
    addi a0, a0, 4
    addi t0, t0, 1
    j    check_loop
check_yes:
    li   a0, 1
    ret
check_no:
    li   a0, 0
    ret

# === int_to_text: đổi một số thành chuỗi ký tự ===
# Vào: a0 = số, a1 = cuối buffer.  Ra: a0 = địa chỉ đầu chuỗi
int_to_text:
    mv   t0, a0                # t0 = số cần đổi
    mv   t1, a1                # t1 = cuối buffer
    addi t1, t1, -1
    sb   zero, 0(t1)
    mv   t2, t0                # t2 = phần còn phải chia
digit_loop:
    li   t3, 10
    rem  t4, t2, t3            # chữ số cuối, âm nếu số âm
    div  t2, t2, t3
    bge  t4, zero, put_digit
    neg  t4, t4                # đổi chữ số âm thành dương
put_digit:
    addi t4, t4, '0'
    addi t1, t1, -1
    sb   t4, 0(t1)
    bnez t2, digit_loop        # còn thương khác 0 thì chia tiếp

    bge  t0, zero, text_done
    addi t1, t1, -1            # số âm: thêm dấu '-' phía trước
    li   t3, '-'
    sb   t3, 0(t1)
text_done:
    mv   a0, t1
    ret

# === save_file: ghi mảng ra result.txt ===
# Vào: a0 = mảng, a1 = n.  Ra: không có (báo lỗi nếu không mở được)
# s0 = địa chỉ số đang ghi, s1 = số còn lại, s2 = fd
# s3 = số byte đang có trong write_buf
save_file:
    addi sp, sp, -32
    sw   ra, 16(sp)
    sw   s0, 0(sp)
    sw   s1, 4(sp)
    sw   s2, 8(sp)
    sw   s3, 12(sp)
    mv   s0, a0
    mv   s1, a1

    li   a7, 1024              # syscall 1024: mở file
    la   a0, result_name
    li   a1, 1                 # 1 = mở để ghi
    ecall
    mv   s2, a0
    blt  s2, zero, save_error
    li   s3, 0

# -- đổi từng số thành chữ
save_next:
    beq  s1, zero, save_rest
    lw   a0, 0(s0)
    la   a1, num_buf
    addi a1, a1, 16            # cuối num_buf
    jal  int_to_text           # a0 = đầu chuỗi

    la   t0, write_buf
    add  t0, t0, s3            # chỗ trống trong write_buf
append:
    lb   t1, 0(a0)
    beq  t1, zero, append_space
    sb   t1, 0(t0)
    addi a0, a0, 1
    addi t0, t0, 1
    addi s3, s3, 1
    j    append
append_space:
    li   t1, ' '
    sb   t1, 0(t0)
    addi s3, s3, 1
    addi s0, s0, 4
    addi s1, s1, -1

# -- gần đầy thì ghi ra file
    li   t1, 4080              # một số dài nhất 12 byte
    blt  s3, t1, save_next
    li   a7, 64                # syscall 64: ghi file
    mv   a0, s2
    la   a1, write_buf
    mv   a2, s3
    ecall
    li   s3, 0
    j    save_next

# -- ghi phần còn lại rồi đóng file
save_rest:
    li   a7, 64                # syscall 64: ghi file
    mv   a0, s2
    la   a1, write_buf
    mv   a2, s3
    ecall
    li   a7, 57                # syscall 57: đóng file
    mv   a0, s2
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
    lw   ra, 16(sp)
    lw   s0, 0(sp)
    lw   s1, 4(sp)
    lw   s2, 8(sp)
    lw   s3, 12(sp)
    addi sp, sp, 32
    ret
