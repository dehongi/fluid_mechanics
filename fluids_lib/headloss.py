"""Head loss calculations for pipe flow."""

import math
from typing import Optional, List, Dict

from .constants import GRAVITY, FITTINGS, HAZEN_WILLIAMS_C


def darcy_weisbach(
    friction_factor: float,
    length: float,
    diameter: float,
    velocity: float
) -> float:
    """
    Calculate major head loss using Darcy-Weisbach equation.
    
    Formula: h_f = f × (L/D) × (V²/2g)
    
    Args:
        friction_factor: Darcy friction factor (dimensionless)
        length: Pipe length in m
        diameter: Pipe diameter in m
        velocity: Mean velocity in m/s
    
    Returns:
        Head loss in meters
    
    Example:
        >>> h = darcy_weisbach(f=0.02, length=100, diameter=0.1, velocity=2.0)
        >>> print(f"{h:.2f} m")
        4.08 m
    """
    return friction_factor * (length / diameter) * (velocity**2 / (2 * GRAVITY))


def darcy_weisbach_from_flow_rate(
    friction_factor: float,
    length: float,
    diameter: float,
    flow_rate: float
) -> float:
    """
    Calculate head loss using Darcy-Weisbach with flow rate.
    
    Formula: h_f = f × (8 × L × Q²) / (π² × g × D⁵)
    
    Args:
        friction_factor: Darcy friction factor
        length: Pipe length in m
        diameter: Pipe diameter in m
        flow_rate: Volumetric flow rate in m³/s
    
    Returns:
        Head loss in meters
    """
    return (
        friction_factor * 8 * length * flow_rate**2 /
        (math.pi**2 * GRAVITY * diameter**5)
    )


def hazen_williams(
    flow_rate: float,
    diameter: float,
    length: float,
    C: float
) -> float:
    """
    Calculate head loss using Hazen-Williams equation.
    
    Empirical equation for water flow. Valid for water at normal
    temperatures (40-75°F / 4-25°C).
    
    Formula (SI): h_f = 10.67 × L × Q^1.852 / (C^1.852 × D^4.87)
    
    Args:
        flow_rate: Volumetric flow rate in m³/s
        diameter: Pipe diameter in m
        length: Pipe length in m
        C: Hazen-Williams coefficient (typically 100-150)
    
    Returns:
        Head loss in meters
    
    Example:
        >>> h = hazen_williams(flow_rate=0.1, diameter=0.2, length=1000, C=130)
        >>> print(f"{h:.2f} m")
    """
    if C <= 0:
        raise ValueError("Hazen-Williams coefficient C must be positive")
    
    return (
        10.67 * length * (flow_rate ** 1.852) /
        ((C ** 1.852) * (diameter ** 4.87))
    )


def hazen_williams_velocity(
    velocity: float,
    diameter: float,
    length: float,
    C: float
) -> float:
    """
    Calculate head loss using Hazen-Williams with velocity.
    
    Formula: h_f = 6.79 × L × (V/C)^1.852 / D^1.167
    
    Args:
        velocity: Mean velocity in m/s
        diameter: Pipe diameter in m
        length: Pipe length in m
        C: Hazen-Williams coefficient
    
    Returns:
        Head loss in meters
    """
    return (
        6.79 * length * ((velocity / C) ** 1.852) /
        (diameter ** 1.167)
    )


def minor_loss(K: float, velocity: float) -> float:
    """
    Calculate minor head loss from pipe fittings.
    
    Formula: h_minor = K × (V²/2g)
    
    Args:
        K: Loss coefficient (dimensionless)
        velocity: Mean velocity in m/s
    
    Returns:
        Head loss in meters
    
    Example:
        >>> h = minor_loss(K=0.9, velocity=2.0)  # 90° elbow
        >>> print(f"{h:.3f} m")
        0.184 m
    """
    return K * (velocity**2 / (2 * GRAVITY))


def total_minor_loss(K_values: List[float], velocity: float) -> float:
    """
    Calculate total minor losses from multiple fittings.
    
    Args:
        K_values: List of K-factors for each fitting
        velocity: Mean velocity in m/s
    
    Returns:
        Total minor head loss in meters
    """
    K_total = sum(K_values)
    return minor_loss(K_total, velocity)


def total_head_loss(
    major_loss: float,
    minor_loss: float = 0.0
) -> float:
    """
    Calculate total head loss.
    
    Args:
        major_loss: Head loss from pipe friction in m
        minor_loss: Head loss from fittings in m
    
    Returns:
        Total head loss in meters
    """
    return major_loss + minor_loss


def equivalent_length(K: float, diameter: float, friction_factor: float) -> float:
    """
    Convert minor loss K-factor to equivalent pipe length.
    
    Formula: L_eq = K × D / f
    
    Args:
        K: Loss coefficient
        diameter: Pipe diameter in m
        friction_factor: Darcy friction factor
    
    Returns:
        Equivalent length in meters
    """
    return K * diameter / friction_factor


def pressure_drop(
    head_loss: float,
    density: float
) -> float:
    """
    Convert head loss to pressure drop.
    
    Formula: ΔP = ρ × g × h
    
    Args:
        head_loss: Head loss in m
        density: Fluid density in kg/m³
    
    Returns:
        Pressure drop in Pa
    """
    return density * GRAVITY * head_loss


def head_from_pressure(
    pressure_drop: float,
    density: float
) -> float:
    """
    Convert pressure drop to head loss.
    
    Formula: h = ΔP / (ρ × g)
    
    Args:
        pressure_drop: Pressure drop in Pa
        density: Fluid density in kg/m³
    
    Returns:
        Head loss in meters
    """
    return pressure_drop / (density * GRAVITY)


# Expansion and contraction losses

def sudden_expansion_K(diameter_1: float, diameter_2: float) -> float:
    """
    Calculate K-factor for sudden expansion.
    
    Formula: K = (1 - A₁/A₂)² = (1 - (D₁/D₂)²)²
    
    Args:
        diameter_1: Upstream (smaller) diameter in m
        diameter_2: Downstream (larger) diameter in m
    
    Returns:
        K-factor (dimensionless)
    """
    if diameter_1 >= diameter_2:
        raise ValueError("diameter_1 must be smaller than diameter_2 for expansion")
    
    area_ratio = (diameter_1 / diameter_2) ** 2
    return (1 - area_ratio) ** 2


def sudden_contraction_K(diameter_1: float, diameter_2: float) -> float:
    """
    Calculate K-factor for sudden contraction.
    
    Approximate formula: K ≈ 0.5 × (1 - A₂/A₁) = 0.5 × (1 - (D₂/D₁)²)
    
    Args:
        diameter_1: Upstream (larger) diameter in m
        diameter_2: Downstream (smaller) diameter in m
    
    Returns:
        K-factor (dimensionless)
    """
    if diameter_2 >= diameter_1:
        raise ValueError("diameter_2 must be smaller than diameter_1 for contraction")
    
    area_ratio = (diameter_2 / diameter_1) ** 2
    return 0.5 * (1 - area_ratio)


def gradual_expansion_K(
    diameter_1: float,
    diameter_2: float,
    angle_degrees: float
) -> float:
    """
    Calculate K-factor for gradual (conical) expansion.
    
    Args:
        diameter_1: Upstream (smaller) diameter in m
        diameter_2: Downstream (larger) diameter in m
        angle_degrees: Cone half-angle in degrees
    
    Returns:
        K-factor (dimensionless)
    """
    K_sudden = sudden_expansion_K(diameter_1, diameter_2)
    
    # Reduction factor based on angle
    if angle_degrees <= 7:
        factor = 0.1
    elif angle_degrees <= 15:
        factor = 0.3
    elif angle_degrees <= 30:
        factor = 0.6
    else:
        factor = 1.0
    
    return K_sudden * factor


def get_fitting_K(fitting_name: str) -> float:
    """
    Get K-factor for a named fitting.
    
    Args:
        fitting_name: Name of fitting (see constants.FITTINGS)
    
    Returns:
        K-factor
    
    Example:
        >>> K = get_fitting_K("elbow_90")
        >>> print(f"K = {K}")
        K = 0.9
    """
    name_lower = fitting_name.lower().replace(" ", "_").replace("-", "_")
    if name_lower not in FITTINGS:
        available = ", ".join(FITTINGS.keys())
        raise ValueError(
            f"Unknown fitting '{fitting_name}'. Available: {available}"
        )
    return FITTINGS[name_lower]


def calculate_fittings_loss(
    fittings: Dict[str, int],
    velocity: float
) -> float:
    """
    Calculate total minor loss from a dictionary of fittings.
    
    Args:
        fittings: Dictionary of {fitting_name: quantity}
        velocity: Mean velocity in m/s
    
    Returns:
        Total minor head loss in meters
    
    Example:
        >>> h = calculate_fittings_loss(
        ...     {"elbow_90": 3, "gate_valve_open": 1, "exit": 1},
        ...     velocity=2.0
        ... )
    """
    K_total = sum(
        get_fitting_K(name) * quantity
        for name, quantity in fittings.items()
    )
    return minor_loss(K_total, velocity)
