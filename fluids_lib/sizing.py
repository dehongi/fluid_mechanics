"""Pipe sizing and pump head calculations."""

import math
from typing import Optional, Callable

from .constants import GRAVITY, PI, ROUGHNESS
from .properties import Fluid
from .pipe import Pipe
from .flow import PipeFlow, velocity_from_flow_rate
from .friction import friction_factor
from .headloss import darcy_weisbach, minor_loss


def required_diameter(
    flow_rate: float,
    head_loss: float,
    length: float,
    fluid: Fluid,
    roughness: float = 0.000045,
    material: Optional[str] = None,
    tol: float = 1e-6,
    max_iter: int = 100
) -> float:
    """
    Calculate required pipe diameter for given flow and allowable head loss.
    
    Uses iterative solution since friction factor depends on diameter.
    
    Args:
        flow_rate: Volumetric flow rate in m³/s
        head_loss: Allowable head loss in m
        length: Pipe length in m
        fluid: Fluid object
        roughness: Absolute roughness in m (default: commercial steel)
        material: Material name (overrides roughness if provided)
        tol: Convergence tolerance
        max_iter: Maximum iterations
    
    Returns:
        Required inner diameter in meters
    
    Example:
        >>> water = Fluid.water(20)
        >>> D = required_diameter(
        ...     flow_rate=0.1, head_loss=5, length=500,
        ...     fluid=water, material="steel"
        ... )
        >>> print(f"Required diameter: {D*1000:.0f} mm")
    """
    # Use material roughness if specified
    if material:
        material_key = material.lower().replace(" ", "_").replace("-", "_")
        if material_key in ROUGHNESS:
            roughness = ROUGHNESS[material_key]
        else:
            raise ValueError(f"Unknown material: {material}")
    
    # Initial guess using smooth pipe assumption (f = 0.02)
    f_guess = 0.02
    D = (
        (8 * f_guess * length * flow_rate**2) /
        (PI**2 * GRAVITY * head_loss)
    ) ** 0.2
    
    for i in range(max_iter):
        # Calculate velocity and Reynolds number
        velocity = velocity_from_flow_rate(flow_rate, D)
        Re = velocity * D / fluid.kinematic_viscosity
        
        # Calculate friction factor
        relative_roughness = roughness / D
        f = friction_factor(Re, relative_roughness)
        
        # Calculate new diameter
        D_new = (
            (8 * f * length * flow_rate**2) /
            (PI**2 * GRAVITY * head_loss)
        ) ** 0.2
        
        if abs(D_new - D) / D < tol:
            return D_new
        
        D = D_new
    
    return D


def required_diameter_hw(
    flow_rate: float,
    head_loss: float,
    length: float,
    C: float
) -> float:
    """
    Calculate required diameter using Hazen-Williams equation.
    
    Non-iterative solution (C is independent of diameter).
    
    Args:
        flow_rate: Volumetric flow rate in m³/s
        head_loss: Allowable head loss in m
        length: Pipe length in m
        C: Hazen-Williams coefficient
    
    Returns:
        Required inner diameter in meters
    """
    # Rearranged Hazen-Williams: D = [10.67 × L × Q^1.852 / (C^1.852 × h)]^(1/4.87)
    return (
        10.67 * length * (flow_rate ** 1.852) /
        ((C ** 1.852) * head_loss)
    ) ** (1 / 4.87)


def pump_head(
    pipe: Pipe,
    fluid: Fluid,
    flow_rate: float,
    elevation_change: float = 0.0,
    pressure_change: float = 0.0,
    minor_K: float = 0.0
) -> float:
    """
    Calculate required pump head for a pipe system.
    
    Uses energy equation:
        H_pump = Δz + ΔP/(ρg) + (V₂² - V₁²)/(2g) + h_losses
    
    For same diameter pipe with same velocity at inlet/outlet:
        H_pump = Δz + ΔP/(ρg) + h_losses
    
    Args:
        pipe: Pipe object
        fluid: Fluid object
        flow_rate: Volumetric flow rate in m³/s
        elevation_change: z₂ - z₁ in meters (positive = pumping up)
        pressure_change: P₂ - P₁ in Pa (positive = pressure increase)
        minor_K: Total minor loss coefficient
    
    Returns:
        Required pump head in meters
    
    Example:
        >>> water = Fluid.water(20)
        >>> pipe = Pipe(diameter=0.2, length=500, material="steel")
        >>> H = pump_head(pipe, water, flow_rate=0.15, elevation_change=30)
        >>> print(f"Pump head: {H:.1f} m")
    """
    # Create flow analysis
    flow = PipeFlow(pipe, fluid, flow_rate=flow_rate)
    
    # Calculate head losses
    h_major = flow.major_head_loss()
    h_minor = minor_loss(K=minor_K, velocity=flow.velocity)
    h_losses = h_major + h_minor
    
    # Pressure head change
    h_pressure = pressure_change / (fluid.density * GRAVITY)
    
    # Total pump head
    return elevation_change + h_pressure + h_losses


def pump_power(
    head: float,
    flow_rate: float,
    density: float,
    efficiency: float = 0.75
) -> float:
    """
    Calculate pump power requirement.
    
    Formula: P = ρ × g × Q × H / η
    
    Args:
        head: Pump head in m
        flow_rate: Volumetric flow rate in m³/s
        density: Fluid density in kg/m³
        efficiency: Pump efficiency (0-1, default 0.75)
    
    Returns:
        Pump power in Watts
    
    Example:
        >>> P = pump_power(head=30, flow_rate=0.1, density=1000, efficiency=0.8)
        >>> print(f"Pump power: {P/1000:.1f} kW")
    """
    if efficiency <= 0 or efficiency > 1:
        raise ValueError("Efficiency must be between 0 and 1")
    
    return (density * GRAVITY * flow_rate * head) / efficiency


def velocity_for_head_loss(
    head_loss: float,
    length: float,
    diameter: float,
    relative_roughness: float,
    fluid: Fluid,
    tol: float = 1e-6,
    max_iter: int = 100
) -> float:
    """
    Calculate velocity that produces a given head loss.
    
    Iterative solution since friction factor depends on velocity.
    
    Args:
        head_loss: Target head loss in m
        length: Pipe length in m
        diameter: Pipe diameter in m
        relative_roughness: ε/D ratio
        fluid: Fluid object
        tol: Convergence tolerance
        max_iter: Maximum iterations
    
    Returns:
        Required velocity in m/s
    """
    # Initial guess
    V = 1.0
    
    for i in range(max_iter):
        Re = V * diameter / fluid.kinematic_viscosity
        f = friction_factor(Re, relative_roughness)
        
        # From Darcy-Weisbach: V = sqrt(2 × g × D × h_f / (f × L))
        V_new = math.sqrt(2 * GRAVITY * diameter * head_loss / (f * length))
        
        if abs(V_new - V) / V < tol:
            return V_new
        
        V = V_new
    
    return V


def flow_rate_for_head_loss(
    head_loss: float,
    length: float,
    diameter: float,
    relative_roughness: float,
    fluid: Fluid
) -> float:
    """
    Calculate flow rate that produces a given head loss.
    
    Args:
        head_loss: Target head loss in m
        length: Pipe length in m
        diameter: Pipe diameter in m
        relative_roughness: ε/D ratio
        fluid: Fluid object
    
    Returns:
        Volumetric flow rate in m³/s
    """
    V = velocity_for_head_loss(
        head_loss, length, diameter, relative_roughness, fluid
    )
    area = PI * diameter**2 / 4
    return V * area


def select_standard_pipe_size(
    required_diameter: float,
    standard_sizes: Optional[list] = None
) -> float:
    """
    Select the next larger standard pipe size.
    
    Args:
        required_diameter: Minimum required diameter in m
        standard_sizes: List of standard sizes in m (default: DN series)
    
    Returns:
        Selected standard diameter in m
    """
    if standard_sizes is None:
        # DN series in meters
        standard_sizes = [
            0.015, 0.020, 0.025, 0.032, 0.040, 0.050, 0.065,
            0.080, 0.100, 0.125, 0.150, 0.200, 0.250, 0.300,
            0.350, 0.400, 0.450, 0.500, 0.600, 0.700, 0.800,
            0.900, 1.000, 1.200, 1.400, 1.600, 1.800, 2.000
        ]
    
    for size in sorted(standard_sizes):
        if size >= required_diameter:
            return size
    
    raise ValueError(
        f"Required diameter {required_diameter*1000:.0f}mm exceeds "
        f"maximum standard size {max(standard_sizes)*1000:.0f}mm"
    )
