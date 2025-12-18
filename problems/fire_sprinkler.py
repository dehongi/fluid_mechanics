"""
Problem 3: Fire Sprinkler System Analysis

Scenario:
A warehouse fire protection system needs to be verified.
- Most remote sprinkler head (Design Point) requires 50 L/min.
- Minimum pressure required at that head: 0.5 bar (gauge).
- Pipeline from pump to design point:
    - 60 meters of DN50 (50mm ID) Galvanized Iron pipe.
    - 5 × 90° elbows.
    - 1 × check valve.
    - 1 × alarm valve (K=4.5).
- Elevation: The remote head is 8 meters above the pump.

Objectives:
1. Calculate the required pressure at the pump outlet in bar.
2. Determine if the velocity exceeds the 5 m/s limit for fire systems.
3. Calculate the required pump head in meters.
"""

from fluids_lib import Fluid, Pipe, PipeFlow
from fluids_lib.headloss import minor_loss
from fluids_lib.constants import GRAVITY

def solve():
    print("--- Problem 3: Fire Sprinkler System Analysis ---")
    
    # 1. System Parameters
    L = 60 # m
    D = 0.050 # m (50 mm)
    Q_lmin = 50
    Q = Q_lmin / (1000 * 60) # m³/s
    z_pump = 0
    z_head = 8
    P_head_bar = 0.5 # bar
    P_head = P_head_bar * 100000 # Pa
    
    # Fittings
    K_elbow = 0.9
    K_check = 2.5
    K_alarm = 4.5
    total_K = (5 * K_elbow) + K_check + K_alarm
    
    # 2. Fluid and Pipe
    water = Fluid.water(20)
    pipe = Pipe(diameter=D, length=L, material="galvanized_iron")
    flow = PipeFlow(pipe, water, flow_rate=Q)
    
    print(f"Flow Rate: {Q_lmin} L/min")
    print(f"Velocity: {flow.velocity:.2f} m/s")
    
    if flow.velocity > 5.0:
        print("WARNING: Velocity exceeds 5.0 m/s limit for fire systems!")
    else:
        print("Velocity within limits.")
        
    # 3. Head Loss
    h_major = flow.major_head_loss()
    h_minor = minor_loss(K=total_K, velocity=flow.velocity)
    total_h_loss = h_major + h_minor
    
    print(f"Total Head Loss: {total_h_loss:.2f} m")
    
    # 4. Pressure Equation (Bernoulli from Pump to Head)
    # P_pump/ρg + z_pump = P_head/ρg + z_head + h_loss
    # P_pump = P_head + ρg(z_head - z_pump + h_loss)
    
    rho = water.density
    g = GRAVITY
    
    P_pump = P_head + rho * g * (z_head - z_pump + total_h_loss)
    P_pump_bar = P_pump / 100000
    
    # Required Pump Head
    H_pump = (P_pump - 0) / (rho * g) # Assuming suction at atm pressure
    
    print(f"Required Pump Outlet Pressure: {P_pump_bar:.2f} bar")
    print(f"Required Total Pump Head: {H_pump:.2f} m")

if __name__ == "__main__":
    solve()
