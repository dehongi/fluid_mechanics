"""Unit tests for fluid properties module."""

import pytest
import math
from fluids_lib.properties import Fluid, WATER_20C, AIR_20C, glycerin, motor_oil


class TestFluid:
    """Tests for Fluid class."""
    
    def test_create_fluid(self):
        """Test creating a custom fluid."""
        fluid = Fluid(density=1000, dynamic_viscosity=0.001)
        assert fluid.density == 1000
        assert fluid.dynamic_viscosity == 0.001
    
    def test_kinematic_viscosity(self):
        """Test kinematic viscosity calculation."""
        fluid = Fluid(density=1000, dynamic_viscosity=0.001)
        expected = 0.001 / 1000  # ν = μ/ρ
        assert fluid.kinematic_viscosity == expected
        assert fluid.nu == expected
    
    def test_aliases(self):
        """Test property aliases."""
        fluid = Fluid(density=1000, dynamic_viscosity=0.001)
        assert fluid.rho == fluid.density
        assert fluid.mu == fluid.dynamic_viscosity
        assert fluid.nu == fluid.kinematic_viscosity
    
    def test_invalid_density(self):
        """Test that negative density raises error."""
        with pytest.raises(ValueError, match="Density must be positive"):
            Fluid(density=-1000, dynamic_viscosity=0.001)
    
    def test_invalid_viscosity(self):
        """Test that negative viscosity raises error."""
        with pytest.raises(ValueError, match="viscosity must be positive"):
            Fluid(density=1000, dynamic_viscosity=-0.001)


class TestWater:
    """Tests for water properties."""
    
    def test_water_at_20c(self):
        """Test water properties at 20°C."""
        water = Fluid.water(temperature=20)
        
        # Known values at 20°C
        assert 995 < water.density < 1000
        assert 0.0009 < water.dynamic_viscosity < 0.0011
        assert water.temperature == 20
        assert water.name == "water"
    
    def test_water_at_0c(self):
        """Test water near freezing."""
        water = Fluid.water(temperature=0)
        
        # Density should be close to 1000 kg/m³
        assert 999 < water.density < 1001
        # Viscosity should be higher at lower temp
        assert water.dynamic_viscosity > 0.0015
    
    def test_water_at_100c(self):
        """Test water at boiling point."""
        water = Fluid.water(temperature=100)
        
        # Density should be lower
        assert 955 < water.density < 965
        # Viscosity should be lower at higher temp
        assert water.dynamic_viscosity < 0.0003
    
    def test_water_invalid_temperature(self):
        """Test that invalid temperatures raise errors."""
        with pytest.raises(ValueError):
            Fluid.water(temperature=-10)
        with pytest.raises(ValueError):
            Fluid.water(temperature=150)
    
    def test_water_20c_constant(self):
        """Test pre-defined constant."""
        assert WATER_20C.name == "water"
        assert WATER_20C.temperature == 20


class TestAir:
    """Tests for air properties."""
    
    def test_air_at_20c(self):
        """Test air properties at standard conditions."""
        air = Fluid.air(temperature=20, pressure=101325)
        
        # Density around 1.2 kg/m³
        assert 1.1 < air.density < 1.3
        # Viscosity around 1.8e-5 Pa·s
        assert 1.7e-5 < air.dynamic_viscosity < 1.9e-5
        assert air.name == "air"
    
    def test_air_density_with_pressure(self):
        """Test that air density changes with pressure."""
        air_1atm = Fluid.air(temperature=20, pressure=101325)
        air_2atm = Fluid.air(temperature=20, pressure=202650)
        
        # Density should roughly double
        assert 1.9 < air_2atm.density / air_1atm.density < 2.1
    
    def test_air_20c_constant(self):
        """Test pre-defined constant."""
        assert AIR_20C.name == "air"


class TestOtherFluids:
    """Tests for other fluid types."""
    
    def test_glycerin(self):
        """Test glycerin creation."""
        g = glycerin(temperature=20)
        assert g.density == 1261
        assert g.name == "glycerin"
    
    def test_motor_oil(self):
        """Test motor oil creation."""
        oil = motor_oil(grade="SAE30", temperature=40)
        assert oil.density == 870
        assert "SAE30" in oil.name
    
    def test_motor_oil_invalid_grade(self):
        """Test invalid oil grade."""
        with pytest.raises(ValueError, match="Unknown oil grade"):
            motor_oil(grade="SAE50")


class TestFluidRepr:
    """Tests for string representation."""
    
    def test_repr_with_name(self):
        """Test repr with named fluid."""
        water = Fluid.water(20)
        repr_str = repr(water)
        assert "water" in repr_str
        assert "20°C" in repr_str
    
    def test_repr_custom(self):
        """Test repr with custom fluid."""
        fluid = Fluid(density=1000, dynamic_viscosity=0.001)
        repr_str = repr(fluid)
        assert "custom" in repr_str
