"""So sánh AntiBenford với các baseline trên synthetic, theo đúng thiết lập của paper.

Paper: Chen & Tsourakakis, "AntiBenford Subgraphs", arXiv 2205.13426.
  - Mục 4.1: mọi đối thủ chạy bằng thư viện spartan2.
  - Mục 4.2 / Hình 2: F1 trên 4 bộ synthetic (cỡ khối bất thường 20/50/80/110),
    AntiBenford lấy top-3 output (chạy, xóa subgraph, lặp 3 lần).

Cấu hình cố định (không có tham số dòng lệnh, để mọi lần chạy giống nhau):
  antibenford  runner nhóm ở commit ec04be2, top-3, không hậu kiểm ψ(S) ≫ ψ(V)
               (paper không cho ngưỡng).
  Mọi đối thủ lấy từ spartan2 release 0.1.3-post4 (c9e48a8, 20/12/2021), bản phát hành
  cuối trước khi code AntiBenford xong (15/02/2022).
  eigenspokes  run(k=10) mặc định, ma trận nguồn × đích, chỉ trả nút gửi.
  holoscope    spartan2, level 0, --cols nnz ("Holoscope outputs the whole graph").
  flowscope    spartan2, alpha=4, maxsize=-1 (không có trong Hình 2, nhóm thêm).
  Mọi baseline: 3 khối, seed 0.

Chạy từ gốc repo:  python AntiBenford_Data_Handoff_v2/paper_comparison/run_paper_comparison.py
Kết quả: results/paper_comparison/
  <method>/<dataset>/{predictions.csv, run_info.json, metrics.json}
  summary.csv, summary.md, fig2_paper_methods.png, f1_all_methods.png
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import time
import types
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HANDOFF = ROOT / "AntiBenford_Data_Handoff_v2"
METHODS_DIR = HANDOFF / "methods"
OUT = ROOT / "results" / "paper_comparison"
SIZES = [20, 50, 80, 110]
DATASETS = [f"synthetic_size{s}" for s in SIZES]
ANTIBENFORD_COMMIT = "ec04be2"  # nhánh method/antibenford

# Seed của svds do _common.seeded_svds lo. Chạy BLAS một luồng để bỏ nốt sai số làm tròn
# có thể khác nhau giữa các lần chạy đa luồng.
SINGLE_THREAD_ENV = {**os.environ, **{v: "1" for v in (
    "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")}}

# tên kết quả -> (script, tham số thêm)
BASELINES = {
    "eigenspokes": ("run_eigenspokes.py", []),
    "holoscope": ("run_Holoscope.py", ["--cols", "nnz"]),
    "flowscope": ("run_flowscope.py", []),
}
NAME = {"antibenford": "AntiBenford", "eigenspokes": "EigenSpokes",
        "holoscope": "HoloScope", "flowscope": "FlowScope"}
# Hình 2 của paper, đọc từ hình (gần đúng)
PAPER_F1 = {"eigenspokes": [0.29, 0.58, 0.55, 0.33], "holoscope": [0.20, 0.39, 0.50, 0.58],
            "antibenford": [0.20, 0.99, 0.99, 0.99]}


def evaluate(ds, out_dir, runtime):
    subprocess.run([sys.executable, str(HANDOFF / "src" / "evaluate.py"),
                    "--labels", str(HANDOFF / "labels" / f"{ds}_labels.csv"),
                    "--predictions", str(out_dir / "predictions.csv"),
                    "--runtime-sec", str(runtime), "--output", str(out_dir / "metrics.json")],
                   check=True, capture_output=True)


def run_baselines():
    for name, (script, extra) in BASELINES.items():
        tmp_root = OUT / "_raw" / name
        subprocess.run([sys.executable, str(METHODS_DIR / script), *DATASETS, "--seed", "0", "-k", "3",
                        "--output-root", str(tmp_root), *extra], check=True, env=SINGLE_THREAD_ENV)
        method_dir = next(p for p in tmp_root.iterdir() if p.is_dir())  # runner ghi <root>/<method>/<ds>
        for ds in DATASETS:
            src, dst = method_dir / ds, OUT / name / ds
            dst.mkdir(parents=True, exist_ok=True)
            for f in src.iterdir():
                (dst / f.name).write_bytes(f.read_bytes())
            runtime = json.loads((dst / "run_info.json").read_text(encoding="utf-8"))["runtime_sec"]
            evaluate(ds, dst, runtime)
        shutil.rmtree(tmp_root)


def load_antibenford():
    src = subprocess.run(["git", "show", f"{ANTIBENFORD_COMMIT}:methods/run_antibenford.py"], cwd=ROOT,
                         check=True, capture_output=True, text=True, encoding="utf-8").stdout
    mod = types.ModuleType("run_antibenford")
    sys.modules[mod.__name__] = mod  # dataclass cần module có trong sys.modules
    exec(compile(src, "run_antibenford.py", "exec"), mod.__dict__)
    return mod


def run_antibenford():
    ab = load_antibenford()
    for ds in DATASETS:
        out = OUT / "antibenford" / ds
        out.mkdir(parents=True, exist_ok=True)
        node_ids, tx, self_loops = ab.read_transactions(HANDOFF / "data" / f"{ds}.csv")
        t0 = time.perf_counter()
        alerts, candidates, _ = ab.detect(tx, len(node_ids), -1.0, 3)  # psi > -1·psi(V): giữ đủ 3 cụm
        runtime = time.perf_counter() - t0
        with (out / "predictions.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["rank", "node_id"])
            w.writerows((r, node_ids[n]) for r, nodes in enumerate(alerts, 1) for n in nodes)
        (out / "run_info.json").write_text(json.dumps({
            "method": "antibenford", "dataset": ds, "runner_commit": ANTIBENFORD_COMMIT,
            "setting": "top-3, không hậu kiểm", "runtime_sec": runtime,
            "self_loops_skipped": self_loops, "candidates": [asdict(c) for c in candidates],
        }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        evaluate(ds, out, runtime)
        print(f"[antibenford] {ds}: cụm {[c.node_count for c in candidates]} runtime={runtime:.3f}s")


def summarize():
    methods = ["antibenford", *BASELINES]
    M = {(m, s): json.loads((OUT / m / f"synthetic_size{s}" / "metrics.json").read_text(encoding="utf-8"))
         for m in methods for s in SIZES}
    with (OUT / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["method", "size", "f1", "precision", "recall", "alert_count", "runtime_sec", "paper_f1"])
        for m in methods:
            for i, s in enumerate(SIZES):
                r = M[m, s]
                w.writerow([m, s, round(r["f1"], 4), round(r["precision"], 4), round(r["recall"], 4),
                            r["alert_count"], round(r["runtime_sec"], 4),
                            PAPER_F1[m][i] if m in PAPER_F1 else ""])

    def c(x):
        return f"{x:.2f}".replace(".", ",")
    lines = ["# F1 trên synthetic (Hình 2)", "",
             "Ô có dạng `nhóm / paper`. Paper chỉ so AntiBenford, EigenSpokes, HoloScope; "
             "FlowScope là nhóm thêm.", "",
             "| Thuật toán | " + " | ".join(f"Cỡ {s}" for s in SIZES) + " |", "| --- |" + " ---: |" * len(SIZES)]
    for m in methods:
        cells = [c(M[m, s]["f1"]) + (f" / {c(PAPER_F1[m][i])}" if m in PAPER_F1 else "") for i, s in enumerate(SIZES)]
        lines.append(f"| {NAME[m]} | " + " | ".join(cells) + " |")
    lines += ["", "# Precision / recall / số nút cảnh báo", "",
              "| Thuật toán | " + " | ".join(f"Cỡ {s}" for s in SIZES) + " |", "| --- |" + " --- |" * len(SIZES)]
    for m in methods:
        lines.append(f"| {NAME[m]} | " + " | ".join(
            f"{c(M[m, s]['precision'])} / {c(M[m, s]['recall'])} / {M[m, s]['alert_count']}" for s in SIZES) + " |")
    (OUT / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return M


def plot(M):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    color = {"antibenford": "#1b3d78", "eigenspokes": "#037a6a", "holoscope": "#b04e00",
             "flowscope": "#9b3060"}
    marker = {"antibenford": "o", "eigenspokes": "^", "holoscope": "s", "flowscope": "x"}
    # HoloScope, FlowScope trùng nhau khi cùng cảnh báo toàn đồ thị: marker to dưới, nhỏ trên
    size = {"antibenford": 10, "eigenspokes": 10, "holoscope": 16, "flowscope": 8}
    plt.rcParams.update({"font.size": 14})

    def style(ax, title):
        ax.set(xticks=SIZES, xlabel="Cỡ khối bất thường", ylabel="F1", ylim=(-0.03, 1.05))
        ax.set_title(title, loc="left", fontweight="bold")
        ax.grid(axis="y", color="#e3e3e3"); ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False, fontsize=11)

    f1 = {m: [M[m, s]["f1"] for s in SIZES] for m in color}

    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=300)
    for m in ["eigenspokes", "holoscope", "antibenford"]:
        ax.plot(SIZES, f1[m], color=color[m], marker=marker[m], lw=2.2, ms=8, label=f"{NAME[m]} (nhóm)")
        ax.plot(SIZES, PAPER_F1[m], color=color[m], marker=marker[m], lw=1.2, ms=6, ls="--", alpha=0.5,
                label=f"{NAME[m]} (paper)")
    style(ax, "Hình 2: nhóm (liền) và paper (nét đứt)")
    fig.savefig(OUT / "fig2_paper_methods.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=300)
    for m in ["holoscope", "flowscope", "eigenspokes", "antibenford"]:
        ax.plot(SIZES, f1[m], color=color[m], marker=marker[m], lw=2.2, ms=size[m],
                mfc="white" if m != "flowscope" else color[m], mew=2, label=NAME[m])
    style(ax, "F1 trên synthetic, mọi phương pháp")
    fig.savefig(OUT / "f1_all_methods.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    shutil.rmtree(OUT / "_raw", ignore_errors=True)
    OUT.mkdir(parents=True, exist_ok=True)
    run_baselines()
    shutil.rmtree(OUT / "_raw", ignore_errors=True)
    run_antibenford()
    plot(summarize())
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
