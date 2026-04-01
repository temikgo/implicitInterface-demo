# implicit interface demo

This repository is a demonstration project for implicit interfaces in MPL.
It includes two implementations of the same small RPG game:

- explicit interfaces version
- implicit interfaces version

In the future, this repository will also include performance comparisons and benchmarks (initial version included already).

## Project Structure

- `gameExplicit/` – RPG game implemented with explicit interfaces
- `gameImplicit/` – the same RPG game implemented with implicit interfaces
- `benchmarks/` – benchmark scripts
- `run_benchmarks.py` – runs all benchmarks and produces comparison plots
  
## How to run gameExplicit (Linux)

1. Clone the repository to `$MPL_LIBS_PATH`
2. Check paths in `gameExplicit/run.sh`
3. Run `run.sh` from the `gameExplicit` directory

## How to run gameImplicit (Linux)

1. Clone the repository to `$MPL_LIBS_PATH`
2. Copy `implicitInterface.mpl` from `https://gitea.gravilink.org/Common/implicit-interface` to the root directory
3. Check paths in `gameImplicit/run.sh`
4. Run `run.sh` from the `gameImplicit` directory

## Benchmarking

Benchmarks require `Python 3` and `matplotlib`
Use a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install matplotlib plotly kaleido
plotly_get_chrome
python3 run_benchmarks.py
```

The script will automatically compile both versions of the game under multiple configurations and generate plots.
