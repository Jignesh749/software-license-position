# Draft Effective License Position

## Data quality

| issue                                    |   rows |
|:-----------------------------------------|-------:|
| product name normalised                  |     10 |
| duplicate install across discovery tools |     50 |

## License position

| product              | vendor   | metric     |   quantity |   consumed |   position | status    |   exposure_cost |   days_to_renewal |
|:---------------------|:---------|:-----------|-----------:|-----------:|-----------:|:----------|----------------:|------------------:|
| Stats Package        | VendorC  | per_user   |        388 |        436 |        -48 | SHORTFALL |           91200 |               169 |
| Office Suite Pro     | VendorA  | per_device |       2149 |       2300 |       -151 | SHORTFALL |           63420 |                91 |
| Design Studio        | VendorB  | per_user   |        382 |        395 |        -13 | SHORTFALL |            8580 |               304 |
| Visio Plan           | VendorA  | per_user   |        333 |        361 |        -28 | SHORTFALL |            5040 |               228 |
| DB Server Enterprise | VendorA  | per_core   |        637 |        588 |         49 | surplus   |               0 |               211 |
| PDF Editor           | VendorB  | per_user   |        112 |        108 |          4 | surplus   |               0 |               260 |
| Remote Desktop Tool  | VendorD  | per_device |       1061 |        875 |        186 | surplus   |               0 |               305 |
| Project Planner      | VendorA  | per_user   |        271 |        264 |          7 | surplus   |               0 |               383 |

Compliance exposure (shortfalls x list price): **$168,240**  
Renewals in next 120 days: **1**

## Harvest candidates (per-user licences idle > 60 days)

| product         |   idle_users |   unit_cost |   potential_savings |
|:----------------|-------------:|------------:|--------------------:|
| Stats Package   |           84 |        1900 |              159600 |
| Design Studio   |           65 |         660 |               42900 |
| Project Planner |           52 |         360 |               18720 |
| Visio Plan      |           57 |         180 |               10260 |
| PDF Editor      |           15 |         240 |                3600 |

Potential annual savings from re-harvesting: **$235,080**