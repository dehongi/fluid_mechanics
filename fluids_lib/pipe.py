"""Pipe geometry and material properties module."""

from dataclasses import dataclass
from typing import Optional
import math

from .constants import PI, ROUGHNESS


@dataclass
class Pipe:
    """
    Represents a pipe with geometry and material properties.
    
    Attributes:
        diameter: Inner diameter in meters
        length: Pipe length in meters
        roughness: Absolute roughness in meters (default: 0 for smooth pipe)
        material: Material name (optional, used to lookup roughness)
    
    Example:
        >>> pipe = Pipe(diameter=0.1, length=50, material="steel")
        >>> print(f"Area: {pipe.area:.4f} m²")
        >>> print(f"Relative roughness: {pipe.relative_roughness:.6f}")
    """
    
    diameter: float
    length: float
    roughness: float = 0.0
    material: Optional[str] = None
    
    def __post_init__(self):
        """Initialize and validate pipe properties."""
        if self.diameter <= 0:
            raise ValueError("Diameter must be positive")
        if self.length <= 0:
            raise ValueError("Length must be positive")
        if self.roughness < 0:
            raise ValueError("Roughness cannot be negative")
        
        # If material is specified, look up roughness from database
        if self.material and self.roughness == 0:
            material_key = self.material.lower().replace(" ", "_").replace("-", "_")
            if material_key in ROUGHNESS:
                object.__setattr__(self, 'roughness', ROUGHNESS[material_key])
            else:
                available = ", ".join(ROUGHNESS.keys())
                raise ValueError(
                    f"Unknown material '{self.material}'. "
                    f"Available materials: {available}"
                )
    
    @property
    def radius(self) -> float:
        """Inner radius in meters."""
        return self.diameter / 2
    
    @property
    def area(self) -> float:
        """Cross-sectional area in m²."""
        return PI * (self.diameter ** 2) / 4
    
    @property
    def perimeter(self) -> float:
        """Wetted perimeter in meters (equals circumference for full pipe)."""
        return PI * self.diameter
    
    @property
    def hydraulic_diameter(self) -> float:
        """
        Hydraulic diameter in meters.
        
        For a full circular pipe, Dh = D (inner diameter).
        """
        return self.diameter
    
    @property
    def relative_roughness(self) -> float:
        """
        Relative roughness (ε/D).
        
        Dimensionless ratio of absolute roughness to diameter.
        """
        return self.roughness / self.diameter
    
    @property
    def D(self) -> float:
        """Alias for diameter."""
        return self.diameter
    
    @property
    def L(self) -> float:
        """Alias for length."""
        return self.length
    
    @property
    def epsilon(self) -> float:
        """Alias for roughness (ε)."""
        return self.roughness
    
    def velocity_from_flow_rate(self, flow_rate: float) -> float:
        """
        Calculate velocity from volumetric flow rate.
        
        Args:
            flow_rate: Volumetric flow rate in m³/s
        
        Returns:
            Mean velocity in m/s
        """
        return flow_rate / self.area
    
    def flow_rate_from_velocity(self, velocity: float) -> float:
        """
        Calculate flow rate from velocity.
        
        Args:
            velocity: Mean velocity in m/s
        
        Returns:
            Volumetric flow rate in m³/s
        """
        return velocity * self.area
    
    def __repr__(self) -> str:
        material_str = f", {self.material}" if self.material else ""
        return (
            f"Pipe(D={self.diameter*1000:.1f}mm, "
            f"L={self.length:.1f}m, "
            f"ε={self.roughness*1000:.4f}mm{material_str})"
        )
    
    @classmethod
    def from_mm(
        cls,
        diameter_mm: float,
        length_m: float,
        roughness_mm: float = 0.0,
        material: Optional[str] = None
    ) -> "Pipe":
        """
        Create pipe with diameter and roughness in millimeters.
        
        Args:
            diameter_mm: Inner diameter in mm
            length_m: Pipe length in m
            roughness_mm: Absolute roughness in mm
            material: Material name (optional)
        
        Returns:
            Pipe object
        """
        return cls(
            diameter=diameter_mm / 1000,
            length=length_m,
            roughness=roughness_mm / 1000,
            material=material
        )
    
    @classmethod
    def from_inches(
        cls,
        diameter_inches: float,
        length_ft: float,
        roughness_inches: float = 0.0,
        material: Optional[str] = None
    ) -> "Pipe":
        """
        Create pipe with dimensions in US customary units.
        
        Args:
            diameter_inches: Inner diameter in inches
            length_ft: Pipe length in feet
            roughness_inches: Absolute roughness in inches
            material: Material name (optional)
        
        Returns:
            Pipe object (internally stores SI units)
        """
        return cls(
            diameter=diameter_inches * 0.0254,
            length=length_ft * 0.3048,
            roughness=roughness_inches * 0.0254,
            material=material
        )


# Common nominal pipe sizes (inner diameters in meters)
NOMINAL_PIPE_SIZES = {
    "1/2 inch": 0.0127,
    "3/4 inch": 0.01905,
    "1 inch": 0.0254,
    "1.5 inch": 0.0381,
    "2 inch": 0.0508,
    "3 inch": 0.0762,
    "4 inch": 0.1016,
    "6 inch": 0.1524,
    "8 inch": 0.2032,
    "10 inch": 0.254,
    "12 inch": 0.3048,
    "DN15": 0.015,
    "DN20": 0.020,
    "DN25": 0.025,
    "DN32": 0.032,
    "DN40": 0.040,
    "DN50": 0.050,
    "DN65": 0.065,
    "DN80": 0.080,
    "DN100": 0.100,
    "DN125": 0.125,
    "DN150": 0.150,
    "DN200": 0.200,
    "DN250": 0.250,
    "DN300": 0.300,
}
