"""Finance Data Warehouse: CSV -> pandas clean -> SQLite star schema -> summary CSVs.
Sample transactions only."""
import sqlite3
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).parent
def main():
    df = pd.read_csv(ROOT / "data/sample_transactions.csv")
    raw = len(df)
    df = df.drop_duplicates(subset=["txn_id"])
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
    df["month"] = df["date"].dt.strftime("%Y-%m")
    df["signed_amount"] = df.apply(lambda r: r.amount if r.type == "income" else -r.amount, axis=1)
    dim_date = df[["date", "month"]].drop_duplicates().assign(
        year=lambda d: d.date.dt.year, month_num=lambda d: d.date.dt.month)
    conn = sqlite3.connect(ROOT / "finance.db")
    df.to_sql("fact_transactions", conn, if_exists="replace", index=False)
    dim_date.to_sql("dim_date", conn, if_exists="replace", index=False)
    pd.DataFrame({"category": sorted(df.category.unique())}).to_sql("dim_category", conn, if_exists="replace", index=False)
    out = ROOT / "output"; out.mkdir(exist_ok=True)
    queries = {
      "monthly_summary": """WITH monthly AS (
                              SELECT month,
                                     SUM(CASE WHEN type='income' THEN amount ELSE 0 END) AS income,
                                     SUM(CASE WHEN type='expense' THEN amount ELSE 0 END) AS expense
                              FROM fact_transactions GROUP BY month)
                            SELECT month, income, expense, income-expense AS savings,
                                   LAG(expense) OVER (ORDER BY month) AS prev_month_expense,
                                   expense - LAG(expense) OVER (ORDER BY month) AS expense_change
                            FROM monthly ORDER BY month""",
      "category_spend": """SELECT category, COUNT(*) AS txns, SUM(amount) AS total_spend
                           FROM fact_transactions WHERE type='expense'
                           GROUP BY category HAVING SUM(amount) > 1000 ORDER BY total_spend DESC""",
      "top_category_per_month": """WITH ranked AS (
                                     SELECT month, category, SUM(amount) AS spend,
                                            ROW_NUMBER() OVER (PARTITION BY month ORDER BY SUM(amount) DESC) AS rn
                                     FROM fact_transactions WHERE type='expense'
                                     GROUP BY month, category)
                                   SELECT month, category, spend FROM ranked WHERE rn=1 ORDER BY month""",
      "running_savings": """WITH monthly AS (
                              SELECT month, SUM(signed_amount) AS net FROM fact_transactions GROUP BY month)
                            SELECT month, net, SUM(net) OVER (ORDER BY month) AS running_savings
                            FROM monthly ORDER BY month""",
    }
    for name, q in queries.items():
        pd.read_sql(q, conn).to_csv(out / f"{name}.csv", index=False)
    conn.close()
    print(f"raw={raw} clean_fact_transactions={len(df)} outputs={list(queries)}")
if __name__ == "__main__":
    main()
