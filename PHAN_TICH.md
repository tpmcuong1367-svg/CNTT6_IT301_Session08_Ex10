# Phân tích và thiết kế: lịch sử "Nghe gần đây"

## 1. Input / Output

| Chức năng | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `record(code, title)` | `code`: `str`, `title`: `str` | Bài mới: `Đã ghi: ZM001 - Bình minh trên phố` | Bẫy 1 (thừa khoảng trắng, mã thường): chuẩn hóa rồi ghi, vd `Đã ghi: ZM002 - Mưa đêm`. Bẫy 2 (nghe lại bài đã có): `Đã đưa lên đầu: <MÃ - TÊN>`, size giữ nguyên. Bẫy 3 (bài đang ở đầu): `Bài ZM003 đang ở đầu lịch sử.`, lịch sử giữ nguyên. Bẫy 4 (vượt limit): `Đã ghi: ZM004 - Phố cũ (bỏ bài cũ nhất: ZM001 - Bình minh trên phố)` |
| `remove_song(code)` | `code`: `str` | `Đã xóa khỏi lịch sử: ZM002 - Mưa đêm` | Bẫy 5: không có bài → `Không tìm thấy bài ZM999 trong lịch sử.` (giữ nguyên); xóa đầu/cuối/duy nhất → vẫn `Đã xóa khỏi lịch sử: ...` và `head`/`tail` được cập nhật đúng |
| `to_lines()` | không | `list[str]` từ mới đến cũ: `["1. ZM003 - ...", "2. ...", ...]` | Lịch sử rỗng: `["Chưa có lịch sử nghe."]` |
| `to_lines_oldest_first()` | không | `list[str]` từ cũ đến mới, đi từ `tail` theo `prev` | Lịch sử rỗng: `["Chưa có lịch sử nghe."]` |

## 2. Giải pháp

**Cách tổ chức mã để không lặp các đoạn sửa liên kết:** tách ba phương thức phụ, mỗi phương thức làm đúng một việc:

- `_find(code)`: duyệt từ `head` theo `next`, trả node có chuỗi bắt đầu bằng `"MÃ - "`, hoặc `None`.
- `_unlink(node)`: gỡ một node khỏi bất kỳ vị trí nào, tự sửa `prev`, `next`, `head`, `tail` và giảm `size`.
- `_push_front(node)`: đưa một node (mới hoặc vừa gỡ) vào đầu, tự sửa `head`, `tail` (khi rỗng) và tăng `size`.

`record` và `remove_song` chỉ ghép ba hàm này: `remove_song` = `_find` + `_unlink`; `record` nghe lại = `_find` + `_unlink` + `_push_front` (dùng lại chính node đó nên không tạo node mới); `record` vượt limit = `_push_front` rồi `_unlink(tail)`. Nhờ vậy phần sửa liên kết chỉ viết **một lần**.

**Bốn trường hợp gỡ node** (`X` là node cần gỡ):

```
Đầu:        X <-> B <-> C           =>  B <-> C           head = B,  B.prev = None
Giữa:       A <-> X <-> C           =>  A <-> C           A.next = C,  C.prev = A
Cuối:       A <-> B <-> X           =>  A <-> B           tail = B,  B.next = None
Duy nhất:   X                       =>  (rỗng)            head = None,  tail = None
```

| Trường hợp | Liên kết phải sửa |
|---|---|
| Node ở đầu (`X.prev is None`) | `head = X.next`; `X.next.prev = None` (nếu có node sau, đã nằm trong nhánh "không phải cuối") |
| Node ở giữa | `X.prev.next = X.next` và `X.next.prev = X.prev`; `head`, `tail` không đổi |
| Node ở cuối (`X.next is None`) | `tail = X.prev`; `X.prev.next = None` (nằm trong nhánh "không phải đầu") |
| Node duy nhất (vừa đầu vừa cuối) | `head = None` và `tail = None` |

Trong `_unlink`, hai câu `if` độc lập xử lý vế `prev` (đầu hoặc không) và vế `next` (cuối hoặc không), nên bốn trường hợp được phủ hết bằng một đoạn mã. Cuối cùng `X.prev = X.next = None` và `size -= 1`.

## 3. Mã giả của record (đủ bốn nhánh)

```
record(code, title):
    code = strip(code).upper(); title = strip(title)
    node = _find(code)                          # O(n)

    nếu node là None:                           # nhánh 1: bài mới
        node = Node("MÃ - TÊN")
        _push_front(node)                       # O(1)
        message = "Đã ghi: " + node.value
        nếu size > limit:                       # nhánh 4: vượt giới hạn
            oldest = tail
            _unlink(oldest)                     # O(1) nhờ có prev
            message += " (bỏ bài cũ nhất: " + oldest.value + ")"
        trả message

    nếu node là head:                           # nhánh 3: đang ở đầu
        trả "Bài MÃ đang ở đầu lịch sử."

    _unlink(node)                               # nhánh 2: nghe lại
    _push_front(node)
    trả "Đã đưa lên đầu: " + node.value
```

## 4. Big-O thời gian (n là số bài trong lịch sử)

| Chức năng | Big-O | Lý do |
|---|---|---|
| `record` | O(n) | Bước `_find` phải duyệt từ `head` để kiểm tra bài đã có chưa |
| `remove_song` | O(n) | `_find` duyệt tìm node; gỡ node chỉ O(1) |
| `to_lines` | O(n) | Đi qua từng node một lần |
| `to_lines_oldest_first` | O(n) | Đi qua từng node một lần từ `tail` |

Trong `record`: bước O(n) là **tìm bài trong lịch sử** (`_find`); các bước O(1) là **đưa node vào đầu** (`_push_front`), **gỡ node đã biết vị trí** (`_unlink`) và **bỏ bài cũ nhất ở cuối** (đi thẳng từ `tail`, không cần duyệt, đây là lợi thế của danh sách liên kết đôi so với danh sách đơn). Bộ nhớ phụ của mọi chức năng (trừ hai hàm hiển thị tạo list kết quả O(n)) là O(1).
