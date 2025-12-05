"""Flow analysis module for pipe flow calculations."""

from dataclasses import dataclass
from typing import Literal, Optional

from .constants import REYNOLDS_LAMINAR_MAX, REYNOLDS_TURBULENT_MIN
from .properties import Fluid
from .pipe import Pipe
from .friction import friction_factor


def reynolds_number(
    velocity: float,
    diameter: float,
    kinematic_viscosity: float
) -> float:
    """
    Calculate Reynolds number.
    
    Re = V × D / ν
    
    Args:
        velocity: Flow velocity in m/s
        diameter: Pipe diameter in m
        kinematic_viscosity: Kinematic viscosity in m²/s
    
    Returns:
        Reynolds number (dimensionless)
    
    Example:
        >>> Re = reynolds_number(velocity=2.0, diameter=0.1, kinematic_viscosity=1e-6)
        >>> print(f"{Re:,.0f}")
        200,000
    """
    return velocity * diameter / kinematic_viscosity


def reynolds_number_from_density(
    velocity: float,
    diameter: float,
    density: float,
    dynamic_viscosity: float
) -> float:
    """
    Calculate Reynolds number using density and dynamic viscosity.
    
    Re = ρ × V × D / μ
    
    Args:
        velocity: Flow velocity in m/s
        diameter: Pipe diameter in m
        density: Fluid density in kg/m³
        dynamic_viscosity: Dynamic viscosity in Pa·s
    
    Returns:
        Reynolds number (dimensionless)
    """
    return density * velocity * diameter / dynamic_viscosity


def flow_regime(reynolds: float) -> Literal["laminar", "transitional", "turbulent"]:
    """
    Determine flow regime based on Reynolds number.
    
    Args:
        reynolds: Reynolds number
    
    Returns:
        Flow regime: "laminar", "transitional", or "turbulent"
    
    Example:
        >>> flow_regime(1500)
        'laminar'
        >>> flow_regime(3000)
        'transitional'
        >>> flow_regime(10000)
        'turbulent'
    """
    if reynolds < REYNOLDS_LAMINAR_MAX:
        return "laminar"
    elif reynolds <= REYNOLDS_TURBULENT_MIN:
        return "transitional"
    else:
        return "turbulent"


def velocity_from_flow_rate(flow_rate: float, diameter: float) -> float:
    """
    Calculate mean velocity from volumetric flow rate.
    
    V = Q / A = 4Q / (πD²)
    
    Args:
        flow_rate: Volumetric flow rate in m³/s
        diameter: Pipe diameter in m
    
    Returns:
        Mean velocity in m/s
    """
    import math
    area = math.pi * diameter**2 / 4
    return flow_rate / area


def flow_rate_from_velocity(velocity: float, diameter: float) -> float:
    """
    Calculate volumetric flow rate from velocity.
    
    Q = V × A = V × πD²/4
    
    Args:
        velocity: Mean velocity in m/s
        diameter: Pipe diameter in m
    
    Returns:
        Volumetric flow rate in m³/s
    """
    import math
    area = math.pi * diameter**2 / 4
    return velocity * area


@dataclass
class PipeFlow:
    """
    Complete pipe flow analysis combining pipe, fluid, and flow conditions.
    
    This class provides a convenient way to analyze pipe flow by combining
    all relevant parameters and computing derived quantities.
    
    Attributes:
        pipe: Pipe object with geometry
        fluid: Fluid object with properties
        flow_rate: Volumetric flow rate in m³/s (optional)
        velocity: Mean velocity in m/s (optional)
    
    Note:
        Either flow_rate or velocity must be specified.
    
    Example:
        >>> water = Fluid.water(temperature=20)
        >>> pipe = Pipe(diameter=0.1, length=100, material="steel")
        >>> flow = PipeFlow(pipe, water, flow_rate=0.01)
        >>> print(f"Re = {flow.reynolds_number:,.0f}")
        >>> print(f"Regime: {flow.regime}")
        >>> print(f"Head loss: {flow.major_head_loss():.2f} m")
    """
    
    pipe: Pipe
    fluid: Fluid
    flow_rate: Optional[float] = None
    velocity: Optional[float] = None
    
    def __post_init__(self):
        """Validate and compute missing parameters."""
        if self.flow_rate is None and self.velocity is None:
            raise ValueError("Either flow_rate or velocity must be specified")
        
        if self.flow_rate is not None and self.velocity is not None:
            # Verify consistency
            computed_velocity = velocity_from_flow_rate(self.flow_rate, self.pipe.diameter)
            if abs(computed_velocity - self.velocity) / self.velocity > 0.01:
                raise ValueError(
                    f"Inconsistent flow_rate and velocity. "
                    f"Expected velocity {computed_velocity:.4f} m/s from flow_rate"
                )
        
        # Compute missing value
        if self.flow_rate is None:
            object.__setattr__(
                self, 'flow_rate',
                flow_rate_from_velocity(self.velocity, self.pipe.diameter)
            )
        elif self.velocity is None:
            object.__setattr__(
                self, 'velocity',
                velocity_from_flow_rate(self.flow_rate, self.pipe.diameter)
            )
        
        # Validate positive values
        if self.flow_rate <= 0:
            raise ValueError("Flow rate must be positive")
        if self.velocity <= 0:
            raise ValueError("Velocity must be positive")
    
    @property
    def reynolds_number(self) -> float:
        """Calculate Reynolds number for this flow."""
        return reynolds_number(
            velocity=self.velocity,
            diameter=self.pipe.diameter,
            kinematic_viscosity=self.fluid.kinematic_viscosity
        )
    
    @property
    def Re(self) -> float:
        """Alias for reynolds_number."""
        return self.reynolds_number
    
    @property
    def regime(self) -> Literal["laminar", "transitional", "turbulent"]:
        """Determine flow regime."""
        return flow_regime(self.reynolds_number)
    
    @property
    def is_laminar(self) -> bool:
        """Check if flow is laminar."""
        return self.regime == "laminar"
    
    @property
    def is_turbulent(self) -> bool:
        """Check if flow is turbulent."""
        return self.regime == "turbulent"
    
    @property
    def friction_factor(self) -> float:
        """Calculate Darcy friction factor."""
        return friction_factor(
            reynolds=self.reynolds_number,
            relative_roughness=self.pipe.relative_roughness
        )
    
    @property
    def f(self) -> float:
        """Alias for friction_factor."""
        return self.friction_factor
    
    def major_head_loss(self) -> float:
        """
        Calculate major head loss using Darcy-Weisbach equation.
        
        Returns:
            Head loss in meters
        """
        from .headloss import darcy_weisbach
        return darcy_weisbach(
            friction_factor=self.friction_factor,
            length=self.pipe.length,
            diameter=self.pipe.diameter,
            velocity=self.velocity
        )
    
    def total_head_loss(self, minor_K: float = 0.0) -> float:
        """
        Calculate total head loss including minor losses.
        
        Args:
            minor_K: Total minor loss coefficient
        
        Returns:
            Total head loss in meters
        """
        from .headloss import minor_loss
        h_major = self.major_head_loss()
        h_minor = minor_loss(K=minor_K, velocity=self.velocity)
        return h_major + h_minor
    
    @property
    def velocity_head(self) -> float:
        """
        Calculate velocity head (V²/2g).
        
        Returns:
            Velocity head in meters
        """
        from .constants import GRAVITY
        return self.velocity**2 / (2 * GRAVITY)
    
    @property
    def dynamic_pressure(self) -> float:
        """
        Calculate dynamic pressure (½ρV²).
        
        Returns:
            Dynamic pressure in Pa
        """
        return 0.5 * self.fluid.density * self.velocity**2
    
    @property
    def mass_flow_rate(self) -> float:
        """
        Calculate mass flow rate.
        
        Returns:
            Mass flow rate in kg/s
        """
        return self.flow_rate * self.fluid.density
    
    def pressure_drop(self, minor_K: float = 0.0) -> float:
        """
        Calculate pressure drop from head loss.
        
        Args:
            minor_K: Total minor loss coefficient
        
        Returns:
            Pressure drop in Pa
        """
        from .constants import GRAVITY
        h_loss = self.total_head_loss(minor_K)
        return self.fluid.density * GRAVITY * h_loss
    
    def __repr__(self) -> str:
        return (
            f"PipeFlow(Q={self.flow_rate:.4f} m³/s, "
            f"V={self.velocity:.3f} m/s, "
            f"Re={self.reynolds_number:,.0f}, "
            f"regime={self.regime})"
        )
