---
venue: ICRA
year: 2025
repo: idslab-autosec__risk_uncertainty
url: https://github.com/idslab-autosec/risk_uncertainty
commit: ea9d67e
paper: Uncertainty-Aware Probabilistic Risk Quantification of SOTIF for Autonomous Vehicles
languages: Python
ros: none
upstream_docker: none
replication_files: Dockerfile, .dockerignore, docker/run_demo.py
base_image: python:3.8-slim-bookworm
gpu_required: "no"
data: bundled (highD recording 01, 104 MB, in the repo)
demo: Renders the deterministic risk field of highD recording 01 frames 1 and 11003 with the upstream code and compares with the authors' reference PNGs
run_command: docker build --progress=plain -t osrr/idslab-autosec__risk_uncertainty:demo . && docker run --rm --cpus=3 -e NVIDIA_VISIBLE_DEVICES=void osrr/idslab-autosec__risk_uncertainty:demo
result: partial
result_detail: "Released stage-1 deterministic risk field only: frame 11003 render pixel-identical to the authors' reference (MAD 0.000), frame 1 MAD 0.223/255 (0.17% pixels >32), PASS in 2 runs; stage-2 probabilistic method and THW/TTC comparison not released, no paper numbers compared"
fixes: python 3.8 slim base with requirements pins (auditwheel/pyelftools left out); libgl1 + libglib2.0-0 for opencv-python import; Agg backend; render from a temp dir because record.py saves to a cwd-relative output_example/ (would overwrite the references)
image_size: 1.1 GB
build_minutes: 2
work_minutes: 25
date: "2026-12-20"
---

## Summary

The repository is a partial release of the ICRA 2025 paper. It contains only the
deterministic (stage 1) SOTIF risk model, a per-vehicle anisotropic Gaussian "torus" risk
field (from the authors' previous work, github.com/idslab-autosec/risk), plus highD
recording 01 and two reference renders. The paper's contribution, the uncertainty-aware
probabilistic risk distribution (stage 2) and its evaluation against THW and TTC on
highD/inD/rounD, is listed as "Coming soon" in the README and is absent. The released
part was containerized (Python 3.8) and its output reproduces the authors' reference
images: frame 11003 pixel-identical, frame 1 nearly identical. Result `partial` because the
paper's method and numbers cannot be checked.

## Repository

- HEAD `ea9d67e` ("upload partical code"), the only commit with code (the two earlier
  commits add the README and figures). Files: `risk.py` (field primitives),
  `record.py` (`Record` class: highD loader, `draw_frame_risk`, `calculate_risk`),
  `quick_run.py` (renders frame 11003), `requirements.txt` (Python 3.8 pins),
  `data/highD/01_*` (tracks, meta, road image; `01.pickle` is not read by any code),
  `output_example/{1,11003}.png` (reference renders), `figure/` (README GIFs).
- No Dockerfile, no tests, no submodules or LFS. No ROS. No neural network.
- `record.py` imports `cv2` and `gaussian_filter` but does not use them; `draw_frame_risk`
  saves to the relative path `output_example/<frame>.png` (record.py, last lines of
  `draw_frame_risk`), so running it from the repo root overwrites the reference images.

## Steps

1. Read README, code, Crossref metadata (authors Yao, Huang, Liu, Han, Lin, Duan; pp.
   16671-16677). The paper is not on arXiv (arXiv API searches by title and by
   "SOTIF uncertainty" found nothing) and IEEE Xplore is paywalled, so the paper text and
   its tables were **not** available; only the abstract (in the README) was used.
2. Triage: Python only, no training, data bundled. The stage-2 method is not in the repo,
   so the target is the released stage-1 risk field and the authors' reference outputs.
3. **Pass criterion (written before the first run):** for frames 1 and 11003, the PNG
   rendered by the unchanged upstream `Record(1).draw_frame_risk()` has the same size as
   `output_example/<frame>.png` and a mean absolute RGB difference below 5.0 (0-255 scale).
4. `Dockerfile`: `python:3.8-slim-bookworm`, the requirements pins except the build tools
   `auditwheel`/`pyelftools`, `libgl1 libglib2.0-0` for `import cv2`, `MPLBACKEND=Agg`,
   `MAKEFLAGS=-j3` (nothing is compiled; all wheels), non-root user `demo`. Build succeeded
   at the first attempt (build log kept locally).
5. `docker/run_demo.py` chdirs into a `tempfile` directory (or `DEMO_OUT`) so the
   relative save path does not hit the references, renders the frames, compares them, and
   prints `ego risk-field sum` (`calculate_risk`) for the first five vehicles of each frame.
6. Run 1 (with `-v out1:/out -e DEMO_OUT=/out`) and run 2 (default temp dir, non-root):
   identical output, PASS, ~12 s. Both with `--cpus=3 -e NVIDIA_VISIBLE_DEVICES=void`.
7. Negative control: my frame-1 render vs the frame-11003 reference gives MAD 65.8, so the
   threshold of 5.0 discriminates. The frame-1 differences (MAD 0.223) are spread over
   x 110-3704 of the 3720-px image. Their cause is unknown.
8. pyflakes and bandit on `docker/run_demo.py`: no findings.

## Result

```
[demo] highD recording 01 loaded: 348750 track rows, 1047 vehicles (0.3 s)
Finish risk plot draw: 1.png
[demo] frame 1: 12 vehicles, rendered in 5.0 s -> size 3720x334 matches; mean |RGB diff| 0.223 (threshold 5.0); pixels differing by >32: 0.174 % -> ok
[demo] frame 1: ego risk-field sum (first 5 vehicles): id 1: 4831781.5, id 2: 1750123.8, id 3: 2962569.3, id 4: 5217298.1, id 5: 5156172.9
Finish risk plot draw: 11003.png
[demo] frame 11003: 22 vehicles, rendered in 6.8 s -> size 3720x334 matches; mean |RGB diff| 0.000 (threshold 5.0); pixels differing by >32: 0.000 % -> ok
[demo] frame 11003: ego risk-field sum (first 5 vehicles): id 532: 469574.9, id 533: 828635.3, id 537: 464373.7, id 538: 899000.7, id 539: 681153.5
[demo] total time 12.3 s
[demo] RESULT: PASS
```

| Check | Reference | Ours (runs 1 and 2) |
| --- | --- | --- |
| Frame 11003 render (README Fig. 1-1 / `quick_run.py`) | `output_example/11003.png` | identical, MAD 0.000 |
| Frame 1 render (`record.py` main) | `output_example/1.png` | MAD 0.223 / 255, 0.17 % pixels > 32 |
| Paper tables (stage 2 vs THW/TTC) | not available (paywalled; code not released) | not run |

## How to reproduce

```
git clone -b osrr-replication https://github.com/OpenSourceRoboticsRepos/idslab-autosec__risk_uncertainty.git
cd idslab-autosec__risk_uncertainty
docker build --progress=plain -t osrr/idslab-autosec__risk_uncertainty:demo .
docker run --rm --cpus=3 -e NVIDIA_VISIBLE_DEVICES=void osrr/idslab-autosec__risk_uncertainty:demo
# keep the PNGs: add  -v "$PWD/out:/out" -e DEMO_OUT=/out --user "$(id -u):$(id -g)"
```

## Limitations / notes

- The paper's method (uncertainty-aware probabilistic risk, trajectory prediction,
  comparison with THW/TTC on highD, inD and rounD, extreme-scenario studies) is not in the
  repository; nothing of it was run. Only the deterministic field from the earlier work ran.
- Paper PDF not obtained (not on arXiv, IEEE paywalled), so no paper numbers are compared.
- Only highD recording 01 is bundled; other highD/inD/rounD recordings need registration
  with levelXdata and were not fetched.
- CPU only; no GPU path exists or is needed. Image 1.1 GB.

## Reviewer note (2026-12-20)

Checked: the logs of runs 1 and 2 both print `[demo] RESULT: PASS`, with frame 1 at mean |RGB diff| 0.223 and frame 11003 at 0.000 against the authors' `output_example/` images. The README's "Uncertainty-Aware Probabilistic Risk Distribution Method Quick Start" section reads "Coming soon." and the only commit with code is ea9d67e (HEAD). The comparison is against the authors' reference renders, not against numbers in the paper, so `partial` is right: the paper's own method is not released.
