# IT3280E Project: đề tài 4 (sắp xếp) và 17 (Ping-Pong)

RISC-V, chạy trên RARS 1.6 (có sẵn trong `rars/`).

```bash
./setup.sh     # cài Java, chạy 1 lần
./run.sh 4     # bài sắp xếp
./run.sh 17    # game Ping-Pong
./run.sh hoc   # trang học và câu hỏi vấn đáp
```

**Bài 4:** F3 → F5 → gõ `in20.txt` → gõ `4`. Kết quả ở `s04/result.txt`.

**Bài 17:**
1. F3 (Assemble).
2. Tools → Bitmap Display: unit 8 × 8, display 512 × 256, base `0x10010000 (static data)` → Connect to Program.
3. Tools → Keyboard and Display MMIO Simulator → Connect to Program → Reset.
4. F5 (Run), nhấp vào ô KEYBOARD, chơi bằng W/S và I/K.

Báo cáo: `report/g09.docx`, `report/g09.pdf`.
