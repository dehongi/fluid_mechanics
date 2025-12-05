"""Unit tests for head loss calculations."""

import pytest
import math
from fluids_lib.headloss import (
    darcy_weisbach,
    darcy_weisbach_from_flow_rate,
    hazen_williams,
    minor_loss,
    total_minor_loss,
    pressure_drop,
    head_from_pressure,
    sudden_expansion_K,
    sudden_contraction_K,
    get_fitting_K,
    calculate_fittings_loss,
)
from fluids_lib.constants import GRAVITY


class TestDarcyWeisbach:
    """Tests for Darcy-Weisbach equation."""
    
    def test_darcy_weisbach_basic(self):
        """Test basic Darcy-Weisbach calculation."""
        # Known example: f=0.02, L=100m, D=0.1m, V=2m/s
        h = darcy_weisbach(
            friction_factor=0.02,
            length=100,
            diameter=0.1,
            velocity=2.0
        )
        
        # h = 0.02 * (100/0.1) * (4/(2*9.81)) = 4.08 m
        expected = 0.02 * (100 / 0.1) * (2.0**2 / (2 * GRAVITY))
        assert h == pytest.approx(expected, rel=1e-6)
    
    def test_darcy_weisbach_zero_length(self):
        """Test with zero length gives zero head loss."""
        h = darcy_weisbach(0.02, 0, 0.1, 2.0)
        assert h == 0.0
    
    def test_darcy_weisbach_from_flow_rate(self):
        """Test Darcy-Weisbach using flow rate."""
        # Same parameters converted
        D = 0.1
        V = 2.0
        Q = V * math.pi * D**2 / 4  # Flow rate
        
        h1 = darcy_weisbach(0.02, 100, D, V)
        h2 = darcy_weisbach_from_flow_rate(0.02, 100, D, Q)
        
        assert h1 == pytest.approx(h2, rel=1e-6)


class TestHazenWilliams:
    """Tests for Hazen-Williams equation."""
    
    def test_hazen_williams_basic(self):
        """Test basic Hazen-Williams calculation."""
        h = hazen_williams(
            flow_rate=0.1,
            diameter=0.2,
            length=1000,
            C=130
        )
        
        # Should give reasonable head loss (larger range for this head loss)
        assert h > 0
    
    def test_hazen_williams_c_comparison(self):
        """Test that higher C gives lower head loss."""
        h_old = hazen_williams(0.1, 0.2, 1000, C=100)  # Old pipe
        h_new = hazen_williams(0.1, 0.2, 1000, C=150)  # New pipe
        
        assert h_new < h_old
    
    def test_hazen_williams_invalid_c(self):
        """Test invalid C value."""
        with pytest.raises(ValueError, match="positive"):
            hazen_williams(0.1, 0.2, 1000, C=-100)


class TestMinorLoss:
    """Tests for minor loss calculations."""
    
    def test_minor_loss_elbow(self):
        """Test minor loss for 90° elbow."""
        K = 0.9  # 90° elbow
        V = 2.0
        
        h = minor_loss(K, V)
        
        # h = K * V²/(2g)
        expected = K * V**2 / (2 * GRAVITY)
        assert h == pytest.approx(expected, rel=1e-6)
    
    def test_minor_loss_exit(self):
        """Test exit loss."""
        K = 1.0  # Exit
        V = 3.0
        
        h = minor_loss(K, V)
        expected = V**2 / (2 * GRAVITY)  # K=1
        assert h == pytest.approx(expected, rel=1e-6)
    
    def test_total_minor_loss(self):
        """Test sum of multiple minor losses."""
        K_values = [0.9, 0.4, 0.2, 1.0]  # Multiple fittings
        V = 2.0
        
        h = total_minor_loss(K_values, V)
        
        expected = sum(K_values) * V**2 / (2 * GRAVITY)
        assert h == pytest.approx(expected, rel=1e-6)


class TestPressureConversion:
    """Tests for pressure/head conversions."""
    
    def test_pressure_drop(self):
        """Test head to pressure conversion."""
        h = 10  # meters
        rho = 1000  # kg/m³
        
        dp = pressure_drop(h, rho)
        
        # ΔP = ρgh
        expected = rho * GRAVITY * h
        assert dp == pytest.approx(expected, rel=1e-6)
    
    def test_head_from_pressure(self):
        """Test pressure to head conversion."""
        dp = 98100  # Pa (approx 10m water)
        rho = 1000
        
        h = head_from_pressure(dp, rho)
        
        expected = dp / (rho * GRAVITY)
        assert h == pytest.approx(expected, rel=1e-6)
    
    def test_round_trip_conversion(self):
        """Test that conversions are inverse."""
        h_original = 15.0
        rho = 1000
        
        dp = pressure_drop(h_original, rho)
        h_recovered = head_from_pressure(dp, rho)
        
        assert h_recovered == pytest.approx(h_original, rel=1e-6)


class TestExpansionContraction:
    """Tests for sudden expansion and contraction K-factors."""
    
    def test_sudden_expansion(self):
        """Test sudden expansion K-factor."""
        K = sudden_expansion_K(0.1, 0.2)
        
        # K = (1 - (D1/D2)²)²
        area_ratio = (0.1 / 0.2) ** 2
        expected = (1 - area_ratio) ** 2
        assert K == pytest.approx(expected, rel=1e-6)
    
    def test_sudden_expansion_invalid(self):
        """Test expansion with wrong diameter order."""
        with pytest.raises(ValueError, match="smaller"):
            sudden_expansion_K(0.2, 0.1)  # D1 should be smaller
    
    def test_sudden_contraction(self):
        """Test sudden contraction K-factor."""
        K = sudden_contraction_K(0.2, 0.1)
        
        # K ≈ 0.5 * (1 - (D2/D1)²)
        area_ratio = (0.1 / 0.2) ** 2
        expected = 0.5 * (1 - area_ratio)
        assert K == pytest.approx(expected, rel=1e-6)
    
    def test_sudden_contraction_invalid(self):
        """Test contraction with wrong diameter order."""
        with pytest.raises(ValueError, match="smaller"):
            sudden_contraction_K(0.1, 0.2)  # D2 should be smaller


class TestFittings:
    """Tests for fitting K-factor lookup."""
    
    def test_get_fitting_k(self):
        """Test getting K-factor for known fitting."""
        K = get_fitting_K("elbow_90")
        assert K == 0.9
    
    def test_get_fitting_k_case_insensitive(self):
        """Test case insensitivity."""
        K1 = get_fitting_K("elbow_90")
        K2 = get_fitting_K("Elbow_90")
        K3 = get_fitting_K("ELBOW_90")
        
        assert K1 == K2 == K3
    
    def test_get_fitting_k_invalid(self):
        """Test unknown fitting raises error."""
        with pytest.raises(ValueError, match="Unknown fitting"):
            get_fitting_K("unknown_fitting")
    
    def test_calculate_fittings_loss(self):
        """Test calculating total loss from fittings dict."""
        fittings = {
            "elbow_90": 2,
            "gate_valve_open": 1,
        }
        V = 2.0
        
        h = calculate_fittings_loss(fittings, V)
        
        # K_total = 2*0.9 + 1*0.2 = 2.0
        K_total = 2 * 0.9 + 1 * 0.2
        expected = K_total * V**2 / (2 * GRAVITY)
        assert h == pytest.approx(expected, rel=1e-6)
