"""Phiên bản 1, tham lam: luôn đi tới khách gần nhất còn giao được. Chạy thử: py version1.py"""
from check import cost, route_errors, violations
from models import line_example, load


def nearest_first(problem):
    waiting, routes = set(range(1, len(problem.customers))), []
    while waiting:
        route = []                                         # một xe mới, xuất phát từ kho
        while True:
            here = route[-1] if route else 0
            # Còn giao được: đủ chỗ trên xe, đến trước giờ đóng, kịp về kho.
            possible = [i for i in waiting if not route_errors(problem, route + [i])]
            if not possible:
                break                                      # không còn ai: xe về kho
            # Gần nhất trước. Bằng nhau thì khách đóng cửa sớm hơn đi trước.
            chosen = min(possible, key=lambda i: (problem.dist[here][i], problem.customers[i].due))
            route.append(chosen)
            waiting.remove(chosen)
        if not route:
            raise ValueError(f"customers {sorted(waiting)} cannot be served")
        routes.append(route)
    return routes


if __name__ == "__main__":
    for p in line_example(), load("R101"):
        routes = nearest_first(p)
        print(p.name, "%d xe, đường %.1f" % cost(p, routes), violations(p, routes) or "hợp lệ")
