# A1: persistence baseline on OOD-t, plus a look at one cube for A2.
# Kaggle script kernel, CPU only (no accelerator), internet on.
# Outputs in /kaggle/working: scores/, results/, inspect.txt (the OOD-t data stays in scratch space)
import subprocess
import textwrap

W = "/kaggle/working"
# Downloaded data goes to scratch space, not the saved output: a big output is slow to list through the API
D = "/kaggle/temp" if __import__("os").path.isdir("/kaggle/temp") else "/tmp"
ENV = f"{W}/env/bin/python"


def sh(cmd, check=True):
    print(f"\n$ {cmd}", flush=True)
    subprocess.run(cmd, shell=True, check=check, executable="/bin/bash")


# 1. Machine
sh(f"nproc; free -g | head -2; df -h /kaggle/working {D} | cat; python --version")

# 2. Authors' code at the commit used by the reproduction
sh(f"cd {W} && (test -d greenearthnet || git clone -q https://github.com/vitusbenson/greenearthnet.git)"
   f" && git -C greenearthnet checkout -q a032963 && git -C greenearthnet log -1 --format='commit %h %cd' --date=short")

# 3. Python 3.10 environment with the data-stack versions the scripts were written for (np.NaN needs numpy < 2)
sh(f"""pip install -q uv && uv venv --clear {W}/env --python 3.10 --seed -q && \
uv pip install -q --python {ENV} numpy==1.23.5 pandas==1.5.3 xarray==2023.5.0 netCDF4==1.6.4 scipy==1.10.1 \
"dask[dataframe]==2023.5.0" pyarrow==12.0.1 statsmodels==0.14.0 bottleneck==1.3.7 tqdm""")

# 4. OOD-t test set (6.3 GB) from Hugging Face
sh(f"""pip install -q earthnet && python -c "
import earthnet as entk
entk.download(dataset='greenearthnet', split='ood-t_chopped', save_directory='{D}/data')
" && find {D}/data/greenearthnet/ood-t_chopped -name '*.nc' | wc -l && du -sh {D}/data/greenearthnet/ood-t_chopped""")

# 5. Persistence: the authors' prediction and per-pixel scoring, then the summary from eval.py
open(f"{W}/run_persistence.py", "w").write(textwrap.dedent(f"""
    import os, shutil, sys
    sys.path.insert(0, "{W}/greenearthnet")
    sys.path.insert(0, "{W}/greenearthnet/model_pixelwise")
    import persistence
    from eval import summarize_scores

    test_dir = "{D}/data/greenearthnet/ood-t_chopped"
    pred_dir = "/tmp/preds/persistence/ood-t_chopped"
    score_dir = "{W}/scores/persistence/ood-t_chopped"

    if __name__ == "__main__":
        persistence.score_over_dataset(test_dir, pred_dir, score_dir, verbose=False, num_workers=os.cpu_count())
        m = summarize_scores(score_dir, compare_dir=None, verbose=False)
        os.makedirs("{W}/results", exist_ok=True)
        shutil.copy(f"{{score_dir}}/metrics_en21x.csv", "{W}/results/persistence_ood-t_chopped_metrics_en21x.csv")
        print("persistence on OOD-t (paper: R2 0.00, RMSE 0.23, NSE -1.28, |bias| 0.17, RMSE first 25 days 0.09)")
        for k in ["R2", "rmse", "nse", "biasabs", "rmse_0_5"]:
            print(f"  {{k:10s}} {{float(m[k]):.4f}}")
"""))
sh(f"cd {W} && time {ENV} run_persistence.py 2>&1 | tail -60", check=False)

# 6. Inspect one location for the A2 rebuild: variables, grid, time range, same grid across seasons
open(f"{W}/inspect_cube.py", "w").write(textwrap.dedent(f"""
    import glob, os
    import numpy as np, xarray as xr
    root = "{D}/data/greenearthnet/ood-t_chopped"
    seasons = sorted(os.listdir(root))
    name = sorted(os.listdir(f"{{root}}/{{seasons[0]}}"))[0]
    print("seasons:", seasons)
    print("cube:", name)
    ds = xr.open_dataset(f"{{root}}/{{seasons[0]}}/{{name}}")
    print(ds)
    print("attrs:", dict(ds.attrs))
    for v in ["lat", "lon"]:
        a = ds[v].values
        print(v, "n", a.size, "first", a[0], "last", a[-1], "step", np.diff(a)[:3], "attrs", dict(ds[v].attrs))
    print("time", str(ds.time.values[0])[:10], "->", str(ds.time.values[-1])[:10], "n", ds.time.size)
    for s in seasons[1:]:
        o = xr.open_dataset(f"{{root}}/{{s}}/{{name}}")
        print(s, "same lat/lon:", bool(np.array_equal(o.lat, ds.lat) and np.array_equal(o.lon, ds.lon)),
              "time", str(o.time.values[0])[:10], "->", str(o.time.values[-1])[:10])
"""))
sh(f"cd {W} && {ENV} inspect_cube.py 2>&1 | tee inspect.txt", check=False)

# 7. Keep the output small enough to save: drop the environment and the code clone
sh(f"rm -rf {W}/env {W}/greenearthnet && du -sh {W}/* | cat")
