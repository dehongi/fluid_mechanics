"""Integration tests for fluids_lib."""

import pytest
import math
from fluids_lib import (
    Fluid, Pipe, PipeFlow,
    friction_factor, darcy_weisbach, hazen_williams, minor_loss,
    required_diameter, pump_head, pump_power,
    GRAVITY,
)


class TestBasicWorkflow:
    """Test complete workflow from fluid definition to head loss."""
    
    def test_complete_pipe_flow_analysis(self):
        """Test a complete pipe flow analysis."""
        # Setup
        water = Fluid.water(temperature=20)
        pipe = Pipe(diameter=0.1, length=100, material="steel")
        flow = PipeFlow(pipe, water, flow_rate=0.01)
        
        # Verify velocity
        expected_velocity = 0.01 / (math.pi * 0.1**2 / 4)
        assert flow.velocity == pytest.approx(expected_velocity, rel=1e-6)
        
        # Verify Reynolds number
        Re = expected_velocity * 0.1 / water.kinematic_viscosity
        assert flow.reynolds_number == pytest.approx(Re, rel=1e-6)
        
        # Verify regime
        assert flow.regime == "turbulent"
        
        # Verify head loss is calculated
        h = flow.major_head_loss()
        assert h > 0
    
    def test_with_minor_losses(self):
        """Test flow analysis including minor losses."""
        water = Fluid.water(20)
        pipe = Pipe(diameter=0.15, length=200, material="pvc")
        flow = PipeFlow(pipe, water, flow_rate=0.05)
        
        # Major loss
        h_major = flow.major_head_loss()
        
        # Minor losses: 3 elbows + gate valve + entrance + exit
        K_total = 3 * 0.9 + 0.2 + 0.5 + 1.0
        h_minor = minor_loss(K_total, flow.velocity)
        
        # Total
        h_total = flow.total_head_loss(minor_K=K_total)
        
        assert h_total == pytest.approx(h_major + h_minor, rel=1e-6)


class TestPipeSizing:
    """Test pipe sizing calculations."""
    
    def test_required_diameter(self):
        """Test calculating required pipe diameter."""
        water = Fluid.water(20)
        
        D = required_diameter(
            flow_rate=0.1,
            head_loss=5,
            length=500,
            fluid=water,
            material="steel"
        )
        
        # Verify the diameter gives approximately the target head loss
        pipe = Pipe(diameter=D, length=500, material="steel")
        flow = PipeFlow(pipe, water, flow_rate=0.1)
        h = flow.major_head_loss()
        
        # Should be close to target
        assert h == pytest.approx(5, rel=0.05)  # Within 5%


class TestPumpCalculations:
    """Test pump head and power calculations."""
    
    def test_pump_head(self):
        """Test pump head calculation."""
        water = Fluid.water(20)
        pipe = Pipe(diameter=0.2, length=500, material="steel")
        
        H = pump_head(
            pipe=pipe,
            fluid=water,
            flow_rate=0.15,
            elevation_change=30,
            minor_K=5.0
        )
        
        # Should include elevation + losses
        assert H > 30  # At least elevation
    
    def test_pump_power(self):
        """Test pump power calculation."""
        P = pump_power(
            head=30,
            flow_rate=0.1,
            density=1000,
            efficiency=0.75
        )
        
        # P = ρghQ/η
        expected = 1000 * GRAVITY * 0.1 * 30 / 0.75
        assert P == pytest.approx(expected, rel=1e-6)


class TestKnownValues:
    """Test against textbook/known values."""
    
    def test_reynolds_number_calculation(self):
        """Test Reynolds number: V=2m/s, D=0.1m, ν=1e-6 → Re=200,000."""
        fluid = Fluid(
            density=1000,
            dynamic_viscosity=0.001  # ν = 1e-6 m²/s
        )
        pipe = Pipe(diameter=0.1, length=10)
        flow = PipeFlow(pipe, fluid, velocity=2.0)
        
        assert flow.reynolds_number == pytest.approx(200000, rel=1e-6)
    
    def test_darcy_weisbach_calculation(self):
        """Test Darcy-Weisbach: f=0.02, L=100m, D=0.1m, V=2m/s → h≈4.08m."""
        h = darcy_weisbach(
            friction_factor=0.02,
            length=100,
            diameter=0.1,
            velocity=2.0
        )
        
        # h = 0.02 * (100/0.1) * (4/(2*9.81)) ≈ 4.08
        assert h == pytest.approx(4.08, rel=0.01)
    
    def test_minor_loss_calculation(self):
        """Test minor loss: K=0.9, V=2m/s → h≈0.18m."""
        h = minor_loss(K=0.9, velocity=2.0)
        
        # h = 0.9 * (4/(2*9.81)) ≈ 0.183
        expected = 0.9 * (2.0**2) / (2 * GRAVITY)
        assert h == pytest.approx(expected, rel=1e-6)
        assert h == pytest.approx(0.183, rel=0.01)


class TestComparison:
    """Test Darcy-Weisbach vs Hazen-Williams comparison."""
    
    def test_dw_vs_hw_water(self):
        """Compare Darcy-Weisbach and Hazen-Williams for water."""
        water = Fluid.water(20)
        pipe = Pipe(diameter=0.2, length=1000, material="cast_iron")
        flow = PipeFlow(pipe, water, flow_rate=0.1)
        
        # Darcy-Weisbach
        h_dw = flow.major_head_loss()
        
        # Hazen-Williams (C=130 for cast iron)
        h_hw = hazen_williams(
            flow_rate=0.1,
            diameter=0.2,
            length=1000,
            C=130
        )
        
        # Should be reasonably close (within 20%)
        assert h_dw == pytest.approx(h_hw, rel=0.2)
