"""Giao diện demo, đủ 5 chức năng. Chạy: py -m streamlit run app.py

File này chỉ lo hiển thị. Danh sách thuật toán nằm ở algorithms.py.
"""
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from algorithms import ALGORITHMS, VERSION_3, timed
from check import EPS, check_input, cost, distance, route_errors, simulate, violations
from drawing import draw_comparison, draw_routes
from models import Customer, Problem, best_known, instance_names, line_example, load, parse_solomon

COLUMNS = ["id", "x", "y", "demand", "ready", "due", "service"]
# Tên cột trên màn hình và lời giải thích khi rê chuột vào tên cột.
HEADERS = {
    "id": st.column_config.NumberColumn("Customer (id)", help="0 is the depot"),
    "x": st.column_config.NumberColumn("Location (x)", help="Horizontal position on the map"),
    "y": st.column_config.NumberColumn("Location (y)", help="Vertical position on the map"),
    "demand": st.column_config.NumberColumn("Goods (demand)", help="Amount of goods to deliver"),
    "ready": st.column_config.NumberColumn("Opens at (ready)", help="Earliest time the delivery can start"),
    "due": st.column_config.NumberColumn("Closes at (due)", help="Latest time the delivery can start"),
    "service": st.column_config.NumberColumn("Unload (service)", help="Time the vehicle stays to unload"),
}
EXAMPLE = "Small example (5 customers on a line)"
TABS = ["1 Orders", "2 Check constraints", "3 Plan routes", "4 Draw routes", "5 Compare algorithms"]
st.set_page_config(page_title="Delivery Route Optimization", layout="wide")


def use(problem):
    """Đổi sang bài toán khác: bỏ kết quả cũ và vẽ lại bảng nhập."""
    st.session_state.problem = problem
    st.session_state.table_number = st.session_state.get("table_number", 0) + 1      # số mới thì bảng được vẽ lại
    for key in ("plan", "comparison"):
        st.session_state.pop(key, None)


def go_to(number):
    """Chuyển sang tab số number. Streamlit chỉ cho đổi tab trước khi vẽ, nên ghi lại rồi chạy lại trang."""
    st.session_state.next_tab = TABS[number - 1]
    st.rerun()


def next_button(label, number):
    """Nút chuyển tab, luôn nằm bên phải ở cuối tab."""
    _, _, right = st.columns(3)
    if right.button(label, width="stretch"):
        go_to(number)


if "problem" not in st.session_state:
    use(load("C101"))

st.title("Delivery Route Optimization")
st.caption("Plans which vehicle serves which customer, and in what order, with vehicle capacity and time windows.")
if "next_tab" in st.session_state:
    st.session_state.tab = st.session_state.pop("next_tab")
tab_input, tab_check, tab_plan, tab_map, tab_compare = st.tabs(TABS, key="tab", on_change="rerun")
# Căn giữa nội dung trong ô thả file, và bỏ viền đỏ mà Streamlit để sót ở tab không còn được chọn.
st.html("""<style>
.stMainBlockContainer {padding-top: 2.5rem}
[data-testid='stFileUploaderDropzone'] {flex-direction: column; align-items: center; justify-content: center; text-align: center}
[data-testid='stFileUploaderDropzoneInstructions'] {justify-content: center}
[data-testid='stTab'][aria-selected='false']:not(:focus, :hover) {color: inherit !important}
[data-testid='stTab']:not(:focus) {box-shadow: none !important}
</style>""")

with tab_input:
    p, number = st.session_state.problem, st.session_state.table_number
    _, middle, _ = st.columns([1, 2, 1])
    with middle:
        names = [EXAMPLE, *instance_names()]
        current = EXAMPLE if p.name == line_example().name else p.name
        choice = st.selectbox("Sample data", names, index=names.index(current) if current in names else None,
                              placeholder="Choose a sample", key=f"s{number}")
        if st.button("Load sample", width="stretch", disabled=choice is None):
            use(line_example() if choice == EXAMPLE else load(choice))
            st.rerun()
        if choice not in (None, current):                  # đã chọn mà chưa bấm nút thì nhắc
            st.caption(f"{choice} is not loaded yet. Press Load sample to use it.")
        file = st.file_uploader("Or open a file in Solomon format", type="txt", key=f"f{number}")
        if file:
            if st.button("Load file", width="stretch"):
                try:
                    use(parse_solomon(file.getvalue().decode("utf-8")))
                    st.rerun()
                except UnicodeDecodeError:
                    st.error("This file could not be read: it is not a plain text file.")
                except ValueError as e:
                    st.error(f"This file could not be read: {e}")
            else:
                st.caption("This file is not loaded yet. Press Load file to use it.")

    st.subheader(f"Current data: {p.name}, {len(p.customers) - 1} customers")
    a, b = st.columns(2)
    vehicles = a.number_input("Vehicles available", 1, None, p.vehicles, key=f"v{number}")
    capacity = b.number_input("Capacity of each vehicle", 1, None, p.capacity, key=f"c{number}")
    st.caption("Row 0 is the depot. Edit any cell or add an order at the bottom, then press a button below. "
               "One unit of distance takes one unit of time.")
    original = pd.DataFrame([[getattr(c, k) for k in COLUMNS] for c in p.customers], columns=COLUMNS)
    table = st.data_editor(original,
                           num_rows="dynamic", hide_index=True, disabled=["id"], column_config=HEADERS, key=f"t{number}", width="stretch")
    rows = table.drop(columns="id").dropna(how="all")          # bỏ các dòng trống
    changed = ((vehicles, capacity) != (p.vehicles, p.capacity)
               or rows.values.tolist() != original.drop(columns="id").values.tolist())
    left, _, right = st.columns(3)
    stay = left.button("Apply changes", type="primary", width="stretch")
    move_on = right.button("Apply and go to Plan routes", width="stretch")
    if stay or move_on:
        if 0 not in rows.index:
            st.error("Changes were not applied: row 0 is the depot and cannot be deleted.")
        elif rows.isna().any().any():
            st.error("Changes were not applied: an order has an empty cell.")
        elif len(rows) < 2:
            st.error("Changes were not applied: at least one customer is needed.")
        else:
            customers = [Customer(i, *row) for i, row in enumerate(rows.values.tolist())]
            if changed:                                    # không sửa gì thì giữ kết quả đã xếp
                use(Problem(p.name, vehicles, capacity, customers))
                st.toast("Changes applied.")
            elif stay:
                st.toast("There are no changes to apply.")
            if move_on:
                go_to(3)
            st.rerun()

p = st.session_state.problem
errors = check_input(p)
if changed:
    for tab in (tab_check, tab_plan, tab_map, tab_compare):
        tab.warning("The table in tab 1 has changes that are not applied yet. This tab still uses the old data.")

with tab_check:
    st.write("**The input data.** Can every customer be served at all?")
    # Nhiều lỗi thì cho cuộn, để phần bên dưới không bị đẩy đi xa.
    with st.container(height=320 if len(errors) > 4 else "content"):
        for e in errors:
            st.error(e)
    if not errors:
        st.success("No problem found in the input.")
    st.write("**A route you type yourself.** Enter customer numbers in visiting order, for example: 2, 3, 4")
    text = st.text_input("Route")
    if text:
        try:
            route = [int(w) for w in text.replace(",", " ").split()]
        except ValueError:
            route = []
        if not route or len(set(route)) < len(route) or not all(1 <= i < len(p.customers) for i in route):
            st.error(f"Use different whole numbers from 1 to {len(p.customers) - 1}.")
        else:
            rows, back = simulate(p, route)
            late = [start > p.customers[i].due + EPS for i, _, start, _ in rows]
            st.dataframe(pd.DataFrame(
                [[i, a, s, p.customers[i].due, "late" if bad else "ok"] for (i, a, s, _), bad in zip(rows, late)],
                columns=["customer", "arrives", "starts", "closes", "result"]).round(1), hide_index=True)
            st.write(f"Back at the depot at {back:.1f}. Distance {distance(p, route):.1f}.")
            broken = route_errors(p, route)
            for e in broken:
                st.error(f"{e.capitalize()}.")
            if not broken:
                st.success("This route breaks no constraint.")
    next_button("Go to Plan routes", 3)

with tab_plan:
    name = st.selectbox("Algorithm", ALGORITHMS, index=list(ALGORITHMS).index(VERSION_3))
    if st.button("Plan routes", type="primary", disabled=bool(errors)):
        st.session_state.plan = (name, *timed(ALGORITHMS[name], p))
    if errors:
        st.info("Fix the input problems shown in tab 2 first.")
    if "plan" in st.session_state:
        used, routes, seconds = st.session_state.plan
        v, d = cost(p, routes)
        st.subheader(f"Result of {used}")
        m = st.columns(3)
        m[0].metric("Vehicles", v)
        m[1].metric("Total distance", f"{d:.1f}")
        m[2].metric("Time", f"{seconds:.2f} s")
        broken = violations(p, routes)
        for e in broken:
            st.error(e)
        if not broken:
            st.success("Every constraint is satisfied.")
        st.dataframe(pd.DataFrame(
            [[k, " → ".join(map(str, r)), sum(p.customers[i].demand for i in r), round(distance(p, r), 1),
              round(simulate(p, r)[1], 1)] for k, r in enumerate(routes, 1)],
            columns=["vehicle", "customers in order", "load", "distance", "back at depot"]),
            hide_index=True, width="stretch")
        next_button("Go to Draw routes", 4)

with tab_map:
    if "plan" not in st.session_state:
        st.info("Plan the routes in tab 3 first.")
    else:
        routes = st.session_state.plan[1]
        only = st.selectbox("Show", [None, *range(1, len(routes) + 1)],
                            format_func=lambda k: f"Vehicle {k}" if k else "All vehicles")
        fig, ax = plt.subplots(figsize=(9, 6))
        draw_routes(ax, p, routes, only)
        st.pyplot(fig, width="content")
        st.caption("Each line is the route of one vehicle. Each number is a customer (id), as in tab 1.")
        plt.close(fig)
        next_button("Go to Compare algorithms", 5)

with tab_compare:
    st.write("Runs every algorithm on the current data. Fewer vehicles come first, then shorter distance.")
    if st.button("Compare", type="primary", disabled=bool(errors)):
        rows = []
        with st.spinner("Running…"):
            for name, solve in ALGORITHMS.items():
                routes, seconds = timed(solve, p)
                v, d = cost(p, routes)
                rows.append([name, v, round(d, 1), "no" if violations(p, routes) else "yes", f"{seconds:.2f}"])
        # Chỉ ghi kỷ lục khi dữ liệu còn đúng như bộ đề gốc, chưa bị sửa.
        if p.name in best_known() and vars(p) == vars(load(p.name)):
            v, d = best_known()[p.name]
            rows.append(["Best known", v, round(d, 1), "yes", ""])
        st.session_state.comparison = pd.DataFrame(rows, columns=["algorithm", "vehicles", "distance", "valid", "seconds"])
    if errors:
        st.info("Fix the input problems shown in tab 2 first.")
    if "comparison" in st.session_state:
        t = st.session_state.comparison
        fig = draw_comparison(t["algorithm"], t["vehicles"], t["distance"])
        st.pyplot(fig)
        plt.close(fig)
        st.dataframe(t, hide_index=True, width="stretch")
        if "Best known" in set(t["algorithm"]):
            st.caption("Best known results are published by SINTEF.")
