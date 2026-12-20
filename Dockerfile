# Headless demo image for risk_uncertainty (ICRA 2025, "Uncertainty-Aware Probabilistic
# Risk Quantification of SOTIF for Autonomous Vehicles").
#
# The repository releases only the deterministic (stage 1) risk field: an anisotropic
# Gaussian "torus" risk field per vehicle, drawn on the bundled highD recording 01.
# The demo renders the risk map of frames 1 and 11003 with the upstream code
# (record.py / risk.py, unchanged), compares them with the authors' reference images in
# output_example/, prints per-vehicle risk-field values, and ends with
# "[demo] RESULT: PASS|FAIL". CPU only (about 1-2 minutes).
#
# Build (from the repository root):
#   docker build --progress=plain -t osrr/idslab-autosec__risk_uncertainty:demo .
# Run:
#   docker run --rm --cpus=3 -e NVIDIA_VISIBLE_DEVICES=void --name osrr_riskunc \
#     osrr/idslab-autosec__risk_uncertainty:demo
# Keep the rendered PNGs on the host:
#   docker run --rm --cpus=3 -e NVIDIA_VISIBLE_DEVICES=void -v "$PWD/out:/out" \
#     -e DEMO_OUT=/out --user "$(id -u):$(id -g)" osrr/idslab-autosec__risk_uncertainty:demo
# Options: -e DEMO_FRAMES="1 11003" (frames to render; only 1 and 11003 have references),
#          -e DEMO_MAX_DIFF=5.0 (pass threshold, mean absolute RGB difference, 0-255 scale).
FROM python:3.8-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLBACKEND=Agg \
    MAKEFLAGS=-j3

# opencv-python (imported by record.py) needs libGL and glib at import time.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Versions from requirements.txt (Python 3.8 era); auditwheel/pyelftools are build tools
# that the code does not use and are left out.
RUN pip install --no-cache-dir \
    numpy==1.24.4 scipy==1.10.1 pandas==2.0.3 matplotlib==3.7.5 \
    opencv-python==4.10.0.84 pillow==10.4.0 contourpy==1.1.1 cycler==0.12.1 \
    fonttools==4.53.1 kiwisolver==1.4.5 pyparsing==3.1.2 python-dateutil==2.9.0.post0 \
    pytz==2024.1 tzdata==2024.1 importlib_resources==6.4.0 zipp==3.19.2

WORKDIR /opt/risk_uncertainty
COPY . /opt/risk_uncertainty

RUN useradd -m -u 1000 demo
USER demo

CMD ["python3", "/opt/risk_uncertainty/docker/run_demo.py"]
