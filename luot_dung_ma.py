"""Sổ lượt dùng mã khuyến mãi Xanh SM: mỗi mã có số lượt tối đa, mỗi khách chỉ dùng một mã một lần."""


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, chữ in hoa."""
    return text.strip().upper()


class PromoBook:
    def __init__(self):
        # Dict tra số lượt còn lại theo mã; set tra cặp (khách, mã) đã dùng.
        self.codes = {}
        self.used_pairs = set()

    def add_code(self, code, max_uses):
        """Thêm mã với số lượt tối đa; trả dòng thông báo."""
        code = normalize(code)

        if code in self.codes:
            return "Mã đã tồn tại: " + code

        if max_uses < 1:
            return "Số lượt không hợp lệ: " + str(max_uses)

        self.codes[code] = max_uses
        return "Đã thêm mã " + code + " (" + str(max_uses) + " lượt)"

    def use(self, customer, code):
        """Khách dùng mã; trả dòng thông báo. Chỉ trừ lượt khi áp dụng thành công."""
        customer = normalize(customer)
        code = normalize(code)

        if code not in self.codes:
            return "Mã không tồn tại: " + code

        pair = (customer, code)
        if pair in self.used_pairs:
            return customer + " đã dùng mã " + code

        if self.codes[code] <= 0:
            return "Mã " + code + " đã hết lượt"

        # Chỉ cập nhật cả hai cấu trúc sau khi mọi điều kiện đều hợp lệ.
        self.codes[code] -= 1
        self.used_pairs.add(pair)
        return "Áp dụng " + code + " cho " + customer + " (còn " + str(self.codes[code]) + " lượt)"

    def remaining(self, code):
        """Số lượt còn lại của mã; mã không có thì trả -1."""
        code = normalize(code)
        return self.codes.get(code, -1)


if __name__ == "__main__":
    book = PromoBook()
    print(book.add_code("XANH50", 2))
    print(book.add_code("xanh50 ", 5))
    print(book.add_code("SANBAY", 0))
    print(book.use("KH001", "XANH50"))
    print(book.use("kh001 ", " xanh50"))
    print(book.use("KH002", "XANH50"))
    print(book.use("KH003", "XANH50"))
    print(book.use("KH003", "TET2026"))
    print("Còn lại:", book.remaining("XANH50"), book.remaining("TET2026"))
