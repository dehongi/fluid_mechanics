# FluidsLib Architecture

## Overview

FluidsLib is a modular Python library for closed conduit fluid mechanics calculations. The architecture follows a layered design where higher-level modules depend on lower-level ones.

## Package Structure

```
fluids_lib/
├── __init__.py          # Public API exports
├── properties.py        # Fluid properties
├── pipe.py              # Pipe geometry
├── flow.py              # Flow analysis
├── friction.py          # Friction factor calculations
├── headloss.py          # Head loss calculations
├── sizing.py            # Pipe sizing utilities
└── constants.py         # Physical constants
```

## Module Dependencies

```
properties.py ──┐
                ├──► flow.py ──► friction.py ──► headloss.py ──► sizing.py
pipe.py ────────┘
```

## Core Classes

### Fluid
Represents a fluid with its physical properties.

**Attributes:**
- `density` (float): kg/m³
- `dynamic_viscosity` (float): Pa·s
- `kinematic_viscosity` (float): m²/s (computed)
- `temperature` (float): °C

**Factory Methods:**
- `Fluid.water(temperature)` — Water at given temperature
- `Fluid.air(temperature, pressure)` — Air at given conditions
- `Fluid.custom(...)` — Custom fluid properties

### Pipe
Represents a pipe segment with geometry and material properties.

**Attributes:**
- `diameter` (float): Inner diameter in meters
- `length` (float): Pipe length in meters
- `roughness` (float): Absolute roughness in meters
- `material` (str): Material name

**Computed Properties:**
- `area` — Cross-sectional area (π×D²/4)
- `relative_roughness` — ε/D ratio

### PipeFlow
Combines Fluid and Pipe with flow rate for complete analysis.

**Attributes:**
- `pipe` (Pipe): Pipe object
- `fluid` (Fluid): Fluid object
- `flow_rate` (float): Volumetric flow rate in m³/s

**Computed Properties:**
- `velocity` — Mean flow velocity (Q/A)
- `reynolds_number` — Reynolds number
- `regime` — Flow regime ("laminar", "transitional", "turbulent")
- `friction_factor` — Automatically calculated

## Friction Factor Methods

| Method | Function | Use Case |
|--------|----------|----------|
| Laminar | `f = 64/Re` | Re < 2300 |
| Colebrook-White | Iterative | Most accurate for turbulent |
| Haaland | Explicit | Fast approximation |
| Swamee-Jain | Explicit | Direct calculation |

## Head Loss Calculations

### Major Losses (Darcy-Weisbach)
```python
h_f = f * (L/D) * (V**2 / (2*g))
```

### Major Losses (Hazen-Williams)  
For water only:
```python
h_f = 10.67 * L * Q**1.852 / (C**1.852 * D**4.87)
```

### Minor Losses
```python
h_minor = K * (V**2 / (2*g))
```

## Error Handling

- `ValueError` — Invalid input parameters (negative diameter, etc.)
- `ConvergenceError` — Iterative solution did not converge (Colebrook-White)

## Units

All calculations use **SI units**:
- Length: meters (m)
- Mass: kilograms (kg)
- Time: seconds (s)
- Temperature: Celsius (°C)
- Pressure: Pascals (Pa)
