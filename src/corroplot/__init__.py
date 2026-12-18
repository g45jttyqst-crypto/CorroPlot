"""Plot two-column electrochemical data without changing acquisition order."""

import argparse
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure

MODES = ("anodic", "cathodic", "potentiostatic", "galvanostatic")
DENSITY = r"Current density (A cm$^{-2}$)"


def read_curve(path, mode):
    """Read signed current density for sweeps, or time for transients."""
    path = Path(path)
    if mode not in MODES:
        raise ValueError(f"Unknown mode: {mode}")
    delimiter = "," if path.suffix.lower() == ".csv" else None
    data = np.loadtxt(path, delimiter=delimiter, ndmin=2, encoding="utf-8-sig")
    if data.shape[1] != 2 or not np.isfinite(data).all():
        raise ValueError(f"{path}: expected two finite numeric columns")
    x, y = data.T
    if mode in ("anodic", "cathodic"):
        keep = x > 0 if mode == "anodic" else x < 0
        # Leave gaps between disconnected segments of a cyclic scan.
        x = np.where(keep, np.abs(x), np.nan)
    if np.isfinite(x).sum() < 2:
        raise ValueError(f"{path}: fewer than two usable points for {mode}")
    return x, y


def plot_curves(paths, mode, reference="SCE"):
    """Return a Matplotlib figure for further editing or export."""
    figure = Figure(figsize=(7, 5), layout="constrained")
    axes = figure.subplots()
    colors = ("#172F4F", "#C04425", "#007B72", "#713D91")
    for index, path in enumerate(paths):
        x, y = read_curve(path, mode)
        axes.plot(x, y, label=Path(path).stem, color=colors[index % len(colors)],
                  linewidth=1.6)
    if not axes.lines:
        raise ValueError("Supply at least one input file")
    potential = f"Potential (V vs. {reference})"
    if mode in ("anodic", "cathodic"):
        axes.set_xscale("log")
        axes.set_xlabel("Absolute current density (A cm$^{-2}$)" if mode == "cathodic" else DENSITY)
        axes.set_ylabel(potential)
    else:
        axes.set_xlabel("Time (s)")
        axes.set_ylabel(DENSITY if mode == "potentiostatic" else potential)
    axes.tick_params(which="both", direction="in", top=True, right=True)
    axes.legend(frameon=False)
    return figure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES)
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("-o", "--output", required=True, type=Path)
    parser.add_argument("--reference", default="SCE", help="Label only, no conversion")
    parser.add_argument("--dpi", type=int, default=300)
    args = parser.parse_args()
    if args.dpi <= 0:
        parser.error("DPI must be positive")
    if args.output.suffix.lower() not in {".png", ".pdf", ".svg", ".tif", ".tiff"}:
        parser.error("Choose PNG, PDF, SVG or TIFF output")
    try:
        figure = plot_curves(args.inputs, args.mode, args.reference)
        figure.savefig(args.output, dpi=args.dpi)
    except (OSError, ValueError) as error:
        parser.error(str(error))
