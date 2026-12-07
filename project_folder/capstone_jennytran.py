"""
ISM2411 Capstone — Accounting Analysis
Author: Jenny Tran
Date:   Dec 6, 2026

Business Questions:
  1. How many of each payment term gets paid late?
  2. Which departments spend the most and which spends the least?
  3. Does spending jump at the start or end of the year?
"""

import pandas as pd
import matplotlib.pyplot as plt

# ── 1. LOAD ───────────────────────────────────────────────────
DATA_FILE = "data/capstone_retail.csv"   # ← your dataset's file
df = pd.read_csv('data/capstone_accounting.csv')
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# ── 2. CLEAN ──────────────────────────────────────────────────
# Document every decision with a comment explaining WHY.

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Drop rows missing essential identifiers
# Reason: cannot attribute invoice amount without an invoice date
df = df.dropna(subset=["invoice_date"])

# Parse invoice_date — coerce bad dates to NaT
df["invoice_date"] = pd.to_datetime(df["invoice_date"], errors="coerce")

# Fix amount: strip "$" and ",", convert to float
df["amount"] = df["amount"].str.replace("$", "", regex=False)
df["amount"] = df["amount"].str.replace(",", "", regex=False).astype(float)

# Exclude credit memos (negative amount)
# Reason: questions focus on debit; returns analyzed separately
df = df[df["amount"] >= 0]

# Fix expense_category typos: case and spaces first, then the misspellings
# that value_counts() shows
df["expense_category"] = df["expense_category"].str.strip().str.title()
df["expense_category"] = df["expense_category"].replace(
    {"Office Suplies": "Office Supplies", "Sofware": "Software"}
)

# Remove duplicates
df = df.drop_duplicates()
print("Clean shape:", df.shape)

# ── 3. DERIVED COLUMNS ────────────────────────────────────────
df["month"] = df["invoice_date"].dt.month_name()

# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────
print("\nDescriptive stats (clean):")
print(df.describe())
print("\nInvoice total by vendor:")
print(df.groupby("vendor")["amount"].sum().sort_values(ascending=False))

print('\n')

# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# How many of each payment term gets paid late? (Late means days_to_pay is more than the terms allow.)

# Filter late payments for each term
late_payments_net60 = df[(df['payment_terms'] == 'Net 60') & (df['days_to_pay'] > 60.0)]
late_payments_net30 = df[(df['payment_terms'] == 'Net 30') & (df['days_to_pay'] > 30.0)]
late_payments_net15 = df[(df['payment_terms'] == 'Net 15') & (df['days_to_pay'] > 15.0)]

total_late_payments = pd.concat([late_payments_net60, late_payments_net30, late_payments_net15])

# Calculate number of late payments each term
total_late_payments = total_late_payments.groupby('payment_terms')['days_to_pay'].count().reset_index()

# Calculating percentage of payments that are late for each term
total_payments = df['days_to_pay'].count()
total_late_payments['percentage_payments_late'] = (total_late_payments['days_to_pay'] / total_payments) * 100
print(total_late_payments)

# Plot on bar chart to compare categorical data (payment terms)
plt.figure(figsize=(6, 5))
bars = plt.bar(total_late_payments['payment_terms'], total_late_payments['days_to_pay'], color='firebrick')
plt.bar_label(bars)
plt.title('Number of Late Payments by Term', fontsize=14, fontweight='bold')
plt.xlabel('Payment Terms')
plt.ylabel('Number of Late Payments')
plt.tight_layout()
plt.savefig('charts/q1_late_payments_by_term.png', dpi=150)

# Net 15 has 749, Net 30 has 632, and Net 60 has 254. Net 15 has the most amount of late payments.

print('\n')

# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# Which department spends the most and which spends the least?

# Organize invoice amount by department
amount_by_department = df.groupby('department')['amount'].sum().reset_index()
amount_by_department = amount_by_department.sort_values('amount', ascending=False)

# Calculate percentage of total amount by department
total_amount = df['amount'].sum()
amount_by_department['percentage_of_total'] = (amount_by_department['amount'] / total_amount) * 100
print(amount_by_department)

# Plot on bar chart to show comparison between categorical data (departments)
plt.figure(figsize=(10, 5))
bars = plt.bar(amount_by_department['department'], amount_by_department['amount'], color='turquoise')
plt.bar_label(bars)
plt.title('Invoice amount by Department', fontsize=14, fontweight='bold')
plt.xlabel('Department')
plt.ylabel('Total invoice amount ($)')
plt.ticklabel_format(style='plain', axis='y', useOffset=False)
plt.tight_layout()
plt.savefig('charts/q2_invoice_amount_by_department.png', dpi=150)

# Information Technology spends the most with $4,962,424.96 while Human Resources spends the least with $1,797,180.26.

print('\n')

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# Does spending jump at the start or end of the year?

# Organize invoice amount by only month
amount_by_month = df.groupby('month')['amount'].sum().reset_index()
amount_by_month = amount_by_month.sort_values('amount', ascending=False)
print(amount_by_month)

# Organize invoice amount by invoice_date (day, month, and year)
amount_by_date = df.groupby('invoice_date')['amount'].sum().reset_index()

# Plot on line chart to show spending over time
plt.figure(figsize=(12, 4))
plt.plot(amount_by_date['invoice_date'], amount_by_date['amount'], color='darkblue', linewidth=1)
plt.title('Invoice Amount by Date Trend', fontsize=14, fontweight='bold')
plt.xlabel('Invoice Date (year-month)')
plt.ylabel('Invoice Amount ($)')
plt.tight_layout()
plt.savefig('charts/q3_invoice_amount_by_date_trend.png', dpi=150)
plt.show()

# Spending occurs most at the start of the year, with January's invoice amount being the most with $2,850,450.59. However, the last month of the
# year, December, has the second most in invoice amount with $2,406,683.79.

# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")
