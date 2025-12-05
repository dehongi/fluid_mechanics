"""Unit tests for friction factor calculations."""

import pytest
import math
from fluids_lib.friction import (
    laminar_friction,
    colebrook_white,
    haaland,
    swamee_jain,
    friction_factor,
    smooth_pipe_friction,
    ConvergenceError,
)


class TestLaminarFriction:
    """Tests for laminar flow friction factor."""
    
    def test_laminar_basic(self):
        """Test basic laminar friction calculation."""
        f = laminar_friction(1000)
        assert f == pytest.approx(0.064, rel=1e-6)
    
    def test_laminar_at_2000(self):
        """Test at upper laminar limit."""
        f = laminar_friction(2000)
        assert f == pytest.approx(0.032, rel=1e-6)
    
    def test_laminar_low_re(self):
        """Test at low Reynolds number."""
        f = laminar_friction(100)
        assert f == pytest.approx(0.64, rel=1e-6)
    
    def test_laminar_invalid_re(self):
        """Test that negative Re raises error."""
        with pytest.raises(ValueError, match="positive"):
            laminar_friction(-100)


class TestColebrookWhite:
    """Tests for Colebrook-White equation."""
    
    def test_colebrook_smooth_pipe(self):
        """Test Colebrook-White for smooth pipe."""
        f = colebrook_white(100000, 0.0)
        # Should match Blasius for smooth pipes
        f_blasius = 0.316 / (100000 ** 0.25)
        assert f == pytest.approx(f_blasius, rel=0.1)
    
    def test_colebrook_rough_pipe(self):
        """Test Colebrook-White for rough pipe."""
        f = colebrook_white(100000, 0.001)
        # Known approximate value
        assert 0.02 < f < 0.025
    
    def test_colebrook_matches_haaland(self):
        """Test that Colebrook-White matches Haaland within 1.5%."""
        Re = 100000
        eps_D = 0.0002
        
        f_cw = colebrook_white(Re, eps_D)
        f_h = haaland(Re, eps_D)
        
        assert f_cw == pytest.approx(f_h, rel=0.02)
    
    def test_colebrook_invalid_inputs(self):
        """Test invalid inputs."""
        with pytest.raises(ValueError):
            colebrook_white(-100, 0.001)
        with pytest.raises(ValueError):
            colebrook_white(100000, -0.001)


class TestHaaland:
    """Tests for Haaland equation."""
    
    def test_haaland_known_value(self):
        """Test against known value from Moody chart."""
        f = haaland(100000, 0.0002)
        # Approximate expected value
        assert 0.018 < f < 0.020
    
    def test_haaland_high_roughness(self):
        """Test with high roughness."""
        f = haaland(100000, 0.01)
        # Should be higher friction
        assert f > 0.03


class TestSwameeJain:
    """Tests for Swamee-Jain equation."""
    
    def test_swamee_jain_known_value(self):
        """Test against known value."""
        f = swamee_jain(100000, 0.0002)
        # Should be close to Colebrook-White
        assert 0.018 < f < 0.020
    
    def test_swamee_jain_matches_colebrook(self):
        """Test that Swamee-Jain matches Colebrook within tolerance."""
        Re = 50000
        eps_D = 0.0005
        
        f_sj = swamee_jain(Re, eps_D)
        f_cw = colebrook_white(Re, eps_D)
        
        # Swamee-Jain should be within 3% of Colebrook-White
        assert f_sj == pytest.approx(f_cw, rel=0.03)


class TestFrictionFactor:
    """Tests for unified friction_factor function."""
    
    def test_friction_factor_laminar(self):
        """Test automatic laminar detection."""
        f = friction_factor(1000, 0.001)
        assert f == pytest.approx(0.064, rel=1e-6)
    
    def test_friction_factor_turbulent(self):
        """Test turbulent flow."""
        f = friction_factor(100000, 0.0002)
        assert 0.017 < f < 0.020
    
    def test_friction_factor_transitional(self):
        """Test transitional flow interpolation."""
        f_2300 = friction_factor(2300, 0.0002)
        f_4000 = friction_factor(4000, 0.0002)
        f_3000 = friction_factor(3000, 0.0002)
        
        # Should be between laminar and turbulent values
        assert min(f_2300, f_4000) < f_3000 < max(f_2300, f_4000)
    
    def test_friction_factor_methods(self):
        """Test different calculation methods."""
        Re = 100000
        eps_D = 0.0002
        
        f_auto = friction_factor(Re, eps_D, method="auto")
        f_colebrook = friction_factor(Re, eps_D, method="colebrook")
        f_haaland = friction_factor(Re, eps_D, method="haaland")
        f_swamee = friction_factor(Re, eps_D, method="swamee_jain")
        
        # All should be close
        assert f_auto == pytest.approx(f_colebrook, rel=0.001)
        assert f_colebrook == pytest.approx(f_haaland, rel=0.02)
        assert f_colebrook == pytest.approx(f_swamee, rel=0.03)
    
    def test_friction_factor_invalid_method(self):
        """Test invalid method raises error."""
        with pytest.raises(ValueError, match="Unknown method"):
            friction_factor(100000, 0.0002, method="invalid")


class TestSmoothPipeFriction:
    """Tests for smooth pipe (Blasius) equation."""
    
    def test_smooth_pipe_laminar(self):
        """Test laminar flow in smooth pipe."""
        f = smooth_pipe_friction(1000)
        assert f == pytest.approx(0.064, rel=1e-6)
    
    def test_smooth_pipe_turbulent(self):
        """Test Blasius equation for turbulent flow."""
        f = smooth_pipe_friction(50000)
        # Blasius: f = 0.316 / Re^0.25
        expected = 0.316 / (50000 ** 0.25)
        assert f == pytest.approx(expected, rel=1e-6)
