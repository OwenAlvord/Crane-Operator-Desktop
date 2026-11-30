# Crane Operator Desktop Simulator — Specification

## 1. Purpose

Create a simple, fun desktop game for practicing crane operation concepts. The player uses the keyboard to pick up loads and deliver them to targets while staying within the crane's rated capacity.

This is a simplified student game, not real-world crane operating guidance, training, or engineering software. It does not simulate detailed crane physics, rigging, or structural behavior.

## 2. Inputs

- **Crane radius:** The horizontal distance in feet from the crane tower's center to the load's center. When no load is attached, use the hook's horizontal position.
- **Keyboard controls:** Left and Right move the hook horizontally in 1 ft steps. Space attempts to pick up a load at the pickup point or deliver a carried load at a target.
- **Loads:** A small, fixed set of preloaded loads with different displayed weights. Only one load can be carried at a time. Use 8,000 lb, 12,000 lb, and 14,000 lb loads for the initial game and validation examples.
- **Wind setting:** Before starting a round, the player selects a steady wind strength from 0 to 3 ft/s. Wind pushes in the displayed direction (rightward in the initial version) while a load is suspended. The selected strength stays fixed for the round.
- **Round controls:** Start begins a round; Reset returns the game to its starting state.

## 3. Calculations

### Radius and capacity lookup

- Use the smallest listed chart radius that is greater than or equal to the current radius. Do not interpolate between chart values.
- A radius below 50 ft uses the 50 ft row. A radius exactly equal to a chart value uses that row. For example, 74 ft uses the 75 ft row; exactly 75 ft also uses the 75 ft row; 76 ft uses the 100 ft row.
- A radius greater than 150 ft has no chart capacity and cannot be used to pick up a load. The empty hook may be moved up to 160 ft to make this no-lift state visible. While carrying a load, prevent crane or wind movement from taking the load beyond 150 ft.
- Use the load's current horizontal position, including wind displacement, to determine its radius while carrying.

| Radius (ft) | Capacity (lb) |
|---:|---:|
| 50 | 20,000 |
| 75 | 13,000 |
| 100 | 9,000 |
| 125 | 7,000 |
| 150 | 5,500 |

### Capacity status

Let `C` be the capacity at the looked-up radius and `W` be the load weight.

- If the radius is greater than 150 ft, show **No lift — outside chart** and do not allow pickup.
- If `W < 0.90 × C`, the load is allowed with no capacity warning.
- If `0.90 × C ≤ W ≤ C`, the load is allowed and show a capacity warning. Exactly 90% and exactly 100% are both allowed with a warning.
- If `W > C`, show **Overload — lift blocked** and do not allow pickup. Overload begins only above 100% of capacity.

### Pickup, carrying, and delivery

- A load begins at the marked pickup point. The player moves the hook over it and presses Space to attempt pickup.
- Pickup succeeds only if the hook is at the pickup point and the load passes the capacity check. If pickup is blocked, the load remains at the pickup point and the interface explains why.
- While carrying a load, Left and Right move the hook and load. The displayed radius and capacity status update as the load moves. Movement that would take the load beyond 150 ft is blocked.
- A delivery target has a 10 ft horizontal delivery zone around its center. Pressing Space within this zone delivers the load. Outside the zone, the load remains suspended and the interface prompts the player to move closer.
- Successfully delivered loads are removed from play. The player then picks up the next load.

### Wind

- Wind is a simple sideways displacement, not a force or full physics simulation.
- While carrying a load, wind displacement is `wind strength × seconds since pickup`, in the selected direction. The player can counter the displacement by moving the hook in the opposite direction.
- Use the displaced load position for radius, delivery-zone, and precision calculations. Do not apply wind while the hook is empty.

### Timer and score

- The timer starts when the player starts a round and stops when all loads are delivered. Reset starts a new round and resets the timer and score.
- Each successful delivery earns 100 base points. Elapsed time is displayed but does not change the score.
- Measure placement accuracy as the horizontal distance `d` in feet between the load's center and the target's center at delivery:
  - `d ≤ 2 ft`: add a 50-point precision bonus.
  - `2 ft < d ≤ 5 ft`: add a 25-point precision bonus.
  - `5 ft < d ≤ 10 ft`: no precision bonus.
  - `d > 10 ft`: the load is outside the delivery zone and is not delivered.
- Add the base points and any precision bonus to the running score after each delivery.

## 4. Outputs

- A simple 2D side-view display of the crane tower, hook, load, pickup point, buildings, and delivery targets.
- Current horizontal radius, the chart row used, and its capacity; show that capacity is unavailable when radius exceeds 150 ft.
- Load weight and a clear status: within capacity, capacity warning, no lift outside the chart, or overload with pickup blocked.
- Selected wind strength and visible sideways load movement while carrying.
- Elapsed time, current score, delivery feedback, and any precision bonus earned.

## 5. Look and feel

- Use a clear, beginner-friendly Windows desktop window built with Python's Tkinter GUI toolkit.
- Keep the controls, crane scene, radius, capacity status, wind setting, timer, and score visible.
- Use distinct, readable feedback for allowed lifts, warnings, blocked lifts, successful deliveries, and precision bonuses.
- Keep movement and rules predictable; do not imply that the simulator represents real crane operation.

## 6. Validation

Check these cases by hand and in the finished application:

### Chart lookup

- Radius 49 ft → use 50 ft row → 20,000 lb capacity.
- Radius 74 ft → use 75 ft row → 13,000 lb capacity.
- Radius exactly 75 ft → use 75 ft row → 13,000 lb capacity.
- Radius 76 ft → use 100 ft row → 9,000 lb capacity.
- Radius exactly 150 ft → use 150 ft row → 5,500 lb capacity.
- Radius 151 ft → no chart capacity; pickup is blocked.

### Capacity boundaries at 74 ft

At 74 ft, the capacity is 13,000 lb and 90% is `13,000 × 0.90 = 11,700 lb`.

- 11,699 lb → allowed, no warning.
- 11,700 lb → allowed with warning (exactly 90%).
- 12,000 lb → allowed with warning (`12,000 ÷ 13,000 ≈ 92.3%`).
- 13,000 lb → allowed with warning (exactly 100%).
- 13,001 lb → overload; pickup is blocked.
- 14,000 lb → overload; pickup is blocked.

### Pickup and delivery

- At 74 ft, attempt to pick up a 12,000 lb load: pickup succeeds with a warning.
- At 74 ft, attempt to pick up a 14,000 lb load: pickup is blocked and the load remains at the pickup point.
- At 151 ft, attempt to pick up a load of any weight: pickup is blocked because the radius is outside the chart.
- Release at a target-center distance of 10 ft: delivery succeeds. At 10.1 ft: delivery does not occur and the load remains suspended.

### Wind, placement, timer, and score

- With wind set to 2 ft/s, after 5 seconds carrying a load, the wind displacement is `2 × 5 = 10 ft` in the displayed direction. Confirm the displayed load position, radius, and delivery distance reflect that displacement.
- With no wind, a delivery 1 ft from the target center earns `100 + 50 = 150` points; a delivery 4 ft from center earns `100 + 25 = 125` points; a delivery 8 ft from center earns 100 points.
- A round lasting 90 seconds displays 90 seconds elapsed. Confirm that elapsed time does not change the score.
- For three successful deliveries at distances of 1 ft, 4 ft, and 8 ft, the total score is `150 + 125 + 100 = 375` points. The timer stops after the final delivery; Reset returns the timer and score to zero.

## 7. Out of scope

- Real-world crane operating instruction, certification, or safety guidance.
- Detailed structural, rigging, load-swing, wind-force, or engineering calculations.
- Multiplayer, online accounts, or network features.

## 8. Platform

- Desktop application planned for Windows, using Python's Tkinter GUI toolkit.

## 9. Features

- Keyboard-controlled horizontal crane and hook movement, pickup, and delivery.
- A fixed set of differently weighted loads and building delivery targets.
- Conservative, upward load-chart lookup and clear capacity warnings or blocked overloads.
- A simple adjustable wind setting that displaces a suspended load sideways.
- A timer and score with a center-proximity precision placement bonus.
