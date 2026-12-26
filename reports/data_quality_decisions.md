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