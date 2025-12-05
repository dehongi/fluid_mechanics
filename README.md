# FluidsLib

A comprehensive Python library for solving fluid mechanics problems in closed conduit flows (pipes).

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Features

- **Fluid Properties** — Density, viscosity, and temperature-dependent properties for common fluids
- **Pipe Geometry** — Diameter, length, roughness with built-in material database
- **Flow Analysis** — Reynolds number calculation and flow regime classification
- **Friction Factors** — Colebrook-White, Haaland, and Swamee-Jain equations
- **Head Loss** — Darcy-Weisbach, Hazen-Williams, and minor loss calculations
- **Pipe Sizing** — Determine required diameter and pump head

## Installation

```bash
# Clone and install in development mode
git clone <repository-url>
cd fluid-mechanics
pip install -e .

# Or install dependencies directly
pip install -r requirements.txt
```

## Quick Start

```python
from fluids_lib import Fluid, Pipe, PipeFlow
from fluids_lib.headloss import darcy_weisbach, minor_loss

# Define fluid and pipe
water = Fluid.water(temperature=20)  # 20°C
pipe = Pipe(diameter=0.1, length=100, material="steel")

# Analyze flow
flow = PipeFlow(pipe, water, flow_rate=0.01)  # 0.01 m³/s
print(f"Reynolds Number: {flow.reynolds_number:,.0f}")
print(f"Flow Regime: {flow.regime}")
print(f"Velocity: {flow.velocity:.2f} m/s")

# Calculate head loss
h_major = flow.major_head_loss()
h_minor = minor_loss(K=0.9, velocity=flow.velocity)  # 90° elbow
print(f"Major Loss: {h_major:.2f} m")
print(f"Minor Loss: {h_minor:.3f} m")
print(f"Total Head Loss: {h_major + h_minor:.2f} m")
```

## Modules

| Module | Description |
|--------|-------------|
| `properties` | Fluid properties (water, air, oils) with temperature dependence |
| `pipe` | Pipe geometry with material roughness database |
| `flow` | Reynolds number, velocity, and flow regime analysis |
| `friction` | Friction factor calculations for all flow regimes |
| `headloss` | Major (Darcy-Weisbach, Hazen-Williams) and minor losses |
| `sizing` | Pipe diameter and pump head calculations |

## Key Equations

### Reynolds Number
```
Re = (ρ × V × D) / μ = (V × D) / ν
```

### Darcy-Weisbach (Major Head Loss)
```
h_f = f × (L/D) × (V²/2g)
```

### Colebrook-White (Friction Factor)
```
1/√f = -2 × log₁₀(ε/3.7D + 2.51/(Re×√f))
```

### Minor Losses
```
h_minor = K × (V²/2g)
```

## Material Roughness Values

| Material | Roughness (mm) |
|----------|----------------|
| PVC/Plastic | 0.0015 |
| Commercial Steel | 0.045 |
| Cast Iron | 0.26 |
| Galvanized Iron | 0.15 |
| Concrete | 0.3 - 3.0 |
| Riveted Steel | 0.9 - 9.0 |

## Common K-Factors (Minor Losses)

| Fitting | K Value |
|---------|---------|
| 90° Elbow (standard) | 0.9 |
| 45° Elbow | 0.4 |
| Gate Valve (fully open) | 0.2 |
| Globe Valve | 10.0 |
| Check Valve | 2.5 |
| Pipe Entrance (sharp) | 0.5 |
| Pipe Exit | 1.0 |

## Development

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v --cov=fluids_lib
```

## License

MIT License - see [LICENSE](LICENSE) file for details.

## References

- Cengel, Y.A. & Cimbala, J.M. (2018). *Fluid Mechanics: Fundamentals and Applications*
- White, F.M. (2016). *Fluid Mechanics*
- Moody, L.F. (1944). Friction factors for pipe flow. *Trans. ASME*
