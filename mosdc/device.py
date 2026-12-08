"""Long-channel bulk NMOS with total positive drain-to-source current."""
from dataclasses import dataclass, fields
import json
import math
from pathlib import Path


EPSILON_0_F_M = 8.8541878188e-12
K_SIO2 = 3.9
K_SI = 11.7
Q_C = 1.602176634e-19
K_B_J_K = 1.380649e-23
T_K = 300.0
NI_CM3 = 1e10


def _stack_eot_nm(t_hfo2_nm, k_hfo2, t_il_nm, k_il):
    for name, value in (("t_hfo2_nm", t_hfo2_nm), ("k_hfo2", k_hfo2),
                        ("t_il_nm", t_il_nm), ("k_il", k_il)):
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"gate_stack.{name} must be a finite positive number")
    return K_SIO2 * (t_hfo2_nm / k_hfo2 + t_il_nm / k_il)


@dataclass(frozen=True)
class Device:
    eot_nm: float
    mu_cm2_v_s: float
    width_um: float
    length_um: float
    na_cm3: float
    vth0_v: float

    def __post_init__(self):
        for field in fields(self):
            value = getattr(self, field.name)
            if type(value) not in (int, float) or not math.isfinite(value):
                raise ValueError(f"{field.name} must be a finite number")
            if field.name != "vth0_v" and value <= 0:
                raise ValueError(f"{field.name} must be positive")
        if self.na_cm3 <= NI_CM3:
            raise ValueError(f"na_cm3 must exceed ni = {NI_CM3:g} cm^-3")

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ValueError("device parameters must form a JSON object")
        if ("gate_stack" in data) == ("eot_nm" in data):
            raise ValueError("provide exactly one of eot_nm and gate_stack")
        try:
            if "gate_stack" in data:
                data = data.copy()
                data["eot_nm"] = _stack_eot_nm(**data.pop("gate_stack"))
            return cls(**data)
        except TypeError as error:
            raise ValueError(f"invalid device parameters: {error}") from error

    @classmethod
    def from_json(cls, path):
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

    @property
    def cox_f_m2(self):
        return EPSILON_0_F_M * K_SIO2 / (self.eot_nm * 1e-9)

    @property
    def gamma_sqrt_v(self):
        na_m3 = self.na_cm3 * 1e6
        return math.sqrt(2 * Q_C * EPSILON_0_F_M * K_SI * na_m3) / self.cox_f_m2


@dataclass(frozen=True)
class DevicePoint:
    id_a: float
    vth_v: float
    region: str


def _channel_overdrive(vg, channel_v, vth):
    overdrive = (vg - channel_v) - vth
    # A rounded terminal potential or threshold can differ from its nominal
    # value by half an ulp. Resolve ties at the precision of these inputs.
    roundoff_v = (math.ulp(vg) + math.ulp(channel_v) + math.ulp(vth)) / 2
    return 0.0 if abs(overdrive) < roundoff_v else overdrive


def device_point(device, vg, vd, vs, vb):
    """Evaluate the four absolute terminal potentials, all in volts."""
    if not all(math.isfinite(v) for v in (vg, vd, vs, vb)):
        raise ValueError("terminal potentials must be finite (V)")
    vds = vd - vs
    vsb = vs - vb
    if vds < 0:
        raise ValueError(f"VDS < 0: VD - VS = {vds:g} V")
    if vsb < 0:
        raise ValueError(f"VSB < 0: VS - VB = {vsb:g} V")
    phi_f = (K_B_J_K * T_K / Q_C) * math.log(device.na_cm3 / NI_CM3)
    vth = device.vth0_v + device.gamma_sqrt_v * (math.sqrt(2 * phi_f + vsb) - math.sqrt(2 * phi_f))
    vov = _channel_overdrive(vg, vs, vth)
    if vov <= 0:
        return DevicePoint(0.0, vth, "cutoff")
    beta = device.mu_cm2_v_s * 1e-4 * device.cox_f_m2 * device.width_um / device.length_um
    u = min(vds, vov)
    region = "linear" if _channel_overdrive(vg, vd, vth) > 0 else "saturation"
    return DevicePoint(beta * u * (vov - 0.5 * u), vth, region)
