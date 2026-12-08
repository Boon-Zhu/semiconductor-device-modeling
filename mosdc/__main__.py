import argparse
from dataclasses import asdict
import json
import re

from .device import Device, device_point
from . import sweep
from . import inverter


class VoltageArgumentParser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Use the newer argparse numeric-prefix rule on Python 3.12 too.
        # Subparsers inherit this class, including multi-value sweep options.
        self._negative_number_matcher = re.compile(r"-\.?\d")


def run_device(args):
    device = Device.from_json(args.params)
    point = device_point(device, args.vg, args.vd, args.vs, args.vb)
    output = asdict(point)
    output.update(eot_nm=device.eot_nm, cox_f_m2=device.cox_f_m2,
                  gamma_sqrt_v=device.gamma_sqrt_v)
    print(json.dumps(output, allow_nan=False))


def main():
    parser = VoltageArgumentParser(prog="mosdc")
    commands = parser.add_subparsers(dest="command", required=True)
    device = commands.add_parser("device", help="four-terminal NMOS operating point")
    device.add_argument("--params", required=True, help="device parameter JSON file")
    for terminal in ("vg", "vd", "vs", "vb"):
        device.add_argument("--" + terminal, type=float, required=True,
                            metavar="V", help=f"{terminal} terminal potential (V)")
    device.set_defaults(run=run_device)
    sweep.register(commands)
    inverter.register(commands)
    args = parser.parse_args()
    try:
        args.run(args)
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
