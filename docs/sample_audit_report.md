#Sample pipeline audit and quarantine report
During initial ingestion of `data/daily_transactions.csv` (`2461` rows),the pipeline inserted `2450` valid transactions and quarantined `11` anomalous rows into `rejected_transactions` without halting execution:

```text
PS C:\Users\Admin\Documents\GitHub\smart-expense-pipeline> python src/ingest.py
Run #1 Complete | Read: 2461 | Inserted: 2450 | Quarantined: 11 | Net Cashflow: 1087056.82
PS C:\Users\Admin\Documents\GitHub\smart-expense-pipeline> python src/ingest.py
Run #2 Complete | Read: 2461 | Inserted: 0 | Quarantined: 2461 | Net Cashflow: 0.00
PS C:\Users\Admin\Documents\GitHub\smart-expense-pipeline> python -c "import sqlite3; conn=sqlite3.connect('expense_tracker.db'); rows=conn.execute('select reject_id,error_reason,raw_row_data from rejected_transactions where run_id=1').fetchall(); print(f'Total run 1 rejects:{len(rows)}\n'); [print(f'#{r[0]}|Reason: {r[1]}\n  Data:{r[2]}\n')for r in rows]"
Total run 1 rejects:11

#1|Reason: UNIQUE constraint failed: transactions.tx_hash
  Data:{"Date": "1/12/2017", "Mode": "Saving Bank account 1", "Category": "Recurring Deposit", "Subcategory": "", "Note": "", "Amount": "1000", "Income/Expense": "Transfer-Out", "Currency": "INR"}

#2|Reason: UNIQUE constraint failed: transactions.tx_hash
  Data:{"Date": "1/11/2017", "Mode": "Saving Bank account 1", "Category": "Recurring Deposit", "Subcategory": "", "Note": "", "Amount": "1000", "Income/Expense": "Transfer-Out", "Currency": "INR"}

#3|Reason: UNIQUE constraint failed: transactions.tx_hash
  Data:{"Date": "1/10/2017", "Mode": "Saving Bank account 1", "Category": "Recurring Deposit", "Subcategory": "", "Note": "", "Amount": "1000", "Income/Expense": "Transfer-Out", "Currency": "INR"}

#4|Reason: UNIQUE constraint failed: transactions.tx_hash
  Data:{"Date": "1/9/2017", "Mode": "Saving Bank account 1", "Category": "Recurring Deposit", "Subcategory": "", "Note": "", "Amount": "1000", "Income/Expense": "Transfer-Out", "Currency": "INR"}

#5|Reason: UNIQUE constraint failed: transactions.tx_hash
  Data:{"Date": "1/8/2017", "Mode": "Saving Bank account 1", "Category": "Recurring Deposit", "Subcategory": "", "Note": "", "Amount": "1000", "Income/Expense": "Transfer-Out", "Currency": "INR"}

#6|Reason: UNIQUE constraint failed: transactions.tx_hash
  Data:{"Date": "1/7/2017", "Mode": "Saving Bank account 1", "Category": "Recurring Deposit", "Subcategory": "", "Note": "", "Amount": "1000", "Income/Expense": "Transfer-Out", "Currency": "INR"}

#7|Reason: UNIQUE constraint failed: transactions.tx_hash
  Data:{"Date": "18/05/2017 11:06:06", "Mode": "Cash", "Category": "Food", "Subcategory": "Tea", "Note": "", "Amount": "10", "Income/Expense": "Expense", "Currency": "INR"}

#8|Reason: UNIQUE constraint failed: transactions.tx_hash
  Data:{"Date": "12/5/2017", "Mode": "Cash", "Category": "Food", "Subcategory": "Tea", "Note": "", "Amount": "10", "Income/Expense": "Expense", "Currency": "INR"}

#9|Reason: UNIQUE constraint failed: transactions.tx_hash
  Data:{"Date": "29/01/2017 19:22:36", "Mode": "Cash", "Category": "Transportation", "Subcategory": "auto", "Note": "within city", "Amount": "30", "Income/Expense": "Expense", "Currency": "INR"}

#10|Reason: UNIQUE constraint failed: transactions.tx_hash
  Data:{"Date": "10/11/2016", "Mode": "Saving Bank account 1", "Category": "Investment", "Subcategory": "Mutual fund", "Note": "", "Amount": "1000", "Income/Expense": "Expense", "Currency": "INR"}

#11|Reason: UNIQUE constraint failed: transactions.tx_hash
  Data:{"Date": "10/10/2016", "Mode": "Saving Bank account 1", "Category": "Investment", "Subcategory": "Mutual fund", "Note": "", "Amount": "1000", "Income/Expense": "Expense", "Currency": "INR"}
  ```