"""Chạy mọi cách giải trên 56 bộ đề, so với kỷ lục, ghi số liệu và hình vào results/. Chạy: py experiments.py"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from algorithms import ALGORITHMS, VERSION_1, VERSION_2, VERSION_3, timed
from check import cost, violations
from drawing import ALGORITHM_COLOURS, draw_routes
from models import best_known, instance_names, load
from version1 import nearest_first
from version2 import push_back, remove_vehicles, version2
from version3 import version3

RESULTS = Path(__file__).parent / "results"


# Thêm hai cách để biết từng bước của phiên bản 2 đóng góp bao nhiêu.
EXPERIMENTS = ALGORITHMS | {
    "Version 1 + push back only": lambda p: [push_back(p, r) for r in nearest_first(p)],
    "Version 1 + remove vehicles only": lambda p: remove_vehicles(p, nearest_first(p)),
}


def run(name):
    p, (best_v, best_d), rows = load(name), best_known()[name], []
    for algorithm, solve in EXPERIMENTS.items():
        routes, seconds = timed(solve, p)
        v, d = cost(p, routes)
        # Phiên bản 1 có thể dùng quá số xe, tính là một lỗi. Có thêm lỗi nào khác nghĩa là code sai.
        assert len(violations(p, routes)) == (v > p.vehicles), (name, algorithm)
        rows.append({"instance": name, "group": name[:-2], "algorithm": algorithm, "vehicles": v,
                     "distance": d, "best_vehicles": best_v, "best_distance": best_d,
                     "too_many_vehicles": v > p.vehicles, "seconds": seconds})
    return rows


def summarise(t):
    """Trung bình trên các bộ đề, thêm dòng kỷ lục."""
    s = t.groupby("algorithm", sort=False).agg(
        vehicles=("vehicles", "mean"), distance=("distance", "mean"),
        too_many_vehicles=("too_many_vehicles", "sum"), seconds=("seconds", "mean"))
    s.loc["Best known"] = [t.best_vehicles.mean(), t.best_distance.mean(), 0, float("nan")]
    s["distance_gap_%"] = 100 * (s.distance / s.distance["Best known"] - 1)
    return s.round(2)


def compare_with_best(t):
    """So từng bộ đề: phiên bản 2 và 3 với kỷ lục, rồi với leo đồi."""
    hill = t[t.algorithm == "Hill climbing"].set_index("instance")
    lines = []
    for name in (VERSION_2, VERSION_3):
        mine = t[t.algorithm == name].set_index("instance")
        extra = mine.vehicles - mine.best_vehicles
        same = mine[extra == 0]
        longer = 100 * (same.distance / same.best_distance - 1).mean()
        wins = sum((mine.vehicles[n], mine.distance[n]) < (hill.vehicles[n], hill.distance[n]) for n in mine.index)
        lines += [f"{name} dùng số xe bằng kỷ lục ở {len(same)} bộ, hơn một xe ở {sum(extra == 1)} bộ.",
                  f"  Ở {len(same)} bộ bằng số xe đó, đường dài hơn kỷ lục trung bình {longer:.0f}%.",
                  f"  {name} tốt hơn leo đồi ở {wins} trên {len(mine)} bộ."]
    return "\n".join(lines)


def draw_bars(t, column, title, file):
    """Mỗi nhóm bộ đề một cụm cột: phiên bản 1, 2, 3, leo đồi, kỷ lục."""
    means = t.pivot_table(index="group", columns="algorithm", values=column, sort=False)
    means["Best known"] = t.groupby("group", sort=False)["best_" + column].mean()
    fig, ax = plt.subplots(figsize=(7.4, 3.5), dpi=200)
    for k, name in enumerate((VERSION_1, VERSION_2, VERSION_3, "Hill climbing", "Best known")):
        bars = ax.bar([g + (k - 2) * 0.18 for g in range(len(means))], means[name], 0.165,
                      color=ALGORITHM_COLOURS[name], label=name)
        ax.bar_label(bars, fmt="%.0f" if column == "distance" else "%.1f", fontsize=6, color="#444444", padding=1)
    ax.set_xticks(range(len(means)), means.index)
    ax.set_title(title, loc="left", fontsize=10, pad=24)
    ax.set_xlabel("Instance group")
    ax.set_ylabel("Vehicles" if column == "vehicles" else "Distance units")
    ax.legend(ncols=5, frameon=False, fontsize=8, loc="lower left", bbox_to_anchor=(-0.01, 1.0))
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="y", color="#e5e5e5", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, labelsize=8)
    fig.tight_layout()
    fig.savefig(RESULTS / file)
    plt.close(fig)


def draw_before_and_after(name):
    """Bộ đề name trước và sau khi chuyển từng khách: phiên bản 2 và phiên bản 3."""
    p = load(name)
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 4), dpi=200)
    for ax, title, solve in (axes[0], VERSION_2, version2), (axes[1], VERSION_3, version3):
        routes = solve(p)
        draw_routes(ax, p, routes)
        for note in list(ax.texts):                        # hình in nhỏ: bỏ số thứ tự khách cho dễ nhìn
            note.remove()
        if ax is axes[0]:                                  # hai hình cùng bảng chú thích, giữ một bảng
            ax.get_legend().remove()
        ax.set_title("%s: %d vehicles, distance %.0f" % (title, *cost(p, routes)), loc="left", fontsize=10)
    fig.tight_layout()
    fig.savefig(RESULTS / f"{name}_before_after.png")
    plt.close(fig)


def main():
    RESULTS.mkdir(exist_ok=True)
    with ProcessPoolExecutor() as pool:
        t = pd.DataFrame([row for rows in pool.map(run, instance_names()) for row in rows])
    t.round(3).to_csv(RESULTS / "all_runs.csv", index=False)
    summary = summarise(t)
    summary.to_csv(RESULTS / "summary.csv")
    print(summary.to_string())
    print(compare_with_best(t))
    draw_bars(t, "vehicles", "Average number of vehicles per instance group (lower is better)", "vehicles.png")
    draw_bars(t, "distance", "Average total distance per instance group (lower is better)", "distance.png")
    draw_before_and_after("C103")
    print("Đã ghi vào", RESULTS)


if __name__ == "__main__":
    main()
