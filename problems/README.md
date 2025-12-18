# FluidsLib Practical Problems

This directory contains real-world scenarios designed to demonstrate the library's application in various engineering contexts.

## Scenarios

### 1. Municipal Water Distribution (`municipal_water.py`)
**Objective**: Size a water main for a given population based on per capita consumption and peak hour factors.
- **Concepts**: Population-based flow calculation, required diameter iteration, selection from standard DN series, head loss verification.
- **Result**: Successfully identifies DN250 as the required size to stay under 2.0m/km head loss.

### 2. Industrial Oil Pumping (`industrial_oil.py`)
**Objective**: Calculate pump requirements for high-viscosity crude oil transport in a refinery.
- **Concepts**: Custom fluid properties, Reynolds number classification in viscous flow, elevation change, pump head, and power (efficiency).
- **Result**: Calculates ~35m of head and ~24kW of power for a 2km pipeline.

### 3. Fire Sprinkler System (`fire_sprinkler.py`)
**Objective**: Analyze a fire protection system to ensure minimum pressure at the most remote head.
- **Concepts**: Pressure requirements, velocity limits (fire code), minor losses in fittings (alarm valves, check valves), Bernoulli-based pump outlet pressure.
- **Result**: Verifies velocity is within 5 m/s limits and calculates the required pump discharge pressure (~1.5 bar).

## How to Run

Ensure the project root is in your `PYTHONPATH`:

```bash
export PYTHONPATH=$PYTHONPATH:.
python3 problems/municipal_water.py
python3 problems/industrial_oil.py
python3 problems/fire_sprinkler.py
```

## Implementation Notes
- All problems use the core `fluids_lib` modules.
- Scenarios are inspired by standard fluid mechanics textbooks (Cengel, White).
- Standard pipe sizes follow the DN (Diameter Nominal) series implemented in `sizing.py`.
