# AeroSync AI — Test Case Matrix

| ID | Natural Language Query | Target Function | Expected Behavior | Status |
|---|---|---|---|---|
| T-01 | "How many total kilometers have I logged?" | `get_total_volume` | Sums distance across all sports | ✅ Passed |
| T-02 | "What is my average power on rides?" | `get_average_power` | Averages watts for Ride/VirtualRide | ✅ Passed |
| T-03 | "What was my longest ride ever?" | `get_best_activity` | Orders by distance DESC for Rides | ✅ Passed |
| T-04 | "Show me a breakdown of all my sports." | `get_sport_breakdown` | Aggregates counts/km by sport_type | ✅ Passed |

