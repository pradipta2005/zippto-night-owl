"""Build aggregated, non-identifying public data files for the Zippto Night Owl dashboard.

Reads local datasets from data/raw/ and data/processed/ (read-only) and writes
strictly aggregated files plus a clearly labelled synthetic demo table to data/public/.

Never modifies raw data, processed data, M1-M4 scripts, SQL, or existing reports.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PARQUET_PATH = ROOT / "data" / "processed" / "orders_since_launch_economics.parquet"
ASSIGNMENT_PATH = ROOT / "data" / "raw" / "experiment_assignment.csv"
CUSTOMER_PATH = ROOT / "data" / "raw" / "customers.csv"
M4_GROUP_SUMMARY_PATH = (
    ROOT / "reports" / "evidence" / "experiment_group_summary.csv"
    if (ROOT / "reports" / "evidence" / "experiment_group_summary.csv").exists()
    else ROOT / "reports" / "experiment_group_summary.csv"
)

PUBLIC_DIR = ROOT / "data" / "public"
LAUNCH_DATE = pd.Timestamp("2026-09-28")

FORBIDDEN_COLUMNS = {
    "order_id", "customer_id", "user_id", "store_id", "rider_id",
    "created_at", "created_at_ist", "created_at_raw", "order_datetime",
    "timestamp", "assigned_at", "signup_date", "promo_code",
}

REAL_ID_PATTERNS = [
    ("order_id-like", re.compile(r"\bO\d{6,}\b")),
    ("customer_id-like", re.compile(r"\bC\d{5,}\b")),
    ("store_id-like", re.compile(r"\bS[A-Z]{3}\d{2}\b")),
    ("rider_id-like", re.compile(r"\bR\d{4,}\b")),
]


def clean_city(value: object) -> str:
    if pd.isna(value):
        return "Unknown"
    raw = str(value).strip()
    mapping = {
        "blr": "Bengaluru", "bangalore": "Bengaluru", "bengaluru": "Bengaluru",
        "bombay": "Mumbai", "mumbai": "Mumbai",
        "gurgaon": "Gurugram", "gurugram": "Gurugram",
        "hyd": "Hyderabad", "hyderabad": "Hyderabad",
    }
    return mapping.get(raw.lower(), raw.title())


def clean_group(value: object) -> str:
    if pd.isna(value):
        return "Unassigned"
    key = re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")
    if "control" in key:
        return "control"
    if "free" in key or "treat" in key or key in {"test", "variant_b"}:
        return "free_delivery"
    return key or "Unassigned"


def build_synthetic_demo_orders(n_rows: int = 250, seed: int = 42) -> pd.DataFrame:
    """Create a small, clearly synthetic dataset for the public Order Explorer tab."""
    rng = np.random.default_rng(seed)
    cities = ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]
    city_weights = [0.34, 0.31, 0.18, 0.17]
    groups = ["control", "free_delivery"]

    start_ts = pd.Timestamp("2026-09-28 00:00:00")
    total_seconds = 56 * 24 * 3600

    chosen_cities = rng.choice(cities, size=n_rows, p=city_weights)
    chosen_groups = rng.choice(groups, size=n_rows)
    rand_seconds = rng.integers(0, total_seconds, size=n_rows)
    order_dt = [start_ts + pd.Timedelta(seconds=int(s)) for s in rand_seconds]
    dt_index = pd.DatetimeIndex(order_dt)

    hours = dt_index.hour.to_numpy()
    is_night = (hours >= 0) & (hours <= 3)
    hour_band = np.select(
        [is_night, (hours >= 4) & (hours <= 5), (hours >= 6) & (hours <= 21), (hours >= 22) & (hours <= 23)],
        ["Night (00–03)", "Early (04–05)", "Day (06–21)", "Late (22–23)"],
        default="Unknown",
    )
    week_num = ((dt_index.normalize() - LAUNCH_DATE).days // 7 + 1).to_numpy()
    week_label = [f"W{int(w)}" for w in week_num]

    gmv = np.round(np.clip(rng.normal(loc=np.where(is_night, 475, 575), scale=160, size=n_rows), 150, 1400), 2)
    discount = np.round(np.where(rng.random(n_rows) < 0.25, rng.uniform(10, 60, size=n_rows), 0.0), 2)
    delivery_fee = np.where((chosen_groups == "free_delivery") & is_night, 0.0, 25.0)
    refund_gmv = np.round(np.where(rng.random(n_rows) < 0.03, gmv * rng.uniform(0.3, 1.0, size=n_rows), 0.0), 2)
    net_gmv = np.round(gmv - refund_gmv, 2)
    net_revenue = np.round(0.22 * (gmv - discount) + delivery_fee, 2)

    rider_cost = np.where(is_night, 58.0, np.where((hours >= 22) | (hours <= 5), 42.0, 34.0))
    packaging_cost = np.full(n_rows, 7.0)
    night_store_cost = np.where(is_night, 70.0, 0.0)
    contribution_margin = np.round(net_revenue - rider_cost - packaging_cost - night_store_cost, 2)

    promised = rng.choice([20, 25, 30], size=n_rows)
    delivered = np.round(np.clip(promised + rng.normal(loc=np.where(is_night, -3, 2), scale=7, size=n_rows), 8, 60), 0)
    on_time = delivered <= promised

    city_code = {"Bengaluru": "BEN", "Mumbai": "MUM", "Gurugram": "GUR", "Hyderabad": "HYD"}
    store_ids = [f"DEMO-S-{city_code[c]}-{int(rng.integers(1, 5)):02d}" for c in chosen_cities]

    return pd.DataFrame(
        {
            "order_id": [f"DEMO-ORD-{i + 1:04d}" for i in range(n_rows)],
            "customer_id": [f"DEMO-CUST-{int(rng.integers(1, 120)):04d}" for _ in range(n_rows)],
            "store_id": store_ids,
            "city_clean": chosen_cities,
            "order_datetime": dt_index,
            "hour": hours,
            "hour_band": hour_band,
            "week_label": week_label,
            "experiment_group": chosen_groups,
            "gmv": gmv,
            "discount": discount,
            "delivery_fee": delivery_fee,
            "refund_gmv": refund_gmv,
            "net_gmv": net_gmv,
            "net_revenue": net_revenue,
            "rider_cost": rider_cost,
            "packaging_cost": packaging_cost,
            "night_store_cost": night_store_cost,
            "contribution_margin": contribution_margin,
            "promised_minutes": promised.astype(float),
            "delivered_minutes": delivered.astype(float),
            "on_time": on_time,
        }
    )


def validate_no_pii_in_text(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    for label, pattern in REAL_ID_PATTERNS:
        hits = pattern.findall(text)
        if hits:
            raise AssertionError(
                f"Validation FAILED: {path.name} contains {len(hits)} {label} matches (sample: {hits[:3]})."
            )


def validate_aggregate_frame(name: str, frame: pd.DataFrame, max_rows: int) -> None:
    bad_cols = sorted(set(frame.columns.str.lower()) & FORBIDDEN_COLUMNS)
    if bad_cols:
        raise AssertionError(f"Validation FAILED: {name} contains forbidden columns: {bad_cols}")
    if len(frame) > max_rows:
        raise AssertionError(
            f"Validation FAILED: {name} has {len(frame)} rows (exceeds aggregate safety cap of {max_rows})."
        )


def main() -> None:
    if not PARQUET_PATH.exists():
        raise FileNotFoundError(f"Missing local processed dataset: {PARQUET_PATH}")
    if not ASSIGNMENT_PATH.exists():
        raise FileNotFoundError(f"Missing local assignment file: {ASSIGNMENT_PATH}")

    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)

    # Load local datasets (read-only)
    df = pd.read_parquet(PARQUET_PATH)
    exp = pd.read_csv(ASSIGNMENT_PATH)
    cust = pd.read_csv(CUSTOMER_PATH) if CUSTOMER_PATH.exists() else pd.DataFrame()

    df["order_id"] = df["order_id"].astype("string").str.strip()
    df["customer_id"] = df["customer_id"].astype("string").str.strip()
    df["created_at_ist"] = pd.to_datetime(df["created_at_ist"], errors="raise")
    df["order_date"] = df["created_at_ist"].dt.normalize()
    df["hour"] = pd.to_numeric(df["hour"], errors="raise").astype(int)
    df["is_night"] = df["hour"].between(0, 3)
    df["hour_band"] = np.select(
        [
            df["hour"].between(0, 3),
            df["hour"].between(4, 5),
            df["hour"].between(6, 21),
            df["hour"].between(22, 23),
        ],
        ["Night (00–03)", "Early (04–05)", "Day (06–21)", "Late (22–23)"],
        default="Unknown",
    )
    df["city_clean"] = df["city_clean"].map(clean_city)
    df["week_num"] = ((df["order_date"] - LAUNCH_DATE).dt.days // 7 + 1).astype(int)
    df["week_label"] = df["week_num"].map(lambda w: f"W{w}")

    valid_sla = df["delivered_minutes"].notna() & df["promised_minutes"].notna()
    df["sla_valid"] = valid_sla.astype(int)
    df["on_time_int"] = (valid_sla & (df["delivered_minutes"] <= df["promised_minutes"])).astype(int)

    # Deduplicate assignment table & attach canonical customer home city
    exp["customer_id"] = exp["customer_id"].astype("string").str.strip()
    exp["experiment_group"] = exp["experiment_group"].map(clean_group)
    exp = exp.drop_duplicates("customer_id", keep="last").copy()

    if not cust.empty:
        cust["customer_id"] = cust["customer_id"].astype("string").str.strip()
        cust["city_clean"] = cust["city"].map(clean_city)
        cust_lookup = cust[["customer_id", "city_clean"]].drop_duplicates("customer_id")
        exp = exp.merge(cust_lookup, on="customer_id", how="left")
    else:
        order_city = df.drop_duplicates("customer_id").set_index("customer_id")["city_clean"]
        exp["city_clean"] = exp["customer_id"].map(order_city)
    exp["city_clean"] = exp["city_clean"].fillna("Unknown")

    df = df.drop(columns=["experiment_group"], errors="ignore")
    df = df.merge(exp[["customer_id", "experiment_group"]], on="customer_id", how="left")
    df["experiment_group"] = df["experiment_group"].fillna("Unassigned")

    # ------------------------------------------------------------------
    # 1. operating_aggregates.csv
    # ------------------------------------------------------------------
    group_cols = ["city_clean", "hour", "hour_band", "is_night", "week_num", "week_label", "experiment_group"]
    op_agg = df.groupby(group_cols, as_index=False).agg(
        orders=("order_id", "count"),
        gmv_sum=("gmv", "sum"),
        discount_sum=("discount", "sum"),
        delivery_fee_sum=("delivery_fee", "sum"),
        refund_gmv_sum=("refund_gmv", "sum"),
        net_gmv_sum=("net_gmv", "sum"),
        net_revenue_sum=("net_revenue", "sum"),
        rider_cost_sum=("rider_cost", "sum"),
        packaging_cost_sum=("packaging_cost", "sum"),
        night_store_cost_sum=("night_store_cost", "sum"),
        contribution_before_store_sum=("contribution_before_store", "sum"),
        contribution_margin_sum=("contribution_margin", "sum"),
        on_time_orders=("on_time_int", "sum"),
        sla_valid_orders=("sla_valid", "sum"),
    ).sort_values(["city_clean", "week_num", "hour", "experiment_group"])

    # ------------------------------------------------------------------
    # 2. repeat_buyer_summary.csv (exact precomputed slices; no IDs)
    # ------------------------------------------------------------------
    def buyer_stats(frame: pd.DataFrame, scope: str, city: str, period: str) -> dict[str, object]:
        counts = frame.groupby("customer_id").size()
        return {
            "scope": scope,
            "city_clean": city,
            "period": period,
            "unique_buyers": int(len(counts)),
            "repeat_buyers": int(counts.ge(2).sum()),
            "repeat_rate": float(counts.ge(2).sum() / len(counts)) if len(counts) else np.nan,
        }

    repeat_rows = [
        buyer_stats(df, "overall", "ALL", "ALL"),
        buyer_stats(df[df["is_night"]], "overall_period", "ALL", "Night"),
        buyer_stats(df[~df["is_night"]], "overall_period", "ALL", "Day"),
    ]
    for city in sorted(df["city_clean"].unique()):
        cdf = df[df["city_clean"] == city]
        repeat_rows.append(buyer_stats(cdf, "city", city, "ALL"))
        repeat_rows.append(buyer_stats(cdf[cdf["is_night"]], "city_period", city, "Night"))
        repeat_rows.append(buyer_stats(cdf[~cdf["is_night"]], "city_period", city, "Day"))
    repeat_df = pd.DataFrame(repeat_rows)

    # ------------------------------------------------------------------
    # 3. experiment_city_summary.csv & experiment_city_week.csv
    # ------------------------------------------------------------------
    exp_orders = df[df["is_night"] & df["week_num"].between(1, 8)].copy()

    # Use canonical order city for city-level order metrics & home city for assigned users
    assigned_by_city = (
        exp.groupby(["city_clean", "experiment_group"], as_index=False)["customer_id"]
        .nunique()
        .rename(columns={"customer_id": "assigned_users"})
    )

    exp_city_orders = exp_orders.groupby(["city_clean", "experiment_group"], as_index=False).agg(
        night_orders=("order_id", "count"),
        night_buyers=("customer_id", "nunique"),
        gmv_sum=("gmv", "sum"),
        delivery_fee_sum=("delivery_fee", "sum"),
        variable_cm_sum=("contribution_before_store", "sum"),
        fully_loaded_cm_sum=("contribution_margin", "sum"),
    )
    exp_city = assigned_by_city.merge(exp_city_orders, on=["city_clean", "experiment_group"], how="left")
    for col in ["night_orders", "night_buyers", "gmv_sum", "delivery_fee_sum", "variable_cm_sum", "fully_loaded_cm_sum"]:
        exp_city[col] = exp_city[col].fillna(0)
    exp_city["night_orders"] = exp_city["night_orders"].astype(int)
    exp_city["night_buyers"] = exp_city["night_buyers"].astype(int)
    exp_city = exp_city.sort_values(["city_clean", "experiment_group"])

    # Check if any customer placed night orders in >1 city (affects city-sum buyer uniqueness)
    multi_city_buyers = int((exp_orders.groupby("customer_id")["city_clean"].nunique() > 1).sum())

    # Full city x week x group grid
    cities = sorted(assigned_by_city["city_clean"].unique())
    groups = sorted(assigned_by_city["experiment_group"].unique())
    grid = pd.MultiIndex.from_product(
        [cities, range(1, 9), groups],
        names=["city_clean", "week_num", "experiment_group"],
    ).to_frame(index=False)

    exp_wk_orders = exp_orders.groupby(["city_clean", "week_num", "experiment_group"], as_index=False).agg(
        night_orders=("order_id", "count"),
        night_buyers=("customer_id", "nunique"),
        gmv_sum=("gmv", "sum"),
        delivery_fee_sum=("delivery_fee", "sum"),
        variable_cm_sum=("contribution_before_store", "sum"),
        fully_loaded_cm_sum=("contribution_margin", "sum"),
    )
    exp_wk = (
        grid.merge(assigned_by_city, on=["city_clean", "experiment_group"], how="left")
        .merge(exp_wk_orders, on=["city_clean", "week_num", "experiment_group"], how="left")
    )
    for col in ["assigned_users", "night_orders", "night_buyers", "gmv_sum", "delivery_fee_sum", "variable_cm_sum", "fully_loaded_cm_sum"]:
        exp_wk[col] = exp_wk[col].fillna(0)
    exp_wk["assigned_users"] = exp_wk["assigned_users"].astype(int)
    exp_wk["night_orders"] = exp_wk["night_orders"].astype(int)
    exp_wk["night_buyers"] = exp_wk["night_buyers"].astype(int)
    exp_wk["week_label"] = exp_wk["week_num"].map(lambda w: f"W{int(w)}")
    exp_wk = exp_wk.sort_values(["city_clean", "experiment_group", "week_num"])

    # ------------------------------------------------------------------
    # 4. Synthetic demonstration table (zero real competition records)
    # ------------------------------------------------------------------
    demo_df = build_synthetic_demo_orders(n_rows=250, seed=42)

    # ------------------------------------------------------------------
    # 5. metadata.json
    # ------------------------------------------------------------------
    metadata = {
        "start_date": df["order_date"].min().strftime("%Y-%m-%d"),
        "end_date": df["order_date"].max().strftime("%Y-%m-%d"),
        "launch_date": LAUNCH_DATE.strftime("%Y-%m-%d"),
        "total_orders": int(len(df)),
        "night_orders": int(df["is_night"].sum()),
        "assigned_users_total": int(exp["customer_id"].nunique()),
        "multi_city_night_buyers": multi_city_buyers,
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "data_classification": "public_aggregated_non_identifying",
    }

    # ------------------------------------------------------------------
    # Validate before writing
    # ------------------------------------------------------------------
    validate_aggregate_frame("operating_aggregates.csv", op_agg, max_rows=5000)
    validate_aggregate_frame("repeat_buyer_summary.csv", repeat_df, max_rows=100)
    validate_aggregate_frame("experiment_city_summary.csv", exp_city, max_rows=50)
    validate_aggregate_frame("experiment_city_week.csv", exp_wk, max_rows=500)

    # Reconciliation assertions against raw parquet totals
    assert int(op_agg["orders"].sum()) == len(df), "Order count mismatch in operating_aggregates"
    assert abs(op_agg["gmv_sum"].sum() - df["gmv"].sum()) < 1e-3, "GMV mismatch"
    assert abs(op_agg["contribution_margin_sum"].sum() - df["contribution_margin"].sum()) < 1e-3, "CM mismatch"
    assert abs(op_agg["night_store_cost_sum"].sum() - df["night_store_cost"].sum()) < 1e-3, "Store cost mismatch"

    if M4_GROUP_SUMMARY_PATH.exists():
        m4 = pd.read_csv(M4_GROUP_SUMMARY_PATH).set_index("experiment_group")
        for grp in ["control", "free_delivery"]:
            sub = exp_city[exp_city["experiment_group"] == grp]
            assert int(sub["assigned_users"].sum()) == int(m4.loc[grp, "assigned_users"]), f"Assigned mismatch {grp}"
            assert int(sub["night_orders"].sum()) == int(m4.loc[grp, "night_orders"]), f"Night order mismatch {grp}"
            var_u = sub["variable_cm_sum"].sum() / sub["assigned_users"].sum()
            full_u = sub["fully_loaded_cm_sum"].sum() / sub["assigned_users"].sum()
            assert abs(var_u - m4.loc[grp, "variable_cm_per_assigned_user"]) < 1e-5, f"Var CM mismatch {grp}"
            assert abs(full_u - m4.loc[grp, "fully_loaded_cm_per_assigned_user"]) < 1e-5, f"Full CM mismatch {grp}"

    # Write outputs
    paths = {
        "operating_aggregates.csv": op_agg,
        "repeat_buyer_summary.csv": repeat_df,
        "experiment_city_summary.csv": exp_city,
        "experiment_city_week.csv": exp_wk,
    }
    for filename, frame in paths.items():
        out_path = PUBLIC_DIR / filename
        frame.to_csv(out_path, index=False)
        validate_no_pii_in_text(out_path)

    meta_path = PUBLIC_DIR / "metadata.json"
    meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    validate_no_pii_in_text(meta_path)

    demo_path = PUBLIC_DIR / "demo_orders_synthetic.csv"
    demo_df.to_csv(demo_path, index=False)
    # Confirm synthetic demo has zero overlap with real IDs
    real_oids = set(df["order_id"].dropna())
    real_cids = set(df["customer_id"].dropna()) | set(exp["customer_id"].dropna())
    real_sids = set(df["store_id"].astype("string").dropna()) if "store_id" in df.columns else set()
    assert not (set(demo_df["order_id"]) & real_oids), "Demo order_id overlaps real data!"
    assert not (set(demo_df["customer_id"]) & real_cids), "Demo customer_id overlaps real data!"
    assert not (set(demo_df["store_id"]) & real_sids), "Demo store_id overlaps real data!"
    validate_no_pii_in_text(demo_path)

    print("SUCCESS — built & validated data/public/ outputs:")
    for f in sorted(PUBLIC_DIR.iterdir()):
        print(f"  {f.name:<32} {f.stat().st_size:>10,} bytes")
    print(f"  multi_city_night_buyers: {multi_city_buyers}")


if __name__ == "__main__":
    main()
