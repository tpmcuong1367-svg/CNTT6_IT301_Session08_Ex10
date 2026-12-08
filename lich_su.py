"""Lịch sử nghe gần đây: danh sách liên kết đôi, bài vừa nghe nằm ở đầu. Mỗi node giữ chuỗi "MÃ_BÀI - TÊN_BÀI"."""


class Node:
    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


class RecentHistory:
    def __init__(self, limit=4):
        self.head = None      # bài vừa nghe gần nhất
        self.tail = None      # bài nghe lâu nhất
        self.size = 0         # số bài trong lịch sử
        self.limit = limit    # số bài tối đa được giữ

    def _find(self, code):
        prefix = code + " - "
        current = self.head
        while current is not None:
            if current.value.startswith(prefix):
                return current
            current = current.next
        return None

    def _unlink(self, node):
        if node.prev is None:
            self.head = node.next
        else:
            node.prev.next = node.next
        if node.next is None:
            self.tail = node.prev
        else:
            node.next.prev = node.prev
        node.prev = None
        node.next = None
        self.size -= 1

    def _push_front(self, node):
        node.prev = None
        node.next = self.head
        if self.head is None:
            self.tail = node
        else:
            self.head.prev = node
        self.head = node
        self.size += 1

    def record(self, code, title):
        """Ghi nhận một lượt nghe. Trả về thông báo (xem đề, mục 2.1)."""
        code = code.strip().upper()
        title = title.strip()
        node = self._find(code)

        if node is None:
            node = Node(f"{code} - {title}")
            self._push_front(node)
            message = f"Đã ghi: {node.value}"
            if self.size > self.limit:
                oldest = self.tail
                self._unlink(oldest)
                message += f" (bỏ bài cũ nhất: {oldest.value})"
            return message

        if node is self.head:
            return f"Bài {code} đang ở đầu lịch sử."

        self._unlink(node)
        self._push_front(node)
        return f"Đã đưa lên đầu: {node.value}"

    def remove_song(self, code):
        """Xóa một bài khỏi lịch sử. Trả về thông báo (xem đề, mục 2.2)."""
        code = code.strip().upper()
        node = self._find(code)
        if node is None:
            return f"Không tìm thấy bài {code} trong lịch sử."
        self._unlink(node)
        return f"Đã xóa khỏi lịch sử: {node.value}"

    def to_lines(self):
        """Trả về list các dòng, bài vừa nghe gần nhất đứng trước (xem đề, mục 2.3)."""
        if self.head is None:
            return ["Chưa có lịch sử nghe."]
        lines = []
        current = self.head
        while current is not None:
            lines.append(f"{len(lines) + 1}. {current.value}")
            current = current.next
        return lines

    def to_lines_oldest_first(self):
        """Trả về list các dòng, bài nghe lâu nhất đứng trước, đi từ tail theo prev (xem đề, mục 2.4)."""
        if self.tail is None:
            return ["Chưa có lịch sử nghe."]
        lines = []
        current = self.tail
        while current is not None:
            lines.append(f"{len(lines) + 1}. {current.value}")
            current = current.prev
        return lines


if __name__ == "__main__":
    history = RecentHistory(limit=4)
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("  zm002 ", " Mưa đêm "))
    print(history.record("ZM003", "Đường về nhà"))
    print(history.record("zm001", "Bình minh trên phố"))
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("ZM004", "Phố cũ"))
    print(history.record("ZM005", "Gió qua thềm"))
    for line in history.to_lines():
        print(line)
    print("Từ cũ đến mới:")
    for line in history.to_lines_oldest_first():
        print(line)
    print("Số bài trong lịch sử:", history.size)
    print(history.remove_song("ZM999"))
    print(history.remove_song("zm003"))
    print(history.remove_song("ZM005"))
    for line in history.to_lines():
        print(line)
    print("Bài cũ nhất:", history.tail.value)
