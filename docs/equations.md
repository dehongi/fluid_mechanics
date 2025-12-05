# Fluid Mechanics Equations Reference

This document provides the mathematical foundation for all calculations in FluidsLib.

## Flow Fundamentals

### Continuity Equation
For incompressible, steady flow:
```
Q = A × V
```
Where:
- Q = Volumetric flow rate (m³/s)
- A = Cross-sectional area (m²)
- V = Mean velocity (m/s)

### Reynolds Number
Determines flow regime:
```
Re = (ρ × V × D) / μ = (V × D) / ν
```
Where:
- ρ = Fluid density (kg/m³)
- V = Mean velocity (m/s)
- D = Pipe diameter (m)
- μ = Dynamic viscosity (Pa·s)
- ν = Kinematic viscosity (m²/s)

**Flow Regime Classification:**
| Reynolds Number | Flow Regime |
|-----------------|-------------|
| Re < 2300 | Laminar |
| 2300 ≤ Re ≤ 4000 | Transitional |
| Re > 4000 | Turbulent |

---

## Friction Factor

### Laminar Flow (Re < 2300)
```
f = 64 / Re
```

### Turbulent Flow

#### Colebrook-White Equation (Implicit)
Most accurate, requires iteration:
```
1/√f = -2 × log₁₀(ε/(3.7×D) + 2.51/(Re×√f))
```

#### Haaland Equation (Explicit)
Good approximation (±1.5% of Colebrook):
```
1/√f = -1.8 × log₁₀[(ε/(3.7×D))^1.11 + 6.9/Re]
```

#### Swamee-Jain Equation (Explicit)
Valid for 10⁻⁶ < ε/D < 10⁻² and 5000 < Re < 10⁸:
```
f = 0.25 / [log₁₀(ε/(3.7×D) + 5.74/Re^0.9)]²
```

---

## Head Loss

### Darcy-Weisbach Equation (Major Losses)
Universal equation for pipe friction losses:
```
h_f = f × (L/D) × (V²/2g)
```
Where:
- h_f = Head loss due to friction (m)
- f = Darcy friction factor (dimensionless)
- L = Pipe length (m)
- D = Pipe diameter (m)
- V = Mean velocity (m/s)
- g = Gravitational acceleration (9.81 m/s²)

**Alternative form (with flow rate):**
```
h_f = f × (8 × L × Q²) / (π² × g × D⁵)
```

### Hazen-Williams Equation
Empirical equation for water at 60°F (16°C):
```
h_f = 10.67 × L × Q^1.852 / (C^1.852 × D^4.87)
```
Where:
- C = Hazen-Williams coefficient
- Q = Flow rate (m³/s)
- D = Diameter (m)

**Common C Values:**
| Pipe Material | C Value |
|---------------|---------|
| PVC | 150 |
| New Steel | 140 |
| Old Steel | 100 |
| Cast Iron | 130 |
| Concrete | 120 |

### Minor Losses
Losses from fittings, valves, and transitions:
```
h_minor = K × (V²/2g)
```

**Equivalent Length Method:**
```
L_eq = K × D / f
```

---

## Pipe Sizing

### Required Diameter
Solving Darcy-Weisbach for D (iterative since f depends on D):
```
D = [8 × f × L × Q² / (π² × g × h_f)]^(1/5)
```

### Pump Head
Total head required from a pump:
```
H_pump = (z₂ - z₁) + (P₂ - P₁)/(ρg) + (V₂² - V₁²)/(2g) + h_losses
```

---

## Fluid Properties

### Kinematic Viscosity
```
ν = μ / ρ
```

### Water Viscosity (Temperature Dependent)
Approximate formula for water (T in °C):
```
μ = 0.001792 / (1 + 0.03368×T + 0.00022×T²)  [Pa·s]
```

### Water Density (Temperature Dependent)
```
ρ = 1000 × (1 - (T-4)²/119000)  [kg/m³]
```
