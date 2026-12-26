"""Hai cách đối chứng để so sánh: chèn rẻ nhất và leo đồi. Chạy thử: py baseline.py"""
from check import cost
from models import load
from version2 import best_place
from version3 import move_customers


def cheapest_insertion(problem):
    """Khách đóng cửa sớm xếp trước, mỗi khách vào chỗ rẻ nhất. Không còn chỗ thì gọi xe mới."""
    routes = []
    for i in sorted(range(1, len(problem.customers)), key=lambda i: problem.customers[i].due):
        best = best_place(problem, routes, i)
        if best:
            routes[best[1]] = best[2]
        else:
            routes.append([i])
    return routes


def hill_climbing(problem):
    """Leo đồi: bắt đầu từ chèn rẻ nhất, rồi dùng cùng bước chuyển từng khách với phiên bản 3."""
    return move_customers(problem, cheapest_insertion(problem))


if __name__ == "__main__":
    p = load("R101")
    print("Chèn rẻ nhất: %d xe, đường %.1f" % cost(p, cheapest_insertion(p)))
    print("Leo đồi:      %d xe, đường %.1f" % cost(p, hill_climbing(p)))
