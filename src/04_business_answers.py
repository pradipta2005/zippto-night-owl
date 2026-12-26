
"""
ZIPTTO NIGHT OWL
M3 - 12 BUSINESS QUESTIONS (20 MARKS)

Uses DuckDB SQL to calculate all 12 answers.
Saves every answer together with its exact SQL query.
"""

from pathlib import Path
import duckdb
import json
import math


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE = Path(__file__).resolve().parents[1]

RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"
REPORTS = BASE / "reports"
SQL_DIR = BASE / "sql"

REPORTS.mkdir(exist_ok=True)
SQL_DIR.mkdir(exist_ok=True)

DELIVERED_FILE = (
    PROCESSED / "orders_cleaned_delivered.csv"
)

ECONOMICS_FILE = (
    PROCESSED / "orders_since_launch_economics.parquet"
)

RAW_ORDERS_FILE = RAW / "orders.csv"
ASSIGNMENT_FILE = RAW / "experiment_assignment.csv"


# ============================================================
# 2. CONNECT TO DUCKDB
# ============================================================

con = duckdb.connect()

def sql_path(path):
    return path.as_posix().replace("'", "''")


# Register all required datasets as SQL views.

con.execute(f"""
    CREATE VIEW clean_delivered AS
    SELECT *
    FROM read_csv_auto(
        '{sql_path(DELIVERED_FILE)}',
        header = true
    )
""")

con.execute(f"""
    CREATE VIEW since_launch AS
    SELECT *
    FROM read_parquet(
        '{sql_path(ECONOMICS_FILE)}'
    )
""")

con.execute(f"""
    CREATE VIEW raw_orders AS
    SELECT *
    FROM read_csv_auto(
    	'{sql_path(RAW_ORDERS_FILE)}',
   	 header = true,
    	all_varchar = true
    )
""")

con.execute(f"""
    CREATE VIEW experiment_assignment AS
    SELECT *
    FROM read_csv_auto(
        '{sql_path(ASSIGNMENT_FILE)}',
        header = true
    )
""")


# ============================================================
# 3. DEFINE ALL 12 QUESTIONS AND THEIR SQL QUERIES
# ============================================================

queries = {

    # --------------------------------------------------------
    # Q1: CLEANED DELIVERED ORDERS - ALL 16 WEEKS
    # --------------------------------------------------------

    "Q1": (
        "How many delivered orders are there after cleaning?",
        """
        SELECT
            COUNT(*) AS cleaned_delivered_orders
        FROM clean_delivered;
        """
    ),

    # --------------------------------------------------------
    # Q2: NET GMV BY CITY SINCE LAUNCH
    # --------------------------------------------------------

    "Q2": (
        "What is net GMV by city since launch, ranked?",
        """
        SELECT
            city_clean AS city,
            COUNT(*) AS delivered_orders,
            ROUND(SUM(gmv), 2) AS gross_gmv,
            ROUND(SUM(refund_gmv), 2) AS refunded_gmv,
            ROUND(SUM(net_gmv), 2) AS net_gmv
        FROM since_launch
        GROUP BY city_clean
        ORDER BY net_gmv DESC;
        """
    ),

    # --------------------------------------------------------
    # Q3: NIGHT ORDER SHARE
    # --------------------------------------------------------

    "Q3": (
        "What share of orders since launch are night orders?",
        """
        SELECT
            COUNT(*) FILTER (WHERE is_night) AS night_orders,
            COUNT(*) AS total_orders,
            ROUND(
                100.0 *
                COUNT(*) FILTER (WHERE is_night)
                / COUNT(*),
                2
            ) AS night_order_share_pct
        FROM since_launch;
        """
    ),

    # --------------------------------------------------------
    # Q4: AVERAGE ORDER VALUE
    # --------------------------------------------------------

    "Q4": (
        "What is the AOV of night and day orders?",
        """
        SELECT
            CASE
                WHEN is_night THEN 'Night'
                ELSE 'Day'
            END AS period,
            COUNT(*) AS orders,
            ROUND(AVG(gmv), 2) AS average_order_value,
            ROUND(SUM(gmv), 2) AS total_gmv
        FROM since_launch
        GROUP BY is_night
        ORDER BY is_night;
        """
    ),

    # --------------------------------------------------------
    # Q5: ON-TIME DELIVERY PERCENTAGE
    # --------------------------------------------------------

    "Q5": (
        "What is the on-time percentage for night and day?",
        """
        SELECT
            CASE
                WHEN is_night THEN 'Night'
                ELSE 'Day'
            END AS period,
            COUNT(*) FILTER (
                WHERE delivered_minutes <= promised_minutes
            ) AS on_time_orders,
            COUNT(*) AS total_delivered_orders,
            ROUND(
                100.0 *
                COUNT(*) FILTER (
                    WHERE delivered_minutes <= promised_minutes
                )
                / COUNT(*),
                2
            ) AS on_time_pct
        FROM since_launch
        GROUP BY is_night
        ORDER BY is_night;
        """
    ),

    # --------------------------------------------------------
    # Q6: CONTRIBUTION MARGIN PER ORDER
    # --------------------------------------------------------

    "Q6": (
        "What is contribution margin per order for night and day?",
        """
        SELECT
            CASE
                WHEN is_night THEN 'Night'
                ELSE 'Day'
            END AS period,
            COUNT(*) AS orders,
            ROUND(SUM(net_revenue), 2) AS net_revenue,
            ROUND(SUM(rider_cost), 2) AS rider_cost,
            ROUND(SUM(packaging_cost), 2) AS packaging_cost,
            ROUND(SUM(night_store_cost), 2) AS night_store_cost,
            ROUND(SUM(contribution_margin), 2) AS total_margin,
            ROUND(AVG(contribution_margin), 2) AS margin_per_order
        FROM since_launch
        GROUP BY is_night
        ORDER BY is_night;
        """
    ),

    # --------------------------------------------------------
    # Q7: MOST NEGATIVE NIGHT CITY
    # --------------------------------------------------------

    "Q7": (
        "Which city has the most negative night contribution margin?",
        """
        SELECT
            city_clean AS city,
            COUNT(*) AS night_orders,
            ROUND(SUM(contribution_margin), 2) AS total_night_margin,
            ROUND(AVG(contribution_margin), 2)
                AS margin_per_night_order
        FROM since_launch
        WHERE is_night = TRUE
        GROUP BY city_clean
        ORDER BY margin_per_night_order ASC
        LIMIT 1;
        """
    ),

    # --------------------------------------------------------
    # Q8: NIGHT REPEAT RATE
    # --------------------------------------------------------

    "Q8": (
        "What percentage of night customers placed two or more orders?",
        """
        WITH customer_night_orders AS (
            SELECT
                customer_id,
                COUNT(*) AS night_orders
            FROM since_launch
            WHERE is_night = TRUE
            GROUP BY customer_id
        )

        SELECT
            COUNT(*) AS night_customers,
            COUNT(*) FILTER (
                WHERE night_orders >= 2
            ) AS repeat_customers,
            ROUND(
                100.0 *
                COUNT(*) FILTER (
                    WHERE night_orders >= 2
                )
                / COUNT(*),
                2
            ) AS night_repeat_rate_pct
        FROM customer_night_orders;
        """
    ),

    # --------------------------------------------------------
    # Q9: REFUND RATE
    # --------------------------------------------------------

    "Q9": (
        "What is the refund rate for night and day orders?",
        """
        SELECT
            CASE
                WHEN is_night THEN 'Night'
                ELSE 'Day'
            END AS period,
            ROUND(SUM(gmv), 2) AS gross_gmv,
            ROUND(SUM(refund_gmv), 2) AS refunded_gmv,
            ROUND(
                100.0 * SUM(refund_gmv)
                / NULLIF(SUM(gmv), 0),
                2
            ) AS refund_rate_pct
        FROM since_launch
        GROUP BY is_night
        ORDER BY is_night;
        """
    ),

    # --------------------------------------------------------
    # Q10: DUPLICATE ORDER ROWS REMOVED
    # --------------------------------------------------------

    "Q10": (
        "How many duplicate order rows were removed?",
        """
        SELECT
            COUNT(*) - COUNT(DISTINCT order_id)
                AS duplicate_order_rows_removed
        FROM raw_orders;
        """
    ),

    # --------------------------------------------------------
    # Q11: RAW UTC TIMESTAMP ROWS
    # --------------------------------------------------------

    "Q11": (
        "How many raw rows have timestamps in UTC?",
        """
        SELECT
            COUNT(*) FILTER (
                WHERE RIGHT(created_at, 1) = 'Z'
            ) AS raw_utc_timestamp_rows
        FROM raw_orders;
        """
    ),

    # --------------------------------------------------------
    # Q12: EXPERIMENT NIGHT ORDERS PER ASSIGNED USER
    # --------------------------------------------------------

    "Q12": (
        "How many night orders per assigned user in each experiment group?",
        """
        WITH user_night_orders AS (
            SELECT
                a.customer_id,
                a.experiment_group,
                COUNT(o.order_id) AS night_orders
            FROM experiment_assignment a
            LEFT JOIN since_launch o
                ON a.customer_id = o.customer_id
                AND o.is_night = TRUE
            GROUP BY
                a.customer_id,
                a.experiment_group
        ),

        group_summary AS (
            SELECT
                experiment_group,
                COUNT(*) AS assigned_users,
                SUM(night_orders) AS night_orders,
                AVG(night_orders) AS orders_per_assigned_user
            FROM user_night_orders
            GROUP BY experiment_group
        )

        SELECT
            experiment_group,
            assigned_users,
            night_orders,
            ROUND(orders_per_assigned_user, 4)
                AS night_orders_per_assigned_user,

            ROUND(
                100.0 * (
                    orders_per_assigned_user /
                    NULLIF(
                        (
                            SELECT orders_per_assigned_user
                            FROM group_summary
                            WHERE experiment_group = 'control'
                        ),
                        0
                    ) - 1
                ),
                2
            ) AS lift_vs_control_pct

        FROM group_summary
        ORDER BY experiment_group;
        """
    )
}


# ============================================================
# 4. EXECUTE EACH SQL QUERY
# ============================================================

answer_records = []
sql_document = []

print("\n" + "=" * 75)
print("ZIPTTO NIGHT OWL - 12 BUSINESS QUESTIONS")
print("=" * 75)

results = {}

for question_id, (question, query) in queries.items():

    print("\n" + "-" * 75)
    print(question_id, "-", question)
    print("-" * 75)

    result_df = con.execute(query).fetchdf()

    results[question_id] = result_df

    print(result_df.to_string(index=False))

    result_json = json.dumps(
        result_df.to_dict(orient="records"),
        default=str
    )

    answer_records.append({
        "question_id": question_id,
        "question": question,
        "answer": result_json,
        "sql_query": query.strip()
    })

    sql_document.append(
        f"""
-- =========================================================
-- {question_id}: {question}
-- =========================================================

{query.strip()}

"""
    )


# ============================================================
# 5. SAVE ANSWERS AND SQL QUERIES
# ============================================================

import pandas as pd

answer_df = pd.DataFrame(answer_records)

answer_df.to_csv(
    REPORTS / "12_business_answers.csv",
    index=False
)

(SQL_DIR / "12_business_questions.sql").write_text(
    "\n".join(sql_document),
    encoding="utf-8"
)

# Create a human-readable Markdown report.

markdown = [
    "# ZIPTTO NIGHT OWL",
    "# 12 Business Questions - Answers and SQL",
    "",
    "All results are calculated from cleaned delivered orders.",
    "Timezone: IST. Launch date: 28 September 2026.",
    ""
]

for question_id, (question, query) in queries.items():

    markdown.append(f"## {question_id}: {question}")
    markdown.append("")

    markdown.append("**Answer:**")
    markdown.append("")

    markdown.append(
        results[question_id].to_string(index=False)
    )

    markdown.append("")
    markdown.append("**SQL Query:**")
    markdown.append("")
    markdown.append("```sql")
    markdown.append(query.strip())
    markdown.append("```")
    markdown.append("")

(REPORTS / "12_business_answers.md").write_text(
    "\n".join(markdown),
    encoding="utf-8"
)


# ============================================================
# 6. VALIDATE IMPORTANT ANSWERS
# ============================================================

def scalar(question_id, column):
    return results[question_id].iloc[0][column]


checks = {
    "Q1 delivered orders": (
        int(scalar("Q1", "cleaned_delivered_orders")) == 316981
    ),

    "Q3 night orders": (
        int(scalar("Q3", "night_orders")) == 29343
    ),

    "Q3 total orders": (
        int(scalar("Q3", "total_orders")) == 173726
    ),

    "Q7 most negative city is Hyderabad": (
        scalar("Q7", "city") == "Hyderabad"
    ),

    "Q10 duplicate rows": (
        int(scalar("Q10", "duplicate_order_rows_removed")) == 3702
    ),

    "Q11 UTC timestamp rows": (
        int(scalar("Q11", "raw_utc_timestamp_rows")) == 102224
    )
}

q6 = results["Q6"]

night_cm = float(
    q6.loc[q6["period"] == "Night", "margin_per_order"].iloc[0]
)

day_cm = float(
    q6.loc[q6["period"] == "Day", "margin_per_order"].iloc[0]
)

checks["Q6 night contribution margin"] = (
    math.isclose(night_cm, -21.52, abs_tol=0.02)
)

checks["Q6 day contribution margin"] = (
    math.isclose(day_cm, 97.17, abs_tol=0.02)
)

print("\n" + "=" * 75)
print("M3 VALIDATION")
print("=" * 75)

for name, passed in checks.items():
    print(
        f"{'[PASS]' if passed else '[FAIL]'} {name}"
    )

if not all(checks.values()):
    raise ValueError(
        "One or more business answer checks failed."
    )

print("\nFiles generated:")
print("reports/12_business_answers.csv")
print("reports/12_business_answers.md")
print("sql/12_business_questions.sql")

print("\nALL 12 BUSINESS QUESTIONS COMPLETED.")
print("=" * 75)

con.close()
