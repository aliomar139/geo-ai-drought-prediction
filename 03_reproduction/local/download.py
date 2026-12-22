from huggingface_hub import snapshot_download
p = snapshot_download("earthnet2021/greenearthnet", repo_type="dataset", allow_patterns=["ood-t_chopped/*"],
                      local_dir="data/greenearthnet", max_workers=8)
print("downloaded to", p)
