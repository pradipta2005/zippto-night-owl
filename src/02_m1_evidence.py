
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"
REPORTS = BASE / "reports"

orders = pd.read_csv(RAW / "orders.csv")
stores = pd.read_csv(RAW / "stores.csv")

# 1. Raw duplicates


exact_duplicates = int(orders.duplicated().sum())


orders["_raw_row"] = range(len(orders))


duplicate_extra_rows = (
    len(orders) - orders["order_id"].nunique()
)

duplicate_ids = int(
    (orders.groupby("order_id").size() > 1).sum()
)

# 2. Reproduce the agreed deduplication rule.
orders["_priority"] = (
    orders["source_system"]
    .map({"app": 0, "legacy_pos": 1})
    .fillna(9)
)

dedup = (
    orders.sort_values(
        ["order_id", "_priority", "_raw_row"],
        kind="mergesort"
    )
    .drop_duplicates("order_id", keep="first")
    .copy()
)

# 3. City standardization audit
store_map = stores.set_index("store_id")["city"].to_dict()

dedup["city_clean"] = dedup["store_id"].map(store_map)

city_changed = (
    dedup["city"].fillna("").astype(str).str.strip()
    != dedup["city_clean"].fillna("").astype(str).str.strip()
)

city_mapping = (
    dedup.groupby(
        ["city", "city_clean"],
        dropna=False
    )
    .size()
    .reset_index(name="rows")
)

city_mapping.to_csv(
    REPORTS / "m1_city_mapping.csv",
    index=False
)

# 4. Refund audit
raw_refunds = orders[
    orders["status"] == "REFUNDED"
].copy()

clean_refunds = dedup[
    (~dedup["is_test"])
    & (dedup["status"] == "REFUNDED")
].copy()

clean_refunds["base_order_id"] = (
    clean_refunds["order_id"]
    .str.replace(r"-R$", "", regex=True)
)

clean_refunds["refund_value"] = -clean_refunds["gmv"]

# Link refunds to delivered orders.
clean_delivered = dedup[
    (~dedup["is_test"])
    & (dedup["status"] == "DELIVERED")
]

delivered_ids = set(clean_delivered["order_id"])

matched_refunds = clean_refunds[
    clean_refunds["base_order_id"].isin(delivered_ids)
]

refund_summary = pd.DataFrame([
    {
        "stage": "Raw",
        "refund_rows": len(raw_refunds),
        "negative_rows": int((raw_refunds["gmv"] < 0).sum()),
        "refund_value_inr": -raw_refunds["gmv"].sum()
    },
    {
        "stage": "After deduplication and test removal",
        "refund_rows": len(clean_refunds),
        "negative_rows": int((clean_refunds["gmv"] < 0).sum()),
        "refund_value_inr": clean_refunds["refund_value"].sum()
    }
])

refund_summary.to_csv(
    REPORTS / "refund_reconciliation.csv",
    index=False
)

# 5. Test order reconciliation
raw_tests = orders[orders["is_test"]]
clean_tests = dedup[dedup["is_test"]]

# 6. Timezone audit
utc_rows = orders["created_at"].str.endswith("Z", na=False)

timezone_summary = (
    orders.assign(is_utc=utc_rows)
    .groupby(["source_system", "is_utc"])
    .size()
    .reset_index(name="rows")
)

timezone_summary.to_csv(
    REPORTS / "m1_timezone_reconciliation.csv",
    index=False
)

# 7. Final issue register
issues = [
    {
        "issue": "Duplicate order IDs",
        "rows_affected": duplicate_extra_rows,
        "before": len(orders),
        "after": len(dedup),
        "fix": "Deduplicate by order_id; prefer app records"
    },
    {
        "issue": "Exact duplicate rows",
        "rows_affected": exact_duplicates,
        "before": len(orders),
        "after": len(orders) - exact_duplicates,
        "fix": "Identify identical repeated rows"
    },
    {
        "issue": "City spelling variations",
        "rows_affected": int(city_changed.sum()),
        "before": orders["city"].nunique(),
        "after": dedup["city_clean"].nunique(),
        "fix": "Use stores.csv as canonical city mapping"
    },
    {
        "issue": "UTC timestamps",
        "rows_affected": int(utc_rows.sum()),
        "before": len(orders),
        "after": len(dedup),
        "fix": "Convert legacy_pos UTC timestamps to IST"
    },
    {
        "issue": "Test orders",
        "rows_affected": len(raw_tests),
        "before": len(dedup),
        "after": len(dedup) - len(clean_tests),
        "fix": "Remove is_test=True after deduplication"
    },
    {
        "issue": "Negative refund transactions",
        "rows_affected": len(clean_refunds),
        "before": len(raw_refunds),
        "after": len(clean_refunds),
        "fix": "Preserve separately and link using -R suffix"
    }
]

issue_df = pd.DataFrame(issues)

issue_df.to_csv(
    REPORTS / "m1_data_quality_issue_register.csv",
    index=False
)

print("\nM1 DETAILED EVIDENCE")
print("=" * 55)

print("Exact duplicate rows:", exact_duplicates)
print("Duplicate order ID extra rows:", duplicate_extra_rows)
print("Distinct duplicate IDs:", duplicate_ids)
print("City rows standardized:", int(city_changed.sum()))
print("Raw refund rows:", len(raw_refunds))
print("Clean refund rows:", len(clean_refunds))
print("Raw negative refund value:", round(-raw_refunds.gmv.sum(), 2))
print("Clean negative refund value:", round(clean_refunds.refund_value.sum(), 2))
print("Matched refunds:", len(matched_refunds))
print("Unmatched refunds:", len(clean_refunds) - len(matched_refunds))
print("Raw test rows:", len(raw_tests))
print("Unique test orders:", clean_tests.order_id.nunique())

print("\nAdditional reports saved successfully.")
