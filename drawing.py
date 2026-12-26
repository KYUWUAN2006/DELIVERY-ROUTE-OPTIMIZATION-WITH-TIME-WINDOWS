"""Các hình vẽ, dùng chung cho giao diện và thực nghiệm."""
import matplotlib.pyplot as plt

VEHICLE_COLOURS = plt.get_cmap("tab20").colors
ALGORITHM_COLOURS = {"Version 1": "#f47230", "Version 2": "#257de0", "Version 3": "#a8327e", "Cheapest insertion": "#f2a600",
                     "Hill climbing": "#00b894", "Best known": "#8a8a8a"}


def draw_routes(ax, problem, routes, only=None):
    """Mỗi xe một màu, từ xe 21 thì màu lặp lại nhưng là nét đứt. Bảng chú thích nằm bên phải hình.

    only là số thứ tự của một xe: xe đó giữ màu, các xe khác thành xám nhạt.
    """
    depot = problem.customers[0]
    ax.plot(depot.x, depot.y, "s", color="black", markersize=9, zorder=3, label="Depot")
    for k, route in enumerate(routes, 1):
        chosen = only in (None, k)
        points = [problem.customers[i] for i in [0, *route, 0]]
        ax.plot([c.x for c in points], [c.y for c in points], "-o" if k <= 20 else "--o",
                color=VEHICLE_COLOURS[(k - 1) % 20] if chosen else "#e0e0e0",
                linewidth=1.3 if only is None else 2, markersize=3 if only is None else 4, zorder=2 if chosen else 1,
                label=f"Vehicle {k}" if chosen else "_")
        if chosen:
            for c in points[1:-1]:
                ax.annotate(str(c.id), (c.x, c.y), xytext=(3, 3), textcoords="offset points",
                            fontsize=6 if only is None else 9)
    if only is not None:
        ax.plot([], [], "-o", color="#e0e0e0", label="Other vehicles")
    ax.legend(loc="upper left", bbox_to_anchor=(1, 1), frameon=False, fontsize=8,
              ncols=2 if only is None and len(routes) > 20 else 1)
    ax.set_xlabel("Location (x)")
    ax.set_ylabel("Location (y)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.axis("equal")                                        # hai trục cùng tỉ lệ để độ dài nhìn đúng


def draw_comparison(names, vehicles, distances):
    """Hai biểu đồ cột ngang cạnh nhau: số xe và quãng đường của từng thuật toán."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
    for ax, title, values in (axes[0], "Vehicles used (fewer is better)", vehicles), (axes[1], "Total distance (shorter is better)", distances):
        bars = ax.barh(names, values, 0.65, color=[ALGORITHM_COLOURS[n] for n in names])
        ax.bar_label(bars, fmt="%.0f", padding=4, fontsize=11)
        ax.set_title(title, loc="left", fontsize=12)
        ax.set_xticks([])
        ax.tick_params(length=0, labelsize=11)
        ax.spines[:].set_visible(False)
    axes[0].invert_yaxis()                                  # thuật toán đầu tiên nằm trên cùng
    fig.tight_layout()
    return fig
