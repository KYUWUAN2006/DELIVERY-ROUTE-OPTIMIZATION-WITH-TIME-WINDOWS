"""Danh sách thuật toán, dùng chung cho giao diện và thực nghiệm."""
import time

from baseline import cheapest_insertion, hill_climbing
from version1 import nearest_first
from version2 import version2
from version3 import version3

VERSION_1 = "Version 1"
VERSION_2 = "Version 2"
VERSION_3 = "Version 3"
ALGORITHMS = {
    VERSION_1: nearest_first,
    VERSION_2: version2,
    VERSION_3: version3,
    "Cheapest insertion": cheapest_insertion,
    "Hill climbing": hill_climbing,
}


def timed(solve, problem):
    """Trả về (lời giải, số giây đã chạy)."""
    began = time.perf_counter()
    routes = solve(problem)
    return routes, time.perf_counter() - began
