CREATE DATABASE IF NOT EXISTS finance_dw; USE finance_dw;
CREATE TABLE dim_category (category VARCHAR(80) PRIMARY KEY);
CREATE TABLE dim_date (date DATE PRIMARY KEY, month CHAR(7), year INT, month_num INT);
CREATE TABLE fact_transactions (
  txn_id INT PRIMARY KEY, date DATE, category VARCHAR(80), type VARCHAR(10),
  amount DECIMAL(12,2), wallet VARCHAR(30), month CHAR(7), signed_amount DECIMAL(12,2),
  FOREIGN KEY (category) REFERENCES dim_category(category),
  FOREIGN KEY (date) REFERENCES dim_date(date));
