#!/usr/bin/env python3
"""The hero figure: every scene on one map.

Function-word profile -> z-score -> first two principal components of the
reference set -> every other text projected into the same plane.

  python3 harness/hero_figure.py [--scene A=scenes/a/1.txt ...] [--out results/hero]

Reference clouds: Shakespeare's solo scenes, windows of the Fletcher canon.
Projected: the co-written plays (Henry VIII, The Two Noble Kinsmen), Double
Falshood, and any generated scenes given with --scene ARM=PATH.
"""
import argparse
import pathlib
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import scenes as SC
import stylometry as ST

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"


def vec(f):
    return np.array([f[k] for k in ST.FUNC])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scene", action="append", default=[], help="ARM=path")
    ap.add_argument("--out", default="results/hero")
    a = ap.parse_args()

    S, F = ST.shakespeare_ref(), ST.fletcher_windows()
    mu, sd = ST.pooled([S, F])
    X = np.vstack([vec(r["f"]) for r in S + F])
    Z = (X - np.array([mu[k] for k in ST.FUNC])) / np.array([sd[k] for k in ST.FUNC])
    _, _, vt = np.linalg.svd(Z - Z.mean(0), full_matrices=False)
    P = vt[:2]
    center = Z.mean(0)

    def proj(f):
        z = (vec(f) - np.array([mu[k] for k in ST.FUNC])) / np.array([sd[k] for k in ST.FUNC])
        return (z - center) @ P.T

    fig, ax = plt.subplots(figsize=(9, 7), dpi=160)
    for ref, color, label in ((S, "#2b5c8a", "Shakespeare, solo scenes"),
                             (F, "#a8322d", "Fletcher canon (windows)")):
        pts = np.array([proj(r["f"]) for r in ref])
        ax.scatter(pts[:, 0], pts[:, 1], s=10, alpha=.45, c=color, label=label, linewidths=0)

    co = []
    for sc in SC.shakespeare_scenes():
        if sc["work"] in ST.COWRITTEN and len(sc["text"].split()) >= 300:
            f, n = ST.features(sc["text"])
            co.append((sc["work"], n, proj(f)))
    if co:
        pts = np.array([c[2] for c in co])
        ax.scatter(pts[:, 0], pts[:, 1], s=46, marker="D", facecolors="none",
                   edgecolors="#7b3fa0", label="co-written plays (Henry VIII, TNK, Pericles)")

    df = []
    text = (ST.CORPUS / "double_falshood" / "double_falshood_1728.txt").read_text(errors="replace")
    ws = text.split()
    for i in range(0, len(ws), 1200):
        f, n = ST.features(" ".join(ws[i:i + 1200]))
        if n >= 400:
            df.append(proj(f))
    if df:
        pts = np.array(df)
        ax.scatter(pts[:, 0], pts[:, 1], s=40, marker="^", c="#1f7a4d", label="Double Falshood (1728)")

    colors = {"A": "#d97706", "B": "#0f766e", "C": "#6b7280", "D": "#be185d"}
    for spec in a.scene:
        arm, path = spec.split("=", 1)
        f, n = ST.features(pathlib.Path(path).read_text(errors="replace"))
        if n < 100:
            continue
        x, y = proj(f)
        ax.scatter([x], [y], s=180, marker="*", c=colors.get(arm, "#000000"),
                   edgecolors="black", linewidths=.6, label=f"generated: arm {arm}", zorder=5)

    ax.set_title("Cardenio: function-word space of the corpus and the reconstructions")
    ax.set_xlabel("PC 1")
    ax.set_ylabel("PC 2")
    ax.legend(loc="best", fontsize=8, frameon=False)
    ax.grid(alpha=.15)
    RESULTS.mkdir(exist_ok=True)
    out = pathlib.Path(a.out)
    if not out.is_absolute():
        out = ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "svg"):
        fig.savefig(f"{out}.{ext}", bbox_inches="tight")
    print(f"wrote {a.out}.png / .svg  ({len(S)} S, {len(F)} F, {len(co)} co-written, {len(df)} DF)")


if __name__ == "__main__":
    main()
