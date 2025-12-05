"""
FluidsLib - A Python library for fluid mechanics calculations in closed conduit flows.

This library provides tools for analyzing pipe flow, calculating head losses,
and sizing pipes for water supply and distribution systems.

Main Classes:
    Fluid: Represents a fluid with physical properties
    Pipe: Represents a pipe with geometry and material
    PipeFlow: Combines pipe, fluid, and flow rate for analysis

Main Functions:
    friction_factor: Calculate Darcy friction factor
    darcy_weisbach: Calculate major head loss
    hazen_williams: Calculate head loss using empirical method
    minor_loss: Calculate minor losses from fittings
    required_diameter: Size pipe for given conditions
    pump_head: Calculate required pump head

Example:
    >>> from fluids_lib import Fluid, Pipe, PipeFlow
    >>> 
    >>> water = Fluid.water(temperature=20)
    >>> pipe = Pipe(diameter=0.1, length=100, material="steel")
    >>> flow = PipeFlow(pipe, water, flow_rate=0.01)
    >>> 
    >>> print(f"Reynolds Number: {flow.reynolds_number:,.0f}")
    >>> print(f"Head Loss: {flow.major_head_loss():.2f} m")
"""

__version__ = "0.1.0"
__author__ = "Hamed"

# Core classes
from .properties import Fluid, WATER_20C, AIR_20C, glycerin, motor_oil
from .pipe import Pipe, NOMINAL_PIPE_SIZES
from .flow import PipeFlow, reynolds_number, flow_regime

# Friction factor calculations
from .friction import (
    friction_factor,
    laminar_friction,
    colebrook_white,
    haaland,
    swamee_jain,
    ConvergenceError,
)

# Head loss calculations
from .headloss import (
    darcy_weisbach,
    darcy_weisbach_from_flow_rate,
    hazen_williams,
    minor_loss,
    total_minor_loss,
    total_head_loss,
    pressure_drop,
    head_from_pressure,
    get_fitting_K,
    calculate_fittings_loss,
    sudden_expansion_K,
    sudden_contraction_K,
)

# Sizing calculations
from .sizing import (
    required_diameter,
    required_diameter_hw,
    pump_head,
    pump_power,
    flow_rate_for_head_loss,
    select_standard_pipe_size,
)

# Constants
from .constants import (
    GRAVITY,
    ROUGHNESS,
    FITTINGS,
    HAZEN_WILLIAMS_C,
    REYNOLDS_LAMINAR_MAX,
    REYNOLDS_TURBULENT_MIN,
)

__all__ = [
    # Version info
    "__version__",
    "__author__",
    # Classes
    "Fluid",
    "Pipe",
    "PipeFlow",
    # Pre-defined fluids
    "WATER_20C",
    "AIR_20C",
    "glycerin",
    "motor_oil",
    # Flow functions
    "reynolds_number",
    "flow_regime",
    # Friction functions
    "friction_factor",
    "laminar_friction",
    "colebrook_white",
    "haaland",
    "swamee_jain",
    "ConvergenceError",
    # Head loss functions
    "darcy_weisbach",
    "darcy_weisbach_from_flow_rate",
    "hazen_williams",
    "minor_loss",
    "total_minor_loss",
    "total_head_loss",
    "pressure_drop",
    "head_from_pressure",
    "get_fitting_K",
    "calculate_fittings_loss",
    "sudden_expansion_K",
    "sudden_contraction_K",
    # Sizing functions
    "required_diameter",
    "required_diameter_hw",
    "pump_head",
    "pump_power",
    "flow_rate_for_head_loss",
    "select_standard_pipe_size",
    # Constants
    "GRAVITY",
    "ROUGHNESS",
    "FITTINGS",
    "HAZEN_WILLIAMS_C",
    "NOMINAL_PIPE_SIZES",
    "REYNOLDS_LAMINAR_MAX",
    "REYNOLDS_TURBULENT_MIN",
]
