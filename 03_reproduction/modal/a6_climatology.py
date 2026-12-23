"""A6 on Modal: climatology on OOD-s and OOD-st (Table 5), and again on OOD-t with the same builder settings.

For each of the 878 + 238 locations: rebuild the 2017-2022 Sentinel-2 cube, check it against the published test cubes,
score the climatology with the authors' own functions, and keep only the scores (Modal volume "greenearthnet-a6").
Needs `pip install "modal<1.7"`. Run from the repo root:
  modal run --detach 03_reproduction/modal/a6_climatology.py --mode pilot    # 4 OOD-t + 16 OOD-s/OOD-st locations
  modal run --detach 03_reproduction/modal/a6_climatology.py --mode full     # everything not done yet
  modal run --detach 03_reproduction/modal/a6_climatology.py --mode redo     # places that got a tile covering only a part
  modal run          03_reproduction/modal/a6_climatology.py --mode combine  # metrics_en21x.csv per split
  modal run          03_reproduction/modal/a6_climatology.py --mode export   # small OOD-t climatology scores for A4
The run continues without this computer, skips finished locations, and stops at --max-usd (estimated cost).
"""
import hashlib
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("MODAL_IMAGE_BUILDER_VERSION", "2025.06")
import modal

sys.path.insert(0, str(Path(__file__).parent))
from a6_speed_test import WEIGHTS, base, cpu_now, usage

RAW = "https://raw.githubusercontent.com/vitusbenson/greenearthnet/a032963"
OUT = "/out"
RES = "/out/published_settings"  # /out/places holds the first pilot, built with the settings of A2
SPLITS = ("ood-s_chopped", "ood-st_chopped")
image = (
    base.run_commands(
        "uv pip install -q --system pyarrow==12.0.1 statsmodels==0.14.0 bottleneck==1.3.7 numpy==1.23.5 pandas==1.5.3 scipy==1.10.1",
        "mkdir -p /root/authors && cd /root/authors && python -c \"import urllib.request as u; "
        f"[u.urlretrieve('{RAW}/' + a, b) for a, b in [('eval.py', 'eval.py'), ('model_pixelwise/climatology.py', 'climatology.py'), ('model_pixelwise/previousyear.py', 'previousyear.py')]]\"",
    )
    .env({"PYTHONPATH": "/root/authors", "OMP_NUM_THREADS": "1", "HF_HUB_DISABLE_PROGRESS_BARS": "1"})
    .add_local_file(Path.home() / ".cache/torch/hub/checkpoints" / WEIGHTS, f"/root/.cache/torch/hub/checkpoints/{WEIGHTS}")
    .add_local_file("03_reproduction/kaggle/rebuild_lib.py", "/root/rebuild_lib.py")
    .add_local_file("03_reproduction/modal/a6_speed_test.py", "/root/a6_speed_test.py")
)
app = modal.App("greenearthnet-a6-climatology", image=image)
vol = modal.Volume.from_name("greenearthnet-a6", create_if_missing=True, version=2)


def _setup(gap_log, widest):
    import torch
    torch.set_num_threads(1)
    import rebuild_lib as rl
    rl.published_settings(widest)
    rl.no_silent_gaps(gap_log)


def _fetch(path, root):
    import random, time
    from huggingface_hub import hf_hub_download
    for k in range(6):
        try:
            return hf_hub_download("earthnet2021/greenearthnet", path, repo_type="dataset", local_dir=root, local_dir_use_symlinks=False)
        except Exception:
            if k == 5:
                raise
            time.sleep(random.uniform(0.5, 1.5) * 10 * 2 ** k)


def _against_target(full, files):
    """The rebuilt cube against the published ones: missing images, brightness, and which pixels are usable."""
    import numpy as np, xarray as xr
    import rebuild_lib as rl
    images, missing, partial, red, ndvi, same, n = 0, [], 0, [], [], 0, 0
    for f in files:
        with xr.open_dataset(f) as t:
            assert np.allclose(t.lon, full.lon, atol=1e-7) and np.allclose(t.lat, full.lat, atol=1e-7), f"other grid: {f}"
            t = t[["s2_B8A", "s2_B04", "s2_SCL", "s2_dlmask"]].load()
        seen = np.isfinite(t.s2_B8A).mean(("lat", "lon")).values
        t = t.isel(time=np.flatnonzero(seen > 0))
        mine = full.reindex(time=t.time)
        have = np.isfinite(mine.s2_B8A).mean(("lat", "lon")).values
        images += t.time.size
        missing += [str(d)[:10] for d in t.time.values[have == 0]]
        partial += int(((have > 0) & (have < seen[seen > 0] - 0.01)).sum())
        a, b = rl.ndvi(t).values, rl.ndvi(mine).values
        same, n = same + (np.isfinite(a) == np.isfinite(b)).sum(), n + a.size
        both = np.isfinite(a) & np.isfinite(b)
        if both.any():
            ndvi.append(np.median(np.abs(a - b)[both]))
            red.append(np.median(np.abs(t.s2_B04.values - mine.s2_B04.values)[both]))
    return {"images": images, "missing": sorted(set(missing)), "partial": partial, "usable_agree": round(float(same / n), 4),
            "ndvi_diff_worst_cube": round(float(max(ndvi, default=0)), 5), "red_diff_worst_cube": round(float(max(red, default=0)), 5)}


@app.function(cpu=1.0, memory=6 * 1024, timeout=5400, max_containers=24, volumes={OUT: vol})
def place(name, files, widest=True):
    import shutil, time, traceback
    from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
    from multiprocessing import get_context
    t0, c0 = time.time(), cpu_now()
    out = {"cube": name, "targets": len(files), "widest_tile": widest}
    tmp = Path("/tmp") / name[:-3]
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    try:
        import numpy as np, pandas as pd, xarray as xr
        import climatology, previousyear
        import rebuild_lib as rl
        with ThreadPoolExecutor(4) as ex:
            paths = [Path(p) for p in ex.map(lambda f: _fetch(f, str(tmp / "targets")), files)]
        targ = xr.open_dataset(paths[0]).load()
        start, _ = rl.five_daily_start(targ, "2017-01-01")
        gaps = tmp / "gaps.tsv"
        with ProcessPoolExecutor(3, mp_context=get_context("spawn"), initializer=_setup, initargs=(str(gaps), widest)) as ex:
            mc, _, gerr, secs = rl.build(targ, start, "2022-12-31", mapper=ex.map)
        assert gerr < 1e-7, f"grid error {gerr}"
        out["build_min"] = round(secs / 60, 1)
        notes = gaps.read_text().splitlines() if gaps.exists() else []
        out["retries"] = sum(x.startswith("retry") for x in notes)
        out["gaps"] = [x for x in notes if x.startswith("GAP")]
        out["first_retry"] = next(iter(notes), "")[:200]
        seen = np.isfinite(mc.s2_B8A).any(("lat", "lon"))
        out["images_per_year"] = {int(y): int(v) for y, v in seen.groupby("time.year").sum().to_series().items()}
        full = tmp / "full.nc"
        rl.save(mc, full)
        del mc
        with xr.open_dataset(full) as f:
            out["check"] = _against_target(f.load(), paths)
        # The climatology depends only on the cube and the year left out, so it is computed once per year.
        original, cache = climatology.predict_clim, {}
        def once_per_year(path, t):
            y = int(t.time.dt.year[0])
            if y not in cache:
                cache[y] = original(path, t)
                assert cache[y] is not None, "climatology failed"
            return cache[y]
        climatology.predict_clim = once_per_year
        try:
            rows = []
            for p, f in zip(paths, files):
                df = climatology.score_from_args((p, full, tmp / "preds" / f.split("/")[0], "ndvi_pred")).reset_index()
                rows.append(df.assign(split=f.split("/")[0], model="climatology"))
                if f.startswith("ood-t"):
                    df = previousyear.score_from_args((p, full, tmp / "preds_py", "ndvi_pred")).reset_index()
                    rows.append(df.assign(split=f.split("/")[0], model="previousyear"))
        finally:
            climatology.predict_clim = original
        df = pd.concat(rows, ignore_index=True)
        out["rows"] = len(df)
        os.makedirs(f"{RES}/places", exist_ok=True)
        df.to_parquet(f"{RES}/places/{name[:-3]}.parquet", compression="snappy")
        out.update(ok=True, **usage(t0, c0))
        Path(f"{RES}/places/{name[:-3]}.json").write_text(json.dumps(out))
        vol.commit()
    except Exception as e:
        out.update(ok=False, error=f"{type(e).__name__}: {str(e)[:400]}", trace=traceback.format_exc()[-1500:], **usage(t0, c0))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


def _all_places():
    import time
    from huggingface_hub import HfApi
    saved = Path(f"{OUT}/files.json")
    if saved.exists():
        files = json.loads(saved.read_text())
    else:
        for k in range(8):
            try:
                t0 = time.time()
                info = HfApi().dataset_info("earthnet2021/greenearthnet", timeout=120)
                files = [x.rfilename for x in info.siblings if x.rfilename.endswith(".nc")]
                print(f"listed {len(files)} files in {time.time() - t0:.0f} s", flush=True)
                break
            except Exception as e:
                print(f"file list, attempt {k + 1}: {type(e).__name__} {str(e)[:150]}", flush=True)
                time.sleep(20 * (k + 1))
        else:
            raise RuntimeError("Hugging Face did not return the file list")
        saved.write_text(json.dumps(files))
        vol.commit()
    places, check = {}, {}
    for f in sorted(files):
        if f.split("/")[0] in SPLITS:
            places.setdefault(f.split("/")[-1], []).append(f)
        elif f.startswith("ood-t_chopped/"):
            check.setdefault(f.split("/")[-1], []).append(f)
    return places, check


@app.function(cpu=0.25, memory=1024, timeout=86400, volumes={OUT: vol})
def drive(mode, max_usd):
    import random, time
    vol.reload()
    places, check = _all_places()
    assert len(places) == 878 and sum(map(len, places.values())) == 10536 + 7024, len(places)
    assert len(check) == 238, len(check)
    names, extra = (random.Random(0).sample(sorted(p), len(p)) for p in (places, check))
    places.update(check)
    names = extra[:4] + names[:16] if mode == "pilot" else extra + names
    records = [json.loads(p.read_text()) for p in Path(f"{RES}/places").glob("*.json")]
    finished = {r["cube"] for r in records}
    if mode == "redo":  # built before the tile rule (widest_first), and missing a part of the area in some images
        finished -= {r["cube"] for r in records if not r.get("widest_tile") and r["check"]["partial"] > 0}
    todo, spent, t0 = [n for n in names if n not in finished], sum(r["usd"] for r in records), time.time()
    print(f"{len(names)} places, {len(todo)} to do, estimated cost so far ${spent:.2f}", flush=True)
    for attempt in range(3):
        failed, done = [], 0
        for i in range(0, len(todo), 120):
            if spent > max_usd:
                print(f"STOPPED at the estimated cost limit: ${spent:.2f}", flush=True)
                return
            batch = todo[i:i + 120]
            for r in place.map(batch, [places[n] for n in batch], order_outputs=False):
                spent += r["usd"]
                done += 1
                if not r["ok"]:
                    failed.append(r["cube"])
                print(json.dumps({"n": f"{done}/{len(todo)}", "min": round((time.time() - t0) / 60), "spent": round(spent, 2), **r}), flush=True)
        todo = failed
        if not todo:
            break
        print(f"round {attempt + 1}: {len(todo)} failed", flush=True)
    print(f"FINISHED {mode}: {len(todo)} places failed {todo[:20]}, estimated cost ${spent:.2f}", flush=True)


@app.function(cpu=2.0, memory=24 * 1024, timeout=3600, volumes={OUT: vol})
def combine():
    from concurrent.futures import ThreadPoolExecutor
    import pandas as pd
    import eval as authors_eval
    vol.reload()
    places, check = _all_places()
    names = [n for n in sorted({**places, **check}) if Path(f"{RES}/places/{n[:-3]}.parquet").exists()]
    with ThreadPoolExecutor(16) as ex:
        records = list(ex.map(lambda n: json.loads(Path(f"{RES}/places/{n[:-3]}.json").read_text()), names))
        df = pd.concat(ex.map(lambda n: pd.read_parquet(f"{RES}/places/{n[:-3]}.parquet"), names), ignore_index=True)
    print("read", len(df), "rows", flush=True)
    result = {"places": len(names), "records": records, "metrics": {}, "samples": {}}
    expected = {s: {n[:-3] for n, fs in {**places, **check}.items() if any(f.startswith(s + "/") for f in fs)} for s in df.split.unique()}
    have = {n[:-3] for n in names}
    for (model, split), part in df.groupby(["model", "split"]):
        if expected[split] - have:
            print(f"{split}: {len(expected[split] - have)} places still to do, not scored")
            continue
        d = Path(f"{RES}/scores/{model}/{split}")
        d.mkdir(parents=True, exist_ok=True)
        for season, x in part.drop(columns=["model", "split"]).groupby("season"):
            x.to_parquet(d / f"scores_en21x_{season}.parquet", compression="snappy")
        clim = Path(f"{RES}/scores/climatology/{split}") if model != "climatology" else None
        authors_eval.summarize_scores(d, compare_dir=clim, verbose=False)
        result["metrics"][f"{model}/{split}"] = (d / "metrics_en21x.csv").read_text()
        # mean of each quantity per location and land cover, enough to estimate outperformance against another model
        q = pd.DataFrame({"id": part.id, "landcover": part.landcover, "nnse": 1 / part.nnse.astype("float64"), "R2": part.r**2,
                          "rmse": part.rmse.astype("float64"), "biasabs": part.bias.astype("float64").abs(), "pixels": 1})
        result["samples"][f"{model}/{split}"] = q.groupby(["id", "landcover"]).agg(
            {"nnse": "mean", "R2": "mean", "rmse": "mean", "biasabs": "mean", "pixels": "sum"}).to_csv()
    vol.commit()
    return result


@app.function(cpu=2.0, memory=8 * 1024, timeout=1800, volumes={OUT: vol})
def export():
    """Smaller copy of the OOD-t climatology scores for A4: only the columns that summarize_scores compares."""
    import pandas as pd
    vol.reload()
    src, dst = Path(f"{RES}/scores/climatology/ood-t_chopped"), Path(f"{RES}/export/ood-t_chopped")
    dst.mkdir(parents=True, exist_ok=True)
    for f in sorted(src.glob("scores_en21x_*.parquet")):
        pd.read_parquet(f, columns=["lat", "lon", "id", "season", "landcover", "nnse", "r", "rmse", "bias"]).to_parquet(dst / f.name, compression="zstd")
    vol.commit()
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(dst.glob("*.parquet"))}


@app.local_entrypoint()
def main(mode: str = "pilot", max_usd: float = 18.0, out: str = "a6_result.json"):
    if mode == "combine":
        r = combine.remote()
        Path(out).write_text(json.dumps(r))
        print(r["places"], "places\n", r["metrics"])
    elif mode == "export":
        print(export.remote())
    else:
        call = drive.spawn(mode, max_usd)  # not .remote(): that is cancelled when this computer disconnects
        print("started", call.object_id, "- follow it with: modal app logs", app.app_id)
