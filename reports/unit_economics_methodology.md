# Unit Economics Methodology

Analysis start:
2026-09-28 00:00:00

Analysis end:
2026-11-22 00:00:00

Night definition:
00:00 to 03:59 IST.

Revenue:
22% * (GMV - discount - refunded GMV)
+ delivery fee.

Rider cost:
Mapped by actual order hour using cost_rider_by_hour.csv.

Packaging:
Rs 7.00 per delivered order.

Night store cost:
Rs 2300.00 per night-enabled store per night.

Night-store costs:
A complete store x calendar-date grid is created.
All fixed store-night costs are counted, including zero-order
store-nights. Costs are allocated to active orders where possible.
Unallocatable costs remain in city-level night overhead.

Contribution margin:
Net revenue - rider cost - packaging cost - night store cost.

Refunds:
Negative refund transactions are linked to original delivered
orders by the -R suffix and reduce net goods sales.