"""Headless demo for risk_uncertainty: render the deterministic risk field on highD
recording 01 with the upstream code and compare with the authors' reference images.

Prints "[demo] RESULT: PASS" when every rendered frame has the same size as the
reference PNG in output_example/ and a mean absolute RGB difference below
DEMO_MAX_DIFF (default 5.0 on the 0-255 scale).
"""
import os
import sys
import tempfile
import time

import numpy as np
from PIL import Image

REPO = os.environ.get("RISK_REPO", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO)

from record import Record  # noqa: E402  (upstream module, needs REPO on sys.path)


def load_rgb(path):
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"), dtype=np.float64)


def main():
    frames = [int(f) for f in os.environ.get("DEMO_FRAMES", "1 11003").split()]
    max_diff = float(os.environ.get("DEMO_MAX_DIFF", "5.0"))
    out_dir = os.environ.get("DEMO_OUT") or tempfile.mkdtemp(prefix="risk_demo_")
    # record.py saves to the relative path output_example/<frame>.png, so render from
    # out_dir to leave the bundled reference images untouched.
    os.makedirs(os.path.join(out_dir, "output_example"), exist_ok=True)
    os.chdir(out_dir)
    print(f"[demo] repo: {REPO}")
    print(f"[demo] output dir: {out_dir}")

    t0 = time.time()
    rec = Record(1)
    print(f"[demo] highD recording 01 loaded: {rec.tracks.shape[0]} track rows, "
          f"{len(rec.tracks_meta)} vehicles ({time.time() - t0:.1f} s)")

    ok = True
    for frame in frames:
        vehicles = rec.get_all_frame_vehicle(frame)
        t1 = time.time()
        rec.draw_frame_risk(frame)
        dt = time.time() - t1
        out_png = os.path.join(out_dir, "output_example", f"{frame}.png")
        ref_png = os.path.join(REPO, "output_example", f"{frame}.png")
        line = f"[demo] frame {frame}: {len(vehicles)} vehicles, rendered in {dt:.1f} s"
        if not os.path.isfile(out_png):
            print(line + " -> no output image")
            ok = False
            continue
        if not os.path.isfile(ref_png):
            print(line + " -> no reference image to compare (not counted)")
            continue
        out_img, ref_img = load_rgb(out_png), load_rgb(ref_png)
        if out_img.shape != ref_img.shape:
            print(line + f" -> size {out_img.shape} differs from reference {ref_img.shape}")
            ok = False
            continue
        diff = np.abs(out_img - ref_img)
        mad = float(diff.mean())
        frac = float((diff.max(axis=2) > 32).mean())
        passed = mad < max_diff
        ok = ok and passed
        print(line + f" -> size {out_img.shape[1]}x{out_img.shape[0]} matches; "
              f"mean |RGB diff| {mad:.3f} (threshold {max_diff}); "
              f"pixels differing by >32: {100 * frac:.3f} % -> {'ok' if passed else 'MISMATCH'}")

        # Per-vehicle scalar risk field (sum of the ego field over the road grid).
        qrf = [(int(v[0]), rec.calculate_risk(int(v[0]), frame)) for v in vehicles[:5]]
        print(f"[demo] frame {frame}: ego risk-field sum (first 5 vehicles): "
              + ", ".join(f"id {i}: {q:.1f}" for i, q in qrf))

    print(f"[demo] total time {time.time() - t0:.1f} s")
    print(f"[demo] RESULT: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
