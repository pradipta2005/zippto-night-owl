
"""
ZIPTTO NIGHT OWL
Step 1: Raw Data Quality Audit
Purpose: M1 - Data Quality (12 marks)

This script:
1. Inspects raw orders.
2. Identifies duplicate order IDs.
3. Standardizes timestamps into IST.
4. Standardizes cities using the stores dimension.
5. Identifies test orders, refunds and cancellations.
6. Produces before-and-after audit reports.
7. Creates a cleaned delivered-orders dataset.
"""

from pathlib import Path
import pandas as pd
import json


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

ORDERS_FILE = RAW_DIR / "orders.csv"
STORES_FILE = RAW_DIR / "stores.csv"


# ============================================================
# 2. LOAD RAW DATA
# ============================================================

print("\n" + "=" * 65)
print("ZIPTTO NIGHT OWL - DATA QUALITY AUDIT")
print("=" * 65)

orders = pd.read_csv(ORDERS_FILE, low_memory=False)
stores = pd.read_csv(STORES_FILE)

orders["_raw_row_number"] = range(len(orders))

print(f"\nRaw order rows: {len(orders):,}")
print(f"Unique raw order IDs: {orders['order_id'].nunique():,}")

# Preserve the original timestamp values.
orders["created_at_raw"] = orders["created_at"].astype("string")

# Identify timestamps explicitly marked as UTC.
orders["is_utc_stamped"] = (
    orders["created_at_raw"].str.endswith("Z", na=False)
)

utc_count = int(orders["is_utc_stamped"].sum())


# ============================================================
# 3. TIMESTAMP CLEANING: CONVERT EVERYTHING TO IST
# ============================================================

# The app system stores local IST timestamps.
# The legacy_pos system stores UTC timestamps ending in Z.

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_raw"].str.replace(
        r"Z$", "", regex=True
    ),
    format="mixed",
    errors="coerce"
)

legacy_mask = orders["source_system"].eq("legacy_pos")

# Convert only legacy_pos timestamps from UTC to IST.
orders.loc[legacy_mask, "created_at_ist"] = (
    orders.loc[legacy_mask, "created_at_ist"]
    + pd.Timedelta(hours=5, minutes=30)
)

timestamp_parse_failures = int(
    orders["created_at_ist"].isna().sum()
)

# Check source-system and timestamp-marker consistency.
timezone_source_mismatch = int(
    (
        (legacy_mask & ~orders["is_utc_stamped"])
        | (~legacy_mask & orders["is_utc_stamped"])
    ).sum()
)


# ============================================================
# 4. DUPLICATE AUDIT AND REMOVAL
# ============================================================

duplicate_id_counts = orders.groupby("order_id").size()

duplicate_ids = int(
    (duplicate_id_counts > 1).sum()
)

duplicate_rows_removed = int(
    len(orders) - orders["order_id"].nunique()
)

# Prefer app records when an order is present in both systems.
# For records from the same source, retain the first raw occurrence.

orders["_source_priority"] = (
    orders["source_system"]
    .map({"app": 0, "legacy_pos": 1})
    .fillna(9)
)

dedup = (
    orders.sort_values(
        ["order_id", "_source_priority", "_raw_row_number"],
        kind="mergesort"
    )
    .drop_duplicates("order_id", keep="first")
    .sort_values("_raw_row_number")
    .copy()
)

print("\n--- DUPLICATE AUDIT ---")
print(f"Duplicate order IDs: {duplicate_ids:,}")
print(f"Duplicate rows removed: {duplicate_rows_removed:,}")
print(f"Rows after deduplication: {len(dedup):,}")


# ============================================================
# 5. CITY STANDARDIZATION
# ============================================================

# The stores dimension is the authoritative source for city names.

store_city_map = stores.set_index("store_id")["city"].to_dict()

dedup["city_clean"] = dedup["store_id"].map(store_city_map)

missing_store_matches = int(
    dedup["city_clean"].isna().sum()
)

# Count rows where the original city differs from the
# canonical city associated with that store.

city_change_mask = (
    dedup["city"].fillna("").astype(str).str.strip()
    != dedup["city_clean"].fillna("").astype(str).str.strip()
)

city_rows_changed = int(city_change_mask.sum())

city_audit = (
    dedup.groupby(
        ["city", "city_clean"],
        dropna=False
    )
    .size()
    .reset_index(name="rows")
)

city_audit.to_csv(
    REPORTS_DIR / "city_standardization_audit.csv",
    index=False
)


# ============================================================
# 6. TEST ORDER IDENTIFICATION
# ============================================================

orders["is_test"] = orders["is_test"].fillna(False).astype(bool)
dedup["is_test"] = dedup["is_test"].fillna(False).astype(bool)

raw_test_rows = int(orders["is_test"].sum())

raw_unique_test_ids = int(
    orders.loc[orders["is_test"], "order_id"].nunique()
)

test_rows_after_dedup = int(dedup["is_test"].sum())

# Exclude test orders from business analysis.
business_orders = dedup.loc[
    ~dedup["is_test"]
].copy()


# ============================================================
# 7. SEPARATE DELIVERED, REFUNDED AND CANCELLED RECORDS
# ============================================================

delivered = business_orders.loc[
    business_orders["status"].eq("DELIVERED")
].copy()

refunds = business_orders.loc[
    business_orders["status"].eq("REFUNDED")
].copy()

cancelled = business_orders.loc[
    business_orders["status"].eq("CANCELLED")
].copy()

print("\n--- STATUS RECONCILIATION ---")
print("After duplicate removal and test-order exclusion:")
print(business_orders["status"].value_counts().to_string())

# Refund rows have negative GMV and an order ID ending in -R.
# Keep them as a separate transaction table.

refunds["base_order_id"] = (
    refunds["order_id"].str.replace(
        r"-R$", "", regex=True
    )
)

refunds["refund_gmv"] = -refunds["gmv"]

delivered_order_ids = set(delivered["order_id"])

refunds["matched_delivered_order"] = (
    refunds["base_order_id"].isin(delivered_order_ids)
)

matched_refunds = int(
    refunds["matched_delivered_order"].sum()
)

unmatched_refunds = int(
    (~refunds["matched_delivered_order"]).sum()
)

# Attach refund values to their corresponding original orders
# without deleting the separate negative refund transactions.

refund_amount_by_order = (
    refunds.groupby("base_order_id")["refund_gmv"].sum()
)

delivered["refund_gmv"] = (
    delivered["order_id"]
    .map(refund_amount_by_order)
    .fillna(0.0)
)

delivered["net_gmv"] = (
    delivered["gmv"] - delivered["refund_gmv"]
)


# ============================================================
# 8. CREATE BEFORE-AND-AFTER STATUS AUDIT
# ============================================================

def status_counts(df, stage):
    result = (
        df["status"]
        .value_counts(dropna=False)
        .rename_axis("status")
        .reset_index(name="rows")
    )

    result.insert(0, "stage", stage)
    return result


status_audit = pd.concat(
    [
        status_counts(orders, "Raw"),
        status_counts(dedup, "After deduplication"),
        status_counts(business_orders, "After test removal")
    ],
    ignore_index=True
)

status_audit.to_csv(
    REPORTS_DIR / "status_reconciliation.csv",
    index=False
)


# ============================================================
# 9. MISSING VALUE AUDIT
# ============================================================

missing_reports = []

for stage, df in [
    ("Raw", orders),
    ("After deduplication", dedup),
    ("After test removal", business_orders),
    ("Delivered orders", delivered)
]:
    missing = df.isna().sum()

    for column, count in missing.items():
        missing_reports.append({
            "stage": stage,
            "column": column,
            "missing_rows": int(count),
            "percentage": (
                round(count / len(df) * 100, 4)
                if len(df) else 0
            )
        })

missing_audit = pd.DataFrame(missing_reports)

missing_audit.to_csv(
    REPORTS_DIR / "missing_values_audit.csv",
    index=False
)


# ============================================================
# 10. TIMEZONE AUDIT REPORT
# ============================================================

timezone_audit = (
    orders.groupby(
        ["source_system", "is_utc_stamped"],
        dropna=False
    )
    .size()
    .reset_index(name="rows")
)

timezone_audit.to_csv(
    REPORTS_DIR / "timezone_audit.csv",
    index=False
)


# ============================================================
# 11. SAVE CLEANED DATASETS
# ============================================================

# Keep the full deduplicated dataset for auditability.

audit_columns = [
    column for column in orders.columns
    if column in dedup.columns
    and column not in ["_source_priority"]
]

dedup_output = dedup[audit_columns].copy()

dedup_output.to_csv(
    PROCESSED_DIR / "orders_deduplicated.csv",
    index=False
)

# Save cleaned delivered orders with refund information.
delivered.to_csv(
    PROCESSED_DIR / "orders_cleaned_delivered.csv",
    index=False
)

# Preserve refunds as separate negative transactions.
refunds.to_csv(
    PROCESSED_DIR / "refunds_cleaned.csv",
    index=False
)


# ============================================================
# 12. DATA QUALITY SUMMARY
# ============================================================

summary = [
    {
        "metric": "Raw order rows",
        "value": len(orders)
    },
    {
        "metric": "Unique raw order IDs",
        "value": orders["order_id"].nunique()
    },
    {
        "metric": "Duplicate order IDs",
        "value": duplicate_ids
    },
    {
        "metric": "Duplicate rows removed",
        "value": duplicate_rows_removed
    },
    {
        "metric": "Rows after deduplication",
        "value": len(dedup)
    },
    {
        "metric": "Raw UTC-stamped rows",
        "value": utc_count
    },
    {
        "metric": "Timestamp parsing failures",
        "value": timestamp_parse_failures
    },
    {
        "metric": "Timezone-source mismatches",
        "value": timezone_source_mismatch
    },
    {
        "metric": "Distinct raw city labels",
        "value": orders["city"].nunique()
    },
    {
        "metric": "City rows standardized after deduplication",
        "value": city_rows_changed
    },
    {
        "metric": "Missing store-city matches",
        "value": missing_store_matches
    },
    {
        "metric": "Raw test rows",
        "value": raw_test_rows
    },
    {
        "metric": "Unique test orders",
        "value": raw_unique_test_ids
    },
    {
        "metric": "Test orders removed after deduplication",
        "value": test_rows_after_dedup
    },
    {
        "metric": "Delivered orders after cleaning",
        "value": len(delivered)
    },
    {
        "metric": "Refund transactions after deduplication",
        "value": len(refunds)
    },
    {
        "metric": "Refunds linked to delivered orders",
        "value": matched_refunds
    },
    {
        "metric": "Unmatched refunds",
        "value": unmatched_refunds
    },
    {
        "metric": "Cancelled orders after cleaning",
        "value": len(cancelled)
    }
]

summary_df = pd.DataFrame(summary)

summary_df.to_csv(
    REPORTS_DIR / "data_quality_summary.csv",
    index=False
)

# Save an explanation of the cleaning decisions.

notes = """
# Data Quality Decisions

1. Duplicate order IDs:
   Deduplicate using order_id. Prefer app records over legacy_pos
   when both sources contain the same order.

2. Timestamps:
   App timestamps are interpreted as IST.
   legacy_pos timestamps marked Z are UTC and are converted
   by adding 5 hours and 30 minutes.

3. Cities:
   Store dimension is the authoritative source for city names.
   The original city value is retained and city_clean is added.

4. Test orders:
   Remove records flagged is_test=True after deduplication.

5. Refunds:
   Keep negative refund rows separately.
   Link each refund to its original delivered order using -R.
   Attach the positive refund amount to the original order
   for financial reporting.

6. Cancellations:
   Retain in the audit dataset but exclude from delivered-order
   business analysis.

7. Missing delivery minutes:
   Missing values for refunded and cancelled transactions are
   expected. Do not impute delivery times for those records.
"""

(REPORTS_DIR / "data_quality_decisions.md").write_text(
    notes.strip(),
    encoding="utf-8"
)


# ============================================================
# 13. PRINT FINAL AUDIT RESULTS
# ============================================================

print("\n" + "=" * 65)
print("FINAL DATA QUALITY AUDIT")
print("=" * 65)

for _, row in summary_df.iterrows():
    print(f"{row['metric']:<48} {row['value']:>12,}")

print("\n--- DELIVERED ORDER STATUS ---")
print(f"Delivered:  {len(delivered):,}")
print(f"Refunded:   {len(refunds):,}")
print(f"Cancelled:  {len(cancelled):,}")

print("\n--- VALIDATION ---")

checks = {
    "No timestamp parsing failures": timestamp_parse_failures == 0,
    "No timezone-source mismatches": timezone_source_mismatch == 0,
    "All store IDs mapped to cities": missing_store_matches == 0,
    "All refund transactions matched": unmatched_refunds == 0,
    "Deduplication count reconciles": (
        len(orders) - len(dedup) == duplicate_rows_removed
    )
}

for description, passed in checks.items():
    print(
        f"{'[PASS]' if passed else '[FAIL]'} {description}"
    )

print("\nReports saved in:", REPORTS_DIR)
print("Cleaned datasets saved in:", PROCESSED_DIR)

print("\nDATA QUALITY AUDIT COMPLETED.")
print("=" * 65)
