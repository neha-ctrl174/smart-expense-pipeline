-- 1. Monthly Cashflow Summary (Excludes internal 'Transfer-Out' rows!)
CREATE VIEW IF NOT EXISTS vw_monthly_cashflow AS
SELECT 
    strftime('%Y-%m', tx_date) AS month,
    ROUND(SUM(CASE WHEN tx_type = 'Income' THEN amount ELSE 0 END), 2) AS total_income,
    ROUND(SUM(CASE WHEN tx_type = 'Expense' THEN amount ELSE 0 END), 2) AS total_expense,
    ROUND(SUM(CASE WHEN tx_type = 'Income' THEN amount WHEN tx_type = 'Expense' THEN -amount ELSE 0 END), 2) AS net_savings
FROM transactions
GROUP BY strftime('%Y-%m', tx_date)
ORDER BY month DESC;

-- 2. Top Spending Categories (Joins transactions with categories lookup table)
CREATE VIEW IF NOT EXISTS vw_category_spend AS
SELECT 
    c.category_name,
    COUNT(t.transaction_id) AS tx_count,
    ROUND(SUM(t.amount), 2) AS total_spent,
    ROUND(AVG(t.amount), 2) AS avg_tx_amount
FROM transactions t
JOIN categories c ON t.category_id = c.category_id
WHERE t.tx_type = 'Expense'
GROUP BY c.category_name
ORDER BY total_spent DESC;

-- 3. Payment Mode Breakdown (Joins transactions with accounts lookup table)
CREATE VIEW IF NOT EXISTS vw_payment_mode_summary AS
SELECT 
    a.account_name,
    a.payment_channel,
    COUNT(t.transaction_id) AS tx_count,
    ROUND(SUM(t.amount), 2) AS total_volume
FROM transactions t
JOIN accounts a ON t.account_id = a.account_id
WHERE t.tx_type = 'Expense'
GROUP BY a.account_name, a.payment_channel
ORDER BY total_volume DESC;

-- 4. Uses a Window Function to flag transactions > 3x category average
CREATE VIEW IF NOT EXISTS vw_unusual_expenses AS
WITH category_stats AS (
    SELECT 
        t.transaction_id,
        t.tx_date,
        c.category_name,
        t.clean_merchant,
        t.amount,
        AVG(t.amount) OVER (PARTITION BY c.category_name) AS cat_avg
    FROM transactions t
    JOIN categories c ON t.category_id = c.category_id
    WHERE t.tx_type = 'Expense'
)
SELECT 
    tx_date,
    category_name,
    clean_merchant,
    ROUND(amount, 2) AS amount,
    ROUND(cat_avg, 2) AS category_avg
FROM category_stats
WHERE amount > (cat_avg * 3) AND amount > 500
ORDER BY amount DESC;