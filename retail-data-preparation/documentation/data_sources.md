# Data Sources and Collection

All data in this project is **synthetic**. No real customer information is used; names and e-mail addresses are invented (`@example.com`). Amounts are in South African Rand (ZAR).

## 1. Five data sources relevant to a retail business

| # | Source system | Information it provides | Contribution to retail analytics | In this project |
|---|---|---|---|---|
| 1 | **Point-of-Sale (POS)** | Transaction ID, date, branch, customer, product, quantity, price, payment method | The core of revenue, units-sold, basket and branch-performance analysis | **Implemented** – `retail_sales.csv` |
| 2 | **Customer Relationship Management (CRM)** | Customer ID, name, city, province, age, loyalty tier, registration date | Customer segmentation, loyalty and retention analysis, regional demand | **Implemented** – `customer_data.xlsx` |
| 3 | **Inventory Management System** | Product ID, product name, category, brand, catalogue (list) price, stock quantity | Links sales to categories, validates prices, supports stock planning | **Implemented** – `product_data.json` |
| 4 | **E-commerce platform** | Online orders, web sessions, delivery details, online-vs-store channel | Compares online and in-store performance, delivery and conversion analysis | Explained only (not implemented) |
| 5 | **Supplier and procurement system** | Supplier ID, purchase orders, cost prices, lead times | Margin analysis, re-order planning, supplier reliability (supplier name/ID already appear in the product file) | Explained only (supplier fields included in the product file) |

The assessment requires at least five sources to be **identified and explained** and at least two file formats to be used. This project explains five sources and implements three datasets in three formats (CSV, Excel, JSON).

## 2. The three datasets

### `retail_sales.csv` – POS extract (fact table)
One row per product line sold. Raw file: **829 rows**, of which 793 are genuine line items across 520 transactions; the rest are deliberately inserted duplicates.

| Column | Meaning | Expected type |
|---|---|---|
| Transaction_ID | Sale identifier, format `TXN-######` | text |
| Transaction_Date | Date of sale (written in four different formats in the raw file) | date |
| Branch | Johannesburg, Pretoria, Cape Town, Durban or Bloemfontein | category |
| Customer_ID | Links to the CRM (`C####`); empty for walk-in customers | text |
| Product_ID | Links to the product master (`P###`) | text |
| Quantity | Units sold | integer |
| Unit_Price | Price charged per unit, ZAR | decimal |
| Payment_Method | Card, Cash, EFT or SnapScan | category |

### `customer_data.xlsx` – CRM extract (dimension table, sheet `Customers`)
Raw file: **127 rows** (120 customers + 7 duplicate rows).

| Column | Meaning |
|---|---|
| Customer_ID | Primary key (`C0001`–`C0120`) |
| First_Name, Last_Name, Email | Fictional customer details |
| City, Province | Customer's location |
| Age | Age in years (a few cells are stored as text in the workbook; pandas may convert some on load) |
| Loyalty_Tier | Bronze, Silver, Gold or Platinum |
| Registration_Date | Date the customer registered (mixed formats) |

### `product_data.json` – Inventory / product master (dimension table)
A nested JSON file with a `metadata` block and a `products` list. Raw file: **42 records** (40 products + 2 duplicates).

| Column | Meaning |
|---|---|
| Product_ID | Primary key (`P001`–`P040`) |
| Product_Name, Category, Brand | Product description (5 categories) |
| List_Price | Catalogue price in ZAR |
| Supplier_ID, Supplier_Name | Supplier (conceptual source 5) |
| Stock_Quantity | Units in stock |

## 3. How the datasets are collected
In a real company the three files would be **extracts** produced by the source systems: a nightly CSV export from the POS, an Excel report from the CRM and a JSON export (typically via an API) from the inventory system. For this assessment, the script `scripts/generate_synthetic_data.py` plays the role of those systems. It uses a **fixed random seed (42)**, so running it again produces identical files, and then deliberately injects realistic quality problems.

## 4. How the datasets relate

```
customer_data.xlsx --Customer_ID--> retail_sales.csv <--Product_ID-- product_data.json
 (CRM, 1 row per customer)       (POS, 1 row per line sold)     (Inventory, 1 row per product)
```

* `retail_sales.csv` is the **fact table**: many sales rows per customer and per product (a *many-to-one* relationship to each lookup table).
* The CRM and product files are **dimension / lookup tables** with one row per key.
* In the notebook the sales table is merged with customers on `Customer_ID`, and the result is merged with products on `Product_ID`, using `how="left"` so no sale is lost and `validate="many_to_one"` so a duplicate key cannot multiply rows.

## 5. Deliberately injected data-quality problems (answer key)

This table lists what the generator inserted. The notebook does **not** use these numbers; it finds the problems by itself. They are provided so the cleaning results can be checked against the known truth.

| Dataset | Problem injected | Count |
|---|---|---|
| Sales | Missing Transaction_ID | 8 |
| Sales | Transaction_ID with spaces / lower-case (repairable) | 8 |
| Sales | Malformed Transaction_ID (e.g. `100345`, `TXN-ABC12`) | 5 |
| Sales | Dates in 4 mixed formats | all rows |
| Sales | Impossible dates (30 Feb, month 13), future dates, year 1900 | 6 |
| Sales | Missing dates | 4 |
| Sales | Branch spelling variants (`JHB`, `Joburg`, `cape town `, ...) | 180 |
| Sales | Missing Branch / Payment_Method | 10 / 12 |
| Sales | Payment_Method variants | 40 |
| Sales | Customer_ID format variants (repairable) / IDs not in the CRM | 12 / 6 |
| Sales | Product_ID format variants (repairable) / IDs not in the catalogue / missing | 15 / 3 / 3 |
| Sales | Quantity stored as text (repairable) | 22 |
| Sales | Negative / zero / extreme (>50) quantity | 7 / 5 / 3 |
| Sales | Non-numeric or fractional quantity | 4 |
| Sales | Missing quantity | 6 |
| Sales | Unit_Price as text (`R149.99`, `149,99`) | 35 |
| Sales | Zero / negative / missing Unit_Price | 6 / 4 / 10 |
| Sales | Exact duplicate rows | 30 |
| Sales | Near-duplicates (same line, different formatting) | 6 |
| Customers | Messy names, city variants, province variants / wrong province | 20, 30, 24 |
| Customers | Missing City / Email / Age | 6 / 8 / 8 |
| Customers | Age as text / impossible age | 10 / 3 |
| Customers | Loyalty tier spelling variants | 15 |
| Customers | Mixed, missing or invalid registration dates | all rows |
| Customers | Exact duplicate rows / same ID with conflicting details | 4 / 3 |
| Products | Messy names, category variants | 10, 10 |
| Products | Missing Category / Supplier / Brand | 3 / 2 / 1 |
| Products | List_Price stored as text | 3 |
| Products | Zero or negative List_Price | 2 |
| Products | Exact duplicate rows | 2 |

## 6. Raw data is never modified
The files in `data/raw/` are read-only inputs. The notebook loads them into `*_raw` DataFrames, performs all cleaning on `.copy()` objects, and at the end proves the raw files are unchanged by comparing MD5 file fingerprints taken before and after.
