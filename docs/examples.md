# FluidsLib Examples

Practical examples demonstrating common fluid mechanics calculations.

## Example 1: Basic Pipe Flow Analysis

Calculate Reynolds number and head loss for water flowing through a steel pipe.

```python
from fluids_lib import Fluid, Pipe, PipeFlow

# Problem: Water at 20°C flows through a 100m steel pipe
# with 100mm diameter at 0.01 m³/s

water = Fluid.water(temperature=20)
pipe = Pipe(diameter=0.1, length=100, material="steel")
flow = PipeFlow(pipe, water, flow_rate=0.01)

print(f"Velocity: {flow.velocity:.3f} m/s")
print(f"Reynolds Number: {flow.reynolds_number:,.0f}")
print(f"Flow Regime: {flow.regime}")
print(f"Friction Factor: {flow.friction_factor:.4f}")
print(f"Head Loss: {flow.major_head_loss():.2f} m")
```

**Expected Output:**
```
Velocity: 1.273 m/s
Reynolds Number: 127,155
Flow Regime: turbulent
Friction Factor: 0.0183
Head Loss: 1.51 m
```

---

## Example 2: Complete Pipe System

Calculate total head loss including minor losses from fittings.

```python
from fluids_lib import Fluid, Pipe, PipeFlow
from fluids_lib.headloss import minor_loss, total_head_loss
from fluids_lib.fittings import FITTINGS

# System: 200m of 150mm PVC pipe with:
# - 3 × 90° elbows
# - 1 × gate valve (open)
# - entrance and exit losses

water = Fluid.water(temperature=15)
pipe = Pipe(diameter=0.15, length=200, material="pvc")
flow = PipeFlow(pipe, water, flow_rate=0.05)

# Minor loss K-factors
K_total = (
    3 * FITTINGS["elbow_90"] +      # 3 elbows
    FITTINGS["gate_valve_open"] +    # gate valve
    FITTINGS["entrance_sharp"] +     # entrance
    FITTINGS["exit"]                 # exit
)

h_major = flow.major_head_loss()
h_minor = minor_loss(K=K_total, velocity=flow.velocity)

print(f"Major Head Loss: {h_major:.2f} m")
print(f"Minor Head Loss: {h_minor:.2f} m")
print(f"Total Head Loss: {h_major + h_minor:.2f} m")
```

---

## Example 3: Required Pipe Diameter

Determine the pipe size needed for a given flow and allowable head loss.

```python
from fluids_lib import Fluid
from fluids_lib.sizing import required_diameter

# Problem: Find diameter for 0.1 m³/s flow
# with maximum 5m head loss over 500m length

water = Fluid.water(temperature=20)
D = required_diameter(
    flow_rate=0.1,
    head_loss=5,
    length=500,
    fluid=water,
    material="steel"
)

print(f"Required Diameter: {D*1000:.0f} mm")
```

---

## Example 4: Comparing Friction Factor Methods

Compare different friction factor calculation methods.

```python
from fluids_lib.friction import (
    laminar_friction,
    colebrook_white,
    haaland,
    swamee_jain
)

Re = 100000
relative_roughness = 0.0002  # ε/D

print("Friction Factor Comparison:")
print(f"  Colebrook-White: {colebrook_white(Re, relative_roughness):.5f}")
print(f"  Haaland:         {haaland(Re, relative_roughness):.5f}")
print(f"  Swamee-Jain:     {swamee_jain(Re, relative_roughness):.5f}")
```

**Expected Output:**
```
Friction Factor Comparison:
  Colebrook-White: 0.01849
  Haaland:         0.01847
  Swamee-Jain:     0.01853
```

---

## Example 5: Pump Head Calculation

Calculate required pump head for a water supply system.

```python
from fluids_lib import Fluid, Pipe, PipeFlow
from fluids_lib.sizing import pump_head

# System: Pump water from tank at 0m to tank at 30m elevation
# through 500m of 200mm steel pipe at 0.15 m³/s

water = Fluid.water(temperature=20)
pipe = Pipe(diameter=0.2, length=500, material="steel")

H = pump_head(
    pipe=pipe,
    fluid=water,
    flow_rate=0.15,
    elevation_change=30,
    minor_K=5.0  # Total minor losses
)

print(f"Required Pump Head: {H:.1f} m")
print(f"Required Pump Power: {H * 0.15 * 1000 * 9.81 / 0.75 / 1000:.1f} kW")
```

---

## Example 6: Hazen-Williams vs Darcy-Weisbach

Compare the two methods for water pipe calculations.

```python
from fluids_lib import Fluid, Pipe, PipeFlow
from fluids_lib.headloss import darcy_weisbach, hazen_williams

water = Fluid.water(temperature=20)
pipe = Pipe(diameter=0.2, length=1000, material="cast_iron")
flow = PipeFlow(pipe, water, flow_rate=0.1)

h_dw = flow.major_head_loss()  # Darcy-Weisbach
h_hw = hazen_williams(
    flow_rate=0.1,
    diameter=0.2,
    length=1000,
    C=130  # Cast iron
)

print(f"Darcy-Weisbach: {h_dw:.2f} m")
print(f"Hazen-Williams: {h_hw:.2f} m")
print(f"Difference: {abs(h_dw - h_hw) / h_dw * 100:.1f}%")
```
