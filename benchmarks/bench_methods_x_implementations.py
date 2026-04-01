import subprocess
import time
import sys
import os
import re
import shutil
import statistics
import tempfile

RUNS_PER_POINT = 5

FIXED_R = 10
FIXED_M = 10
FIXED_P = 10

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

POTION_IMPLS = ["BarrierBrew", "HealingPotion", "IronheartElixir"]
BASE_IMPL    = "BarrierBrew"

def copy_to_temp(folder):
    parent  = os.path.abspath(os.path.dirname(os.path.abspath(folder)))
    tmp_dir = tempfile.mkdtemp(prefix="bench_mxi_", dir=parent)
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

def add_methods(folder, n_methods):
    if n_methods == 0:
        return

    iface_path = os.path.join(folder, "interfaces", "Potion.mpl")
    iface_src  = open(iface_path).read()

    extra_iface = ""
    for i in range(1, n_methods + 1):
        extra_iface += (
            f"getName{i}: {{\n"
            f"out: String Ref;\n"
            f"  }};\n"
        )
    iface_src = iface_src.replace("getName: {", extra_iface + "getName: {")
    open(iface_path, "w").write(iface_src)

    for impl in POTION_IMPLS:
        impl_path = os.path.join(folder, "potions", f"{impl}.mpl")
        impl_src  = open(impl_path).read()

        extra_impl = ""
        for i in range(1, n_methods + 1):
            extra_impl += f"getName{i}: [name storageAddress @name addressToReference];\n"
        impl_src = impl_src.replace("getName: [", extra_impl + "getName: [")
        open(impl_path, "w").write(impl_src)

def insert_extra_appends(src, base_impl, n):
    prefix = (
        "    globalPotionId 1 + !globalPotionId\n"
        '    ("Potion_" globalPotionId) assembleString\n'
        '    "barrier_brew" toString\n'
        "    2\n"
    )
    variants = [
        f"    {base_impl}.to Potion.wrap @potions.append",
        f"    {base_impl}.to owner .lower @potions.append",
    ]
    found_variant = None
    for v in variants:
        if prefix + v in src:
            found_variant = v
            break

    postfix = found_variant.split(".to ")[1]
    extra   = [prefix + f"    {base_impl}{i}.to {postfix}" for i in range(2, n + 1)]
    old_block = prefix + found_variant
    new_block = old_block + "\n" + "\n".join(extra)
    return src.replace(old_block, new_block, 1)

def generate_implementations(folder, n_impls):
    if n_impls <= 1:
        return

    potions_dir = os.path.join(folder, "potions")
    base_src = open(os.path.join(potions_dir, f"{BASE_IMPL}.mpl")).read()

    for i in range(2, n_impls + 1):
        new_name = f"{BASE_IMPL}{i}"
        open(os.path.join(potions_dir, f"{new_name}.mpl"), "w").write(
            base_src.replace(BASE_IMPL, new_name)
        )

    potions_mpl = os.path.join(folder, "potions.mpl")
    src = open(potions_mpl).read()

    extra_uses = "\n".join(
        f'"potions/{BASE_IMPL}{i}" use' for i in range(2, n_impls + 1)
    )
    src = re.sub(
        rf'"potions/{BASE_IMPL}"\s+use',
        f'"potions/{BASE_IMPL}" use\n' + extra_uses,
        src
    )
    src = insert_extra_appends(src, BASE_IMPL, n_impls)
    open(potions_mpl, "w").write(src)

def compile_and_measure(tmp_game_folder):
    out_dir  = os.path.join(tmp_game_folder, "output")
    os.makedirs(out_dir, exist_ok=True)
    ll_path  = os.path.join(out_dir, "mpl.ll")
    bin_path = os.path.join(out_dir, "main")

    include_flags = []
    for d in INCLUDE_DIRS:
        include_flags += ["-I", d]

    compile_times = []
    for _ in range(RUNS_PER_POINT):
        if os.path.exists(ll_path):
            os.remove(ll_path)
        start = time.perf_counter()
        result = subprocess.run(
            [
                "mplc",
                *include_flags,
                "-static_loop_length_limit", "2222",
                "benchmark.mpl",
                "-o", ll_path,
                "-triple", "x86_64-unknown-linux-gnu",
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

def run_single(folder, n_methods, n_impls):
    tmp_dir, tmp_game = copy_to_temp(folder)
    try:
        patch_files(tmp_game, FIXED_R, FIXED_M, FIXED_P)
        add_methods(tmp_game, n_methods)
        generate_implementations(tmp_game, n_impls)
        return compile_and_measure(tmp_game)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(
            "usage: python bench_methods_x_implementations.py <folder> <N_METHODS> <N_IMPLS>",
            file=sys.stderr,
        )
        sys.exit(1)
    metrics = run_single(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    print(
        f"{metrics['compile']:.6f}\t"
        f"{metrics['runtime']:.6f}\t"
        f"{metrics['ll_size']}\t"
        f"{metrics['bin_size']}"
    )
