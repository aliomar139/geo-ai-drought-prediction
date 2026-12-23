# Backup: collects the 238 rebuilt iidx/ cubes (11 A2 kernels) and the A3 scores into one kernel output.
# Kaggle script kernel, CPU only, no internet needed. Inputs: the A2 kernels with cubes and the A3 kernel.
# Output in /kaggle/working: iidx/, a3/scores/, a3/results/, manifest.tsv (file, source kernel, bytes, sha256)
import hashlib
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

I, W = Path("/kaggle/input"), Path("/kaggle/working")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 22):
            h.update(b)
    return h.hexdigest()


def kernel(p):
    return next(x for x in p.parts if x.startswith("greenearthnet-"))


files = [p for p in I.rglob("*") if p.is_file()]
jobs = [(p, f"iidx/{p.name}") for p in files if p.parent.name == "iidx" and p.suffix == ".nc"]
assert len(jobs) == len({d for _, d in jobs}) == 238, len(jobs)
a3 = [p for p in files if kernel(p) == "greenearthnet-a3-baselines"]
for top in ("scores", "results"):
    part = [(p, f"a3/{top}/" + str(p).split(f"/{top}/", 1)[1]) for p in a3 if f"/{top}/" in str(p)]
    assert part, f"no A3 {top}"
    jobs += part
total = sum(p.stat().st_size for p, _ in jobs)
print(f"{len(jobs)} files, {total/1e9:.2f} GB", flush=True)
assert total < 19e9, "too big for one kernel output"


def copy(job):
    src, rel = job
    dst = W / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    a, b = sha(src), sha(dst)
    assert a == b, rel
    return f"{rel}\t{kernel(src)}\t{dst.stat().st_size}\t{a}\n"


with ThreadPoolExecutor(4) as pool:
    rows = sorted(pool.map(copy, jobs))
(W / "manifest.tsv").write_text("file\tsource_kernel\tbytes\tsha256\n" + "".join(rows))
print(f"BACKUP OK: {len(rows)} files copied, all checksums match", flush=True)
