"""
Problem 2: Industrial Oil Pumping System

Scenario:
A refinery needs to pump heavy crude oil from a storage tank to a processing unit.
- Fluid: Crude oil (standard properties in library).
- Flow rate: 200 m³/h.
- Pipeline length: 2,000 meters.
- Pipeline diameter: 250 mm (Steel).
- Target temperature: 40°C.
- Elevation change: The processing unit is 15 meters higher than the tank.
- Fittings: 4 × 90° elbows, 2 × gate valves (open).

Objectives:
1. Calculate the Reynolds number and identify the flow regime.
2. Calculate total head loss (major + minor).
3. Determine the required pump head.
4. Calculate the required pump power assuming 70% efficiency.
"""

from fluids_lib import Fluid, Pipe, PipeFlow
from fluids_lib.sizing import pump_head, pump_power
from fluids_lib.headloss import minor_loss
from fluids_lib.constants import ROUGHNESS

def solve():
    print("--- Problem 2: Industrial Oil Pumping System ---")
    
    # 1. System Parameters
    L = 2000  # m
    D = 0.250 # m (250 mm)
    Q_m3h = 200
    Q = Q_m3h / 3600 # m³/s
    temp = 40 # °C
    z_diff = 15 # m
    efficiency = 0.70
    
    # Fittings K-factors
    K_elbow = 0.9 # 90 degree elbow
    K_valve = 0.2 # gate valve open
    total_K = (4 * K_elbow) + (2 * K_valve)
    
    # 2. Fluid Properties
    # Since specific crude oil might not be in Fluid.oil, 
    # we'll use a generic oil or check properties.py
    # For this example, let's assume a heavy oil
    oil = Fluid(
        name="Heavy Crude",
        density=900,         # kg/m³
        dynamic_viscosity=0.05, # Pa·s (quite viscous)
        temperature=temp
    )
    
    # 3. Pipe and Flow Analysis
    pipe = Pipe(diameter=D, length=L, material="steel")
    flow = PipeFlow(pipe, oil, flow_rate=Q)
    
    print(f"Fluid: {oil.name} at {temp}°C")
    print(f"Velocity: {flow.velocity:.2f} m/s")
    print(f"Reynolds Number: {flow.reynolds_number:,.0f}")
    print(f"Flow Regime: {flow.regime}")
    
    # 4. Head Loss Calculation
    h_major = flow.major_head_loss()
    h_minor = minor_loss(K=total_K, velocity=flow.velocity)
    total_h_loss = h_major + h_minor
    
    print(f"Major Head Loss: {h_major:.2f} m")
    print(f"Minor Head Loss: {h_minor:.2f} m")
    print(f"Total Head Loss: {total_h_loss:.2f} m")
    
    # 5. Pump Requirements
    H_pump = pump_head(
        pipe=pipe,
        fluid=oil,
        flow_rate=Q,
        elevation_change=z_diff,
        minor_K=total_K
    )
    
    power_W = pump_power(
        head=H_pump,
        flow_rate=Q,
        density=oil.density,
        efficiency=efficiency
    )
    
    print(f"Required Pump Head: {H_pump:.2f} m")
    print(f"Required Pump Power: {power_W/1000:.1f} kW")

if __name__ == "__main__":
    solve()
