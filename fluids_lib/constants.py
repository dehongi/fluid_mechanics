"""Physical constants used in fluid mechanics calculations."""

# Gravitational acceleration (m/s²)
GRAVITY = 9.80665

# Pi constant
PI = 3.141592653589793

# Flow regime thresholds
REYNOLDS_LAMINAR_MAX = 2300
REYNOLDS_TURBULENT_MIN = 4000

# Water properties at standard conditions (20°C)
WATER_DENSITY_20C = 998.2  # kg/m³
WATER_VISCOSITY_20C = 0.001002  # Pa·s

# Air properties at standard conditions (20°C, 101.325 kPa)
AIR_DENSITY_20C = 1.204  # kg/m³
AIR_VISCOSITY_20C = 1.825e-5  # Pa·s

# Pipe roughness values (meters)
ROUGHNESS = {
    "drawn_tubing": 0.0000015,
    "pvc": 0.0000015,
    "plastic": 0.0000015,
    "glass": 0.0000015,
    "copper": 0.0000015,
    "brass": 0.0000015,
    "steel": 0.000045,
    "commercial_steel": 0.000045,
    "stainless_steel": 0.000015,
    "wrought_iron": 0.000045,
    "galvanized_iron": 0.00015,
    "cast_iron": 0.00026,
    "asphalted_cast_iron": 0.00012,
    "concrete": 0.0003,
    "concrete_rough": 0.003,
    "riveted_steel": 0.0009,
    "wood_stave": 0.00018,
}

# Hazen-Williams coefficients
HAZEN_WILLIAMS_C = {
    "pvc": 150,
    "plastic": 150,
    "copper": 140,
    "new_steel": 140,
    "steel": 120,
    "old_steel": 100,
    "cast_iron": 130,
    "old_cast_iron": 100,
    "concrete": 120,
    "clay": 110,
    "corrugated_metal": 60,
}

# Minor loss K-factors for common fittings
FITTINGS = {
    # Elbows
    "elbow_90": 0.9,
    "elbow_90_long_radius": 0.6,
    "elbow_90_mitered": 1.1,
    "elbow_45": 0.4,
    "elbow_45_long_radius": 0.2,
    
    # Tees
    "tee_line_flow": 0.2,
    "tee_branch_flow": 1.0,
    
    # Valves
    "gate_valve_open": 0.2,
    "gate_valve_1_4_closed": 0.3,
    "gate_valve_1_2_closed": 2.1,
    "gate_valve_3_4_closed": 17.0,
    "globe_valve_open": 10.0,
    "ball_valve_open": 0.05,
    "butterfly_valve_open": 0.3,
    "check_valve_swing": 2.5,
    "check_valve_ball": 70.0,
    
    # Entrances and exits
    "entrance_sharp": 0.5,
    "entrance_rounded": 0.04,
    "entrance_projecting": 1.0,
    "exit": 1.0,
    
    # Contractions and expansions (approximate)
    "contraction_sudden": 0.5,
    "expansion_sudden": 1.0,
    
    # Other
    "coupling": 0.04,
    "union": 0.04,
    "reducer": 0.15,
}
