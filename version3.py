"""Phiên bản 3: lấy tuyến của phiên bản 2, rồi chuyển từng khách lẻ sang chỗ tốt hơn. Chạy thử: py version3.py"""
from check import EPS, cost, violations
from models import load, move_example
from version2 import best_place, version2


def move_customers(problem, routes):
    """Nhấc từng khách ra, đặt lại vào chỗ rẻ nhất ở bất kỳ xe nào. Chỉ giữ khi tốt hơn."""
    improved = True
    while improved:                                        # lặp đến khi một lượt không chuyển được ai
        improved = False
        for i in range(1, len(problem.customers)):
            without = [[j for j in r if j != i] for r in routes]
            without = [r for r in without if r]            # xe không còn khách thì bớt xe
            best = best_place(problem, without, i)
            if best is None:
                continue
            without[best[1]] = best[2]
            (v0, d0), (v1, d1) = cost(problem, routes), cost(problem, without)
            if (v1, d1 + EPS) < (v0, d0):
                routes, improved = without, True
    return routes


def version3(problem):
    return move_customers(problem, version2(problem))


if __name__ == "__main__":
    for p in move_example(), load("R101"):
        for name, solve in ("Phiên bản 2:", version2), ("Phiên bản 3:", version3):
            routes = solve(p)
            print(p.name, name, "%d xe, đường %.1f" % cost(p, routes), violations(p, routes) or "hợp lệ")
