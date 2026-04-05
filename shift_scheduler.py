# conda install -c conda-forge ortools
from ortools.sat.python import cp_model

# ─────────────────────────────────────────────────────────────
# Data
# ─────────────────────────────────────────────────────────────
day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
DAYS      = range(7)
HOURS     = range(24)          # 00–23

# Opening hours and staff demand per hour
# (if an hour is missing or demand = 0, the shop is closed)
staff_needed = {
    #     00        08 09 10 11 12 13 14 15 16 17 18 19 20 21 22 23
    0: {  0:0, **{h:2 for h in range(8,18)}, 18:1 },                 # Mon
    1: { **{h:1 for h in range(8,18)}, 18:1 },                       # Tue
    2: { **{h:1 for h in range(8,18)}, 18:1 },                       # Wed
    3: { **{h:1 for h in range(8,18)}, 18:2 },                       # Thu (late promo)
    4: { **{h:1 for h in range(8,14)}, **{h:2 for h in range(14,18)} }, # Fri
    5: { **{h:2 for h in range(9,15)} },                             # Sat
    6: {},                                                           # Sun closed
}

# Workforce
employees = [
    {   "name": "Alice",
        "wage": 15,
        "avail": {(d, h) for d in range(5) for h in range(8,18)},   # weekdays 08-17
        "max_week_hours": 35,
        "max_day_hours": 8,
    },
    {   "name": "Bob",
        "wage": 12,
        "avail": {(d, h) for d in DAYS for h in HOURS},             # any time
        "max_week_hours": 40,
        "max_day_hours": 8,
    },
    {   "name": "Charlie",
        "wage": 18,
        "avail": {(5, h) for h in range(9,15)},                     # Sat only
        "max_week_hours": 10,
        "max_day_hours": 6,
    },
    {   "name": "Dana",
        "wage": 17,
        "avail": {(d, h) for d in DAYS if d != 2 for h in range(13,22)}, # no Wed, afternoons
        "max_week_hours": 30,
        "max_day_hours": 7,
    },
]
E = range(len(employees))

# ─────────────────────────────────────────────────────────────
# Model
# ─────────────────────────────────────────────────────────────
m = cp_model.CpModel()

# x[e,d,h] = 1 if employee e works hour h on day d
x = {(e,d,h): m.NewBoolVar(f"x_{e}_{d}_{h}") for e in E for d in DAYS for h in HOURS}

# Cover every open hour, forbid closed ones
for d in DAYS:
    for h in HOURS:
        need = staff_needed.get(d, {}).get(h, 0)
        if need:
            m.Add(sum(x[e,d,h] for e in E) == need)
        else:
            for e in E:
                m.Add(x[e,d,h] == 0)

# One person can work at most one hour slot at a time (implicit with Bool vars)

# Availability and hour caps
for e in E:
    avail = employees[e]["avail"]
    weekly_limit = employees[e]["max_week_hours"]
    day_limit    = employees[e]["max_day_hours"]

    # Gate by availability
    for d in DAYS:
        for h in HOURS:
            if (d,h) not in avail:
                m.Add(x[e,d,h] == 0)

    # Weekly hours
    m.Add(sum(x[e,d,h] for d in DAYS for h in HOURS) <= weekly_limit)

    # Daily hours
    for d in DAYS:
        m.Add(sum(x[e,d,h] for h in HOURS) <= day_limit)

# Objective: minimise total wage cost
m.Minimize(sum(x[e,d,h] * employees[e]["wage"] for e,d,h in x))

# ─────────────────────────────────────────────────────────────
# Solve
# ─────────────────────────────────────────────────────────────
solver = cp_model.CpSolver()
solver.parameters.max_time_in_seconds = 10
status = solver.Solve(m)

# ─────────────────────────────────────────────────────────────
# Display
# ─────────────────────────────────────────────────────────────
if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    print(f"Total labour cost: ${solver.ObjectiveValue():,.2f}\n")

    for d in DAYS:
        if not staff_needed.get(d):
            print(f"{day_names[d]} closed\n")
            continue

        print(day_names[d])
        for h in sorted(staff_needed[d]):
            crew = [employees[e]["name"] for e in E if solver.Value(x[e,d,h])]
            hh = f"{h:02d}:00"
            print(f"  {hh}: {', '.join(crew)}")
        print()
else:
    print("No feasible schedule found.")