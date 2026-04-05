# Shift Scheduler

An optimal weekly staff shift scheduler using constraint programming (Google OR-Tools CP-SAT solver) to minimize wage costs while meeting staffing demands.

## Features

- **Constraint programming:** Solves a complex scheduling problem exactly using OR-Tools CP-SAT
- **Demand-driven:** Respects per-hour minimum staffing levels
- **Per-employee constraints:** Honors availability, max weekly hours, and max daily hours
- **Cost optimization:** Minimizes total wage expense
- **Console output:** Prints optimal schedule and total cost

## Requirements

- Python 3.6+
- `ortools` — constraint programming library

## Installation

```bash
pip install ortools
```

Or with conda:

```bash
conda install -c conda-forge ortools
```

## Usage

1. **Configure staffing demand** at the top of the file:
   
   ```python
   staff_needed = {
       (0, 8): 2,   # Monday 8am: need 2 staff
       (0, 9): 3,   # Monday 9am: need 3 staff
       # ... (define for all 168 hours)
   }
   ```

2. **Configure employees** with wages and availability:
   
   ```python
   employees = [
       {"name": "Alice", "wage": 15, "availability": set of (day, hour) tuples},
       # ... (define for all employees)
   ]
   ```

3. **Run the scheduler:**
   
   ```bash
   python shift_scheduler.py
   ```

## Configuration

Edit these at the top of the file:

- `staff_needed` — Dictionary mapping `(day_of_week, hour)` to minimum staff required
  - Days: 0 (Monday) to 6 (Sunday)
  - Hours: 0–23
  - Only define hours when the business is open
- `employees` — List of employee dicts with `name`, `wage`, `availability`
  - `availability` is a set of tuples `(day, hour)` indicating when they can work

## Output

Console output showing:

- Optimal schedule: which employee works which hours
- Total cost: sum of all assigned hours × wages

Example:

```
Total labour cost: $1,123.00

Mon
  00:00: 
  08:00: Alice, Bob
  09:00: Alice, Bob
  10:00: Alice, Bob
  11:00: Alice, Bob
  12:00: Alice, Bob
  13:00: Alice, Dana
  14:00: Alice, Dana
  15:00: Bob, Dana
  16:00: Alice, Bob
  17:00: Bob, Dana
  18:00: Dana

Tue
  08:00: Alice
  09:00: Alice
  10:00: Alice
  11:00: Alice
  12:00: Alice
  13:00: Bob
  14:00: Bob
  15:00: Bob
  16:00: Bob
  17:00: Bob
  18:00: Bob

Wed
  08:00: Bob
  09:00: Bob
  10:00: Alice
  11:00: Alice
  12:00: Alice
  13:00: Bob
  14:00: Alice
  15:00: Alice
  16:00: Bob
  17:00: Alice
  18:00: Bob

Thu
  08:00: Bob
  09:00: Alice
  10:00: Alice
  11:00: Bob
  12:00: Bob
  13:00: Bob
  14:00: Bob
  15:00: Alice
  16:00: Bob
  17:00: Bob
  18:00: Bob, Dana

Fri
  08:00: Bob
  09:00: Alice
  10:00: Alice
  11:00: Bob
  12:00: Alice
  13:00: Bob
  14:00: Alice, Bob
  15:00: Alice, Bob
  16:00: Alice, Bob
  17:00: Alice, Bob

Sat
  09:00: Bob, Charlie
  10:00: Bob, Charlie
  11:00: Bob, Charlie
  12:00: Bob, Charlie
  13:00: Bob, Dana
  14:00: Bob, Dana

Sun closed
```

## Notes

- The CP-SAT solver guarantees an optimal solution (lowest cost) that meets all constraints
- Solver time may be slow for very large problems (100+ employees); consider splitting into regions
- If no feasible solution exists, the solver will report infeasibility (e.g., demand exceeds available staff)
- Availability constraints prevent over-scheduling; ensure you have enough available capacity to meet demand

## Example

See hardcoded `staff_needed` and `employees` lists in the script for a sample 4-employee, 7-day schedule.
