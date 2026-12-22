# A3 + A4 (baselines): climatology and previous year on OOD-t from the rebuilt iidx/ cubes,
# then the outperformance score of persistence and previous year against climatology.
# Kaggle script kernel, CPU only. Downloads OOD-t itself and recomputes persistence (as in A1).
# Inputs (kernel sources): every A2 shard kernel (iidx/ cubes). Outputs in /kaggle/working: scores/, results/
import glob
import subprocess
import textwrap

W = "/kaggle/working"
# Downloaded data goes to scratch space, not the saved output: a big output is slow to list through the API
D = "/kaggle/temp" if __import__("os").path.isdir("/kaggle/temp") else "/tmp"
ENV = f"{W}/env/bin/python"


def sh(cmd, check=True):
    print(f"\n$ {cmd}", flush=True)
    subprocess.run(cmd, shell=True, check=check, executable="/bin/bash")


sh("ls /kaggle/input; nproc; df -h /kaggle/working | cat")
sh(f"cd {W} && (test -d greenearthnet || git clone -q https://github.com/vitusbenson/greenearthnet.git)"
   f" && git -C greenearthnet checkout -q a032963")
sh(f"""pip install -q uv && uv venv --clear {W}/env --python 3.10 --seed -q && \
uv pip install -q --python {ENV} numpy==1.23.5 pandas==1.5.3 xarray==2023.5.0 netCDF4==1.6.4 scipy==1.10.1 \
"dask[dataframe]==2023.5.0" pyarrow==12.0.1 statsmodels==0.14.0 bottleneck==1.3.7 tqdm""")

# OOD-t test cubes, then one iidx/ folder of links to every rebuilt cube from the A2 shard kernels
sh(f"""pip install -q earthnet && python -c "
import earthnet as entk
entk.download(dataset='greenearthnet', split='ood-t_chopped', save_directory='{D}/data')
" && find {D}/data/greenearthnet/ood-t_chopped -name '*.nc' | wc -l""")
test_dir = f"{D}/data/greenearthnet/ood-t_chopped"
sh(f"mkdir -p {W}/iidx && find -L /kaggle/input -path '*/iidx/*.nc' -exec ln -sf {{}} {W}/iidx/ \\; ; ls {W}/iidx | wc -l")

# Subset mode: if some of the 238 locations have no rebuilt cube yet, score every model on only the
# locations that have one (all 8 seasons each), so climatology, previous year and persistence stay comparable.
# Result files then carry the suffix _subset<N> (N = locations used); the full run has no suffix.
import os
have = set(os.listdir(f"{W}/iidx"))
SUFFIX = ""
if len(have) < 238:
    sub = f"{D}/ood-t_subset"
    for season in sorted(os.listdir(test_dir)):
        os.makedirs(f"{sub}/{season}", exist_ok=True)
        for f in os.listdir(f"{test_dir}/{season}"):
            if f in have:
                os.symlink(f"{test_dir}/{season}/{f}", f"{sub}/{season}/{f}")
    test_dir, SUFFIX = sub, f"_subset{len(have)}"
    print(f"SUBSET MODE: {len(have)} of 238 locations have a rebuilt cube", flush=True)
    sh(f"find {sub} -name '*.nc' | wc -l")

open(f"{W}/run_a3.py", "w").write(textwrap.dedent(f"""
    import os, shutil, sys
    sys.path.insert(0, "{W}/greenearthnet")
    sys.path.insert(0, "{W}/greenearthnet/model_pixelwise")
    import climatology, previousyear, persistence
    from eval import summarize_scores

    T = "{test_dir}"
    R = "{W}/results"; os.makedirs(R, exist_ok=True)
    S = "{W}/scores"
    KEYS = ["R2", "rmse", "nse", "biasabs", "rmse_0_5"]

    def report(name, m, paper):
        print(f"\\n{{name}} on OOD-t   (paper: {{paper}})")
        for k in KEYS + (["gain_outperform"] if "gain_outperform" in m else []):
            print(f"  {{k:16s}} {{float(m[k]):.4f}}")

    if __name__ == "__main__":
        n = os.cpu_count()
        for mod, name in [(climatology, "climatology"), (previousyear, "previousyear")]:
            mod.score_over_dataset(T, __import__("pathlib").Path("{W}/iidx"), f"/tmp/preds/{{name}}", f"{{S}}/{{name}}/ood-t_chopped",
                                   verbose=False, num_workers=n)
        persistence.score_over_dataset(T, "/tmp/preds/persistence", f"{{S}}/persistence/ood-t_chopped", verbose=False, num_workers=n)
        print("iidx cubes used:", len(os.listdir("{W}/iidx")), "| test cubes scored:", sum(len(os.listdir(f"{{T}}/{{x}}")) for x in os.listdir(T)), flush=True)
        m = summarize_scores(f"{{S}}/climatology/ood-t_chopped", compare_dir=None, verbose=False)
        shutil.copy(f"{{S}}/climatology/ood-t_chopped/metrics_en21x.csv", f"{{R}}/climatology_ood-t_chopped{SUFFIX}_metrics_en21x.csv")
        report("climatology", m, "R2 0.58, RMSE 0.18, NSE -0.34, |bias| 0.13, RMSE 25d 0.16")
        clim = f"{{S}}/climatology/ood-t_chopped"
        for name, paper in [("previousyear", "R2 0.56, RMSE 0.20, NSE -0.40, |bias| 0.14, outperform 19.3%, RMSE 25d 0.18"),
                            ("persistence", "R2 0.00, RMSE 0.23, NSE -1.28, |bias| 0.17, outperform 21.8%, RMSE 25d 0.09")]:
            m = summarize_scores(f"{{S}}/{{name}}/ood-t_chopped", compare_dir=clim, verbose=False)
            shutil.copy(f"{{S}}/{{name}}/ood-t_chopped/metrics_en21x.csv", f"{{R}}/{{name}}_ood-t_chopped{SUFFIX}_metrics_en21x.csv")
            report(name, m, paper)
"""))
sh(f"cd {W} && time {ENV} run_a3.py 2>&1 | grep -v Warning")
sh(f"rm -rf {W}/env {W}/greenearthnet {W}/iidx; du -sh {W}/* | cat")
