
"""
ZIPTTO NIGHT OWL
M4 - EXPERIMENT ANALYSIS
India AI Open - Round 2

Evaluation coverage:
1. Randomization checks
2. Conversion analysis
3. Order frequency analysis
4. AOV analysis
5. Contribution margin analysis
6. Statistical significance
7. 95% confidence intervals
8. Eight-week novelty effect

Statistical methods:
- Intention-to-treat
- Chi-square balance tests
- Welch's t-tests
- Newcombe confidence interval for conversion
- Customer-level bootstrap
- Customer-level permutation test for AOV
- Poisson regression with customer-clustered robust SE

All monetary values are INR.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from scipy import stats

from statsmodels.stats.proportion import (
    proportions_ztest,
    confint_proportions_2indep
)

import statsmodels.api as sm


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE = Path(__file__).resolve().parents[1]

RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"
REPORTS = BASE / "reports"

REPORTS.mkdir(parents=True, exist_ok=True)

LAUNCH_DATE = pd.Timestamp("2026-09-28")

BOOTSTRAP_REPS = 1000
PERMUTATION_REPS = 2000

RANDOM_SEED = 20261226
rng = np.random.default_rng(RANDOM_SEED)


# ============================================================
# 2. LOAD DATA
# ============================================================

print("\n" + "=" * 75)
print("ZIPTTO NIGHT OWL - EXPERIMENT ANALYSIS")
print("=" * 75)

assignment = pd.read_csv(
    RAW / "experiment_assignment.csv"
)

customers = pd.read_csv(
    RAW / "customers.csv"
)

delivered = pd.read_csv(
    PROCESSED / "orders_cleaned_delivered.csv",
    low_memory=False
)

orders = pd.read_parquet(
    PROCESSED / "orders_since_launch_economics.parquet"
)

assignment["assigned_at"] = pd.to_datetime(
    assignment["assigned_at"]
)

delivered["created_at_ist"] = pd.to_datetime(
    delivered["created_at_ist"]
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

orders["order_date"] = pd.to_datetime(
    orders["order_date"]
)


# ============================================================
# 3. INPUT VALIDATION
# ============================================================

if assignment["customer_id"].duplicated().any():
    raise ValueError(
        "Duplicate customer assignments found."
    )

if len(assignment) != 42000:
    raise ValueError(
        "Expected 42,000 assigned customers."
    )

expected_groups = {
    "free_delivery",
    "control"
}

actual_groups = set(
    assignment["experiment_group"].unique()
)

if actual_groups != expected_groups:
    raise ValueError(
        f"Unexpected experiment groups: {actual_groups}"
    )

if orders["customer_id"].isna().any():
    raise ValueError(
        "Missing customer IDs found in order data."
    )

if orders["contribution_margin"].isna().any():
    raise ValueError(
        "Missing contribution margin values found."
    )

# Check that every post-launch order belongs to an assigned user.

unassigned_orders = (
    ~orders["customer_id"].isin(
        assignment["customer_id"]
    )
).sum()

if unassigned_orders > 0:
    raise ValueError(
        f"{unassigned_orders} orders have no experiment assignment."
    )

print("\n--- DATA POPULATION ---")
print("Assigned users:", f"{len(assignment):,}")
print("Post-launch delivered orders:", f"{len(orders):,}")

print("\nAssignment groups:")
print(
    assignment["experiment_group"]
    .value_counts()
    .to_string()
)


# ============================================================
# 4. IDENTIFY NIGHT ORDERS
# ============================================================

# Night definition: 00:00 to 03:59 IST.

orders["is_night"] = (
    orders["created_at_ist"]
    .dt.hour
    .between(0, 3)
)

night = orders.loc[
    orders["is_night"]
].copy()

night = night.merge(
    assignment[
        ["customer_id", "experiment_group"]
    ],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

if night["experiment_group"].isna().any():
    raise ValueError(
        "Night orders without experiment assignments."
    )

# Variable contribution excludes allocated fixed store cost.
# Fully loaded contribution includes it.

night["variable_cm"] = (
    night["net_revenue"]
    - night["rider_cost"]
    - night["packaging_cost"]
)

print(
    "\nNight orders:",
    f"{len(night):,}"
)


# ============================================================
# 5. USER-LEVEL INTENTION-TO-TREAT DATASET
# ============================================================

# IMPORTANT:
# Start with all assigned customers.
# Customers with zero night orders must remain in the analysis.

user_metrics = (
    night.groupby("customer_id")
    .agg(
        night_orders=("order_id", "size"),
        night_gmv=("gmv", "sum"),
        night_net_revenue=("net_revenue", "sum"),
        night_rider_cost=("rider_cost", "sum"),
        night_packaging_cost=("packaging_cost", "sum"),
        night_store_cost=("night_store_cost", "sum"),
        night_cm=("contribution_margin", "sum"),
        night_variable_cm=("variable_cm", "sum"),
        avg_order_gmv=("gmv", "mean")
    )
)

users = assignment[
    ["customer_id", "experiment_group"]
].merge(
    user_metrics,
    left_on="customer_id",
    right_index=True,
    how="left",
    validate="one_to_one"
)

numeric_columns = [
    "night_orders",
    "night_gmv",
    "night_net_revenue",
    "night_rider_cost",
    "night_packaging_cost",
    "night_store_cost",
    "night_cm",
    "night_variable_cm"
]

users[numeric_columns] = (
    users[numeric_columns]
    .fillna(0)
)

users["night_buyer"] = (
    users["night_orders"] > 0
).astype(int)

users["avg_order_gmv"] = (
    users["avg_order_gmv"]
    .fillna(0)
)


# ============================================================
# 6. EXPERIMENT GROUP SUMMARY
# ============================================================

summary_rows = []

for group, df in users.groupby("experiment_group"):

    group_orders = night.loc[
        night["experiment_group"] == group
    ]

    assigned_users = len(df)

    total_orders = int(
        df["night_orders"].sum()
    )

    buyers = int(
        df["night_buyer"].sum()
    )

    summary_rows.append({

        "experiment_group": group,

        "assigned_users": assigned_users,

        "night_orders": total_orders,

        "night_buyers": buyers,

        "conversion_pct": (
            100 * buyers / assigned_users
        ),

        "night_orders_per_assigned_user": (
            total_orders / assigned_users
        ),

        "orders_per_buyer": (
            total_orders / buyers
            if buyers > 0 else np.nan
        ),

        "aov": (
            group_orders["gmv"].mean()
        ),

        "gmv_per_assigned_user": (
            df["night_gmv"].mean()
        ),

        "net_revenue_per_assigned_user": (
            df["night_net_revenue"].mean()
        ),

        "variable_cm_per_assigned_user": (
            df["night_variable_cm"].mean()
        ),

        "store_cost_per_assigned_user": (
            df["night_store_cost"].mean()
        ),

        "fully_loaded_cm_per_assigned_user": (
            df["night_cm"].mean()
        ),

        "fully_loaded_cm_per_order": (
            group_orders["contribution_margin"].mean()
        ),

        "delivery_fee_per_order": (
            group_orders["delivery_fee"].mean()
        )

    })


group_summary = (
    pd.DataFrame(summary_rows)
    .set_index("experiment_group")
)

print("\n" + "=" * 75)
print("EXPERIMENT GROUP SUMMARY")
print("=" * 75)

print(
    group_summary.T.to_string(
        float_format=lambda x: f"{x:,.4f}"
    )
)

group_summary.to_csv(
    REPORTS / "experiment_group_summary.csv"
)


# ============================================================
# 7. RANDOMIZATION VALIDATION
# ============================================================

print("\n" + "=" * 75)
print("RANDOMIZATION VALIDATION")
print("=" * 75)

treatment_n = int(
    (
        assignment["experiment_group"]
        == "free_delivery"
    ).sum()
)

control_n = int(
    (
        assignment["experiment_group"]
        == "control"
    ).sum()
)

# 50:50 sample ratio mismatch test.

srm_test = stats.chisquare(
    [treatment_n, control_n],
    f_exp=[
        len(assignment) / 2,
        len(assignment) / 2
    ]
)

print("\nAssignment balance:")
print("Free delivery users:", treatment_n)
print("Control users:", control_n)
print("50:50 sample ratio p-value:", srm_test.pvalue)


# ============================================================
# 8. CITY-LEVEL RANDOMIZATION BALANCE
# ============================================================

baseline = assignment.merge(
    customers[
        ["customer_id", "city", "signup_date"]
    ],
    on="customer_id",
    how="left",
    validate="one_to_one"
)

city_table = pd.crosstab(
    baseline["city"],
    baseline["experiment_group"]
)

city_chi = stats.chi2_contingency(
    city_table
)

print("\nCity assignment balance:")
print(city_table.to_string())
print("City balance p-value:", city_chi.pvalue)


# ============================================================
# 9. PRE-EXPERIMENT BASELINE BALANCE
# ============================================================

pre_orders = delivered.loc[
    delivered["created_at_ist"] < LAUNCH_DATE
].copy()

pre_user = (
    pre_orders.groupby("customer_id")
    .agg(
        pre_orders=("order_id", "size"),
        pre_gmv=("gmv", "sum")
    )
)

baseline = baseline.merge(
    pre_user,
    on="customer_id",
    how="left"
)

baseline[
    ["pre_orders", "pre_gmv"]
] = baseline[
    ["pre_orders", "pre_gmv"]
].fillna(0)


def standardized_mean_difference(a, b):

    pooled_std = np.sqrt(
        (
            a.var(ddof=1)
            + b.var(ddof=1)
        ) / 2
    )

    if pooled_std == 0:
        return np.nan

    return (
        a.mean() - b.mean()
    ) / pooled_std


balance_rows = []

for metric in ["pre_orders", "pre_gmv"]:

    a = baseline.loc[
        baseline["experiment_group"] == "free_delivery",
        metric
    ]

    b = baseline.loc[
        baseline["experiment_group"] == "control",
        metric
    ]

    test = stats.ttest_ind(
        a,
        b,
        equal_var=False
    )

    smd = standardized_mean_difference(a, b)

    balance_rows.append({

        "metric": metric,

        "free_delivery_mean": a.mean(),

        "control_mean": b.mean(),

        "standardized_mean_difference": smd,

        "p_value": test.pvalue

    })

    print(f"\n{metric}:")
    print("Free delivery mean:", a.mean())
    print("Control mean:", b.mean())
    print("Standardized mean difference:", smd)
    print("p-value:", test.pvalue)


pd.DataFrame(balance_rows).to_csv(
    REPORTS / "experiment_preperiod_balance.csv",
    index=False
)

randomization_df = pd.DataFrame([
    {
        "check": "50:50 sample ratio",
        "p_value": srm_test.pvalue
    },
    {
        "check": "City balance",
        "p_value": city_chi.pvalue
    }
])

randomization_df.to_csv(
    REPORTS / "experiment_randomization_checks.csv",
    index=False
)


# ============================================================
# 10. DEFINE TREATMENT AND CONTROL
# ============================================================

T = users.loc[
    users["experiment_group"] == "free_delivery"
].reset_index(drop=True)

C = users.loc[
    users["experiment_group"] == "control"
].reset_index(drop=True)


# ============================================================
# 11. BOOTSTRAP CONFIDENCE INTERVALS
# ============================================================

print("\n" + "=" * 75)
print("BOOTSTRAP STATISTICAL ANALYSIS")
print("=" * 75)

# Resample customers, not individual orders.
# This preserves the relationship between multiple orders
# belonging to the same customer.

bootstrap_results = {

    "frequency_diff": [],

    "frequency_lift": [],

    "full_cm_diff": [],

    "variable_cm_diff": [],

    "aov_diff": []

}


for i in range(BOOTSTRAP_REPS):

    treatment_indices = rng.integers(
        0,
        len(T),
        size=len(T)
    )

    control_indices = rng.integers(
        0,
        len(C),
        size=len(C)
    )

    t = T.iloc[treatment_indices]

    c = C.iloc[control_indices]

    treatment_frequency = (
        t["night_orders"].mean()
    )

    control_frequency = (
        c["night_orders"].mean()
    )

    treatment_orders = t["night_orders"].sum()

    control_orders = c["night_orders"].sum()

    if treatment_orders == 0 or control_orders == 0:
        raise ValueError(
            "Zero denominator in bootstrap AOV calculation."
        )

    treatment_aov = (
        t["night_gmv"].sum()
        / treatment_orders
    )

    control_aov = (
        c["night_gmv"].sum()
        / control_orders
    )

    bootstrap_results["frequency_diff"].append(
        treatment_frequency - control_frequency
    )

    bootstrap_results["frequency_lift"].append(
        treatment_frequency / control_frequency - 1
    )

    bootstrap_results["full_cm_diff"].append(
        t["night_cm"].mean()
        - c["night_cm"].mean()
    )

    bootstrap_results["variable_cm_diff"].append(
        t["night_variable_cm"].mean()
        - c["night_variable_cm"].mean()
    )

    bootstrap_results["aov_diff"].append(
        treatment_aov - control_aov
    )

    if (i + 1) % 250 == 0:

        print(
            f"Bootstrap iterations completed: "
            f"{i + 1}/{BOOTSTRAP_REPS}"
        )


def get_ci(values):

    bounds = np.quantile(
        np.asarray(values),
        [0.025, 0.975]
    )

    return (
        float(bounds[0]),
        float(bounds[1])
    )


# ============================================================
# 12. CONVERSION ANALYSIS
# ============================================================

t_buyers = int(
    T["night_buyer"].sum()
)

c_buyers = int(
    C["night_buyer"].sum()
)

t_conversion = (
    T["night_buyer"].mean()
)

c_conversion = (
    C["night_buyer"].mean()
)

conversion_difference_pp = (
    t_conversion - c_conversion
) * 100

conversion_test = proportions_ztest(
    [t_buyers, c_buyers],
    [len(T), len(C)]
)

# Newcombe confidence interval for difference
# between two independent proportions.

conversion_ci_raw = (
    confint_proportions_2indep(
        t_buyers,
        len(T),
        c_buyers,
        len(C),
        method="newcomb"
    )
)

# IMPORTANT:
# Convert the two returned boundaries individually.
# Do not multiply the tuple itself by 100.

conversion_ci = (
    float(conversion_ci_raw[0]) * 100,
    float(conversion_ci_raw[1]) * 100
)

print("\n--- CONVERSION ---")

print(
    "Free delivery:",
    round(t_conversion * 100, 4)
)

print(
    "Control:",
    round(c_conversion * 100, 4)
)

print(
    "Difference in percentage points:",
    round(conversion_difference_pp, 4)
)

print(
    "95% CI:",
    conversion_ci
)

print(
    "p-value:",
    conversion_test[1]
)


# ============================================================
# 13. ORDER FREQUENCY ANALYSIS
# ============================================================

t_frequency = (
    T["night_orders"].mean()
)

c_frequency = (
    C["night_orders"].mean()
)

frequency_difference = (
    t_frequency - c_frequency
)

frequency_lift = (
    t_frequency / c_frequency - 1
)

frequency_test = stats.ttest_ind(
    T["night_orders"],
    C["night_orders"],
    equal_var=False
)

frequency_ci = get_ci(
    bootstrap_results["frequency_diff"]
)

frequency_lift_ci = (
    get_ci(bootstrap_results["frequency_lift"])
)

frequency_lift_ci_pct = (
    frequency_lift_ci[0] * 100,
    frequency_lift_ci[1] * 100
)

print("\n--- ORDER FREQUENCY ---")

print("Free delivery:", t_frequency)
print("Control:", c_frequency)

print(
    "Absolute difference:",
    frequency_difference
)

print(
    "Relative lift %:",
    frequency_lift * 100
)

print(
    "95% CI for absolute difference:",
    frequency_ci
)

print(
    "95% CI for relative lift %:",
    frequency_lift_ci_pct
)

print(
    "p-value:",
    frequency_test.pvalue
)


# ============================================================
# 14. AOV ANALYSIS
# ============================================================

# Primary AOV:
# Total night GMV / total night orders in each group.
#
# This is conditional on placing at least one night order.
# It is not an unconditional effect across all assigned users.

treatment_aov = (
    T["night_gmv"].sum()
    / T["night_orders"].sum()
)

control_aov = (
    C["night_gmv"].sum()
    / C["night_orders"].sum()
)

aov_difference = (
    treatment_aov - control_aov
)

# Cluster bootstrap CI.

aov_ci = get_ci(
    bootstrap_results["aov_diff"]
)

print("\n--- AOV ---")

print(
    "Free delivery:",
    treatment_aov
)

print(
    "Control:",
    control_aov
)

print(
    "AOV difference:",
    aov_difference
)

print(
    "95% customer-cluster bootstrap CI:",
    aov_ci
)


# ============================================================
# 15. AOV CUSTOMER-LEVEL PERMUTATION TEST
# ============================================================

# We permute experiment labels across assigned customers.
# This preserves the original treatment and control group sizes.
#
# Every assigned customer remains in the permutation dataset,
# including customers with zero night orders.
#
# For each permutation:
# AOV = total GMV / total orders.
#
# The test evaluates the same order-weighted AOV difference
# used in the bootstrap confidence interval.

print("\n--- AOV PERMUTATION TEST ---")

pooled_gmv = users["night_gmv"].to_numpy(dtype=float)

pooled_orders = users["night_orders"].to_numpy(dtype=float)

n_treatment = len(T)

n_control = len(C)

if n_treatment + n_control != len(users):
    raise ValueError(
        "Treatment/control group sizes do not reconcile."
    )

observed_aov_difference = (
    treatment_aov - control_aov
)

permuted_aov_differences = np.empty(
    PERMUTATION_REPS
)

n_users = len(users)

for i in range(PERMUTATION_REPS):

    shuffled_indices = rng.permutation(
        n_users
    )

    treatment_indices = (
        shuffled_indices[:n_treatment]
    )

    control_indices = (
        shuffled_indices[n_treatment:]
    )

    t_gmv = (
        pooled_gmv[treatment_indices].sum()
    )

    t_orders = (
        pooled_orders[treatment_indices].sum()
    )

    c_gmv = (
        pooled_gmv[control_indices].sum()
    )

    c_orders = (
        pooled_orders[control_indices].sum()
    )

    if t_orders == 0 or c_orders == 0:
        raise ValueError(
            "Zero denominator in AOV permutation."
        )

    t_aov = t_gmv / t_orders

    c_aov = c_gmv / c_orders

    permuted_aov_differences[i] = (
        t_aov - c_aov
    )

    if (i + 1) % 500 == 0:

        print(
            f"Permutation iterations completed: "
            f"{i + 1}/{PERMUTATION_REPS}"
        )

# Two-sided randomization/permutation p-value.
# Add-one correction prevents a zero estimated p-value.

aov_permutation_p = (
    1
    + np.sum(
        np.abs(permuted_aov_differences)
        >= abs(observed_aov_difference)
    )
) / (
    PERMUTATION_REPS + 1
)

print(
    "Observed AOV difference:",
    observed_aov_difference
)

print(
    "95% bootstrap CI:",
    aov_ci
)

print(
    "Permutation p-value:",
    aov_permutation_p
)


# ============================================================
# 16. CONTRIBUTION MARGIN ANALYSIS
# ============================================================

# Variable contribution margin:
# Net revenue - rider - packaging.
#
# Fully loaded contribution margin:
# Variable contribution - allocated night store cost.
#
# Both are measured per assigned user, including zero-order users.

t_full_cm = (
    T["night_cm"].mean()
)

c_full_cm = (
    C["night_cm"].mean()
)

full_cm_difference = (
    t_full_cm - c_full_cm
)

full_cm_test = stats.ttest_ind(
    T["night_cm"],
    C["night_cm"],
    equal_var=False
)

full_cm_ci = get_ci(
    bootstrap_results["full_cm_diff"]
)


# Variable contribution margin.

t_variable_cm = (
    T["night_variable_cm"].mean()
)

c_variable_cm = (
    C["night_variable_cm"].mean()
)

variable_cm_difference = (
    t_variable_cm - c_variable_cm
)

variable_cm_test = stats.ttest_ind(
    T["night_variable_cm"],
    C["night_variable_cm"],
    equal_var=False
)

variable_cm_ci = get_ci(
    bootstrap_results["variable_cm_diff"]
)

print("\n--- FULLY LOADED CONTRIBUTION MARGIN PER ASSIGNED USER ---")

print("Free delivery:", t_full_cm)
print("Control:", c_full_cm)
print("Difference:", full_cm_difference)
print("95% CI:", full_cm_ci)
print("p-value:", full_cm_test.pvalue)

print("\n--- VARIABLE CONTRIBUTION MARGIN PER ASSIGNED USER ---")

print("Free delivery:", t_variable_cm)
print("Control:", c_variable_cm)
print("Difference:", variable_cm_difference)
print("95% CI:", variable_cm_ci)
print("p-value:", variable_cm_test.pvalue)


# ============================================================
# 17. COMBINED STATISTICAL INFERENCE TABLE
# ============================================================

inference_rows = [

    {
        "metric": "Conversion difference (percentage points)",
        "treatment": t_conversion * 100,
        "control": c_conversion * 100,
        "difference": conversion_difference_pp,
        "ci_lower": conversion_ci[0],
        "ci_upper": conversion_ci[1],
        "p_value": conversion_test[1],
        "test": "Two-proportion z-test"
    },

    {
        "metric": "Night orders per assigned user",
        "treatment": t_frequency,
        "control": c_frequency,
        "difference": frequency_difference,
        "ci_lower": frequency_ci[0],
        "ci_upper": frequency_ci[1],
        "p_value": frequency_test.pvalue,
        "test": "Welch t-test; customer bootstrap CI"
    },

    {
        "metric": "AOV per night order",
        "treatment": treatment_aov,
        "control": control_aov,
        "difference": aov_difference,
        "ci_lower": aov_ci[0],
        "ci_upper": aov_ci[1],
        "p_value": aov_permutation_p,
        "test": "Customer permutation; cluster bootstrap CI"
    },

    {
        "metric": "Fully loaded CM per assigned user",
        "treatment": t_full_cm,
        "control": c_full_cm,
        "difference": full_cm_difference,
        "ci_lower": full_cm_ci[0],
        "ci_upper": full_cm_ci[1],
        "p_value": full_cm_test.pvalue,
        "test": "Welch t-test; customer bootstrap CI"
    },

    {
        "metric": "Variable CM per assigned user",
        "treatment": t_variable_cm,
        "control": c_variable_cm,
        "difference": variable_cm_difference,
        "ci_lower": variable_cm_ci[0],
        "ci_upper": variable_cm_ci[1],
        "p_value": variable_cm_test.pvalue,
        "test": "Welch t-test; customer bootstrap CI"
    }

]

inference_df = pd.DataFrame(
    inference_rows
)

inference_df.to_csv(
    REPORTS / "experiment_inference.csv",
    index=False
)


# ============================================================
# 18. WEEKLY NOVELTY EFFECT
# ============================================================

print("\n" + "=" * 75)
print("WEEKLY NOVELTY EFFECT")
print("=" * 75)

night["week_num"] = (
    (
        night["created_at_ist"].dt.normalize()
        - LAUNCH_DATE
    ).dt.days // 7
) + 1

if night["week_num"].min() != 1:
    raise ValueError(
        "Unexpected first experiment week."
    )

if night["week_num"].max() != 8:
    raise ValueError(
        "Expected exactly eight experiment weeks."
    )


# Customer by week matrix.

weekly_wide = (
    night.groupby(
        ["customer_id", "week_num"]
    )
    .size()
    .unstack(fill_value=0)
    .reindex(
        columns=range(1, 9),
        fill_value=0
    )
)


# Compare assigned-user order frequency every week.

weekly_rows = []

for week in range(1, 9):

    temp = assignment[
        ["customer_id", "experiment_group"]
    ].merge(
        weekly_wide[[week]],
        left_on="customer_id",
        right_index=True,
        how="left"
    )

    temp[week] = (
        temp[week].fillna(0)
    )

    treatment_week = temp.loc[
        temp["experiment_group"] == "free_delivery",
        week
    ]

    control_week = temp.loc[
        temp["experiment_group"] == "control",
        week
    ]

    t_rate = treatment_week.mean()

    c_rate = control_week.mean()

    weekly_rows.append({

        "week": week,

        "free_orders": int(
            treatment_week.sum()
        ),

        "control_orders": int(
            control_week.sum()
        ),

        "free_orders_per_user": t_rate,

        "control_orders_per_user": c_rate,

        "lift_pct": (
            100 * (t_rate / c_rate - 1)
        )

    })


weekly_summary = pd.DataFrame(
    weekly_rows
)

print(
    weekly_summary.to_string(
        index=False,
        float_format=lambda x: f"{x:,.4f}"
    )
)

weekly_summary.to_csv(
    REPORTS / "experiment_weekly_effect.csv",
    index=False
)


# ============================================================
# 19. COMPLETE USER-WEEK PANEL
# ============================================================

# Create all 42,000 users x 8 weeks.
# Missing weeks are explicitly retained as zero-order weeks.

weekly_long = (
    weekly_wide
    .reset_index()
    .melt(
        id_vars="customer_id",
        var_name="week_num",
        value_name="night_orders"
    )
)

weekly_long["week_num"] = (
    weekly_long["week_num"].astype(int)
)

user_week = (
    assignment[
        ["customer_id", "experiment_group"]
    ]
    .assign(_key=1)
    .merge(
        pd.DataFrame({
            "week_num": range(1, 9),
            "_key": 1
        }),
        on="_key"
    )
    .drop(columns="_key")
)

user_week = user_week.merge(
    weekly_long,
    on=["customer_id", "week_num"],
    how="left"
)

user_week["night_orders"] = (
    user_week["night_orders"].fillna(0)
)

user_week["treatment"] = (
    user_week["experiment_group"]
    .eq("free_delivery")
    .astype(int)
)

if len(user_week) != 42000 * 8:
    raise ValueError(
        "User-week panel does not contain 336,000 rows."
    )


# ============================================================
# 20. POISSON REGRESSION WITH WEEK INTERACTIONS
# ============================================================

# Dependent variable:
# Night orders per assigned customer per week.
#
# Reference week: Week 1.
#
# Cluster-robust standard errors account for repeated
# weekly observations from the same customer.

X = pd.DataFrame(
    index=user_week.index
)

X["intercept"] = 1.0

X["treatment"] = (
    user_week["treatment"].astype(float)
)

for week in range(2, 9):

    week_dummy = (
        user_week["week_num"].eq(week)
    ).astype(float)

    X[f"week_{week}"] = week_dummy

    X[f"treatment_week_{week}"] = (
        user_week["treatment"] * week_dummy
    )

poisson_model = sm.GLM(
    user_week["night_orders"].astype(float),
    X.astype(float),
    family=sm.families.Poisson()
).fit(
    cov_type="cluster",
    cov_kwds={
        "groups": user_week["customer_id"]
    }
)

model_ci = poisson_model.conf_int()

model_table = pd.DataFrame({

    "coefficient": poisson_model.params,

    "standard_error": poisson_model.bse,

    "p_value": poisson_model.pvalues,

    "ci_lower": model_ci[0],

    "ci_upper": model_ci[1]

})

model_table["incidence_rate_ratio"] = (
    np.exp(model_table["coefficient"])
)

model_table["irr_ci_lower"] = (
    np.exp(model_table["ci_lower"])
)

model_table["irr_ci_upper"] = (
    np.exp(model_table["ci_upper"])
)

model_table.to_csv(
    REPORTS / "experiment_novelty_model.csv"
)


# ============================================================
# 21. WEEK 1 TREATMENT RATE RATIO
# ============================================================

beta_1 = (
    poisson_model.params["treatment"]
)

se_1 = (
    poisson_model.bse["treatment"]
)

rr_1 = np.exp(beta_1)

rr_1_ci = np.exp([

    beta_1 - 1.96 * se_1,

    beta_1 + 1.96 * se_1

])


# ============================================================
# 22. WEEK 8 TREATMENT RATE RATIO
# ============================================================

interaction_8 = (
    poisson_model.params["treatment_week_8"]
)

se_interaction_8 = (
    poisson_model.bse["treatment_week_8"]
)

beta_8 = (
    beta_1 + interaction_8
)

cov = poisson_model.cov_params()

var_8 = (

    cov.loc["treatment", "treatment"]

    + cov.loc[
        "treatment_week_8",
        "treatment_week_8"
    ]

    + 2 * cov.loc[
        "treatment",
        "treatment_week_8"
    ]

)

se_8 = np.sqrt(var_8)

rr_8 = np.exp(beta_8)

rr_8_ci = np.exp([

    beta_8 - 1.96 * se_8,

    beta_8 + 1.96 * se_8

])

rr_8_p = (

    2 * stats.norm.sf(
        abs(beta_8 / se_8)
    )

)


# ============================================================
# 23. CHANGE IN TREATMENT EFFECT: WEEK 1 TO WEEK 8
# ============================================================

rr_ratio_8_vs_1 = np.exp(
    interaction_8
)

rr_ratio_ci = np.exp([

    interaction_8 - 1.96 * se_interaction_8,

    interaction_8 + 1.96 * se_interaction_8

])

rr_ratio_p = (
    poisson_model.pvalues[
        "treatment_week_8"
    ]
)

print("\n--- POISSON MODEL RESULTS ---")

print(
    "Week 1 treatment/control rate ratio:",
    rr_1
)

print(
    "Week 1 95% CI:",
    rr_1_ci
)

print(
    "Week 1 p-value:",
    poisson_model.pvalues["treatment"]
)

print(
    "\nWeek 8 treatment/control rate ratio:",
    rr_8
)

print(
    "Week 8 95% CI:",
    rr_8_ci
)

print(
    "Week 8 p-value:",
    rr_8_p
)

print(
    "\nWeek 8 vs Week 1 rate-ratio change:"
)

print(
    "Ratio:",
    rr_ratio_8_vs_1
)

print(
    "95% CI:",
    rr_ratio_ci
)

print(
    "Interaction p-value:",
    rr_ratio_p
)


# ============================================================
# 24. SAVE NOVELTY SUMMARY
# ============================================================

novelty_summary = pd.DataFrame([

    {
        "comparison": "Week 1 treatment vs control",

        "rate_ratio": rr_1,

        "ci_lower": rr_1_ci[0],

        "ci_upper": rr_1_ci[1],

        "p_value": poisson_model.pvalues["treatment"]

    },

    {
        "comparison": "Week 8 treatment vs control",

        "rate_ratio": rr_8,

        "ci_lower": rr_8_ci[0],

        "ci_upper": rr_8_ci[1],

        "p_value": rr_8_p

    },

    {
        "comparison": "Week 8 treatment effect relative to week 1",

        "rate_ratio": rr_ratio_8_vs_1,

        "ci_lower": rr_ratio_ci[0],

        "ci_upper": rr_ratio_ci[1],

        "p_value": rr_ratio_p

    }

])

novelty_summary.to_csv(
    REPORTS / "experiment_novelty_summary.csv",
    index=False
)


# ============================================================
# 25. AUTOMATED VALIDATION
# ============================================================

checks = {

    "42,000 assigned customers": (
        len(users) == 42000
    ),

    "21,098 free-delivery users": (
        len(T) == 21098
    ),

    "20,902 control users": (
        len(C) == 20902
    ),

    "All 29,343 night orders included": (
        int(users["night_orders"].sum()) == 29343
    ),

    "15,754 free-delivery night orders": (
        int(T["night_orders"].sum()) == 15754
    ),

    "13,589 control night orders": (
        int(C["night_orders"].sum()) == 13589
    ),

    "Free delivery fee is zero": (
        np.isclose(
            night.loc[
                night["experiment_group"] == "free_delivery",
                "delivery_fee"
            ].mean(),
            0
        )
    ),

    "Control delivery fee is Rs 25": (
        np.isclose(
            night.loc[
                night["experiment_group"] == "control",
                "delivery_fee"
            ].mean(),
            25
        )
    ),

    "All 8 experiment weeks included": (
        len(weekly_summary) == 8
    ),

    "Complete user-week panel": (
        len(user_week) == 336000
    ),

    "Conversion confidence interval has 2 bounds": (
        len(conversion_ci) == 2
    ),

    "AOV permutation p-value is valid": (
        0 <= aov_permutation_p <= 1
    )

}

print("\n" + "=" * 75)
print("M4 AUTOMATED VALIDATION")
print("=" * 75)

for name, passed in checks.items():

    print(
        f"{'[PASS]' if passed else '[FAIL]'} {name}"
    )

if not all(checks.values()):

    raise ValueError(
        "One or more experiment validations failed."
    )


# ============================================================
# 26. EXPERIMENT ANALYSIS REPORT
# ============================================================

report = f"""
# ZIPTTO NIGHT OWL
# M4 - Experiment Analysis

## 1. Experiment design

Treatment: free_delivery
Control: control

Analysis follows intention-to-treat.

All assigned customers are included, including customers
who placed zero night orders.

Assigned customers:
- Free delivery: {len(T):,}
- Control: {len(C):,}

Night orders:
- Free delivery: {int(T['night_orders'].sum()):,}
- Control: {int(C['night_orders'].sum()):,}

## 2. Randomization checks

50:50 sample ratio p-value:
{srm_test.pvalue:.6f}

City balance p-value:
{city_chi.pvalue:.6f}

Pre-period balance results:
See experiment_preperiod_balance.csv.

## 3. Conversion

Free delivery:
{t_conversion * 100:.4f}%

Control:
{c_conversion * 100:.4f}%

Difference:
{conversion_difference_pp:.4f} percentage points

95% Newcombe confidence interval:
{conversion_ci[0]:.4f} to {conversion_ci[1]:.4f} percentage points

P-value:
{conversion_test[1]:.8g}

## 4. Night order frequency

Free delivery:
{t_frequency:.4f} orders per assigned user

Control:
{c_frequency:.4f}

Relative lift:
{frequency_lift * 100:.4f}%

95% bootstrap CI for frequency difference:
{frequency_ci[0]:.4f} to {frequency_ci[1]:.4f}

95% bootstrap CI for relative lift:
{frequency_lift_ci_pct[0]:.4f}% to {frequency_lift_ci_pct[1]:.4f}%

Welch test p-value:
{frequency_test.pvalue:.8g}

## 5. Average order value

Free delivery:
Rs {treatment_aov:.2f}

Control:
Rs {control_aov:.2f}

Difference:
Rs {aov_difference:.2f}

95% customer-cluster bootstrap CI:
Rs {aov_ci[0]:.2f} to Rs {aov_ci[1]:.2f}

Customer-level permutation p-value:
{aov_permutation_p:.8g}

AOV is conditional on customers who placed night orders.
It must not be interpreted as an unconditional
intention-to-treat outcome.

## 6. Contribution margin per assigned user

### Fully loaded

Free delivery:
Rs {t_full_cm:.2f}

Control:
Rs {c_full_cm:.2f}

Difference:
Rs {full_cm_difference:.2f}

95% bootstrap CI:
Rs {full_cm_ci[0]:.2f} to Rs {full_cm_ci[1]:.2f}

Welch test p-value:
{full_cm_test.pvalue:.8g}

### Variable contribution

Free delivery:
Rs {t_variable_cm:.2f}

Control:
Rs {c_variable_cm:.2f}

Difference:
Rs {variable_cm_difference:.2f}

95% bootstrap CI:
Rs {variable_cm_ci[0]:.2f} to Rs {variable_cm_ci[1]:.2f}

Welch test p-value:
{variable_cm_test.pvalue:.8g}

Variable contribution is the more direct promotion
economics comparison because it excludes allocated
fixed night-store overhead.

Fully loaded contribution includes allocated store
overhead and is an accounting view of the overall
operating economics.

## 7. Novelty effect

Week 1 treatment/control rate ratio:
{rr_1:.4f}

95% CI:
{rr_1_ci[0]:.4f} to {rr_1_ci[1]:.4f}

Week 1 p-value:
{poisson_model.pvalues['treatment']:.8g}

Week 8 treatment/control rate ratio:
{rr_8:.4f}

95% CI:
{rr_8_ci[0]:.4f} to {rr_8_ci[1]:.4f}

Week 8 p-value:
{rr_8_p:.8g}

Week 8 relative to Week 1:
{rr_ratio_8_vs_1:.4f}

95% CI:
{rr_ratio_ci[0]:.4f} to {rr_ratio_ci[1]:.4f}

Treatment-week interaction p-value:
{rr_ratio_p:.8g}

Model:
Poisson regression with customer-clustered robust
standard errors.

## 8. Statistical limitations

1. AOV is calculated among purchasers and is conditional
   on post-assignment behaviour.

2. Conversion and frequency use the complete assigned
   population.

3. Customer-level resampling is used to account for
   multiple orders from the same customer.

4. The AOV permutation test preserves assigned group sizes.

5. Fully loaded margin incorporates allocated fixed
   store-night costs. Variable margin is separately
   reported for direct promotion economics.

6. The novelty analysis covers eight weeks only.
   Longer-term behaviour requires more observation time.

7. Causal interpretation relies on valid random assignment
   and limited interference between customers.
"""

(
    REPORTS / "experiment_analysis.md"
).write_text(
    report.strip(),
    encoding="utf-8"
)


# ============================================================
# 27. FINAL DELIVERABLES
# ============================================================

print("\n" + "=" * 75)
print("M4 DELIVERABLES GENERATED")
print("=" * 75)

output_files = [

    "experiment_group_summary.csv",

    "experiment_randomization_checks.csv",

    "experiment_preperiod_balance.csv",

    "experiment_inference.csv",

    "experiment_weekly_effect.csv",

    "experiment_novelty_model.csv",

    "experiment_novelty_summary.csv",

    "experiment_analysis.md"

]

for filename in output_files:

    print(
        f"reports/{filename}"
    )

print("\nAOV permutation iterations:", PERMUTATION_REPS)

print("\nALL EXPERIMENT ANALYSES COMPLETED.")

print("=" * 75)
