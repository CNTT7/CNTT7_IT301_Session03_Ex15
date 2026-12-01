"""Thống kê chi tiêu theo nhóm lồng nhau trên màn hình "Quản lý chi tiêu" của ví MoMo."""


def total_spending(items):
    # Tổng tiền của mọi giao dịch trong items, kể cả giao dịch nằm trong các nhóm con.
    # Mỗi phần tử là một số tiền (số nguyên) hoặc một nhóm con (list).
    total = 0
    for item in items:
        if type(item) == list:
            total += total_spending(item)
        else:
            total += item
    return total


def count_transactions(items):
    # Số giao dịch (số tiền) trong items, kể cả trong các nhóm con.
    count = 0
    for item in items:
        if type(item) == list:
            count += count_transactions(item)
        else:
            count += 1
    return count


def deepest_level(items):
    # Số cấp sâu nhất: list không có nhóm con là 1 cấp.
    deepest = 1
    for item in items:
        if type(item) == list:
            deepest = max(deepest, deepest_level(item) + 1)
    return deepest


def total_spending_loop(items):
    # Không dùng đệ quy: duyệt dữ liệu bằng ngăn xếp các nhóm cần xử lý.
    total = 0
    pending = [items]
    while pending:
        current = pending.pop()
        for item in current:
            if type(item) == list:
                pending.append(item)
            else:
                total += item
    return total


if __name__ == "__main__":
    spending = [120000, [45000, 30000], 15000]
    print("Tổng chi tiêu:", total_spending(spending))
    print("Hoàn tiền cấp ngoài:", total_spending([120000, -20000]))
    print("Hoàn tiền trong nhóm:", total_spending([100000, [30000, -5000], 5000]))
    print("Đếm nhóm lồng:", count_transactions([100, [200, 300]]))
    print("Đếm bỏ qua nhóm rỗng:", count_transactions([[], [100, []], 200]))
    print("Độ sâu nhóm đầu:", deepest_level([[1, [2, [3]]], [4]]))
    print("Độ sâu nhóm cuối:", deepest_level([[4], [1, [2, [3]]]]))
    print("Tháng chưa có giao dịch:", total_spending([]))

    deep = 100
    for _ in range(4999):
        deep = [deep]
    print("Tổng dữ liệu 5000 cấp:", total_spending_loop(deep))
