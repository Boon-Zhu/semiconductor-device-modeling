"""Single-transistor drain and gate sweeps in source-referenced voltages."""
import csv
from dataclasses import asdict
import json
from pathlib import Path
from typing import NamedTuple

from .device import Device, device_point


class SweepAxes(NamedTuple):
    scan: str
    fixed: str


SWEEP_AXES = {"output": SweepAxes("vds", "vgs"), "transfer": SweepAxes("vgs", "vds")}


def sweep_points(device, kind, fixed_v, scan_v, vs=0.0, vb=0.0):
    """Evaluate one curve at the requested source-referenced scan voltages."""
    if kind not in SWEEP_AXES:
        raise ValueError("kind must be output or transfer")
    axes = SWEEP_AXES[kind]
    for voltage in scan_v:
        biases = {axes.fixed: fixed_v, axes.scan: voltage}
        vgs, vds = biases["vgs"], biases["vds"]
        vg, vd = vs + vgs, vs + vds
        point = device_point(device, vg, vd, vs, vb)
        yield dict(vgs_v=vgs, vds_v=vds, vg_v=vg, vd_v=vd,
                   vs_v=vs, vb_v=vb, **asdict(point))


def plot_curves(curves, kind, fixed_values, vs, vb, path):
    from matplotlib.figure import Figure

    axes = SWEEP_AXES[kind]
    axis_column = f"{axes.scan}_v"
    figure = Figure(figsize=(7.2, 4.8), layout="constrained")
    ax = figure.subplots()
    for rows, fixed_v in zip(curves, fixed_values):
        ax.plot([r[axis_column] for r in rows], [r["id_a"] for r in rows],
                label=f"{fixed_v:g} V", linewidth=2)
    title = kind.capitalize()
    ax.set_title(f"{title} characteristics   ·   $V_{{SB}}$ = {vs - vb:g} V", loc="left")
    ax.set_xlabel(f"$V_{{{axes.scan[1:].upper()}}}$ (V)")
    ax.set_ylabel("Total drain current $I_D$ (A)")
    ax.ticklabel_format(axis="y", style="sci", scilimits=(-3, 3), useMathText=True)
    ax.grid(alpha=0.25)
    ax.legend(title=f"Fixed $V_{{{axes.fixed[1:].upper()}}}$")
    figure.savefig(path, dpi=160, format="png")


def run_sweep(args):
    params = json.loads(Path(args.params).read_text(encoding="utf-8"))
    device = Device.from_dict(params)
    if args.points < 2:
        raise ValueError("--points must be at least 2")
    step = (args.stop - args.start) / (args.points - 1)
    voltages = [args.start + i * step for i in range(args.points - 1)] + [args.stop]
    curves = [list(sweep_points(device, args.kind, fixed, voltages, args.vs, args.vb))
              for fixed in args.fixed]
    args.out_dir.mkdir(parents=True, exist_ok=True)
    prefix = args.out_dir / args.kind
    plot_curves(curves, args.kind, args.fixed, args.vs, args.vb, prefix.with_suffix(".png"))
    with prefix.with_suffix(".csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=curves[0][0], lineterminator="\n")
        writer.writeheader()
        for curve in curves:
            writer.writerows(curve)
    axes = SWEEP_AXES[args.kind]
    metadata = {"device": params, "scan_variable": f"{axes.scan}_v", f"{axes.fixed}_v": args.fixed,
                "vs_v": args.vs, "vb_v": args.vb, "start_v": args.start, "stop_v": args.stop,
                "points": args.points}
    prefix.with_suffix(".json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


def register(commands):
    sweep = commands.add_parser("sweep", help="single-transistor DC characteristics")
    kinds = sweep.add_subparsers(dest="kind", required=True)
    for kind, axes in SWEEP_AXES.items():
        parser = kinds.add_parser(kind, help=f"sweep {axes.scan.upper()} at fixed {axes.fixed.upper()}")
        parser.add_argument(f"--{axes.fixed}", dest="fixed", nargs="+", type=float, required=True,
                            metavar="V", help=f"fixed {axes.fixed.upper()} values (V)")
        parser.add_argument("--params", required=True, help="device parameter JSON file")
        parser.add_argument("--start", required=True, type=float, metavar="V", help="first scan voltage (V)")
        parser.add_argument("--stop", required=True, type=float, metavar="V", help="last scan voltage (V)")
        parser.add_argument("--points", type=int, default=101, help="number of points including both endpoints")
        parser.add_argument("--vs", type=float, default=0.0, metavar="V", help="source potential (V)")
        parser.add_argument("--vb", type=float, default=0.0, metavar="V", help="body potential (V)")
        parser.add_argument("--out-dir", required=True, type=Path, help="destination directory")
        parser.set_defaults(run=run_sweep)
