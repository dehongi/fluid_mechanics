"""
Problem 1: Municipal Water Distribution Sizing

Scenario:
A new residential development for a population of 5,000 needs a water main.
- Average daily consumption: 150 liters per person per day.
- Peak Hour Factor: 3.0.
- Allowable pressure drop: 2.0 meters of head per 1,000 meters of pipe.
- Pipe material: Ductile Iron (approx. commercial steel roughness).
- Main length: 1,500 meters.

Objectives:
1. Calculate peak volumetric flow rate.
2. Determine the minimum required diameter.
3. Select the nearest standard DN (Diameter Nominal) size.
4. Verify the actual head loss with the selected size.
"""

from fluids_lib import Fluid, Pipe
from fluids_lib.sizing import required_diameter, select_standard_pipe_size
from fluids_lib.flow import PipeFlow

def solve():
    print("--- Problem 1: Municipal Water Distribution ---")
    
    # 1. Design Constraints
    population = 5000
    avg_per_capita = 150 / 1000  # m³/day
    peak_factor = 3.0
    main_length = 1500  # meters
    allowable_head_loss_per_km = 2.0  # m/km
    
    # 2. Flow Rate Calculation
    # Total m³/day
    total_avg_daily = population * avg_per_capita
    peak_daily = total_avg_daily * peak_factor
    
    # Q in m³/s
    Q_peak = peak_daily / (24 * 3600)
    print(f"Peak Flow Rate: {Q_peak*1000:.2f} L/s ({Q_peak:.4f} m³/s)")
    
    # 3. Allowable Head Loss
    max_head_loss = (allowable_head_loss_per_km / 1000) * main_length
    print(f"Allowable Head Loss: {max_head_loss:.2f} m")
    
    # 4. Fluid and Initial Sizing
    water = Fluid.water(temperature=15)  # 15°C water
    
    # Find minimum diameter
    min_D = required_diameter(
        flow_rate=Q_peak,
        head_loss=max_head_loss,
        length=main_length,
        fluid=water,
        material="steel" # Using steel as proxy for ductile iron
    )
    print(f"Minimum Required Internal Diameter: {min_D*1000:.2f} mm")
    
    # 5. Standard Pipe Selection
    dn_size = select_standard_pipe_size(min_D)
    print(f"Selected Standard Size: DN{dn_size*1000:.0f}")
    
    # 6. Verification
    actual_pipe = Pipe(diameter=dn_size, length=main_length, material="steel")
    flow = PipeFlow(actual_pipe, water, flow_rate=Q_peak)
    actual_loss = flow.major_head_loss()
    
    print(f"Actual Head Loss: {actual_loss:.2f} m")
    print(f"Velocity: {flow.velocity:.2f} m/s")
    
    if actual_loss <= max_head_loss:
        print("RESULT: PASS - Design criteria met.")
    else:
        print("RESULT: FAIL - Head loss exceeds limit with selected size.")

if __name__ == "__main__":
    solve()
