"""Friction factor calculations for pipe flow."""

import math
from typing import Literal, Optional

from .constants import REYNOLDS_LAMINAR_MAX, REYNOLDS_TURBULENT_MIN


class ConvergenceError(Exception):
    """Raised when iterative solution does not converge."""
    pass


def laminar_friction(reynolds: float) -> float:
    """
    Calculate friction factor for laminar flow.
    
    Valid for Re < 2300 (laminar regime).
    
    Formula: f = 64 / Re
    
    Args:
        reynolds: Reynolds number
    
    Returns:
        Darcy friction factor
    
    Example:
        >>> f = laminar_friction(1000)
        >>> print(f"{f:.4f}")
        0.0640
    """
    if reynolds <= 0:
        raise ValueError("Reynolds number must be positive")
    return 64.0 / reynolds


def colebrook_white(
    reynolds: float,
    relative_roughness: float,
    tol: float = 1e-8,
    max_iter: int = 100
) -> float:
    """
    Calculate friction factor using Colebrook-White equation (iterative).
    
    This is the most accurate method for turbulent flow.
    
    Implicit equation:
        1/√f = -2 × log₁₀(ε/(3.7×D) + 2.51/(Re×√f))
    
    Args:
        reynolds: Reynolds number
        relative_roughness: Relative roughness (ε/D)
        tol: Convergence tolerance
        max_iter: Maximum iterations
    
    Returns:
        Darcy friction factor
    
    Raises:
        ConvergenceError: If solution doesn't converge
    
    Example:
        >>> f = colebrook_white(100000, 0.0002)
        >>> print(f"{f:.5f}")
    """
    if reynolds <= 0:
        raise ValueError("Reynolds number must be positive")
    if relative_roughness < 0:
        raise ValueError("Relative roughness cannot be negative")
    
    # Use Haaland as initial guess
    f = haaland(reynolds, relative_roughness)
    
    for i in range(max_iter):
        sqrt_f = math.sqrt(f)
        
        # Colebrook-White equation rearranged
        rhs = -2.0 * math.log10(
            relative_roughness / 3.7 + 2.51 / (reynolds * sqrt_f)
        )
        
        f_new = 1.0 / (rhs ** 2)
        
        if abs(f_new - f) < tol:
            return f_new
        
        f = f_new
    
    raise ConvergenceError(
        f"Colebrook-White did not converge after {max_iter} iterations"
    )


def haaland(reynolds: float, relative_roughness: float) -> float:
    """
    Calculate friction factor using Haaland equation (explicit).
    
    Good approximation of Colebrook-White (within ±1.5%).
    
    Formula:
        1/√f = -1.8 × log₁₀[(ε/3.7D)^1.11 + 6.9/Re]
    
    Args:
        reynolds: Reynolds number
        relative_roughness: Relative roughness (ε/D)
    
    Returns:
        Darcy friction factor
    
    Example:
        >>> f = haaland(100000, 0.0002)
        >>> print(f"{f:.5f}")
    """
    if reynolds <= 0:
        raise ValueError("Reynolds number must be positive")
    if relative_roughness < 0:
        raise ValueError("Relative roughness cannot be negative")
    
    term1 = (relative_roughness / 3.7) ** 1.11
    term2 = 6.9 / reynolds
    
    rhs = -1.8 * math.log10(term1 + term2)
    
    return 1.0 / (rhs ** 2)


def swamee_jain(reynolds: float, relative_roughness: float) -> float:
    """
    Calculate friction factor using Swamee-Jain equation (explicit).
    
    Valid for: 10^-6 < ε/D < 10^-2 and 5000 < Re < 10^8
    
    Formula:
        f = 0.25 / [log₁₀(ε/(3.7D) + 5.74/Re^0.9)]²
    
    Args:
        reynolds: Reynolds number (recommended: 5000-10^8)
        relative_roughness: Relative roughness (ε/D)
    
    Returns:
        Darcy friction factor
    
    Example:
        >>> f = swamee_jain(100000, 0.0002)
        >>> print(f"{f:.5f}")
    """
    if reynolds <= 0:
        raise ValueError("Reynolds number must be positive")
    if relative_roughness < 0:
        raise ValueError("Relative roughness cannot be negative")
    
    log_term = math.log10(
        relative_roughness / 3.7 + 5.74 / (reynolds ** 0.9)
    )
    
    return 0.25 / (log_term ** 2)


def chen(reynolds: float, relative_roughness: float) -> float:
    """
    Calculate friction factor using Chen equation (explicit).
    
    More accurate than Swamee-Jain for rough pipes.
    
    Args:
        reynolds: Reynolds number
        relative_roughness: Relative roughness (ε/D)
    
    Returns:
        Darcy friction factor
    """
    if reynolds <= 0:
        raise ValueError("Reynolds number must be positive")
    if relative_roughness < 0:
        raise ValueError("Relative roughness cannot be negative")
    
    eps = relative_roughness
    A = eps / 3.7065 - 5.0452 / reynolds * math.log10(
        eps**1.1098 / 2.8257 + 5.8506 / (reynolds ** 0.8981)
    )
    
    return 1.0 / (-2.0 * math.log10(A)) ** 2


def friction_factor(
    reynolds: float,
    relative_roughness: float = 0.0,
    method: Literal["auto", "colebrook", "haaland", "swamee_jain"] = "auto"
) -> float:
    """
    Calculate friction factor for any flow regime.
    
    Automatically selects appropriate equation based on Reynolds number.
    
    Args:
        reynolds: Reynolds number
        relative_roughness: Relative roughness (ε/D), default 0 for smooth pipe
        method: Calculation method for turbulent flow
            - "auto": Use Colebrook-White (most accurate)
            - "colebrook": Colebrook-White (iterative)
            - "haaland": Haaland (explicit, fast)
            - "swamee_jain": Swamee-Jain (explicit)
    
    Returns:
        Darcy friction factor
    
    Example:
        >>> # Laminar flow
        >>> f = friction_factor(1000, 0)
        >>> print(f"{f:.4f}")
        0.0640
        
        >>> # Turbulent flow
        >>> f = friction_factor(100000, 0.0002)
        >>> print(f"{f:.5f}")
    """
    if reynolds < REYNOLDS_LAMINAR_MAX:
        # Laminar flow
        return laminar_friction(reynolds)
    
    elif reynolds <= REYNOLDS_TURBULENT_MIN:
        # Transitional flow - interpolate between laminar and turbulent
        f_laminar = laminar_friction(REYNOLDS_LAMINAR_MAX)
        
        if method == "auto" or method == "colebrook":
            f_turbulent = colebrook_white(REYNOLDS_TURBULENT_MIN, relative_roughness)
        elif method == "haaland":
            f_turbulent = haaland(REYNOLDS_TURBULENT_MIN, relative_roughness)
        elif method == "swamee_jain":
            f_turbulent = swamee_jain(REYNOLDS_TURBULENT_MIN, relative_roughness)
        else:
            raise ValueError(f"Unknown method: {method}")
        
        # Linear interpolation
        ratio = (reynolds - REYNOLDS_LAMINAR_MAX) / (REYNOLDS_TURBULENT_MIN - REYNOLDS_LAMINAR_MAX)
        return f_laminar + ratio * (f_turbulent - f_laminar)
    
    else:
        # Turbulent flow
        if method == "auto" or method == "colebrook":
            return colebrook_white(reynolds, relative_roughness)
        elif method == "haaland":
            return haaland(reynolds, relative_roughness)
        elif method == "swamee_jain":
            return swamee_jain(reynolds, relative_roughness)
        else:
            raise ValueError(f"Unknown method: {method}")


def smooth_pipe_friction(reynolds: float) -> float:
    """
    Calculate friction factor for hydraulically smooth pipes.
    
    Uses Blasius equation for turbulent flow in smooth pipes.
    Valid for: 4000 < Re < 10^5
    
    Formula: f = 0.316 / Re^0.25
    
    Args:
        reynolds: Reynolds number
    
    Returns:
        Darcy friction factor
    """
    if reynolds < REYNOLDS_LAMINAR_MAX:
        return laminar_friction(reynolds)
    
    # Blasius equation for smooth pipes
    return 0.316 / (reynolds ** 0.25)
