"""Vẽ 2 hình cho slide so sánh: F1 trên synthetic (Hình 2) và thời gian chạy.

Chỉ đọc kết quả có sẵn, không chạy lại thuật toán.
  - F1 đối thủ: results/paper_comparison/ (tạo bởi
    AntiBenford_Data_Handoff_v2/paper_comparison/run_paper_comparison.py,
    nhánh method/baselines-spartan2: mọi đối thủ là spartan2, cấu hình như paper).
  - F1 và runtime AntiBenford trên synthetic: results/benchmark_comparison.csv (có hậu kiểm).
  - Runtime theo bộ dữ liệu (synthetic + ethereum_clean): runtime_comparison.png.
  - Runtime theo snapshot cộng dồn 2019 như Hình 5b: runtime_snapshots.png (paper | nhóm).
Chạy: python results/competitor_comparison/make_comparison_figures.py
"""
import csv
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

OUT = Path(__file__).resolve().parent
RES = OUT.parent
METHODS = ["antibenford", "holoscope", "eigenspokes", "flowscope"]
NAME = dict(zip(METHODS, ["AntiBenford", "HoloScope", "EigenSpokes", "FlowScope"]))
COLOR = dict(zip(METHODS, ["#1b3d78", "#b04e00", "#037a6a", "#9b3060"]))  # giữ màu cũ của từng thuật toán
LINE = {  # kiểu đường + marker để phân biệt cả khi in đen trắng
    "antibenford": dict(ls="-", marker="o", lw=4.5, ms=13, mfc="white", mew=2.5),
    "holoscope": dict(ls="--", marker="s", lw=2.5, ms=11, mfc="white", mew=2.5),
    "eigenspokes": dict(ls="-.", marker="^", lw=2.5, ms=12, mfc="white", mew=2.5),
    "flowscope": dict(ls=":", marker="x", lw=3, ms=12, mew=3),
}
INK, MUTED, GRID, AXIS = "#172b45", "#33475f", "#dbe3ec", "#9aa5b4"
SIZES = [20, 50, 80, 110]

plt.rcParams.update({"font.size": 15, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": AXIS,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.labelsize": 17})


def vn(x, _=None):
    """Số kiểu Việt Nam cho nhãn trục: 0,01 · 1.000"""
    s = f"{x:,.2f}".rstrip("0").rstrip(".")
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def finish(fig, ax, title, path, ncol=5):
    ax.grid(axis="y", color=GRID, lw=1.2); ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title(title, loc="left", fontweight="bold", fontsize=24, pad=70)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.02), ncol=ncol, frameon=False,
              fontsize=15, handlelength=2.4, columnspacing=1.6)
    fig.savefig(path, dpi=320, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------- F1 trên synthetic (Hình 2 của paper)
# AntiBenford: cấu hình có hậu kiểm (5 cụm, ψ ≥ 2 lần nền), lấy từ results/benchmark_comparison.csv,
#   cùng số với slide kết quả AntiBenford và slide ablation. Đối thủ: results/paper_comparison/.
with (RES / "benchmark_comparison.csv").open(encoding="utf-8") as f:
    AB_SYN = {r["dataset"]: r for r in csv.DictReader(f)
              if r["method"] == "antibenford" and r["dataset"].startswith("synthetic")}


def f1(m, s):
    if m == "antibenford":
        return float(AB_SYN[f"synthetic_size{s}"]["f1"])
    p = RES / "paper_comparison" / m / f"synthetic_size{s}" / "metrics.json"
    return json.loads(p.read_text(encoding="utf-8"))["f1"]


# Kiểu như Hình 2 của paper: đường + marker (EigenSpoke x, HoloScope tròn, AntiBenford thoi),
# chú giải bên phải cùng thứ tự paper. Không vẽ FlowScope như paper: synthetic là đồ thị hai phía,
# không có ví vừa gửi vừa nhận nên FlowScope (tìm luồng A -> M -> C) cho điểm 0 và trả toàn đồ thị.
F1_ORDER = ["eigenspokes", "holoscope", "antibenford"]
F1_STYLE = {
    "eigenspokes": dict(ls="-", marker="x", lw=2.5, ms=13, mew=3),
    "holoscope": dict(ls="-", marker="o", lw=2.5, ms=15, mfc="white", mew=2.5),
    "antibenford": dict(ls="-", marker="D", lw=3.5, ms=11),
}
fig, ax = plt.subplots(figsize=(9, 6.2))
for m in F1_ORDER:
    ys = [f1(m, s) for s in SIZES]
    print(NAME[m].ljust(12), [round(y, 3) for y in ys])
    ax.plot(SIZES, ys, color=COLOR[m], label=NAME[m], zorder=5 if m == "antibenford" else 3, clip_on=False, **F1_STYLE[m])
ax.set_xticks(SIZES); ax.set_ylim(0, 1.08)
ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:.1f}".replace(".", ",")))
ax.set_xlabel("Kích thước khối bất thường"); ax.set_ylabel("F1")
ax.grid(axis="y", color=GRID, lw=1.2); ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
# Chú giải một hàng phía trên trục, không tiêu đề: slide đã có tiêu đề.
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=3, frameon=False, fontsize=16,
          handlelength=2.2, columnspacing=1.4)
fig.savefig(OUT / "synthetic_f1_comparison.png", dpi=320, bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------- Thời gian chạy theo bộ dữ liệu: synthetic + ethereum_clean (cùng bộ ở phần Dữ liệu).
# Mọi thuật toán đo cùng cách: từ sau khi đọc CSV đến khi có tập nút.
#   synthetic: results/paper_comparison/<m>/<ds>/metrics.json
#   ethereum_clean: results/benchmark_comparison.csv (đối thủ spartan2 0.1.3-post4,
#     AntiBenford bản Python của nhóm, 5 cụm, hậu kiểm)
with (RES / "benchmark_comparison.csv").open(encoding="utf-8") as f:
    CLEAN = {r["method"]: float(r["runtime_sec"]) for r in csv.DictReader(f) if r["dataset"] == "ethereum_clean"}


def runtime(m, ds):
    if ds == "ethereum_clean":
        return CLEAN[m]
    if m == "antibenford":
        return float(AB_SYN[ds]["runtime_sec"])
    p = RES / "paper_comparison" / m / ds / "metrics.json"
    return json.loads(p.read_text(encoding="utf-8"))["runtime_sec"]


groups = [(f"synthetic_size{s}", f"Syn-{s}") for s in SIZES] + [("ethereum_clean", "ethereum_clean")]
ORDER = ["antibenford", "flowscope", "holoscope", "eigenspokes"]  # thứ tự như Hình 5b của paper
fig, ax = plt.subplots(figsize=(12, 6))
w = 0.2
for i, m in enumerate(ORDER):
    ys = [runtime(m, ds) for ds, _ in groups]
    print(NAME[m].ljust(12), [round(y, 3) for y in ys])
    ax.bar([j + (i - 1.5) * w for j in range(len(groups))], ys, w * 0.9, color=COLOR[m], label=NAME[m])
ax.set_yscale("log"); ax.set_ylim(0.01, 100)
ax.yaxis.set_major_formatter(FuncFormatter(vn))
ax.set_xticks(range(len(groups)), [l for _, l in groups], rotation=30, ha="right", rotation_mode="anchor")
ax.tick_params(axis="x", length=0)
ax.set_ylabel("Thời gian chạy (giây, thang log)")
ax.grid(axis="y", color=GRID, lw=1.2); ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False, fontsize=15)
ax.set_title("Thời gian chạy theo bộ dữ liệu", loc="left", fontweight="bold", fontsize=22, pad=16)
fig.savefig(OUT / "runtime_comparison.png", dpi=320, bbox_inches="tight", facecolor="white")
plt.close(fig)

# Số ETH tuần/tháng 1/2019 (giao dịch gốc), chỉ dùng cho hai hình phụ bên dưới, không có trong slide.
#   đối thủ: results/eth_spartan2_mt/<m>/<ds>/run_info.json; AntiBenford: ethereum_expanded_comparison.csv
with (RES / "ethereum_expanded_comparison.csv").open(encoding="utf-8") as f:
    E_OLD = {(r["dataset"], r["method"]): float(r["runtime_sec"]) for r in csv.DictReader(f)}


def runtime_eth(m, ds):
    if m == "antibenford":
        return E_OLD[ds, m]
    return json.loads((RES / "eth_spartan2_mt" / m / ds / "run_info.json").read_text(encoding="utf-8"))["runtime_sec"]


# ---------- Thời gian chạy trên snapshot Ethereum 2019 cộng dồn (Hình 5b của paper)
# Trái: số đọc bằng mắt từ Hình 5b. Phải: số của nhóm.
#   AntiBenford C++ của tác giả: upstream_1057e46/scalability/<mốc>/solver*.log, "Total time"
#     (solver commit 1057e46, vá 64-bit + bỏ self-loop, 1 cụm, edgelist của tác giả).
#   AntiBenford C++ tối ưu của nhóm: upstream_1057e46/scalability/results.csv (khởi tạo + peeling).
#   Đối thủ: eth_spartan2_mt (giao dịch gốc tuần/tháng 1/2019 = cùng mạng với edgelist tác giả).
SNAPS = ["1 tuần", "1 tháng", "3 tháng", "6 tháng", "1 năm"]
PERIODS = ["week", "1month", "3month", "6month", "1year"]
PAPER = {"antibenford": [11, 55, 100, 270, 370], "holoscope": [80, 330, 420, 720, 1900],
         "eigenspokes": [5.5, 18, 28, 55, 85], "flowscope": [130, 400, 600, 1500, 1800]}
SCAL = RES / "upstream_1057e46" / "scalability"
ORIG_LOG = {"week": "week/solver.log", "1month": "1month/solver.log", "3month": "3month/solver_without_loops.log"}
orig = [int(re.search(r"Total time: (\d+) ms", (SCAL / ORIG_LOG[q]).read_text()).group(1)) / 1000
        if q in ORIG_LOG else None for q in PERIODS]
with (SCAL / "results.csv").open(encoding="utf-8") as f:
    cpp = {r["period"]: float(r["initialization_sec"]) + float(r["peeling_sec"]) for r in csv.DictReader(f)}
ours = {"antibenford": orig}
for m in METHODS[1:]:
    ours[m] = [runtime_eth(m, "eth_jan2019_week"), runtime_eth(m, "eth_jan2019"), None, None, None]

X = range(len(SNAPS))
fig, (axp, axn) = plt.subplots(1, 2, figsize=(15, 6.4), sharey=True)
for ax, data, sub in [(axp, PAPER, "Paper (Hình 5b, đọc từ hình)"), (axn, ours, "Nhóm")]:
    for m in METHODS:
        pts = [(x, y) for x, y in zip(X, data[m]) if y is not None]
        label = NAME[m] + (" (C++ của tác giả)" if ax is axn and m == "antibenford" else "")
        ax.plot(*zip(*pts), color=COLOR[m], label=label, zorder=5 if m == "antibenford" else 3, **LINE[m])
    ax.set_title(sub, loc="left", fontsize=18, fontweight="bold", pad=10)
    ax.set_xticks(list(X), SNAPS)
    ax.grid(axis="y", color=GRID, lw=1.2); ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
axn.plot(X, [cpp[q] for q in PERIODS], color=COLOR["antibenford"], ls=(0, (1, 1.6)), lw=2.5,
         marker="D", ms=10, label="AntiBenford (C++ tối ưu của nhóm)", zorder=4)
axp.set_yscale("log"); axp.set_ylim(0.3, 4000)
axp.yaxis.set_major_formatter(FuncFormatter(vn))
axp.set_ylabel("Giây (thang log)")
h, l = axn.get_legend_handles_labels()
order = [0, 2, 4, 3, 1]  # legend xếp theo cột; hàng 1: AntiBenford tác giả, tối ưu, HoloScope
h, l = [h[i] for i in order], [l[i] for i in order]
fig.legend(h, l, loc="lower left", bbox_to_anchor=(0.06, 0.94), ncol=3, frameon=False, fontsize=14,
           handlelength=2.6, columnspacing=1.6)
fig.suptitle("Thời gian chạy trên snapshot Ethereum 2019 cộng dồn", x=0.065, y=1.15, ha="left",
             fontweight="bold", fontsize=24)
fig.text(0.065, 0.0,
         "Nhóm: AntiBenford chạy solver C++ trên edgelist của tác giả (máy Mac, không gồm bước tính điểm Benford; "
         "bản của tác giả chưa chạy 6 tháng, 1 năm).\n"
         "Đối thủ: spartan2 0.1.3-post4 trên giao dịch gốc, BLAS đa luồng, máy i7-10850H; "
         "chỉ có 1 tuần, 1 tháng vì tác giả không công bố giao dịch gốc cho 3–12 tháng.\n"
         "Paper: giá trị đọc bằng mắt từ Hình 5b. Máy khác nhau nên chỉ so thứ tự nhanh chậm.",
         fontsize=11.5, color=MUTED, va="top", linespacing=1.5)
fig.savefig(OUT / "runtime_snapshots.png", dpi=240, bbox_inches="tight", facecolor="white")
plt.close(fig)
# ---------- Cùng số của nhóm, vẽ theo kiểu Hình 5b: cột nhóm, thang log, thứ tự thuật toán như paper.
# AntiBenford chỉ dùng solver của tác giả; ô chưa có số để trống (không trộn bản tối ưu của nhóm).
fig, ax = plt.subplots(figsize=(11, 6))
w = 0.2
for i, m in enumerate(ORDER):
    for j, y in enumerate(ours[m]):
        if y is not None:
            ax.bar(j + (i - 1.5) * w, y, w * 0.9, color=COLOR[m], label=NAME[m] if j == 0 else None)
ax.set_yscale("log"); ax.set_ylim(1, 3000)
ax.yaxis.set_major_formatter(FuncFormatter(vn))
ax.set_xticks(list(X), SNAPS, rotation=30, ha="right", rotation_mode="anchor")
ax.tick_params(axis="x", length=0)
ax.set_ylabel("Thời gian chạy (giây, thang log)")
ax.grid(axis="y", color=GRID, lw=1.2); ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False, fontsize=15)
ax.set_title("Thời gian chạy trên snapshot Ethereum 2019 cộng dồn", loc="left", fontweight="bold",
             fontsize=22, pad=16)
fig.text(0.125, -0.13,
         "AntiBenford: solver C++ của tác giả trên edgelist tác giả công bố (máy Mac), chưa chạy 6 tháng, 1 năm.\n"
         "Đối thủ: spartan2 0.1.3-post4 trên giao dịch gốc (máy i7-10850H); tác giả không công bố giao dịch gốc cho 3–12 tháng.",
         fontsize=11.5, color=MUTED, va="top", linespacing=1.5)
fig.savefig(OUT / "runtime_fig5b.png", dpi=240, bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------- Thời gian chạy trên ethereum_clean (đồ thị thực nghiệm chính của nhóm), kiểu cột như Hình 5b.
# Số lấy từ results/benchmark_comparison.csv: đối thủ chạy lại bằng spartan2 0.1.3-post4,
# AntiBenford là bản Python của nhóm (5 cụm, hậu kiểm).
fig, ax = plt.subplots(figsize=(9, 6))
for i, m in enumerate(ORDER):
    ax.bar(i, CLEAN[m], 0.62, color=COLOR[m])
    ax.text(i, CLEAN[m] + 0.6, f"{CLEAN[m]:.1f}".replace(".", ",") + " s",
            ha="center", va="bottom", fontsize=16, color=INK)
ax.set_xticks(range(len(ORDER)), [NAME[m] for m in ORDER])
ax.tick_params(axis="x", length=0, labelsize=16)
ax.set_ylim(0, 46)
ax.set_ylabel("Thời gian chạy (giây)")
ax.grid(axis="y", color=GRID, lw=1.2); ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
# Không tiêu đề, không chú thích: dùng trong slide 4, slide đã có tiêu đề và chú thích.
fig.savefig(OUT / "runtime_ethereum_clean.png", dpi=240, bbox_inches="tight", facecolor="white")
plt.close(fig)
print("ethereum_clean", {m: round(CLEAN[m], 2) for m in ORDER})

for m in METHODS:
    print(NAME[m].ljust(12), "paper", PAPER[m], "| nhóm", [None if y is None else round(y, 2) for y in ours[m]])
print("AntiBenford C++ tối ưu", [round(cpp[q], 2) for q in PERIODS])
print("OK")

# ---------- Slide 4: thời gian chạy trên 2 mốc cộng dồn đầu của Hình 5b (ETH 2019: 1 tuần, 1 tháng),
# giao dịch gốc nên chạy được cả 4 thuật toán. Kiểu như Hình 5b: cột nhóm, thang log, thứ tự paper.
#   đối thủ: results/eth_spartan2_mt/<m>/<ds>/run_info.json (spartan2 0.1.3-post4, HoloScope --cols nnz)
#   AntiBenford: theo đúng cách tác giả làm = phần Python (điểm KL từng ví + trọng số cạnh,
#   upstream_1057e46/datasets/time_kl_weights.py -> scalability/python_kl_weights_times.json)
#   + bộ giải DSP C++ của tác giả commit 1057e46 ("Total time" trong scalability/<mốc>/solver.log), 1 cụm.
SNAP = [("eth_jan2019_week", "1 tuần\n(1,4 triệu giao dịch)"), ("eth_jan2019", "1 tháng\n(6,1 triệu giao dịch)")]
UP = OUT.parent / "upstream_1057e46" / "scalability"
PY_PART = json.loads((UP / "python_kl_weights_times.json").read_text())
CPP_DIR = {"eth_jan2019_week": "week", "eth_jan2019": "1month"}
def ab_hybrid(ds):
    log = (UP / CPP_DIR[ds] / "solver.log").read_text()
    cpp = float(log.split("Total time:")[1].split("ms")[0]) / 1000
    return PY_PART[ds]["score_weight_sec"] + cpp
def runtime_2019(m, ds):
    return ab_hybrid(ds) if m == "antibenford" else runtime_eth(m, ds)
fig, ax = plt.subplots(figsize=(9, 6))
w = 0.2
for i, m in enumerate(ORDER):
    ys = [runtime_2019(m, ds) for ds, _ in SNAP]
    xs = [j + (i - 1.5) * w for j in range(len(SNAP))]
    ax.bar(xs, ys, w * 0.9, color=COLOR[m], label=NAME[m])
    for x, y in zip(xs, ys):
        ax.text(x, y * 1.12, f"{y:.0f}" if y >= 10 else f"{y:.1f}".replace(".", ","), ha="center", va="bottom", fontsize=13, color=INK)
    print("2 mốc", NAME[m].ljust(12), [round(y, 1) for y in ys])
ax.set_yscale("log"); ax.set_ylim(2, 3000)
ax.yaxis.set_major_formatter(FuncFormatter(vn))
ax.set_xticks(range(len(SNAP)), [l for _, l in SNAP])
ax.tick_params(axis="x", length=0, labelsize=15)
ax.set_ylabel("Thời gian chạy (giây, thang log)")
ax.grid(axis="y", color=GRID, lw=1.2); ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=4, frameon=False, fontsize=14,
          handlelength=1.4, columnspacing=1.0)
fig.savefig(OUT / "runtime_eth_2019.png", dpi=320, bbox_inches="tight", facecolor="white")
plt.close(fig)

