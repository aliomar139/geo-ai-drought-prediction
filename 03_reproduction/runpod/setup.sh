#!/bin/bash
# One-time setup on the pod: authors' code, Python 3.10 environment, weights, OOD-t test set.
set -e -o pipefail
ROOT=/workspace/geo
mkdir -p $ROOT && cd $ROOT
S=$SECONDS
apt-get update -qq > /dev/null && apt-get install -y -qq aria2 > /dev/null
# the image's system Python refuses plain pip installs (PEP 668); uv only manages the separate environments below
python3 -m pip install -q --break-system-packages uv
export PATH=$HOME/.local/bin:$PATH

# authors' code, pinned to the commit used on Colab
[ -d greenearthnet ] || git clone -q https://github.com/vitusbenson/greenearthnet.git
git -C greenearthnet checkout -q a032963
echo "code: $(git -C greenearthnet log -1 --format='%h %cd' --date=short)"

# Python 3.10 environment with the versions the code needs (pip 24.0: newer installers reject pytorch-lightning 1.7.7's metadata)
if [ ! -x env/bin/python ]; then
  uv venv -q --clear env --python 3.10 --seed
  env/bin/python -m pip install -q "pip==24.0"
  env/bin/python -m pip install -q \
    --extra-index-url https://download.pytorch.org/whl/cu117 \
    torch==1.13.1+cu117 torchvision==0.14.1+cu117 \
    pytorch-lightning==1.7.7 torchmetrics==0.7.3 timm==0.9.2 segmentation-models-pytorch==0.3.3 \
    huggingface-hub==0.16.4 earthnet==0.3.9 setuptools==59.5.0 tensorboard==2.13.0 protobuf==3.20.3 \
    numpy==1.23.5 pandas==1.5.3 xarray==2023.5.0 netCDF4==1.6.4 zarr==2.14.2 scipy==1.10.1 \
    "dask[dataframe]==2023.5.0" pyarrow==12.0.1 statsmodels==0.14.0 matplotlib==3.7.1 pillow==9.5.0 bottleneck==1.3.7 \
    "git+https://github.com/earthnet2021/earthnet-models-pytorch.git@v0.1.0" 2>&1 | grep -v -i deprecat || true
fi
env/bin/python -c "import torch, pytorch_lightning as pl, earthnet_models_pytorch; print('torch', torch.__version__, '| GPU', torch.cuda.get_device_name(0), '| lightning', pl.__version__)"

# separate small environment for the dataset downloader (needs a newer huggingface-hub)
if [ ! -x dlenv/bin/python ]; then
  uv venv -q dlenv --python 3.12
  uv pip install -q --python dlenv/bin/python earthnet
fi

# pretrained weights (Zenodo), checked against the published MD5
if [ ! -f model_weights.zip ] || [ -f model_weights.zip.aria2 ]; then
  aria2c -q -c -x 8 -s 8 -k 1M https://zenodo.org/records/10793870/files/model_weights.zip
fi
echo "d9f531a7e6e3e1d497af30760ca6fcf9  model_weights.zip" | md5sum -c
[ -d model_weights ] || unzip -q model_weights.zip
echo "checkpoints: $(find model_weights -name '*.ckpt' | wc -l)"

# OOD-t test set (Hugging Face)
dlenv/bin/python -c "import earthnet as entk; entk.download(dataset='greenearthnet', split='ood-t_chopped', save_directory='$ROOT/data')" 2>&1 | tail -1
echo "OOD-t cubes: $(find data/greenearthnet/ood-t_chopped -name '*.nc' | wc -l)"
echo "setup done in $((SECONDS-S))s"
