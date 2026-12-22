"""Write one Kaggle kernel folder per A2 shard: a2_rebuild_s<i>/ with the script and its metadata.
Run from this folder:
  python make_shards.py <kaggle user> <number of shards> [workers per kernel]
  python make_shards.py <kaggle user> retry <tag> <file with one cube name per line> [workers]
The retry form writes a2_rebuild_<tag>/, which builds exactly the listed cubes."""
import json, re, sys
from pathlib import Path

user = sys.argv[1]
if sys.argv[2] == "retry":
    tag, only = sys.argv[3], [l.strip() for l in open(sys.argv[4]) if l.strip()]
    jobs, workers = [(tag, 0, 1, only)], int(sys.argv[5]) if len(sys.argv) > 5 else 3
else:
    n = int(sys.argv[2])
    jobs, workers = [(f"s{i}", i, n, []) for i in range(n)], int(sys.argv[3]) if len(sys.argv) > 3 else 3
here = Path(__file__).parent
body = (here / "a2_rebuild_shard.py").read_text(encoding="utf-8")
lib = (here / "rebuild_lib.py").read_text(encoding="utf-8")
for tag, i, n, only in jobs:
    d = here / f"a2_rebuild_{tag}"
    d.mkdir(exist_ok=True)
    s = (body.replace("SHARD = 0\n", f"SHARD = {i}\n", 1).replace("NSHARDS = 1\n", f"NSHARDS = {n}\n", 1)
             .replace("ONLY = []", f"ONLY = {only!r}", 1).replace('REBUILD_LIB = ""\n', f"REBUILD_LIB = {lib!r}\n", 1))
    s = re.sub(r"^WORKERS = \d+$", f"WORKERS = {workers}", s, count=1, flags=re.M)
    (d / "a2_rebuild_shard.py").write_text(s, encoding="utf-8")
    slug = f"greenearthnet-a2-rebuild-{tag}"
    meta = {"id": f"{user}/{slug}", "title": slug, "code_file": "a2_rebuild_shard.py", "language": "python",
            "kernel_type": "script", "is_private": True, "enable_gpu": False, "enable_tpu": False,
            "enable_internet": True, "dataset_sources": [], "kernel_sources": [], "competition_sources": []}
    (d / "kernel-metadata.json").write_text(json.dumps(meta), encoding="utf-8")
    print(d)
