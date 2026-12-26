
"""
ZIPTTO NIGHT OWL
M2 - UNIT ECONOMICS (18 MARKS)

Calculates:
1. Revenue after discounts and refunds.
2. Rider and packaging expenses.
3. Night store fixed costs.
4. Complete store-night cost grid.
5. Contribution margin by city and hour band.
6. Night vs day profitability.

Uses cleaned outputs from M1.
"""

from pathlib import Path
import json
import numpy as np
import pandas as pd


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE = Path(__file__).resolve().parents[1]

RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"
REPORTS = BASE / "reports"

PROCESSED.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

ORDERS_FILE = PROCESSED / "orders_cleaned_delivered.csv"
STORES_FILE = RAW / "stores.csv"
RIDER_FILE = RAW / "cost_rider_by_hour.csv"
COST_FILE = RAW / "cost_sheet.json"

LAUNCH_DATE = pd.Timestamp("2026-09-28 00:00:00")


# ============================================================
# 2. LOAD DATA AND COST ASSUMPTIONS
# ============================================================

print("\n" + "=" * 70)
print("ZIPTTO NIGHT OWL - UNIT ECONOMICS")
print("=" * 70)

orders = pd.read_csv(ORDERS_FILE, low_memory=False)
stores = pd.read_csv(STORES_FILE)
rider_costs = pd.read_csv(RIDER_FILE)

with open(COST_FILE, "r", encoding="utf-8") as f:
    cost_sheet = json.load(f)

GROSS_MARGIN = float(
    cost_sheet["gross_margin_on_goods"]
)

PACKAGING_COST = float(
    cost_sheet["packaging_cost_per_order"]
)

NIGHT_STORE_COST = float(
    cost_sheet["night_store_cost_per_store_per_night_inr"]
)

print("\n--- COST ASSUMPTIONS ---")
print(f"Gross margin on goods: {GROSS_MARGIN:.0%}")
print(f"Packaging cost/order: Rs {PACKAGING_COST:.2f}")
print(f"Night store cost/store/night: Rs {NIGHT_STORE_COST:,.2f}")


# ============================================================
# 3. VALIDATE CLEANED DATA
# ============================================================

required_columns = [
    "order_id",
    "customer_id",
    "store_id",
    "city_clean",
    "created_at_ist",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "refund_gmv",
    "delivered_minutes",
    "promised_minutes"
]

missing_columns = [
    c for c in required_columns
    if c not in orders.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    format="mixed",
    errors="raise"
)

if orders["order_id"].duplicated().any():
    raise ValueError("Duplicate order IDs found in cleaned orders.")

if not orders["status"].eq("DELIVERED").all():
    raise ValueError("Input must contain delivered orders only.")

if "is_test" in orders.columns and orders["is_test"].any():
    raise ValueError("Test orders found in cleaned dataset.")

print("\nClean delivered orders:", f"{len(orders):,}")


# ============================================================
# 4. ADD CITY AND STORE INFORMATION
# ============================================================

orders = orders.merge(
    stores[["store_id", "city", "night_enabled"]],
    on="store_id",
    how="left",
    validate="many_to_one",
    suffixes=("", "_store")
)

if orders["night_enabled"].isna().any():
    raise ValueError("Some stores are missing from stores.csv.")

# Validate cleaned city against the authoritative stores dimension.
if not orders["city_clean"].eq(orders["city_store"]).all():
    raise ValueError("Clean city does not match canonical store city.")

# Original city is kept for historical audit purposes.
# Canonical store city is used for calculations.


# ============================================================
# 5. FILTER ORDERS SINCE NIGHT DELIVERY LAUNCH
# ============================================================

orders["order_date"] = (
    orders["created_at_ist"].dt.normalize()
)

orders["hour"] = (
    orders["created_at_ist"].dt.hour
)

since = orders.loc[
    orders["created_at_ist"] >= LAUNCH_DATE
].copy()

if since.empty:
    raise ValueError("No delivered orders found since launch.")

since["is_night"] = (
    since["hour"].between(0, 3)
)

since["period"] = np.where(
    since["is_night"],
    "Night",
    "Day"
)

since["hour_band"] = np.select(
    [
        since["hour"].between(0, 3),
        since["hour"].between(4, 5),
        since["hour"].between(6, 21)
    ],
    [
        "00-03 Night",
        "04-05 Early",
        "06-21 Day"
    ],
    default="22-23 Late"
)

print("\n--- POST-LAUNCH POPULATION ---")
print("Delivered orders since launch:", f"{len(since):,}")
print("Night orders:", f"{since['is_night'].sum():,}")
print("Day orders:", f"{(~since['is_night']).sum():,}")
print(
    "Order date range:",
    since["order_date"].min().date(),
    "to",
    since["order_date"].max().date()
)


# ============================================================
# 6. CALCULATE NET REVENUE
# ============================================================

# Refund GMV is attached to the original delivered order
# by the M1 cleaning script.

# Net goods sales after discount and refunds.
since["net_goods_sales"] = (
    since["gmv"] - since["discount"]
)

# Revenue from goods after the stated gross margin assumption,
# plus delivery fee actually collected.

since["net_revenue"] = (
    GROSS_MARGIN * since["net_goods_sales"]
    + since["delivery_fee"]
)

# Preserve the gross transaction GMV separately.
since["net_gmv"] = (
    since["gmv"] - since["refund_gmv"]
)


# ============================================================
# 7. RIDER COST BY ACTUAL ORDER HOUR
# ============================================================

rider_map = rider_costs.set_index(
    "hour"
)["rider_cost_per_order"].to_dict()

since["rider_cost"] = since["hour"].map(rider_map)

if since["rider_cost"].isna().any():
    raise ValueError(
        "Rider cost is missing for one or more order hours."
    )


# ============================================================
# 8. PACKAGING COST
# ============================================================

since["packaging_cost"] = PACKAGING_COST


# ============================================================
# 9. BUILD COMPLETE NIGHT STORE COST GRID
# ============================================================

# All night-enabled stores must incur their fixed cost for
# every operating night, even if they receive zero orders.

night_stores = stores.loc[
    stores["night_enabled"],
    ["store_id", "city"]
].copy()

if night_stores.empty:
    raise ValueError("No night-enabled stores found.")

first_night = LAUNCH_DATE.normalize()

last_night = since["order_date"].max()

operating_dates = pd.date_range(
    first_night,
    last_night,
    freq="D"
)

store_night_grid = (
    night_stores.assign(_key=1)
    .merge(
        pd.DataFrame({
            "order_date": operating_dates,
            "_key": 1
        }),
        on="_key"
    )
    .drop(columns="_key")
)

night_order_counts = (
    since.loc[since["is_night"]]
    .groupby(["store_id", "order_date"])
    .size()
    .rename("night_orders")
    .reset_index()
)

store_night_grid = store_night_grid.merge(
    night_order_counts,
    on=["store_id", "order_date"],
    how="left"
)

store_night_grid["night_orders"] = (
    store_night_grid["night_orders"]
    .fillna(0)
    .astype(int)
)

store_night_grid["fixed_cost"] = NIGHT_STORE_COST

store_night_grid["zero_order_night"] = (
    store_night_grid["night_orders"].eq(0)
)

total_fixed_store_cost = (
    store_night_grid["fixed_cost"].sum()
)

zero_order_nights = store_night_grid.loc[
    store_night_grid["zero_order_night"]
].copy()

print("\n--- STORE-NIGHT AUDIT ---")
print("Night-enabled stores:", len(night_stores))
print("Operating nights:", len(operating_dates))
print("Total store-nights:", len(store_night_grid))
print(
    "Zero-order store-nights:",
    len(zero_order_nights)
)
print(
    "Total fixed store cost:",
    f"Rs {total_fixed_store_cost:,.2f}"
)


# ============================================================
# 10. ALLOCATE STORE COST TO NIGHT ORDERS
# ============================================================

since["night_store_cost"] = 0.0

active_store_nights = store_night_grid.loc[
    store_night_grid["night_orders"] > 0
].copy()

active_store_nights["cost_per_order"] = (
    active_store_nights["fixed_cost"]
    / active_store_nights["night_orders"]
)

allocation_map = (
    active_store_nights
    .set_index(["store_id", "order_date"])["cost_per_order"]
)

night_mask = since["is_night"]

night_order_keys = pd.MultiIndex.from_frame(
    since.loc[
        night_mask,
        ["store_id", "order_date"]
    ]
)

since.loc[
    night_mask,
    "night_store_cost"
] = night_order_keys.map(allocation_map).astype(float)


# A store-night with no orders still incurs its fixed cost.
# Where another night-enabled store in the same city has
# orders on that date, allocate its cost across those orders.
#
# If the entire city has no night orders that date, retain
# the expense as unallocated overhead in the city-level
# contribution margin calculation.

unallocated_by_city = {}

for _, row in zero_order_nights.iterrows():

    same_city_date = (
        since["is_night"]
        & since["city_clean"].eq(row["city"])
        & since["order_date"].eq(row["order_date"])
    )

    active_city_orders = int(same_city_date.sum())

    if active_city_orders > 0:

        since.loc[
            same_city_date,
            "night_store_cost"
        ] += (
            row["fixed_cost"] / active_city_orders
        )

    else:

        unallocated_by_city[row["city"]] = (
            unallocated_by_city.get(row["city"], 0.0)
            + row["fixed_cost"]
        )

allocated_store_cost = (
    since["night_store_cost"].sum()
)

unallocated_store_cost = sum(
    unallocated_by_city.values()
)

if not np.isclose(
    allocated_store_cost + unallocated_store_cost,
    total_fixed_store_cost
):
    raise ValueError("Night store cost allocation does not reconcile.")


# ============================================================
# 11. CONTRIBUTION MARGIN PER ORDER
# ============================================================

since["contribution_before_store"] = (
    since["net_revenue"]
    - since["rider_cost"]
    - since["packaging_cost"]
)

since["contribution_margin"] = (
    since["contribution_before_store"]
    - since["night_store_cost"]
)


# ============================================================
# 12. NIGHT VS DAY UNIT ECONOMICS
# ============================================================

period_summary = (
    since.groupby("period")
    .agg(
        orders=("order_id", "size"),
        gmv=("gmv", "sum"),
        refunds=("refund_gmv", "sum"),
        discounts=("discount", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        store_cost=("night_store_cost", "sum"),
        contribution_before_extra_overhead=(
            "contribution_margin", "sum"
        )
    )
    .reset_index()
)

# Add any unallocated zero-order store-night costs.
extra_night_overhead = sum(
    unallocated_by_city.values()
)

night_row = period_summary["period"].eq("Night")

period_summary.loc[night_row, "store_cost"] += (
    extra_night_overhead
)

period_summary["total_contribution_margin"] = (
    period_summary["contribution_before_extra_overhead"]
    - np.where(
        period_summary["period"].eq("Night"),
        extra_night_overhead,
        0.0
    )
)

period_summary["cm_per_order"] = (
    period_summary["total_contribution_margin"]
    / period_summary["orders"]
)


# ============================================================
# 13. CONTRIBUTION MARGIN BY CITY AND HOUR BAND
# ============================================================

city_hour = (
    since.groupby(
        ["city_clean", "hour_band"],
        observed=False
    )
    .agg(
        orders=("order_id", "size"),
        gmv=("gmv", "sum"),
        refunds=("refund_gmv", "sum"),
        discounts=("discount", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        store_cost=("night_store_cost", "sum"),
        contribution_before_extra_overhead=(
            "contribution_margin", "sum"
        )
    )
    .reset_index()
)

# Reconcile city-specific zero-order-store-night expenses.

for city, extra_cost in unallocated_by_city.items():

    city_night = (
        city_hour["city_clean"].eq(city)
        & city_hour["hour_band"].eq("00-03 Night")
    )

    if city_night.any():

        idx = city_hour.index[city_night][0]

        city_hour.loc[idx, "store_cost"] += extra_cost

        city_hour.loc[
            idx,
            "contribution_before_extra_overhead"
        ] -= extra_cost

city_hour["total_contribution_margin"] = (
    city_hour["contribution_before_extra_overhead"]
)

city_hour["cm_per_order"] = (
    city_hour["total_contribution_margin"]
    / city_hour["orders"].replace(0, np.nan)
)


# ============================================================
# 14. CITY-WISE NIGHT CONTRIBUTION MARGIN
# ============================================================

city_night = city_hour.loc[
    city_hour["hour_band"].eq("00-03 Night")
].copy()

city_night = city_night.sort_values(
    "cm_per_order",
    ascending=True
)


# ============================================================
# 15. VALIDATION CHECKS
# ============================================================

checks = {
    "Cleaned delivered orders = 316981": (
        len(orders) == 316981
    ),
    "Post-launch delivered orders = 173726": (
        len(since) == 173726
    ),
    "Night orders = 29343": (
        int(since["is_night"].sum()) == 29343
    ),
    "Day orders = 144383": (
        int((~since["is_night"]).sum()) == 144383
    ),
    "No night orders at non-enabled stores": (
        not (
            since["is_night"]
            & ~since["night_enabled"]
        ).any()
    ),
    "All rider costs mapped": (
        since["rider_cost"].notna().all()
    ),
    "Store cost allocation reconciles": (
        np.isclose(
            allocated_store_cost + unallocated_store_cost,
            total_fixed_store_cost
        )
    )
}

print("\n--- VALIDATION CHECKS ---")

for name, passed in checks.items():
    print(
        f"{'[PASS]' if passed else '[FAIL]'} {name}"
    )

if not all(checks.values()):
    raise ValueError(
        "One or more unit economics validations failed."
    )


# ============================================================
# 16. SAVE REPORTS
# ============================================================

period_summary.to_csv(
    REPORTS / "unit_economics_night_day.csv",
    index=False
)

city_hour.to_csv(
    REPORTS / "unit_economics_by_city_hour.csv",
    index=False
)

city_night.to_csv(
    REPORTS / "unit_economics_night_by_city.csv",
    index=False
)

store_night_grid.to_csv(
    REPORTS / "night_store_cost_audit.csv",
    index=False
)

# Full order-level analytical data for the dashboard.
since.to_parquet(
    PROCESSED / "orders_since_launch_economics.parquet",
    index=False
)

# Save the analysis assumptions.

assumptions = f"""
# Unit Economics Methodology

Analysis start:
{LAUNCH_DATE}

Analysis end:
{last_night}

Night definition:
00:00 to 03:59 IST.

Revenue:
{GROSS_MARGIN:.0%} * (GMV - discount - refunded GMV)
+ delivery fee.

Rider cost:
Mapped by actual order hour using cost_rider_by_hour.csv.

Packaging:
Rs {PACKAGING_COST:.2f} per delivered order.

Night store cost:
Rs {NIGHT_STORE_COST:.2f} per night-enabled store per night.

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
"""

(
    REPORTS / "unit_economics_methodology.md"
).write_text(
    assumptions.strip(),
    encoding="utf-8"
)


# ============================================================
# 17. DISPLAY RESULTS
# ============================================================

pd.options.display.float_format = lambda x: f"{x:,.2f}"

print("\n" + "=" * 70)
print("UNIT ECONOMICS: NIGHT VS DAY")
print("=" * 70)

print(
    period_summary[
        [
            "period",
            "orders",
            "gmv",
            "net_revenue",
            "rider_cost",
            "packaging_cost",
            "store_cost",
            "total_contribution_margin",
            "cm_per_order"
        ]
    ].to_string(index=False)
)

print("\n" + "=" * 70)
print("CONTRIBUTION MARGIN BY CITY AND HOUR BAND")
print("=" * 70)

print(
    city_hour[
        [
            "city_clean",
            "hour_band",
            "orders",
            "net_revenue",
            "store_cost",
            "total_contribution_margin",
            "cm_per_order"
        ]
    ].to_string(index=False)
)

print("\n" + "=" * 70)
print("CITIES RANKED BY NIGHT CONTRIBUTION MARGIN")
print("=" * 70)

print(
    city_night[
        [
            "city_clean",
            "orders",
            "store_cost",
            "total_contribution_margin",
            "cm_per_order"
        ]
    ].to_string(index=False)
)

print("\nReports saved in:", REPORTS)
print(
    "Order-level dataset saved in:",
    PROCESSED / "orders_since_launch_economics.parquet"
)

print("\nUNIT ECONOMICS ANALYSIS COMPLETED.")
print("=" * 70)
