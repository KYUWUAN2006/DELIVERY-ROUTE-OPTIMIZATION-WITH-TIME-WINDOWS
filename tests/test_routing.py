"""Chạy: py -m pytest"""
from itertools import permutations

import pytest

from baseline import hill_climbing
from check import check_input, cost, distance, route_errors, simulate, violations
from models import DATA, Customer, Problem, instance_names, line_example, load, move_example, parse_solomon
from version1 import nearest_first
from version2 import best_place, push_back, remove_vehicles, version2
from version3 import version3


def table_example():
    """Ví dụ giải tay đầu tiên: khách A đến E, 2 xe chở 10, khoảng cách cho sẵn trong bảng."""
    rows = [(4, 0, 10), (3, 10, 20), (3, 15, 30), (5, 0, 10), (4, 15, 30)]
    p = Problem("TABLE", 2, 10, [Customer(0, 0, 0, 0, 0, 1000, 0)] +
                [Customer(i, 0, 0, q, ready, due, 0) for i, (q, ready, due) in enumerate(rows, 1)])
    p.dist = [[0, 5, 10, 8, 6, 10], [5, 0, 5, 5, 10, 15], [10, 5, 0, 6, 14, 20],
              [8, 5, 6, 0, 10, 17], [6, 10, 14, 10, 0, 8], [10, 15, 20, 17, 8, 0]]
    return p


def test_version1_gives_the_routes_found_by_hand():
    assert nearest_first(table_example()) == [[1, 2, 3], [4, 5]]


def test_vehicle_waits_when_early():
    rows, _ = simulate(table_example(), [4, 5])
    assert rows[1] == (5, 14, 15, 15)


def test_line_example_costs():
    p = line_example()
    assert cost(p, nearest_first(p)) == (2, 24)            # quên khách A đang gấp
    assert distance(p, [3, 1, 5, 2, 4]) == 48              # đóng cửa sớm trước: đúng giờ nhưng đi xa
    assert version2(p) == [[1, 2, 3, 4, 5]]                # 1 xe, 24 km
    assert cost(p, version2(p)) == (1, 24)


def test_inserting_a_into_the_other_route():
    p = line_example()
    assert best_place(p, [[2, 3, 4, 5]], 1)[2] == [1, 2, 3, 4, 5]


def test_push_back_shortens_48_to_24():
    p = line_example()
    assert push_back(p, [3, 1, 5, 2, 4]) == [1, 2, 3, 5, 4]
    assert distance(p, [1, 2, 3, 5, 4]) == 24


def test_version3_moves_one_customer_to_another_vehicle():
    p = move_example()
    assert version2(p) == [[1, 2, 3], [4]]
    assert cost(p, version2(p)) == (2, 40)
    assert version3(p) == [[1, 2], [3, 4]]                 # C sang đi cùng xe với D
    assert cost(p, version3(p)) == (2, 28)


def test_line_example_is_optimal():
    p = line_example()
    valid = [distance(p, r) for r in permutations(range(1, 6)) if not route_errors(p, r)]
    assert min(valid) == 24


def test_each_constraint_is_detected():
    p = table_example()
    assert "over capacity" in route_errors(p, [1, 2, 3, 5])[0]
    assert "late" in route_errors(p, [1, 4])[0]
    p.customers[0].due = 20
    assert route_errors(p, [1, 2, 3]) == ["back at the depot too late"]
    assert "missed" in violations(table_example(), [[1, 2, 3], [4]])[0]
    assert "vehicles" in violations(line_example(), [[1], [2], [3, 4, 5]])[0]


def test_bad_input_is_reported():
    p = line_example()
    p.customers[1].due = 1                                 # A cách kho 3 km, không thể tới kịp
    assert "customer 1" in check_input(p)[0]
    with pytest.raises(ValueError):
        parse_solomon("not a data file")


def test_vehicle_leaves_when_the_depot_opens():
    p = line_example()
    p.customers[0].ready = 50                              # A đóng cửa lúc 18, kho mở lúc 50
    assert route_errors(p, [1]) == ["customer 1 is served late"]


def test_damaged_customer_line_is_not_skipped():
    text = (DATA / "solomon" / "R101.txt").read_text().rstrip()
    with pytest.raises(ValueError):
        parse_solomon(text + " 7")                         # dòng cuối thừa một số
    with pytest.raises(ValueError):
        parse_solomon(text[:-2] + "x")                     # dòng cuối có chữ


def test_files_that_would_break_the_app_are_rejected():
    line = "\n%s 3 4 1 0 100 5"
    start = "NAME\nNUMBER CAPACITY\n%s 10\nCUST NO." + line % 0
    assert len(parse_solomon(start % 2 + line % 1).customers) == 2
    for bad in (start % 0 + line % 1, start % 2 + line % 2, start % 2 + "\n1 nan 4 1 0 100 5"):
        with pytest.raises(ValueError):                    # không có xe, sai số thứ tự, tọa độ không phải số
            parse_solomon(bad)


def test_all_56_files_can_be_read():
    names = instance_names()
    assert len(names) == 56
    assert all(len(load(n).customers) == 101 and not check_input(load(n)) for n in names)


@pytest.mark.parametrize("name", ["C101", "C201", "R101", "R201", "RC101", "RC201"])
def test_solutions_are_valid_and_get_better(name):
    p = load(name)
    first = nearest_first(p)
    fewer = remove_vehicles(p, first)
    final = version2(p)
    moved = version3(p)
    for routes in (first, fewer, final, moved, hill_climbing(p)):
        assert len(violations(p, routes)) == (len(routes) > p.vehicles)      # chỉ có thể lỗi dùng quá số xe
    assert len(fewer) <= len(first)
    assert cost(p, moved) <= cost(p, final) <= cost(p, first)
    assert all(distance(p, push_back(p, r)) <= distance(p, r) for r in first)
