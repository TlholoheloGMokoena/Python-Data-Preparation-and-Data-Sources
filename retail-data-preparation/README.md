# South African Retail Sales – Data Preparation and Cleaning

**Practical Project 1 · Python Data Preparation and Data Sources · Data Engineering**

A reproducible Python/Pandas pipeline that ingests raw retail data from three business systems (CSV, Excel, JSON), explores its quality, cleans and validates it, integrates it into one dataset and calculates business KPIs.

> All data is **synthetic**. No real customer information is used.

---

## Project overview
A fictional retail group operates branches in **Johannesburg, Pretoria, Cape Town, Durban and Bloemfontein**. Its sales data arrives from several systems and contains missing values, duplicates, inconsistent formats and invalid records. As a Junior Data Engineer I prepare this data so it can be trusted for analysis. All amounts are in **South African Rand (ZAR)**.

## Business problem
The company's sales data is unreliable. Records contain missing values, duplicate transactions, inconsistent date formats, mismatched branch names and invalid quantities or prices. Poor-quality data leads to overstated revenue, misleading branch comparisons, inaccurate stock decisions and weak customer insights. This project provides a reproducible Python and Pandas workflow that cleans and integrates the data so management can rely on accurate revenue, transaction, customer and units-sold KPIs. The full statement is in [`documentation/business_problem.md`](documentation/business_problem.md).

## Project objectives
1. Identify the data sources of a retail business and generate realistic synthetic datasets in three file formats.
2. Load and explore the data with Pandas (`head`, `tail`, `shape`, `dtypes`, `info`, `describe`, missing values, duplicates, categories).
3. Clean the data: handle missing values, remove duplicates, standardise types and formats, and handle invalid records transparently.
4. Integrate the sources with `merge()` and create the calculated column `Total_Sales`.
5. Validate the result with automated checks and export `cleaned_retail_sales.csv`.
6. Define business KPIs and document the methodology.

## Data sources
| Source system | File | Format | Joins on |
|---|---|---|---|
| Point-of-Sale (POS) | `data/raw/retail_sales.csv` | CSV | – (fact table) |
| CRM | `data/raw/customer_data.xlsx` | Excel | `Customer_ID` |
| Inventory management | `data/raw/product_data.json` | JSON | `Product_ID` |

Two further sources (e-commerce platform; supplier and procurement system) are explained but not implemented. Details, column descriptions and the list of injected data-quality problems are in [`documentation/data_sources.md`](documentation/data_sources.md).

## Technologies used
Python 3 · pandas · NumPy · Matplotlib · openpyxl · Jupyter Notebook · Git/GitHub

## Repository structure
```
retail-data-preparation/
├── data/
│   ├── raw/                              # original data – never modified
│   │   ├── retail_sales.csv
│   │   ├── customer_data.xlsx
│   │   └── product_data.json
│   └── processed/                        # outputs of the notebook
│       ├── cleaned_retail_sales.csv
│       └── quarantined_records.csv       # records withheld from analysis, with reasons
├── notebooks/
│   └── retail_data_preparation.ipynb     # the complete analysis
├── documentation/
│   ├── business_problem.md
│   ├── data_sources.md
│   ├── kpi_dictionary.md
│   └── methodology.md
├── scripts/
│   └── generate_synthetic_data.py        # recreates the raw data (seed 42)
├── README.md
├── requirements.txt
└── .gitignore
```

## Data cleaning procedures
The notebook follows the order: **explore → clean → integrate → calculate → validate → export**.

| Step | What is done |
|---|---|
| **A. Missing values** | Missing percentages calculated; categorical gaps filled with `"Unknown"`; missing ages imputed with the median; missing critical fields (quantity, date, IDs) are *not* guessed – the records are quarantined. |
| **B. Duplicates** | Exact duplicates displayed and removed with `drop_duplicates()`; hidden duplicates (same sale line written differently) found again after standardisation. |
| **C. Types and formats** | Four date formats converted to one `datetime`; quantities and prices (`"R149.99"`, `"149,99"`) converted to numbers; branch, payment, category, city and name spellings mapped to official values; spaces and capitalisation fixed. |
| **D. Invalid values** | Negative/zero/non-numeric/extreme quantities, invalid dates, and missing/malformed IDs are **quarantined with a recorded reason**. Missing/zero/negative prices are **corrected from the product catalogue** when possible, otherwise quarantined. |
| **E. Integration** | `merge()` of sales + customers on `Customer_ID`, then + products on `Product_ID` (left joins, `validate="many_to_one"`); unmatched records counted and reported. |
| **F. Calculated column** | `Total_Sales = Quantity × Unit_Price`, calculated only after assertions confirm valid inputs. |
| **G. Export** | Saved with `index=False`, reloaded and compared with the in-memory data. |

Nothing is silently discarded: every original row is accounted for as *removed duplicate*, *quarantined* or *kept*, and the notebook checks that these add up.

## KPI definitions
| KPI | Formula |
|---|---|
| Total Revenue | Sum of `Total_Sales` |
| Total Transactions | Count of unique `Transaction_ID` |
| Total Customers | Count of unique `Customer_ID` (excluding `"Unknown"` walk-in sales) |
| Average Transaction Value | Total Revenue ÷ Total Transactions |
| Units Sold | Sum of `Quantity` |

Full definitions (description, unit, business importance) are in [`documentation/kpi_dictionary.md`](documentation/kpi_dictionary.md).

## How to run the notebook
1. **Clone** the repository and open a terminal in its folder:
   ```bash
   git clone https://github.com/<your-username>/retail-data-preparation.git
   cd retail-data-preparation
   ```
2. **Create and activate a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   ```
3. **Install the requirements:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Start Jupyter from the `notebooks/` folder** (the notebook uses relative paths such as `../data/raw`):
   ```bash
   cd notebooks
   jupyter notebook
   ```
5. Open `retail_data_preparation.ipynb` and choose **Kernel → Restart & Run All**.

*Optional – regenerate the raw data* (identical files every time, thanks to the fixed seed):
```bash
python scripts/generate_synthetic_data.py
```

## Expected outputs
Running the notebook produces (and overwrites) these files:

| Output | Description |
|---|---|
| `data/processed/cleaned_retail_sales.csv` | Cleaned, merged, analysis-ready dataset – **741 rows × 17 columns** |
| `data/processed/quarantined_records.csv` | **52** records withheld from the analysis, each with a `Quarantine_Reason` |

Key results of the reference run (829 raw sales rows → 741 final rows):

| Measure | Value |
|---|---|
| Exact duplicates removed | 30 |
| Hidden duplicates removed | 6 |
| Records quarantined | 52 |
| Prices corrected from the catalogue | 19 |
| Validation checks passed | 23 of 23 |
| Total Revenue | R 77,634.51 |
| Total Transactions | 497 |

## Author
| | |
|---|---|
| **Name** | *[Your Full Name]* |
| **Student number** | *[Your Student Number]* |
| **Programme** | Data Engineering |
| **Assessment** | Practical Project 1 – Python Data Preparation and Data Sources |
| **GitHub** | *[your GitHub profile link]* |
