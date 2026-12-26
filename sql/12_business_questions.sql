
-- =========================================================
-- Q1: How many delivered orders are there after cleaning?
-- =========================================================

SELECT
            COUNT(*) AS cleaned_delivered_orders
        FROM clean_delivered;



-- =========================================================
-- Q2: What is net GMV by city since launch, ranked?
-- =========================================================

SELECT
            city_clean AS city,
            COUNT(*) AS delivered_orders,
            ROUND(SUM(gmv), 2) AS gross_gmv,
            ROUND(SUM(refund_gmv), 2) AS refunded_gmv,
            ROUND(SUM(net_gmv), 2) AS net_gmv
        FROM since_launch
        GROUP BY city_clean
        ORDER BY net_gmv DESC;



-- =========================================================
-- Q3: What share of orders since launch are night orders?
-- =========================================================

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



-- =========================================================
-- Q4: What is the AOV of night and day orders?
-- =========================================================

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



-- =========================================================
-- Q5: What is the on-time percentage for night and day?
-- =========================================================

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



-- =========================================================
-- Q6: What is contribution margin per order for night and day?
-- =========================================================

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



-- =========================================================
-- Q7: Which city has the most negative night contribution margin?
-- =========================================================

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



-- =========================================================
-- Q8: What percentage of night customers placed two or more orders?
-- =========================================================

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



-- =========================================================
-- Q9: What is the refund rate for night and day orders?
-- =========================================================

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



-- =========================================================
-- Q10: How many duplicate order rows were removed?
-- =========================================================

SELECT
            COUNT(*) - COUNT(DISTINCT order_id)
                AS duplicate_order_rows_removed
        FROM raw_orders;



-- =========================================================
-- Q11: How many raw rows have timestamps in UTC?
-- =========================================================

SELECT
            COUNT(*) FILTER (
                WHERE RIGHT(created_at, 1) = 'Z'
            ) AS raw_utc_timestamp_rows
        FROM raw_orders;



-- =========================================================
-- Q12: How many night orders per assigned user in each experiment group?
-- =========================================================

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

