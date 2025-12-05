"""Fluid properties module for managing fluid characteristics."""

from dataclasses import dataclass
from typing import Optional
import math

from .constants import (
    WATER_DENSITY_20C,
    WATER_VISCOSITY_20C,
    AIR_DENSITY_20C,
    AIR_VISCOSITY_20C,
)


@dataclass
class Fluid:
    """
    Represents a fluid with its physical properties.
    
    Attributes:
        density: Fluid density in kg/m³
        dynamic_viscosity: Dynamic viscosity in Pa·s (kg/(m·s))
        temperature: Temperature in °C (optional, for reference)
        name: Fluid name (optional)
    
    Example:
        >>> water = Fluid(density=998.2, dynamic_viscosity=0.001002)
        >>> water.kinematic_viscosity
        1.004e-06
    """
    
    density: float
    dynamic_viscosity: float
    temperature: Optional[float] = None
    name: Optional[str] = None
    
    def __post_init__(self):
        """Validate fluid properties."""
        if self.density <= 0:
            raise ValueError("Density must be positive")
        if self.dynamic_viscosity <= 0:
            raise ValueError("Dynamic viscosity must be positive")
    
    @property
    def kinematic_viscosity(self) -> float:
        """
        Calculate kinematic viscosity (ν = μ/ρ).
        
        Returns:
            Kinematic viscosity in m²/s
        """
        return self.dynamic_viscosity / self.density
    
    @property
    def mu(self) -> float:
        """Alias for dynamic_viscosity (μ)."""
        return self.dynamic_viscosity
    
    @property
    def nu(self) -> float:
        """Alias for kinematic_viscosity (ν)."""
        return self.kinematic_viscosity
    
    @property
    def rho(self) -> float:
        """Alias for density (ρ)."""
        return self.density
    
    @classmethod
    def water(cls, temperature: float = 20.0) -> "Fluid":
        """
        Create a water fluid at the specified temperature.
        
        Uses empirical correlations for temperature-dependent properties.
        Valid range: 0°C to 100°C
        
        Args:
            temperature: Water temperature in °C (default: 20)
        
        Returns:
            Fluid object representing water at given temperature
        
        Example:
            >>> water = Fluid.water(temperature=25)
            >>> print(f"Density: {water.density:.1f} kg/m³")
        """
        if temperature < 0 or temperature > 100:
            raise ValueError("Temperature must be between 0 and 100 °C")
        
        # Density correlation (kg/m³)
        # Maximum density at ~4°C, decreasing above and below
        T = temperature
        density = (
            999.83952 
            + 16.945176 * T 
            - 7.9870401e-3 * T**2 
            - 46.170461e-6 * T**3 
            + 105.56302e-9 * T**4 
            - 280.54253e-12 * T**5
        ) / (1 + 16.897850e-3 * T)
        
        # Dynamic viscosity correlation (Pa·s)
        # Vogel equation approximation
        viscosity = 0.001792 / (1 + 0.03368 * T + 0.00022 * T**2)
        
        return cls(
            density=density,
            dynamic_viscosity=viscosity,
            temperature=temperature,
            name="water"
        )
    
    @classmethod
    def air(cls, temperature: float = 20.0, pressure: float = 101325.0) -> "Fluid":
        """
        Create an air fluid at the specified temperature and pressure.
        
        Uses ideal gas law for density and Sutherland's formula for viscosity.
        
        Args:
            temperature: Air temperature in °C (default: 20)
            pressure: Absolute pressure in Pa (default: 101325 = 1 atm)
        
        Returns:
            Fluid object representing air at given conditions
        
        Example:
            >>> air = Fluid.air(temperature=25, pressure=101325)
        """
        T_kelvin = temperature + 273.15
        
        # Density from ideal gas law: ρ = P / (R * T)
        # R for air = 287.058 J/(kg·K)
        R_air = 287.058
        density = pressure / (R_air * T_kelvin)
        
        # Sutherland's formula for viscosity
        # μ = μ₀ * (T/T₀)^1.5 * (T₀ + S) / (T + S)
        T0 = 291.15  # Reference temperature (K)
        mu0 = 1.827e-5  # Reference viscosity (Pa·s)
        S = 120.0  # Sutherland constant for air (K)
        viscosity = mu0 * (T_kelvin / T0)**1.5 * (T0 + S) / (T_kelvin + S)
        
        return cls(
            density=density,
            dynamic_viscosity=viscosity,
            temperature=temperature,
            name="air"
        )
    
    @classmethod
    def custom(
        cls,
        density: float,
        dynamic_viscosity: float,
        temperature: Optional[float] = None,
        name: Optional[str] = None
    ) -> "Fluid":
        """
        Create a custom fluid with specified properties.
        
        Args:
            density: Fluid density in kg/m³
            dynamic_viscosity: Dynamic viscosity in Pa·s
            temperature: Temperature in °C (optional)
            name: Fluid name (optional)
        
        Returns:
            Fluid object with specified properties
        """
        return cls(
            density=density,
            dynamic_viscosity=dynamic_viscosity,
            temperature=temperature,
            name=name
        )
    
    def __repr__(self) -> str:
        parts = [f"Fluid({self.name or 'custom'}"]
        if self.temperature is not None:
            parts.append(f"T={self.temperature}°C")
        parts.append(f"ρ={self.density:.2f} kg/m³")
        parts.append(f"μ={self.dynamic_viscosity:.2e} Pa·s")
        return ", ".join(parts) + ")"


# Pre-defined common fluids
WATER_20C = Fluid.water(20)
AIR_20C = Fluid.air(20)


# Additional fluid definitions
def glycerin(temperature: float = 20.0) -> Fluid:
    """Create glycerin fluid at specified temperature."""
    # Approximate values - glycerin is highly temperature dependent
    if temperature < 15:
        viscosity = 2.33
    elif temperature < 25:
        viscosity = 1.49
    elif temperature < 35:
        viscosity = 0.95
    else:
        viscosity = 0.63
    
    return Fluid(
        density=1261,
        dynamic_viscosity=viscosity,
        temperature=temperature,
        name="glycerin"
    )


def motor_oil(grade: str = "SAE30", temperature: float = 40.0) -> Fluid:
    """
    Create motor oil fluid.
    
    Args:
        grade: Oil grade (SAE10, SAE20, SAE30, SAE40)
        temperature: Temperature in °C
    """
    # Approximate kinematic viscosity at 40°C (m²/s)
    viscosities = {
        "SAE10": 0.000032,
        "SAE20": 0.000054,
        "SAE30": 0.000100,
        "SAE40": 0.000140,
    }
    
    if grade not in viscosities:
        raise ValueError(f"Unknown oil grade: {grade}. Use SAE10, SAE20, SAE30, or SAE40")
    
    density = 870  # Approximate oil density kg/m³
    nu = viscosities[grade]
    mu = nu * density
    
    return Fluid(
        density=density,
        dynamic_viscosity=mu,
        temperature=temperature,
        name=f"motor_oil_{grade}"
    )
