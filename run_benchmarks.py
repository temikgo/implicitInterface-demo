import subprocess
import sys
import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import plotly.graph_objects as go
from plotly.subplots import make_subplots

BENCH_DIR = "benchmarks"
OUTPUT_DIR = "benchmark_output"
FOLDERS   = {
    "explicit": "gameExplicit",
    "implicit": "gameImplicit"
}
STYLES    = {
    "explicit": {"color": "#FF0000", "marker": "o", "label": "explicit"},
    "implicit": {"color": "#00FF00", "marker": "s", "label": "implicit"},
}

RMP_SWEEPS = [
    {
        "param":   "R",
        "values":  [1, 2, 4, 8, 16, 32, 64, 128, 256, 1024, 2048],
        "fixed_r": None, "fixed_m": 2, "fixed_p": 2,
        "xlabel":  "rooms (R)",
    },
    {
        "param":   "M",
        "values":  [1, 2, 4, 8, 16, 32, 64, 128, 256, 1024, 2048],
        "fixed_r": 2, "fixed_m": None, "fixed_p": 2,
        "xlabel":  "mobs (M)",
    },
    {
        "param":   "P",
        "values":  [1, 2, 4, 8, 16, 32, 64, 128, 256, 1024, 2048],
        "fixed_r": 2, "fixed_m": 2, "fixed_p": None,
        "xlabel":  "potions (P)",
    },
]

METHODS_VALUES         = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048]
IMPLEMENTATIONS_VALUES = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048]

MXI_METHODS_VALUES         = [1, 2, 4, 8, 16, 32, 64, 128]
MXI_IMPLEMENTATIONS_VALUES = [1, 2, 4, 8, 16, 32, 64, 128]

METRIC_COLS = [
    ("runtime",  "ms"),
    ("compile",  "ms"),
    ("ll_size",  "kb"),
    ("bin_size", "kb"),
]

ROW_LABELS = ["R sweep", "M sweep", "P sweep", "methods sweep", "implementations sweep"]

def parse_metrics(raw):
    compile_s, runtime_s, ll_bytes, bin_bytes = raw.split("\t")
    return {
        "compile":  float(compile_s) * 1000,
        "runtime":  float(runtime_s) * 1000,
        "ll_size":  int(ll_bytes)    / 1024,
        "bin_size": int(bin_bytes)   / 1024,
    }

def call_bench(script, folder, *args):
    result = subprocess.run(
        [sys.executable, os.path.join(BENCH_DIR, script),
         folder, *[str(a) for a in args]],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(
            f"error in {script} ({folder} {args}):\n{result.stderr}",
            file=sys.stderr,
        )
        sys.exit(1)
    return result.stdout.strip()

def rmp_args(sweep, v):
    r = v if sweep["param"] == "R" else sweep["fixed_r"]
    m = v if sweep["param"] == "M" else sweep["fixed_m"]
    p = v if sweep["param"] == "P" else sweep["fixed_p"]
    return r, m, p

def collect_rmp_sweep(sweep):
    metrics   = [m for m, _ in METRIC_COLS]
    by_metric = {m: {} for m in metrics}

    for key, folder in FOLDERS.items():
        print(f"  [{key}]")
        for m in metrics:
            by_metric[m][key] = []

        for v in sweep["values"]:
            r, m_val, p = rmp_args(sweep, v)
            parsed = parse_metrics(
                call_bench("bench_rmp.py", folder, r, m_val, p)
            )
            for m in metrics:
                by_metric[m][key].append((v, parsed[m]))
            print(
                f"    {sweep['param']}={v:<6} "
                f"compile={parsed['compile']:>7.1f}ms "
                f"runtime={parsed['runtime']:>7.1f}ms "
                f"ll={parsed['ll_size']:>7.1f}kb "
                f"bin={parsed['bin_size']:>7.1f}kb",
                flush=True,
            )

    return by_metric

def collect_extra_sweep(script, values, label):
    metrics   = [m for m, _ in METRIC_COLS]
    by_metric = {m: {} for m in metrics}

    for key, folder in FOLDERS.items():
        print(f"  [{key}]")
        for m in metrics:
            by_metric[m][key] = []

        for n in values:
            parsed = parse_metrics(call_bench(script, folder, n))
            for m in metrics:
                by_metric[m][key].append((n, parsed[m]))
            print(
                f"    {label}={n:<6} "
                f"compile={parsed['compile']:>7.1f}ms "
                f"runtime={parsed['runtime']:>7.1f}ms "
                f"ll={parsed['ll_size']:>7.1f}kb "
                f"bin={parsed['bin_size']:>7.1f}kb",
                flush=True,
            )

    return by_metric

def collect_mxi_sweep():
    metrics = [m for m, _ in METRIC_COLS]
    result  = {
        key: {
            m: np.zeros((len(MXI_METHODS_VALUES), len(MXI_IMPLEMENTATIONS_VALUES)))
            for m in metrics
        }
        for key in FOLDERS
    }

    for key, folder in FOLDERS.items():
        print(f"  [{key}]")
        for i, n_methods in enumerate(MXI_METHODS_VALUES):
            for j, n_implementations in enumerate(MXI_IMPLEMENTATIONS_VALUES):

                if n_methods == 128 and n_implementations == 128:
                    print(f"    skip methods=128 implementations=128 (too large)")
                    for m in metrics:
                        result[key][m][i, j] = np.nan
                    continue

                parsed = parse_metrics(
                    call_bench(
                        "bench_methods_x_implementations.py",
                        folder, n_methods, n_implementations,
                    )
                )
                for m in metrics:
                    result[key][m][i, j] = parsed[m]
                print(
                    f"    methods={n_methods:<4} implementations={n_implementations:<4} "
                    f"compile={parsed['compile']:>7.1f}ms "
                    f"runtime={parsed['runtime']:>7.1f}ms "
                    f"ll={parsed['ll_size']:>7.1f}kb "
                    f"bin={parsed['bin_size']:>7.1f}kb",
                    flush=True,
                )

    return result

def collect_all():
    rmp_data = []
    for sweep in RMP_SWEEPS:
        print(f"\n── sweep {sweep['param']} ──")
        rmp_data.append((sweep, collect_rmp_sweep(sweep)))

    print("\n── methods sweep ──")
    methods_data = collect_extra_sweep(
        "bench_methods.py", METHODS_VALUES, "N"
    )

    print("\n── implementations sweep ──")
    implementations_data = collect_extra_sweep(
        "bench_implementations.py", IMPLEMENTATIONS_VALUES, "N"
    )

    print("\n── methods × implementations sweep ──")
    mxi_data = collect_mxi_sweep()

    return {
        "rmp":             rmp_data,
        "methods":         methods_data,
        "implementations": implementations_data,
        "mxi":             mxi_data,
    }

def draw(ax, by_key, title, xlabel, ylabel):
    for key, results in by_key.items():
        xs = [r[0] for r in results]
        ys = [r[1] for r in results]
        s  = STYLES[key]
        ax.plot(
            xs, ys,
            marker=s["marker"], color=s["color"],
            label=s["label"], linewidth=1.5, markersize=5,
        )
    ax.set_title(title, fontsize=8)
    ax.set_xlabel(xlabel, fontsize=8)
    ax.set_ylabel(ylabel, fontsize=8)
    ax.legend(fontsize=7)
    ax.grid(True, alpha=0.3)

def build_row_data(data):
    rows = []

    for sweep, by_metric in data["rmp"]:
        row = []
        for metric, unit in METRIC_COLS:
            row.append({
                "by_key": by_metric[metric],
                "title":  f"{sweep['param']} sweep — {metric}",
                "xlabel": sweep["xlabel"],
                "ylabel": unit,
            })
        rows.append(row)

    row = []
    for metric, unit in METRIC_COLS:
        row.append({
            "by_key": data["methods"][metric],
            "title":  f"methods sweep — {metric}",
            "xlabel": "methods (N)",
            "ylabel": unit,
        })
    rows.append(row)

    row = []
    for metric, unit in METRIC_COLS:
        row.append({
            "by_key": data["implementations"][metric],
            "title":  f"implementations sweep — {metric}",
            "xlabel": "implementations (N)",
            "ylabel": unit,
        })
    rows.append(row)

    return rows

def save_main_plot(rows):
    fig = plt.figure(figsize=(20, 16))
    gs  = gridspec.GridSpec(len(rows), 4, figure=fig, hspace=0.6, wspace=0.4)

    for row_idx, row in enumerate(rows):
        for col_idx, cell in enumerate(row):
            ax = fig.add_subplot(gs[row_idx, col_idx])
            draw(
                ax, cell["by_key"], cell["title"],
                cell["xlabel"], cell["ylabel"] if col_idx == 0 else "",
            )

    fig.suptitle("explicit vs implicit interfaces — benchmark suite", fontsize=12)
    fig.savefig(os.path.join(OUTPUT_DIR, "benchmark_results.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"saved: {OUTPUT_DIR}/benchmark_results.png")

def save_row_plots(rows):
    out = os.path.join(OUTPUT_DIR, "benchmark_rows")

    for row_idx, row in enumerate(rows):
        label = ROW_LABELS[row_idx]
        fig, axes = plt.subplots(1, 4, figsize=(20, 4))
        fig.subplots_adjust(wspace=0.4)

        for col_idx, (ax, cell) in enumerate(zip(axes, row)):
            draw(
                ax, cell["by_key"], cell["title"],
                cell["xlabel"], cell["ylabel"] if col_idx == 0 else "",
            )

        fig.suptitle(f"explicit vs implicit — {label}", fontsize=11)
        fname = os.path.join(out, f"row_{row_idx:02d}_{label.replace(' ', '_')}.png")
        fig.savefig(fname, dpi=150, bbox_inches="tight")
        plt.close(fig)
        print(f"saved: {fname}")

def save_mxi_plotly(mxi_data):
    out = os.path.join(OUTPUT_DIR, "benchmark_mxi")

    units = {m: u for m, u in METRIC_COLS}

    X, Y = np.meshgrid(
        np.array(MXI_IMPLEMENTATIONS_VALUES,   dtype=float),
        np.array(MXI_METHODS_VALUES, dtype=float),
    )

    CAMERA_ANGLES = [
        ("front",    dict(eye=dict(x=1.5,  y=-1.8, z=1.2))),
        ("top",      dict(eye=dict(x=0.0,  y=0.0,  z=2.5))),
        ("side",     dict(eye=dict(x=2.2,  y=0.5,  z=0.8))),
    ]

    for metric in [m for m, _ in METRIC_COLS]:
        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "surface"}, {"type": "surface"}]],
            subplot_titles=["explicit", "implicit"],
            horizontal_spacing=0.08,
        )

        for col_idx, key in enumerate(["explicit", "implicit"]):
            Z = mxi_data[key][metric]
            fig.add_trace(
                go.Surface(
                    x=X, y=Y, z=Z,
                    colorscale="YlOrRd",
                    colorbar=dict(
                        title=units[metric],
                        x=0.44 if col_idx == 0 else 1.01,
                        len=0.75,
                        thickness=12,
                    ),
                    name=key,
                    showscale=True,
                ),
                row=1, col=col_idx + 1,
            )

        scene = dict(
            xaxis=dict(title="implementations", tickvals=MXI_IMPLEMENTATIONS_VALUES),
            yaxis=dict(title="methods",         tickvals=MXI_METHODS_VALUES),
            zaxis=dict(title=units[metric]),
            camera=CAMERA_ANGLES[0][1],
        )

        fig.update_layout(
            title=dict(
                text=f"methods × implementations — {metric}",
                font=dict(size=14),
            ),
            scene=scene,
            scene2=scene,
            width=1200,
            height=600,
            margin=dict(l=0, r=0, t=50, b=0),
        )

        html_path = os.path.join(out, f"mxi_{metric}.html")
        fig.write_html(html_path, include_plotlyjs="cdn")
        print(f"saved: {html_path}")

        for angle_name, camera in CAMERA_ANGLES:
            fig.update_layout(
                scene=dict(camera=camera),
                scene2=dict(camera=camera),
            )
            png_path  = os.path.join(out, f"mxi_{metric}_{angle_name}.png")
            fig.write_image(png_path, width=1200, height=600, scale=2)
            print(f"saved: {png_path}")

if __name__ == "__main__":
    for key, folder in FOLDERS.items():
        if not os.path.isdir(folder):
            print(f"folder not found: {folder}", file=sys.stderr)
            sys.exit(1)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, "benchmark_rows"), exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, "benchmark_mxi"),  exist_ok=True)

    data = collect_all()
    rows = build_row_data(data)

    save_main_plot(rows)
    save_row_plots(rows)
    save_mxi_plotly(data["mxi"])

    print("\ndone.")
    print(f"  {OUTPUT_DIR}/benchmark_results.png      — main layout")
    print(f"  {OUTPUT_DIR}/benchmark_rows/            — one PNG per row")
    print(f"  {OUTPUT_DIR}/benchmark_mxi/mxi_*.html   — interactive 3D")
    print(f"  {OUTPUT_DIR}/benchmark_mxi/mxi_*_*.png  — static 3D views")