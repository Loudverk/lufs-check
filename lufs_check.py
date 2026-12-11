#!/usr/bin/env python3
"""lufs-check: measure integrated loudness (LUFS), true peak and loudness range
of an audio file, and show how each streaming platform will adjust it.

Usage:
    python lufs_check.py song.wav
    python lufs_check.py song.wav --json

Loudness follows ITU-R BS.1770 (via pyloudnorm). True peak is estimated with
4x oversampling. Platform targets come from platforms.csv next to this file.
"""
import argparse
import csv
import json
import os
import sys

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))


def true_peak_db(data):
    """Estimate true peak in dBTP with 4x oversampling (BS.1770 annex 2 style)."""
    if data.ndim == 1:
        data = data[:, None]
    peak = 0.0
    for ch in range(data.shape[1]):
        up = resample_poly(data[:, ch], 4, 1)
        peak = max(peak, float(np.max(np.abs(up))))
    return 20 * np.log10(peak) if peak > 0 else float("-inf")


def loudness_range(data, rate, meter):
    """Simple loudness range (LRA) from 3 s short-term blocks, 10th to 95th percentile."""
    block, hop = int(3 * rate), int(1 * rate)
    values = []
    for start in range(0, max(1, len(data) - block), hop):
        chunk = data[start:start + block]
        if len(chunk) < block:
            break
        try:
            v = meter.integrated_loudness(chunk)
        except ValueError:
            continue
        if np.isfinite(v) and v > -70:
            values.append(v)
    if len(values) < 2:
        return None
    gated = [v for v in values if v > np.mean(values) - 20]
    return float(np.percentile(gated, 95) - np.percentile(gated, 10))


def load_platforms():
    path = os.path.join(HERE, "platforms.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                target = float(r["target_lufs_integrated"].split()[0])
            except ValueError:
                continue
            rows.append({"platform": r["platform"], "mode": r["mode"], "target": target})
    return rows


def analyse(path):
    data, rate = sf.read(path, always_2d=True)
    meter = pyln.Meter(rate)
    lufs = float(meter.integrated_loudness(data))
    tp = true_peak_db(data)
    lra = loudness_range(data, rate, meter)
    platforms = []
    for p in load_platforms():
        change = p["target"] - lufs
        platforms.append({
            "platform": p["platform"],
            "mode": p["mode"],
            "target_lufs": p["target"],
            "change_db": round(change, 1),
            "result": "turned down" if change < -0.05 else ("may be turned up" if change > 0.05 else "no change"),
        })
    return {
        "file": os.path.basename(path),
        "integrated_lufs": round(lufs, 1),
        "true_peak_dbtp": round(tp, 1),
        "loudness_range_lu": None if lra is None else round(lra, 1),
        "true_peak_ok": bool(tp <= -1.0),
        "platforms": platforms,
    }


def main():
    ap = argparse.ArgumentParser(description="Measure LUFS and true peak, compare with streaming platforms.")
    ap.add_argument("file")
    ap.add_argument("--json", action="store_true", help="print JSON instead of a table")
    a = ap.parse_args()
    r = analyse(a.file)
    if a.json:
        print(json.dumps(r, indent=2))
        return
    print(f"\n{r['file']}")
    print(f"  Integrated loudness: {r['integrated_lufs']} LUFS")
    print(f"  True peak:           {r['true_peak_dbtp']} dBTP {'(ok)' if r['true_peak_ok'] else '(above -1 dBTP, risk of distortion after encoding)'}")
    if r["loudness_range_lu"] is not None:
        print(f"  Loudness range:      {r['loudness_range_lu']} LU")
    print("\n  Platform                    Target   Change")
    for p in r["platforms"]:
        name = f"{p['platform']} ({p['mode']})"[:27]
        print(f"  {name:<27} {p['target_lufs']:>6}   {p['change_db']:+.1f} dB  {p['result']}")
    print("\n  Note: platforms only change playback volume, not your file. Whether quiet tracks are turned up differs per platform.\n")


if __name__ == "__main__":
    sys.exit(main())
