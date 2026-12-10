# Business KPI Dictionary

All KPIs are calculated from the **cleaned dataset** `data/processed/cleaned_retail_sales.csv`. Each KPI is calculated in Part 4 of the notebook.

## Summary

| # | KPI | Description | Formula | Unit |
|---|---|---|---|---|
| 1 | Total Revenue | Total sales revenue generated | Sum of `Total_Sales` | ZAR (R) |
| 2 | Total Transactions | Number of unique sales transactions | Count of unique `Transaction_ID` | Count |
| 3 | Total Customers | Number of unique customers | Count of unique `Customer_ID` (excluding the placeholder `"Unknown"`) | Count |
| 4 | Average Transaction Value | Average revenue per transaction | Total Revenue ÷ Total Transactions | ZAR per transaction |
| 5 | Units Sold | Total number of products sold | Sum of `Quantity` | Units |

## Detailed definitions

### 1. Total Revenue
* **Business description:** The total value of all valid sales in the reporting period.
* **Calculation:** `Total Revenue = Σ Total_Sales`, where `Total_Sales = Quantity × Unit_Price`.
* **Unit of measurement:** South African Rand (ZAR).
* **Business importance:** The headline measure of commercial performance. It is used to compare branches, months and product categories and to track progress against targets. Duplicates and invalid prices would distort it, which is why they are removed or quarantined before it is calculated.

### 2. Total Transactions
* **Business description:** The number of distinct customer purchases. One transaction can contain several product lines.
* **Calculation:** `Total Transactions = count of unique Transaction_ID`.
* **Unit of measurement:** Number of transactions.
* **Business importance:** Measures store traffic and activity. Together with revenue it shows whether growth comes from more purchases or bigger baskets, and it supports staffing and opening-hours decisions.

### 3. Total Customers
* **Business description:** The number of distinct identified customers who made at least one purchase.
* **Calculation:** `Total Customers = count of unique Customer_ID`. The value `"Unknown"` (walk-in sales with no customer) is **not** a customer and is excluded.
* **Unit of measurement:** Number of customers.
* **Business importance:** Indicates the size of the active customer base and the reach of the loyalty programme. *Note:* the count includes customer IDs that appear in the sales data but are missing from the CRM extract; these are reported separately in the notebook.

### 4. Average Transaction Value
* **Business description:** The average amount spent in one transaction (average basket value).
* **Calculation:** `Average Transaction Value = Total Revenue ÷ Total Transactions`.
* **Unit of measurement:** ZAR per transaction.
* **Business importance:** Shows how much customers spend per visit. Management uses it to evaluate promotions, cross-selling and pricing strategies.

### 5. Units Sold
* **Business description:** The total number of product units sold.
* **Calculation:** `Units Sold = Σ Quantity`.
* **Unit of measurement:** Units.
* **Business importance:** Reflects sales volume independently of price. It drives stock replenishment, supplier orders and category performance analysis.

## Values from the final notebook run

| KPI | Value |
|---|---|
| Total Revenue | R 77,634.51 |
| Total Transactions | 497 |
| Total Customers | 122 (4 of these IDs are not in the CRM extract) |
| Average Transaction Value | R 156.21 |
| Units Sold | 1,709 |

These values come from the data produced by the notebook (741 cleaned sales lines). The data is synthetic, so the amounts are illustrative only. Re-running the notebook should reproduce them exactly.
