-- Setup valid lookup rows first
INSERT INTO accounts (account_name, payment_channel) VALUES ('Saving Bank account 1', 'Bank/UPI');
INSERT INTO categories (category_name, subcategory_name) VALUES ('Food', 'Snacks');

-- TEST 1: Valid transaction (Should SUCCEED)
INSERT INTO transactions (tx_hash, tx_date, account_id, category_id, clean_merchant, raw_note, amount, tx_type)
VALUES ('hash_001', '2026-12-19', 1, 1, 'Swiggy', 'UPI/438291/SWIGGY/OKICICI', 250.00, 'Expense');

-- TEST 2: Duplicate tx_hash (Should FAIL with UNIQUE constraint error)
INSERT INTO transactions (tx_hash, tx_date, account_id, category_id, clean_merchant, raw_note, amount, tx_type)
VALUES ('hash_001', '2026-12-19', 1, 1, 'Swiggy', 'UPI/438291/SWIGGY/OKICICI', 250.00, 'Expense');

-- TEST 3: Negative amount (Should FAIL with CHECK constraint error)
INSERT INTO transactions (tx_hash, tx_date, account_id, category_id, clean_merchant, raw_note, amount, tx_type)
VALUES ('hash_002', '2026-12-19', 1, 1, 'Zomato', 'Lunch order', -150.00, 'Expense');

-- TEST 4: Invalid tx_type typo (Should FAIL with CHECK constraint error)
INSERT INTO transactions (tx_hash, tx_date, account_id, category_id, clean_merchant, raw_note, amount, tx_type)
VALUES ('hash_003', '2026-12-19', 1, 1, 'Metro', 'Ticket', 40.00, 'Expnse');