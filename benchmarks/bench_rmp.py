import subprocess
import time
import sys
import os
import shutil
import statistics
import tempfile

RUNS_PER_POINT = 5

PATCH_TARGETS = {
    "R": ("Room.mpl",    "virtual BENCH_R: 0;"),
    "M": ("mobs.mpl",    "virtual BENCH_M: 0;"),
    "P": ("potions.mpl", "virtual BENCH_P: 0;"),
}

INCLUDE_DIRS = [
    "./",
    "../../",
    "../../../mpl-sl",
    "../../../mpl-utils",
    "../../../mpl-sl/linux",
    "../../../mpl-utils/linux",
]

def copy_to_temp(folder):
    parent  = os.path.abspath(os.path.dirname(os.path.abspath(folder)))
    tmp_dir = tempfile.mkdtemp(prefix="bench_all_", dir=parent)
    dst     = os.path.join(tmp_dir, os.path.basename(folder))
    shutil.copytree(os.path.abspath(folder), dst)
    return tmp_dir, dst

def patch_files(folder, r, m, p):
    values = {"R": r, "M": m, "P": p}
    for param, (filename, placeholder) in PATCH_TARGETS.items():
        path = os.path.join(folder, filename)
        if not os.path.exists(path):
            continue
        src = open(path).read()
        if placeholder not in src:
            print(f"placeholder '{placeholder}' not found in {path}", file=sys.stderr)
            sys.exit(1)
        open(path, "w").write(
            src.replace(placeholder, placeholder.replace(": 0;", f": {values[param]};", 1))
        )

def compile_once(tmp_game_folder):
    out_dir   = os.path.join(tmp_game_folder, "output")
    os.makedirs(out_dir, exist_ok=True)

    ll_path  = os.path.join(out_dir, "mpl.ll")
    bin_path = os.path.join(out_dir, "main")

    include_flags = []
    for d in INCLUDE_DIRS:
        include_flags += ["-I", d]

    compile_times = []
    for i in range(RUNS_PER_POINT):
        if os.path.exists(ll_path):
            os.remove(ll_path)
        start = time.perf_counter()
        result = subprocess.run(
            [
                "mplc",
                *include_flags,
                "-triple", "x86_64-unknown-linux-gnu",
                "-static_loop_length_limit", "2222",
                "benchmark.mpl",
                "-o", ll_path,
            ],
            capture_output=True,
            cwd=tmp_game_folder,
        )
        compile_times.append(time.perf_counter() - start)
        if result.returncode != 0:
            print("mplc error:\n" + result.stderr.decode(), file=sys.stderr)
            sys.exit(1)

    ll_size = os.path.getsize(ll_path)

    result = subprocess.run(
        ["clang++", "-lm", "-g", ll_path, "-o", bin_path],
        capture_output=True,
        cwd=tmp_game_folder,
    )
    if result.returncode != 0:
        print("clang++ error:\n" + result.stderr.decode(), file=sys.stderr)
        sys.exit(1)

    bin_size = os.path.getsize(bin_path)

    run_times = []
    for _ in range(RUNS_PER_POINT):
        start = time.perf_counter()
        result = subprocess.run([bin_path], capture_output=True)
        run_times.append(time.perf_counter() - start)
        if result.returncode != 0:
            print(
                f"binary exited with code {result.returncode}:\n"
                + result.stderr.decode(),
                file=sys.stderr,
            )
            sys.exit(1)

    return {
        "compile": statistics.median(compile_times),
        "runtime": statistics.median(run_times),
        "ll_size": ll_size,
        "bin_size": bin_size,
    }

def run_single(folder, r, m, p):
    tmp_dir, tmp_game = copy_to_temp(folder)
    try:
        patch_files(tmp_game, r, m, p)
        return compile_once(tmp_game)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

if __name__ == "__main__":
    if len(sys.argv) != 5:
        print("usage: python bench_all.py <folder> <R> <M> <P>", file=sys.stderr)
        sys.exit(1)

    metrics = run_single(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
    print(
        f"{metrics['compile']:.6f}\t"
        f"{metrics['runtime']:.6f}\t"
        f"{metrics['ll_size']}\t"
        f"{metrics['bin_size']}"
    )
