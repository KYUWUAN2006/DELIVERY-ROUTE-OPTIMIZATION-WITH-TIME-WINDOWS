"""Phiên bản 2: lấy tuyến của phiên bản 1, bớt xe, rồi đẩy khách ra sau. Chạy thử: py version2.py"""
from check import EPS, cost, distance, route_errors, violations
from models import line_example, load
from version1 import nearest_first


def best_place(problem, routes, i):
    """Thử chèn khách i vào mọi vị trí của mọi tuyến.

    Trả về (đường tăng thêm, tuyến số mấy, tuyến mới) của chỗ hợp lệ tăng ít nhất, hoặc None.
    """
    best, dist = None, problem.dist
    for n, route in enumerate(routes):
        points = [0, *route, 0]
        for k in range(len(route) + 1):
            a, b = points[k], points[k + 1]
            extra = dist[a][i] + dist[i][b] - dist[a][b]
            if best is None or extra < best[0]:
                new = route[:k] + [i] + route[k:]
                if not route_errors(problem, new):
                    best = (extra, n, new)
    return best


def empty_vehicle(problem, routes, n):
    """Chuyển hết khách của xe n sang các xe khác. Chỉ một khách không có chỗ thì trả về None."""
    others = routes[:n] + routes[n + 1:]
    for i in routes[n]:
        best = best_place(problem, others, i)
        if best is None:
            return None
        others[best[1]] = best[2]
    return others


def remove_vehicles(problem, routes):
    """Bớt xe: thử xe ít khách nhất trước. Bớt được một xe thì làm lại từ đầu."""
    for n in sorted(range(len(routes)), key=lambda n: len(routes[n])):
        fewer = empty_vehicle(problem, routes, n)
        if fewer is not None:
            return remove_vehicles(problem, fewer)
    return routes


def push_customer(problem, route, k):
    """Đẩy khách ở vị trí k ra sau từng chỗ một. Dừng khi có người trễ hoặc đường không ngắn hơn."""
    while k + 1 < len(route):
        new = route[:k] + [route[k + 1], route[k]] + route[k + 2:]
        if distance(problem, new) > distance(problem, route) - EPS or route_errors(problem, new):
            break
        route, k = new, k + 1
    return route


def push_back(problem, route):
    """Xét đoạn đường dài nhất trước, đẩy khách ở cuối đoạn đó. Có thay đổi thì tìm lại đoạn dài nhất."""
    points = [0, *route]
    longest_first = sorted(range(len(route)), key=lambda k: -problem.dist[points[k]][points[k + 1]])
    for k in longest_first:
        shorter = push_customer(problem, route, k)
        if shorter != route:
            return push_back(problem, shorter)
    return route


def improve(problem, routes):
    """Lặp lại hai bước trên đến khi không còn tốt hơn."""
    while True:
        new = [push_back(problem, r) for r in remove_vehicles(problem, routes)]
        if cost(problem, new) >= cost(problem, routes):
            return routes
        routes = new


def version2(problem):
    return improve(problem, nearest_first(problem))


if __name__ == "__main__":
    for p in line_example(), load("R101"):
        for name, solve in ("Phiên bản 1:", nearest_first), ("Phiên bản 2:", version2):
            routes = solve(p)
            print(p.name, name, "%d xe, đường %.1f" % cost(p, routes), violations(p, routes) or "hợp lệ")
