# End-to-End Pipeline Data Flow

This document maps how raw CSV rows move through extraction, standardization, idempotency hashing, validation routing, and audit reconciliation.

## Pipeline Architecture Flowchart

```mermaid
flowchart TD
    A[Raw CSV Input] --> B[Create Audit Run Entry in pipeline_audit_log]
    B --> C[Read Row by Row]
    C --> D[Transform & Clean: Date to YYYY-MM-DD, Parse Merchant/UPI, Fallback Defaults]
    D --> E{Valid Date, Amount > 0, and Valid tx_type?}
    E -- No --> F[Route to rejected_transactions with error_reason]
    E -- Yes --> G[Generate Deterministic SHA-256 tx_hash]
    G --> H[Lookup or Insert account_id & category_id]
    H --> I[Attempt Insert into transactions]
    I -- Duplicate tx_hash Error --> F
    I -- Success --> J[Update Cashflow Totals]
    F --> K{More Rows?}
    J --> K
    K -- Yes --> C
    K -- No --> L[Finalize pipeline_audit_log Summary]
```

## Stage-by-Stage Responsibilities
1. **Extract & Initialize Audit:** Opens the target `.csv` file and creates a new `run_id` in `pipeline_audit_log` before processing begins.
2. **Standardize & Clean:**
   - Converts mixed dates (`DD/MM/YYYY HH:MM:SS` or `DD/MM/YYYY`) into ISO `YYYY-MM-DD`.
   - Extracts clean merchant names from both manual notes and raw bank/UPI strings (`UPI/12345/MERCHANT/BANK`).
   - Applies safe fallbacks when optional text fields (`Note`, `Subcategory`) are empty so valid expenses are never lost.
3. **Validate & Quarantine (Dead-Letter Queue):** Any row failing domain checks (malformed date, `amount <= 0`, invalid `tx_type`) or triggering a `UNIQUE` `tx_hash` conflict is routed to `rejected_transactions` with an explicit `error_reason` rather than crashing the script.
4. **Reconcile & Close Audit:** Updates `pipeline_audit_log` with `rows_read`, `rows_inserted`, `rows_quarantined`, and net cashflow (`Income - Expense`, excluding internal `Transfer-Out` records).
