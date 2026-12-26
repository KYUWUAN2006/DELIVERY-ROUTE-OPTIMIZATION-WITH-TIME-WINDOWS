"""Dữ liệu của bài toán: kho, khách, xe, khoảng cách. Chạy thử: py models.py

Một tuyến (một xe) là danh sách số thứ tự khách, ví dụ [3, 1, 2]. Xe luôn rời kho và quay về kho.
Một lời giải là danh sách các tuyến.
"""
import csv
import math
from dataclasses import dataclass
from pathlib import Path

DATA = Path(__file__).parent / "data"


@dataclass
class Customer:
    id: int
    x: float
    y: float
    demand: int      # số hàng cần giao
    ready: float     # giờ mở: sớm nhất được bắt đầu giao
    due: float       # giờ đóng: trễ nhất được bắt đầu giao
    service: float   # thời gian dỡ hàng


class Problem:
    """customers[0] là kho. Số thứ tự của khách trùng với vị trí trong danh sách."""

    def __init__(self, name, vehicles, capacity, customers):
        self.name = name
        self.vehicles = vehicles      # số xe tối đa
        self.capacity = capacity      # sức chở của mỗi xe
        self.customers = customers
        # Quy ước của bộ Solomon: đi 1 đơn vị đường mất 1 đơn vị thời gian.
        self.dist = [[math.hypot(a.x - b.x, a.y - b.y) for b in customers] for a in customers]


def parse_solomon(text):
    """Đọc file Solomon: dòng đầu là tên, dòng có 2 số là đội xe, dòng có 7 số là kho hoặc một khách.

    Dòng bắt đầu bằng chữ là dòng tiêu đề. Dòng khác mà sai định dạng thì báo lỗi, để không bỏ sót khách.
    """
    lines = [line.split() for line in text.splitlines() if line.strip()]
    vehicles, customers = None, []
    for words in lines[1:]:
        if words[0][0].isalpha():
            continue                          # dòng tiêu đề
        row = [float(w) for w in words]
        if not all(math.isfinite(v) for v in row):              # float() nhận cả chữ "nan" và "inf"
            raise ValueError("this line has a value that is not a number: " + " ".join(words))
        if len(row) == 2:
            vehicles, capacity = int(row[0]), int(row[1])
        elif len(row) == 7:
            customers.append(Customer(int(row[0]), row[1], row[2], math.ceil(row[3]), row[4], row[5], row[6]))
        else:
            raise ValueError("this line does not have 2 or 7 numbers: " + " ".join(words))
    if vehicles is None or len(customers) < 2:
        raise ValueError("this is not a Solomon file")
    if [c.id for c in customers] != list(range(len(customers))):
        raise ValueError("the numbers in the first column must be 0, 1, 2, ... with the depot first")
    if vehicles < 1 or capacity < 1:
        raise ValueError("the number of vehicles and the capacity must be at least 1")
    return Problem(" ".join(lines[0]), vehicles, capacity, customers)


def load(name):
    return parse_solomon((DATA / "solomon" / f"{name}.txt").read_text())


def instance_names():
    return sorted((p.stem for p in (DATA / "solomon").glob("*.txt")), key=lambda n: (n.rstrip("0123456789"), n))


def best_known():
    """Kỷ lục theo trang SINTEF: {tên bộ đề: (số xe, quãng đường)}."""
    with open(DATA / "best_known.csv") as f:
        return {r["name"]: (int(r["vehicles"]), float(r["distance"])) for r in csv.DictReader(f)}


def line_example():
    """5 khách A, B, C, D, E (số 1 đến 5) nằm trên một đường thẳng, dùng để giải tay."""
    places = [(-3, 18), (2, 48), (6, 16), (8, 52), (9, 40)]      # (vị trí, giờ đóng)
    return Problem("LINE", 2, 5, [Customer(0, 0, 0, 0, 0, 1000, 0)] +
                   [Customer(i, x, 0, 1, 0, due, 0) for i, (x, due) in enumerate(places, 1)])


def move_example():
    """4 khách A, B, C, D (số 1 đến 4) trên một đường thẳng, mỗi xe chở được 3, không ai gấp.

    Phiên bản 2 không bớt được xe nên giữ một tuyến đi vòng. Phiên bản 3 chuyển C sang xe của D.
    """
    return Problem("MOVE", 2, 3, [Customer(0, 0, 0, 0, 0, 1000, 0)] +
                   [Customer(i, x, 0, 1, 0, 40, 0) for i, x in enumerate((-2, -6, 6, 8), 1)])


if __name__ == "__main__":
    p = load("R101")
    print(p.name, "-", len(p.customers) - 1, "khách,", p.vehicles, "xe, mỗi xe chở", p.capacity)
    print("Khách 1:", p.customers[1])
    print("Kho đến khách 1:", round(p.dist[0][1], 2))
