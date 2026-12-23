#!/bin/bash
# Earthformer retrained on GreenEarthNet (task X1): code, a separate environment, and the published weights.
set -e -o pipefail
cd /workspace/geo
[ -d earth-forecasting-transformer ] || git clone -q -b earthnet2021x https://github.com/gaozhihan/earth-forecasting-transformer.git
git -C earth-forecasting-transformer checkout -q 009d911e
echo "earthformer code: $(git -C earth-forecasting-transformer log -1 --format='%h %cd' --date=short)"
if [ ! -x efenv/bin/python ]; then
  uv venv -q efenv --python 3.10 --seed
  efenv/bin/python -m pip install -q "pip==24.0"
  efenv/bin/python -m pip install -q --extra-index-url https://download.pytorch.org/whl/cu117 \
    torch==1.13.1+cu117 torchvision==0.14.1+cu117 pytorch-lightning==1.7.7 torchmetrics==0.7.3 \
    numpy==1.23.5 pandas==1.5.3 xarray==2023.5.0 netCDF4==1.6.4 scipy==1.10.1 matplotlib==3.7.1 \
    omegaconf==2.3.0 einops==0.6.1 boto3 requests tqdm protobuf==3.20.3 setuptools==59.5.0 2>&1 | grep -v -i deprecat || true
fi
mkdir -p ef_weights
[ -f ef_weights/earthformer_earthnet2021x_cond.pt ] || aria2c -q -x 4 -d ef_weights https://deep-earth.s3.amazonaws.com/experiments/earthformer/pretrained_checkpoints/earthformer_earthnet2021x_cond.pt
ls -la ef_weights
# fail here, not in the runs, if any import is missing
efenv/bin/python -c "import sys; sys.path[:0] = ['earth-forecasting-transformer/src', 'earth-forecasting-transformer/scripts/cuboid_transformer/earthnet2021x/cond_weather_data']; import train_cuboid_earthnet2021x; print('earthformer imports ok')"
