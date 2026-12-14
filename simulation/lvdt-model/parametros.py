"""Single source of truth for the LVDT geometry, materials and excitation.

All lengths in metres, SI units everywhere. The sensor is built on a 10 mL syringe barrel
(15 mm outer diameter) with AWG 27 enamelled wire (about 30 m): a 147-turn primary and two
196-turn secondaries, 20.5 mm coils, soft-iron wire core, 5 kHz excitation.
After building the sensor, replace these values with the measured ones and re-run the scripts.
"""

import cmath
import math
from pathlib import Path

from scipy.special import iv

MU0 = 4e-7 * math.pi
RHO_CU_20C = 1.724e-8      # ohm*m, annealed copper at 20 C (IEC 60028)
ALPHA_CU = 0.00393         # 1/K, copper temperature coefficient at 20 C

# --- Design values ---------------------------------------------------------------
_D = dict(
        AWG=27,
        WIRE_D_BARE=0.361e-3,    # m, AWG 27 bare copper diameter
        WIRE_D_INSUL=0.390e-3,   # m, enamelled outer diameter (to be measured)
        FILL_FACTOR=0.935,       # measured: 35 turns in 14.5 mm -> pitch 0.417 mm -> 49 turns per layer
        R_BOBBIN=7.5e-3,        # m, syringe barrel outer radius (15 mm diameter)
        BORE_RADIUS=6.5e-3,      # m, barrel inner radius (assumed 13 mm; to be measured)
        NP=147, NS=196,          # primary 3 layers of 49; each secondary 4 layers of 49
        LEN_P=20.5e-3, LEN_S=20.5e-3,  # m, three coils of 20.5 mm + two gaps of 2 mm = 65.5 mm
        F0=5e3,                  # Hz, compromise: strong signal, moderate iron losses
        CORE_RADIUS=5.0e-3,      # m, bundle of 10 mm diameter inside the barrel
        CORE_LEN=35e-3,          # m, scan: 35 mm gives the widest linear range (+-8.5 mm)
        RSHUNT=10.0,             # ohm, current-sense resistor available in the lab (2 ohm also valid)
        FREC_EXP2=(1e3, 2e3, 5e3, 10e3),
)

# --- Wire: enamelled copper magnet wire ---------------------------------------
AWG = _D["AWG"]
WIRE_D_BARE = _D["WIRE_D_BARE"]
WIRE_D_INSUL = _D["WIRE_D_INSUL"]
FILL_FACTOR = _D["FILL_FACTOR"]

# --- Former ---------------------------------------------------------------------
R_BOBBIN = _D["R_BOBBIN"]
BORE_RADIUS = _D["BORE_RADIUS"]
GAP = 2.0e-3               # m, flange/separator between sections

# --- Windings (primary centred at z = 0, secondaries symmetric) ---------------
NP = _D["NP"]
NS = _D["NS"]
LEN_P = _D["LEN_P"]
LEN_S = _D["LEN_S"]

# --- Excitation and load ---------------------------------------------------
F0 = _D["F0"]
VEX_RMS = 2.0              # V rms, primary excitation
R_GEN = 50.0               # ohm, function generator output resistance
RM_LOAD = 1e6              # ohm, measuring instrument input resistance (scope 1x)
C_PAR_S = 30e-12           # F, assumed lumped self-capacitance of the secondary pair

# --- Core: bundle of soft-iron wires (annealed low-carbon steel) -------------
CORE_RADIUS = _D["CORE_RADIUS"]
CORE_LEN = _D["CORE_LEN"]
MU_R_IRON = 200.0          # initial relative permeability of mild steel (assumed)
RHO_IRON = 1.4e-7          # ohm*m, resistivity of low-carbon steel (assumed)
CORE_WIRE_RADIUS = 0.5e-3  # m, each iron wire is ~1 mm in diameter
CORE_FILL = 0.60           # fraction of the bundle cross-section that is iron


def effective_core_permeability(f_hz):
    """Real part of the relative permeability seen by the coils at f_hz.

    Each iron wire is a conductive cylinder, so eddy currents confine the flux
    to its skin: mu_eff = mu_r * 2*I1(z)/(z*I0(z)), z = a*sqrt(j*w*mu0*mu_r/rho).
    The bundle then mixes iron and air in parallel: 1 + fill*(Re(mu_eff) - 1).
    The imaginary part (core loss) is not modelled; it shows up in the lab as
    an extra series resistance and phase shift in the impedance measurement.
    """
    w = 2 * math.pi * f_hz
    z = CORE_WIRE_RADIUS * cmath.sqrt(1j * w * MU0 * MU_R_IRON / RHO_IRON)
    mu_wire = MU_R_IRON * 2 * iv(1, z) / (z * iv(0, z))
    return 1 + CORE_FILL * (mu_wire.real - 1)


MU_R_CORE = effective_core_permeability(F0)   # at the nominal frequency

# --- Position sweep ----------------------------------------------------------
X_MAX = 12e-3              # m, sweep half-range (beyond the linear range on purpose)
X_STEP = 0.5e-3            # m

# --- Measurement procedure (Exp. 2) ------------------------------------------
RSHUNT = _D["RSHUNT"]
FREC_EXP2 = _D["FREC_EXP2"]

# --- Where the scripts write their results -------------------------------------
FIG_DIR = Path(__file__).resolve().parent / "figures"


def section_centres():
    """Axial centre (m) of primary, secondary 1 (x>0 side) and secondary 2."""
    zs = LEN_P / 2 + GAP + LEN_S / 2
    return 0.0, +zs, -zs
