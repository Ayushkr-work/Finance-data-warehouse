-- 1) JOIN + GROUP BY: spend by category
SELECT c.category, SUM(f.amount) AS total_spend
FROM fact_transactions f JOIN dim_category c ON c.category = f.category
WHERE f.type='expense' GROUP BY c.category ORDER BY total_spend DESC;
-- 2) GROUP BY + HAVING: big categories only
SELECT category, SUM(amount) AS total_spend FROM fact_transactions
WHERE type='expense' GROUP BY category HAVING SUM(amount) > 1000 ORDER BY total_spend DESC;
-- 3) CTE + LAG: monthly income/expense/savings and expense change
WITH monthly AS (
  SELECT month,
         SUM(CASE WHEN type='income' THEN amount ELSE 0 END) AS income,
         SUM(CASE WHEN type='expense' THEN amount ELSE 0 END) AS expense
  FROM fact_transactions GROUP BY month)
SELECT month, income, expense, income-expense AS savings,
       expense - LAG(expense) OVER (ORDER BY month) AS expense_change
FROM monthly ORDER BY month;
-- 4) Window ROW_NUMBER: top expense category per month
WITH ranked AS (
  SELECT month, category, SUM(amount) AS spend,
         ROW_NUMBER() OVER (PARTITION BY month ORDER BY SUM(amount) DESC) AS rn
  FROM fact_transactions WHERE type='expense' GROUP BY month, category)
SELECT month, category, spend FROM ranked WHERE rn=1 ORDER BY month;
-- 5) Window running total: cumulative savings
WITH monthly AS (SELECT month, SUM(signed_amount) AS net FROM fact_transactions GROUP BY month)
SELECT month, net, SUM(net) OVER (ORDER BY month) AS running_savings FROM monthly ORDER BY month;
