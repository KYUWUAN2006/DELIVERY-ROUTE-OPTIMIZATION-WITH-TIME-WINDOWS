"""Đi thử tuyến, kiểm tra ràng buộc và tính quãng đường. Chạy thử: py check.py"""
from models import line_example

EPS = 1e-6    # số thực trong máy tính có sai số rất nhỏ


def simulate(problem, route):
    """Đi thử một tuyến. Trả về danh sách (khách, giờ đến, giờ bắt đầu giao, giờ rời) và giờ về kho."""
    now, here, rows = problem.customers[0].ready, 0, []      # xe rời kho lúc kho mở cửa
    for i in route:
        c = problem.customers[i]
        arrive = now + problem.dist[here][i]
        start = max(arrive, c.ready)          # đến sớm thì phải chờ
        now = start + c.service
        here = i
        rows.append((i, arrive, start, now))
    return rows, now + problem.dist[here][0]


def route_errors(problem, route):
    """Ba ràng buộc của một xe: không quá tải, không giao trễ, về kho kịp giờ."""
    customers, errors = problem.customers, []
    load = sum(customers[i].demand for i in route)
    if load > problem.capacity:
        errors.append(f"load {load:g} is over capacity {problem.capacity}")
    rows, back = simulate(problem, route)
    for i, _, start, _ in rows:
        if start > customers[i].due + EPS:
            errors.append(f"customer {i} is served late")
    if back > customers[0].due + EPS:
        errors.append("back at the depot too late")
    return errors


def violations(problem, routes):
    """Mọi lỗi của cả lời giải. Danh sách rỗng nghĩa là hợp lệ."""
    errors = [f"Vehicle {k}: {e}." for k, r in enumerate(routes, 1) for e in route_errors(problem, r)]
    if sorted(i for r in routes for i in r) != list(range(1, len(problem.customers))):
        errors.append("Some customers are missed or visited twice.")
    if len(routes) > problem.vehicles:
        errors.append(f"Uses {len(routes)} vehicles, only {problem.vehicles} available.")
    return errors


def check_input(problem):
    """Lỗi trong dữ liệu khiến không lời giải nào hợp lệ được."""
    errors = []
    for k, c in enumerate(problem.customers):
        if min(c.demand, c.service, c.ready) < 0:
            errors.append(f"Customer {k}: demand, times and service must not be negative.")
        if c.ready > c.due:
            errors.append(f"Customer {k}: the time window closes before it opens.")
    for c in problem.customers[1:]:           # một xe đi riêng tới khách này có được không?
        errors += [f"Even a direct trip to customer {c.id} fails: {e}." for e in route_errors(problem, [c.id])]
    total = sum(c.demand for c in problem.customers)
    if total > problem.vehicles * problem.capacity:
        errors.append(f"Total demand {total:g} is more than the whole fleet can carry.")
    return errors


def distance(problem, route):
    """Quãng đường của một xe, tính cả lúc rời kho và lúc về kho."""
    points = [0, *route, 0]
    return sum(problem.dist[a][b] for a, b in zip(points, points[1:]))


def cost(problem, routes):
    """Mục tiêu: ít xe trước, đường ngắn sau. Python so sánh cặp số theo đúng thứ tự đó."""
    return len(routes), sum(distance(problem, r) for r in routes)


if __name__ == "__main__":
    p = line_example()
    for routes in [[2, 3, 4, 5], [1]], [[3, 1, 5, 2, 4]], [[1, 2, 3, 4, 5]], [[5, 4, 3, 2, 1]]:
        print(routes, cost(p, routes), violations(p, routes) or "hợp lệ")
