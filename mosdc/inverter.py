"""DC operating point of a grounded-source NMOS with a resistor to VDD."""

from dataclasses import asdict, dataclass
import json
import math

from .device import Device, device_point


CURRENT_TOL_A = 1e-12


@dataclass(frozen=True)
class InverterPoint:
    vout_v: float
    id_a: float
    iload_a: float
    residual_a: float


def solve_inverter(device, vin, vdd, load_ohm):
    if not math.isfinite(vdd) or vdd <= 0:
        raise ValueError("vdd must be finite and positive (V)")
    if not math.isfinite(load_ohm) or load_ohm <= 0:
        raise ValueError("load resistance must be finite and positive (ohm)")

    def evaluate(vout):
        drain = device_point(device, vin, vout, 0.0, 0.0).id_a
        load = (vdd - vout) / load_ohm
        return InverterPoint(vout, drain, load, load - drain)

    high = evaluate(vdd)
    if high.residual_a == 0.0:
        return high
    low = evaluate(0.0)
    if low.residual_a == 0.0:
        return low

    # I_load falls strictly with Vout while I_D is nondecreasing.
    while True:
        middle = low.vout_v + (high.vout_v - low.vout_v) * 0.5
        if middle == low.vout_v or middle == high.vout_v:
            best = min((low, high), key=lambda p: abs(p.residual_a))
            if abs(best.residual_a) <= CURRENT_TOL_A:
                return best
            raise ValueError(f"cannot resolve current residual within {CURRENT_TOL_A:g} A")
        point = evaluate(middle)
        if point.residual_a == 0.0:
            return point
        if point.residual_a > 0:
            low = point
        else:
            high = point


def run_inverter(args):
    point = solve_inverter(Device.from_json(args.params), args.vin, args.vdd, args.load_ohm)
    print(json.dumps(asdict(point), allow_nan=False))


def register(commands):
    parser = commands.add_parser("inverter", help="resistor-load inverter operating point")
    parser.add_argument("--params", required=True, help="device parameter JSON file")
    parser.add_argument("--vin", required=True, type=float, metavar="V", help="input relative to ground (V)")
    parser.add_argument("--vdd", required=True, type=float, metavar="V", help="supply relative to ground (V)")
    parser.add_argument("--load-ohm", "--rl-ohm", required=True, type=float, metavar="OHM",
                        help="resistance between supply and output (ohm)")
    parser.set_defaults(run=run_inverter)
