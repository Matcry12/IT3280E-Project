# Build guide: topic 4 (sorting) and topic 17 (Ping-Pong)

You write the code. This guide gives you the syntax, the ideas, the order to build in, and a check for each step.
Do not start a step until the previous one passes its check.

**You already wrote part of this.** Open these labs and reuse them:

| You need | Your lab file |
|---|---|
| Selection, bubble, insertion sort | `src6/a2_selsort.asm`, `a3_bubble.asm`, `a4_insertion.asm` |
| Stack and recursion (for quick sort) | `src7/a3_stack.asm`, `a4_fact.asm` |
| Drawing a rectangle | `src9/a5_rectangle.asm` |
| Keyboard + Display MMIO | `src9/a4_mmio.asm` |

What is new: files, timing, text ↔ number, quick/heap sort, and a game loop.

---

## Part 0. Shared basics

### Array access: `a[i]`
One word = 4 bytes, so address = base + i × 4.
```asm
    la   t0, arr          # t0 = base address
    slli t2, t1, 2        # t2 = i * 4      (t1 = i)
    add  t2, t0, t2       # t2 = address of arr[i]
    lw   a0, 0(t2)        # a0 = arr[i]
```

### Procedure with the stack
Use this shape for every procedure that calls another one, or that uses `s` registers.
```asm
name:
    addi sp, sp, -8
    sw   ra, 4(sp)        # jal overwrites ra, so save it
    sw   s0, 0(sp)        # s registers belong to the caller, so save them
    # ... body ...
    lw   s0, 0(sp)
    lw   ra, 4(sp)
    addi sp, sp, 8
    ret
```
- `a0`–`a7`: parameters. `a0`: result.
- `t` registers: may be destroyed by any `jal`.
- `s` registers: must keep their value after a `jal`.

### Turning C into assembly
Write C first, then **reverse the condition** to jump out.
```asm
# while (i < n) { body; i++; }
loop:
    bge  t0, t1, end      # opposite of i < n
    # body
    addi t0, t0, 1
    j    loop
end:
```

---

## Part 1. Topic 4: sorting

### System calls (`li a7, number`, then `ecall`)

| a7 | Does | Input | Output |
|---|---|---|---|
| 1 / 4 / 11 | print int / string / char | a0 | |
| 8 | read a string | a0 = buffer, a1 = max length | |
| 30 | current time | | a0 = low 32 bits, in ms |
| 1024 | open a file | a0 = name, a1 = 0 read, 1 write | a0 = fd, or **-1** on error |
| 63 | read a file | a0 = fd, a1 = buffer, a2 = max bytes | a0 = bytes read, **0 = end of file** |
| 64 | write a file | a0 = fd, a1 = buffer, a2 = bytes | a0 = bytes written |
| 57 | close a file | a0 = fd | |

**fd** (file descriptor) is the number the system gives you for an open file. Keep it in an `s` register.

### Traps
1. `ecall 8` keeps the Enter key (`\n`) at the end of the string. Replace it with 0, or the file will not open.
2. RARS looks for the file in the folder **where RARS was started**. If it is not found, type the full path.
3. `ecall 5` (read int) crashes if the user types a letter. Read the menu choice with `ecall 8` and check the character.
4. `.data` has 192 KB before it runs into the heap at `0x10040000`. RARS gives no warning. Two arrays of 40000 bytes fit.
5. Put `.align 2` before a word array that follows strings.

### Step 1. Read a file and count bytes
Learn: open, read, close.
```asm
    li   a7, 1024
    la   a0, name
    li   a1, 0            # 0 = read
    ecall
    mv   s0, a0           # s0 = fd
    bltz s0, open_error

    li   a7, 63
    mv   a0, s0
    la   a1, buf
    li   a2, 4096
    ecall                 # a0 = bytes read, 0 at the end
```
Build: ask for the name → remove `\n` → open → read again and again until a0 = 0 → add up the bytes → close.

✅ Check: `in20.txt` gives **130** bytes. A wrong name gives your error message and asks again.

### Step 2. Text → numbers
The file holds characters, not numbers: `"42"` is the bytes 52, 50. Digit value = character − `'0'`.
```
value = 0;  negative = false
for each character c:
    '-'            -> negative = true
    '0'..'9'       -> value = value * 10 + (c - '0')
    space/newline  -> if we were inside a number: store it, then reset
end of file        -> store the last number, if there is one
```
A number can be cut between two reads (`"12"` then `"34"`). So keep `value`, `negative` and "inside a number" in `s` registers, and do not reset them when you read the next block.

✅ Check: print the count and the first 5 numbers for all three `in*.txt` files. Counts: 20, 1000, 10000.
✅ Also try: no newline at the end, two spaces in a row, a letter in the file, more than 10000 numbers.

### Step 3. One sort on a copy
Keep two arrays: `original` and `work`. Copy original → work before **every** sort. If you do not, the second algorithm gets data that is already sorted, and its time means nothing.

Give every sort the same interface: `a0 = array address, a1 = n`. Adapt your Lab 6 bubble sort first, and remove the printing after each pass.

✅ Check: 20 numbers in the right order, negatives first. Then write `check_sorted`: every `a[i] <= a[i+1]`.

### Step 4. Time it
```asm
    li   a7, 30
    ecall
    mv   s1, a0           # start time
    # ... jal the sort ...
    li   a7, 30
    ecall
    sub  a0, a0, s1       # elapsed ms
```
Time only the sort, not the copy, the file or the printing.

✅ Check: 1000 numbers give a believable time. RARS ran about **2 million instructions per second** on this machine, so bubble sort on 10000 numbers should take **a few minutes**. That is normal, not a bug. For the demo, use 1000 for the slow sorts and 10000 for quick and heap.

### Step 5. Numbers → text, write the file
Do the reverse of step 2. `rem` gives the last digit, `div` removes it.
```asm
    li   t0, 10
    rem  t1, a0, t0       # last digit
    div  a0, a0, t0       # remove it
    addi t1, t1, '0'      # digit -> character
```
Digits come out backwards (1234 → 4,3,2,1). Fill a small buffer from its **end** toward its start. Special cases: 0, and negative numbers.

✅ Check: open `result.txt` and compare it with:
```bash
tr ' ' '\n' < in20.txt | sort -n | head
```

### Step 6. The other algorithms

| Sort | Idea | Average | Worst |
|---|---|---|---|
| Bubble | swap neighbours, the biggest moves to the end | n² | n² |
| Insertion | insert each item into the sorted left part | n² | n² |
| Selection | find the minimum, put it first, repeat | n² | n² |
| Quick | split around a pivot, then sort both sides | n log n | n² |
| Heap | build a max-heap, move the root to the end, repeat | n log n | n log n |

Order: insertion → selection → quick → heap.

**Quick sort**
```
quick(lo, hi):
    if lo >= hi: return
    p = partition(lo, hi)
    quick(lo, p-1)
    quick(p+1, hi)
```
After the first `quick`, you still need `p` and `hi`. Ask yourself: where must they be saved?
Use the middle element as the pivot. With the first or last one, sorted input gives the n² case and very deep recursion.

**Heap sort:** the array is a tree. Children of `i` are `2i+1` and `2i+2`. You need one helper, `sift_down(i, size)`: while a child is bigger, swap with the biggest child and go down.

✅ Check: all five give the same `result.txt`. Test also: 1 number, already sorted, reversed, all equal.

### Step 7. Menu
```
1 Bubble  2 Insertion  3 Selection  4 Quick  5 Heap  6 Open another file  0 Exit
```
Loop until 0. Wrong input → message, then show the menu again.

---

## Part 2. Topic 17: Ping-Pong

### Tool setup (this order matters)
1. **Assemble** (F3).
2. Tools → Bitmap Display: unit 8 × 8, display 512 × 256, base `0x10010000`. Connect.
3. Tools → Keyboard and Display MMIO Simulator. Connect, then press **Reset**.
4. Run, and click the KEYBOARD box before typing.

Connecting before assembling makes the program wait forever: assembling clears the ready bits.

### The screen
512/8 = **64** columns, 256/8 = **32** rows. Each square is one word with the colour `0x00RRGGBB`.

Address of square (x, y) = base + (y × 64 + x) × 4
```asm
    slli t2, t1, 6        # y * 64
    add  t2, t2, t0       # + x
    slli t2, t2, 2        # * 4 bytes
    la   t3, screen
    add  t2, t2, t3
    sw   t4, 0(t2)        # t4 = colour
```
Declare `screen: .space 8192` **first** in `.data`, or your strings show up as coloured dots.

### Keyboard and Display registers

| Address | Meaning |
|---|---|
| `0xFFFF0000` | bit 0 = 1: a new key is waiting |
| `0xFFFF0004` | the key's ASCII code (reading it clears the bit above) |
| `0xFFFF0008` | bit 0 = 1: the display can take a character |
| `0xFFFF000C` | write a character here (12 clears the display) |

### Step 1. Draw
Write `draw_rect(x, y, w, h, colour)` from your Lab 9 code. Everything is a rectangle: a paddle is 1 × 6, the ball is 1 × 1. Erasing = drawing in black.

✅ Check: two green paddles and one red ball, like the picture in the task.

### Step 2. Move the ball
State: `x, y, dx, dy`, where dx and dy are +1 or −1.
```
loop:
    erase ball
    if next y is outside 0..31: dy = -dy
    x += dx;  y += dy
    draw ball
    sleep                     # a7 = 32, a0 = ms, start with 50
```
For now, bounce off the left and right walls too. Use `neg` to flip a direction.

✅ Check: the ball runs for a minute, leaves no trail and never leaves the screen.

### Step 3. Keyboard
Lab 9 **waits** for a key. A game must not wait, or the ball freezes:
```asm
    li   t0, 0xFFFF0000
    lw   t1, 0(t0)
    andi t1, t1, 1
    beqz t1, no_key       # no key: carry on with the game
    lw   t2, 4(t0)        # t2 = ASCII code
```
Then compare with `w s i k`. Accept capitals too. Before moving, check the limits: a 6-high paddle has y from 0 to 26.

✅ Check: every key moves the right paddle, paddles stop at the edges, and the ball keeps moving.

### Step 4. Hit or miss
Look at where the ball **will be**, before moving it.
```
if next x is the paddle column:
    if paddle_y <= next y <= paddle_y + 5:  hit  -> dx = -dx
    else:                                   miss -> point to the other player, ball to centre
```
Draw on paper what happens when the ball hits the top wall and the paddle together. Handle the wall first, then the paddle.

✅ Check: hit at the top end, middle and bottom end of the paddle; miss by one square; no holes left in a paddle.

### Step 5. Score
Write `put_char` first: wait until the ready bit is 1, then write the character. Then `put_string`, which calls it in a loop. For each new score: clear with 12, print again. Update it only when somebody scores.

✅ Check: the score is right on both sides, and the game does not slow down.

### Step 6. Finish
First to 5 wins → message → R = play again, Q = quit. Reset **all** the state on replay.

---

## Part 3. Interview questions
Answer aloud first, then look.

**General**
- *Why save `ra`?* `jal` overwrites it. Without saving, a procedure that calls another cannot return.
- *`t` or `s` registers?* A called procedure may destroy `t`. It must restore `s`.
- *What is MMIO?* Device registers have memory addresses, so `lw`/`sw` control the device.
- *Polling or interrupt?* Polling: the program keeps asking. Interrupt: the device stops the program and a handler runs.

**Topic 4**
- *Why does the parser subtract `'0'`?* The file holds ASCII codes. `'0'` is 48.
- *Why read in blocks?* A small buffer handles a file of any size.
- *Why copy the array before each sort?* Every algorithm must get the same unsorted data.
- *Why is quick sort faster than bubble sort?* About n log n against n² comparisons: for 10000, roughly 130 thousand against 50 million.
- *When is quick sort slow?* When the pivot is always the smallest or largest: n².
- *Quick sort's stack use?* Each call pushes one frame. Good splits: about log n deep. Bad: up to n deep.
- *Why does the time change between runs?* `ecall 30` measures real time, and the computer is doing other work too.

**Topic 17**
- *How do you find a pixel's address?* base + (y × 64 + x) × 4.
- *Why not redraw the whole screen?* 2048 writes per frame is slow and flickers. Only a few squares change.
- *Why must keyboard reading not wait?* The ball would stop until a key is pressed.
- *Two keys at the same time?* The register holds only the latest key, so one can be lost.
- *Why check collision before moving?* Otherwise the ball enters the paddle and erases part of it.
- *How do you make the ball faster?* Shorter sleep. A bigger dx could jump over the paddle.

**They may ask you to change code live.** Practise: ball speed, paddle size, colours, winning score, sort in descending order (which one branch changes?).

---

## Before you hand in
- Names: `g09_s04.asm`, `g09_s17.asm`, `g09.pdf` (09 = row in the class list; confirm with the lecturer).
- The report must contain: approach, algorithm, source code, run results. Take screenshots at each ✅.
