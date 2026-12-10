"""
generate_synthetic_data.py
--------------------------
Creates the THREE RAW datasets used in the project (all data is synthetic):

    data/raw/retail_sales.csv     <- Point-of-Sale (POS) extract       (CSV)
    data/raw/customer_data.xlsx   <- CRM extract                       (Excel)
    data/raw/product_data.json    <- Inventory / product master        (JSON)

Data-quality problems are injected DELIBERATELY so that the notebook has
something realistic to explore and clean. A fixed random seed makes the
output identical every time the script is run.

Run from the repository root:   python scripts/generate_synthetic_data.py
"""

import json
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

SEED = 42
rng = random.Random(SEED)

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

injection_log = {}          # counts of the problems we inject (printed at the end)

# ----------------------------------------------------------------------
# 1. PRODUCT MASTER (Inventory Management System)  -> 40 products
# ----------------------------------------------------------------------
SUPPLIERS = {
    "S01": "Highveld Foods Supply",
    "S02": "Free State Agri Supplies",
    "S03": "Natal Beverage Partners",
    "S04": "Cape Wholesale Distributors",
    "S05": "Gauteng Household Traders",
    "S06": "Karoo Electronics Importers",
}
CATEGORY_SUPPLIERS = {
    "Groceries": ["S01", "S02"],
    "Beverages": ["S03", "S04"],
    "Household": ["S05"],
    "Personal Care": ["S04"],
    "Electronics": ["S06"],
}

# (name, category, brand, list price in ZAR)
PRODUCT_CATALOGUE = [
    ("Tastic Long Grain Rice", "Groceries", "Tastic", 44.99),
    ("White Star Maize Meal", "Groceries", "White Star", 54.99),
    ("Sasko Cake Flour", "Groceries", "Sasko", 36.99),
    ("Koo Baked Beans", "Groceries", "Koo", 17.99),
    ("Jungle Oats", "Groceries", "Jungle", 49.99),
    ("Albany Best Of Both Bread", "Groceries", "Albany", 18.99),
    ("All Gold Tomato Sauce", "Groceries", "All Gold", 32.99),
    ("Simba Chips", "Groceries", "Simba", 16.99),
    ("Coca-Cola 2L", "Beverages", "Coca-Cola", 27.99),
    ("Fanta Orange 2L", "Beverages", "Fanta", 26.99),
    ("Appletiser 1.25L", "Beverages", "Appletiser", 28.99),
    ("Ceres Orange Juice", "Beverages", "Ceres", 31.99),
    ("Five Roses Tea Bags", "Beverages", "Five Roses", 39.99),
    ("Ricoffy Instant Coffee", "Beverages", "Ricoffy", 59.99),
    ("Freshpak Rooibos Tea", "Beverages", "Freshpak", 37.99),
    ("Valpre Spring Water 5L", "Beverages", "Valpre", 24.99),
    ("Omo Washing Powder", "Household", "Omo", 89.99),
    ("Sunlight Dishwashing Liquid", "Household", "Sunlight", 34.99),
    ("Handy Andy Cleaner", "Household", "Handy Andy", 31.99),
    ("Domestos Bleach", "Household", "Domestos", 29.99),
    ("Baby Soft Toilet Paper", "Household", "Baby Soft", 79.99),
    ("Glad Refuse Bags", "Household", "Glad", 36.99),
    ("Doom Insect Spray", "Household", "Doom", 62.99),
    ("Sta-Soft Fabric Softener", "Household", "Sta-Soft", 54.99),
    ("Colgate Toothpaste", "Personal Care", "Colgate", 32.99),
    ("Lux Soap", "Personal Care", "Lux", 12.99),
    ("Vaseline Body Lotion", "Personal Care", "Vaseline", 59.99),
    ("Nivea Roll On", "Personal Care", "Nivea", 44.99),
    ("Dettol Antiseptic Liquid", "Personal Care", "Dettol", 54.99),
    ("Sunsilk Shampoo", "Personal Care", "Sunsilk", 49.99),
    ("Dove Body Wash", "Personal Care", "Dove", 64.99),
    ("Rexona Deodorant", "Personal Care", "Rexona", 39.99),
    ("Rechargeable Lamp", "Electronics", "Eurolux", 249.99),
    ("Portable Power Bank", "Electronics", "Ellies", 399.99),
    ("Phone Charger", "Electronics", "Ellies", 149.99),
    ("Wired Earphones", "Electronics", "Sony", 179.99),
    ("Bluetooth Speaker", "Electronics", "JBL", 899.99),
    ("Extension Cord", "Electronics", "Eurolux", 119.99),
    ("Energy Saver Bulb", "Electronics", "Osram", 39.99),
    ("Solar Torch", "Electronics", "Ellies", 129.99),
]

products = []
for i, (name, category, brand, price) in enumerate(PRODUCT_CATALOGUE, start=1):
    supplier_id = rng.choice(CATEGORY_SUPPLIERS[category])
    products.append({
        "Product_ID": f"P{i:03d}",
        "Product_Name": name,
        "Category": category,
        "Brand": brand,
        "List_Price": price,
        "Supplier_ID": supplier_id,
        "Supplier_Name": SUPPLIERS[supplier_id],
        "Stock_Quantity": rng.randint(0, 500),
    })
clean_products = [dict(p) for p in products]          # untouched copy used to build sales

# ---- inject product-file problems -------------------------------------
prod_idx = list(range(len(products)))
rng.shuffle(prod_idx)

for i in [prod_idx.pop() for _ in range(10)]:         # messy product names
    messy = rng.choice(["upper", "lower", "spaces"])
    name = products[i]["Product_Name"]
    products[i]["Product_Name"] = (name.upper() if messy == "upper"
                                   else name.lower() if messy == "lower"
                                   else f"  {name.replace(' ', '  ')} ")
injection_log["products: messy names"] = 10

category_variants = {
    "Groceries": ["groceries ", "GROCERIES", "Grocery"],
    "Beverages": ["beverages", "Drinks", " BEVERAGES"],
    "Household": ["household", "House Hold", "HOUSEHOLD "],
    "Personal Care": ["personal care", "PersonalCare", "Personal care "],
    "Electronics": ["electronics", "ELECTRONICS", "Electronic "],
}
for i in [prod_idx.pop() for _ in range(10)]:         # category variants
    products[i]["Category"] = rng.choice(category_variants[products[i]["Category"]])
injection_log["products: category variants"] = 10

for i in [prod_idx.pop() for _ in range(3)]:          # missing category
    products[i]["Category"] = None
injection_log["products: missing Category"] = 3
for i in [prod_idx.pop() for _ in range(2)]:          # missing supplier / brand
    products[i]["Supplier_Name"] = None
    products[i]["Supplier_ID"] = None
products[prod_idx.pop()]["Brand"] = None
injection_log["products: missing Supplier/Brand"] = 3

for i in [prod_idx.pop() for _ in range(3)]:          # prices stored as text
    products[i]["List_Price"] = f"R{products[i]['List_Price']:.2f}"
injection_log["products: List_Price as text"] = 3

products[prod_idx.pop()]["List_Price"] = 0            # invalid product prices
products[prod_idx.pop()]["List_Price"] = -10.0
injection_log["products: zero/negative List_Price"] = 2

for i in [prod_idx.pop() for _ in range(3)]:          # stock stored as text
    products[i]["Stock_Quantity"] = str(products[i]["Stock_Quantity"])

duplicate_products = [dict(products[i]) for i in rng.sample(range(len(products)), 2)]
products.extend(duplicate_products)                    # exact duplicate product rows
injection_log["products: exact duplicate rows"] = 2

# ----------------------------------------------------------------------
# 2. CUSTOMERS (CRM) -> 120 customers
# ----------------------------------------------------------------------
FIRST_NAMES = [
    "Thabo", "Lerato", "Sipho", "Naledi", "Pieter", "Annelie", "Priya", "Rajesh",
    "Fatima", "Yusuf", "Zanele", "Bongani", "Palesa", "Johan", "Megan", "Kagiso",
    "Nomsa", "Themba", "Refilwe", "Andile", "Sarah", "David", "Lindiwe", "Mpho",
    "Kabelo", "Ayesha", "Ruan", "Chantelle", "Tumelo", "Busisiwe", "Craig", "Thandi",
    "Kyle", "Nokuthula", "Imran", "Karabo", "Heinrich", "Zodwa", "Vusi", "Tshepo",
]
LAST_NAMES = [
    "Nkosi", "Dlamini", "Naidoo", "Botha", "Khumalo", "Pillay", "Mokoena", "Smith",
    "Molefe", "Venter", "Maseko", "Govender", "Jacobs", "Mahlangu", "Van Wyk",
    "Sithole", "Ndlovu", "Kruger", "Moyo", "Patel", "Zulu", "Mthembu", "Du Toit",
    "Le Roux", "Radebe", "Cele", "Adams", "Pretorius", "Baloyi", "Mabena",
]
CITY_PROVINCE = {
    "Johannesburg": "Gauteng",
    "Pretoria": "Gauteng",
    "Cape Town": "Western Cape",
    "Durban": "KwaZulu-Natal",
    "Bloemfontein": "Free State",
}
BRANCH_WEIGHTS = {"Johannesburg": 0.30, "Cape Town": 0.22, "Pretoria": 0.20,
                  "Durban": 0.18, "Bloemfontein": 0.10}

customers = []
for i in range(1, 121):
    first, last = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
    city = rng.choices(list(BRANCH_WEIGHTS), weights=list(BRANCH_WEIGHTS.values()))[0]
    reg_date = date(2018, 1, 1) + timedelta(days=rng.randint(0, (date(2025, 6, 30) - date(2018, 1, 1)).days))
    customers.append({
        "Customer_ID": f"C{i:04d}",
        "First_Name": first,
        "Last_Name": last,
        "Email": f"{first}.{last}{i}@example.com".lower().replace(" ", ""),
        "City": city,
        "Province": CITY_PROVINCE[city],
        "Age": rng.randint(18, 75),
        "Loyalty_Tier": rng.choices(["Bronze", "Silver", "Gold", "Platinum"],
                                    weights=[0.45, 0.30, 0.18, 0.07])[0],
        "Registration_Date": reg_date,
    })
clean_customers = [dict(c) for c in customers]        # untouched copy used to build sales

# ---- inject customer-file problems -----------------------------------
def pick(n):
    """n distinct random customer positions (independent for each issue type)."""
    return rng.sample(range(120), n)


for i in pick(20):         # name casing / spacing
    style = rng.choice(["lower", "upper", "space"])
    c = customers[i]
    if style == "lower":
        c["First_Name"], c["Last_Name"] = c["First_Name"].lower(), c["Last_Name"].lower()
    elif style == "upper":
        c["First_Name"], c["Last_Name"] = c["First_Name"].upper(), c["Last_Name"].upper()
    else:
        c["First_Name"], c["Last_Name"] = f" {c['First_Name']} ", f"{c['Last_Name']}  "
injection_log["customers: messy names"] = 20

city_variants = {
    "Johannesburg": ["JHB", "joburg", "Johannesburg ", "johannesburg"],
    "Pretoria": ["PTA", "pretoria", "Tshwane", "Pretoria "],
    "Cape Town": ["CPT", "cape town", "Cape town", "Cape Town "],
    "Durban": ["DBN", "durban", "DURBAN"],
    "Bloemfontein": ["BFN", "Bloem", "bloemfontein"],
}
for i in pick(30):         # city variants
    customers[i]["City"] = rng.choice(city_variants[customers[i]["City"]])
injection_log["customers: city variants"] = 30

province_variants = {"Gauteng": ["GP", "gauteng "], "Western Cape": ["WC", "western cape"],
                     "KwaZulu-Natal": ["KZN", "kwazulu-natal"], "Free State": ["FS", "free state "]}
for i in pick(20):         # province variants
    customers[i]["Province"] = rng.choice(province_variants[customers[i]["Province"]])
for i in pick(4):          # province contradicts the city
    customers[i]["Province"] = "Limpopo"
injection_log["customers: province variants / wrong"] = 24

for i in pick(6):
    customers[i]["City"] = None
for i in pick(8):
    customers[i]["Email"] = None
age_positions = pick(21)                      # 8 missing + 10 text + 3 impossible (disjoint rows)
for i in age_positions[:8]:
    customers[i]["Age"] = None
for i in age_positions[8:18]:                 # age stored as text
    customers[i]["Age"] = str(customers[i]["Age"])
for i, bad_age in zip(age_positions[18:], [0, -5, 210]):
    customers[i]["Age"] = bad_age             # impossible ages
injection_log["customers: missing City/Email/Age"] = 6 + 8 + 8
injection_log["customers: Age as text / impossible"] = 13

for i in pick(15):         # loyalty tier variants
    customers[i]["Loyalty_Tier"] = rng.choice([customers[i]["Loyalty_Tier"].lower(),
                                               customers[i]["Loyalty_Tier"].upper(),
                                               f" {customers[i]['Loyalty_Tier']} "])
injection_log["customers: Loyalty_Tier variants"] = 15

for i in range(len(customers)):                        # mixed registration date formats
    d = customers[i]["Registration_Date"]
    fmt = rng.choices(["%Y-%m-%d", "%d/%m/%Y", "%B %d, %Y"], weights=[0.6, 0.25, 0.15])[0]
    customers[i]["Registration_Date"] = d.strftime(fmt)
for i in pick(4):
    customers[i]["Registration_Date"] = None
customers[rng.randrange(120)]["Registration_Date"] = "31/02/2022"   # impossible date
injection_log["customers: mixed/missing/invalid Registration_Date"] = 120 + 5

for i in pick(3):
    customers[i]["Customer_ID"] = f"{customers[i]['Customer_ID']} "  # trailing space in ID

exact_dups = [dict(customers[i]) for i in rng.sample(range(len(customers)), 4)]
conflict_dups = []
for i in rng.sample(range(len(customers)), 3):         # same ID, conflicting details
    row = dict(customers[i])
    row["Email"] = None
    row["Loyalty_Tier"] = "Bronze"
    conflict_dups.append(row)
customers.extend(exact_dups + conflict_dups)
injection_log["customers: exact duplicate rows"] = 4
injection_log["customers: same ID, conflicting details"] = 3

# ----------------------------------------------------------------------
# 3. SALES (POS) -> 520 genuine transactions (multi-line baskets), then dirty them
# ----------------------------------------------------------------------
MONTH_WEIGHTS = [6, 6, 7, 7, 7, 7, 8, 8, 8, 9, 12, 16]     # busier Nov/Dec
PAYMENT_WEIGHTS = {"Card": 0.50, "Cash": 0.25, "EFT": 0.10, "SnapScan": 0.15}

customers_by_city = {c: [x["Customer_ID"] for x in clean_customers if x["City"] == c]
                     for c in CITY_PROVINCE}
all_customer_ids = [x["Customer_ID"] for x in clean_customers]
product_weights = [1 / (p["List_Price"] ** 0.5) for p in clean_products]   # cheaper items sell more

rows = []
txn_number = 100001
while txn_number < 100001 + 520:             # 520 unique transactions
    branch = rng.choices(list(BRANCH_WEIGHTS), weights=list(BRANCH_WEIGHTS.values()))[0]
    month = rng.choices(range(1, 13), weights=MONTH_WEIGHTS)[0]
    day_limit = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1]
    txn_date = date(2025, month, rng.randint(1, day_limit))
    if rng.random() < 0.06:
        customer_id = None                                   # walk-in customer
    elif rng.random() < 0.70:
        customer_id = rng.choice(customers_by_city[branch])  # local customer
    else:
        customer_id = rng.choice(all_customer_ids)
    payment = rng.choices(list(PAYMENT_WEIGHTS), weights=list(PAYMENT_WEIGHTS.values()))[0]
    n_lines = rng.choices([1, 2, 3], weights=[0.60, 0.30, 0.10])[0]
    chosen = set()
    while len(chosen) < n_lines:
        chosen.add(rng.choices(range(len(clean_products)), weights=product_weights)[0])
    for p_index in sorted(chosen):
        prod = clean_products[p_index]
        qty = (rng.choice([1, 1, 1, 2]) if prod["Category"] == "Electronics"
               else rng.choices([1, 2, 3, 4, 5, 6], weights=[0.35, 0.25, 0.15, 0.10, 0.10, 0.05])[0])
        price = prod["List_Price"]
        if rng.random() < 0.08:
            price = round(price * 0.90, 2)                   # 10% promotion
        rows.append({
            "Transaction_ID": f"TXN-{txn_number}",
            "Transaction_Date": txn_date,
            "Branch": branch,
            "Customer_ID": customer_id,
            "Product_ID": prod["Product_ID"],
            "Quantity": qty,
            "Unit_Price": price,
            "Payment_Method": payment,
        })
    txn_number += 1

genuine_rows = len(rows)
pool = list(range(len(rows)))
rng.shuffle(pool)

def take(n, condition=lambda r: True):
    """Take n unused row positions whose row satisfies `condition`."""
    picked = []
    for pos in list(pool):
        if len(picked) == n:
            break
        if condition(rows[pos]):
            picked.append(pos)
            pool.remove(pos)
    return picked

# --- dates: mixed formats first --------------------------------------
for r in rows:
    fmt = rng.choices(["%Y-%m-%d", "%d/%m/%Y", "%B %d, %Y", "%d-%b-%Y"],
                      weights=[0.55, 0.20, 0.15, 0.10])[0]
    r["Transaction_Date"] = r["Transaction_Date"].strftime(fmt)
injection_log["sales: dates written in 4 mixed formats"] = genuine_rows

for pos, bad in zip(take(3), ["2025-02-30", "31/04/2025", "2025-13-05"]):
    rows[pos]["Transaction_Date"] = bad                      # impossible dates
for pos, bad in zip(take(2), ["2031-03-14", "15/01/2030"]):
    rows[pos]["Transaction_Date"] = bad                      # future dates
rows[take(1)[0]]["Transaction_Date"] = "1900-01-01"          # far in the past
for pos in take(4):
    rows[pos]["Transaction_Date"] = None                     # missing dates
injection_log["sales: invalid dates (impossible/future/ancient)"] = 6
injection_log["sales: missing dates"] = 4

# --- transaction IDs --------------------------------------------------
for pos in take(8):
    rows[pos]["Transaction_ID"] = None
injection_log["sales: missing Transaction_ID"] = 8
for pos in take(8):
    tid = rows[pos]["Transaction_ID"]
    rows[pos]["Transaction_ID"] = rng.choice([tid.lower(), f" {tid} ", f"{tid} "])
injection_log["sales: Transaction_ID lower-case/spaces (fixable)"] = 8
for pos, bad in zip(take(5), ["100345", "TXN100346", "TXN-ABC12", "TX-100999", "TXN-12"]):
    rows[pos]["Transaction_ID"] = bad
injection_log["sales: malformed Transaction_ID"] = 5

# --- branch -----------------------------------------------------------
branch_variants = {
    "Johannesburg": ["JHB", "Joburg", "johannesburg ", "JOHANNESBURG"],
    "Pretoria": ["PTA", "pretoria", "Tshwane", "PRETORIA "],
    "Cape Town": ["CPT", "Cape town", "cape town ", "CAPE TOWN"],
    "Durban": ["DBN", "durban", "DURBAN ", "Durban "],
    "Bloemfontein": ["BFN", "Bloem", "bloemfontein ", "BLOEMFONTEIN"],
}
for pos in take(10):
    rows[pos]["Branch"] = None
injection_log["sales: missing Branch"] = 10
for pos in take(180):
    rows[pos]["Branch"] = rng.choice(branch_variants[rows[pos]["Branch"]])
injection_log["sales: Branch name variants"] = 180

# --- customer IDs -----------------------------------------------------
for pos in take(12, lambda r: r["Customer_ID"] is not None):
    cid = rows[pos]["Customer_ID"]
    rows[pos]["Customer_ID"] = rng.choice([cid.lower(), f" {cid}", f"{cid[0]}-{cid[1:]}"])
injection_log["sales: Customer_ID format variants (fixable)"] = 12
for pos, bad in zip(take(6, lambda r: r["Customer_ID"] is not None),
                    ["C0999", "C0998", "C0999", "C0997", "C0996", "C0999"]):
    rows[pos]["Customer_ID"] = bad
injection_log["sales: Customer_ID not in CRM (orphans)"] = 6

# --- product IDs ------------------------------------------------------
for pos in take(15):
    pid = rows[pos]["Product_ID"]
    rows[pos]["Product_ID"] = rng.choice([pid.lower(), f" {pid} ", f"{pid} "])
injection_log["sales: Product_ID format variants (fixable)"] = 15
for pos, bad in zip(take(3), ["P999", "P998", "P997"]):
    rows[pos]["Product_ID"] = bad
injection_log["sales: Product_ID not in catalogue (orphans)"] = 3
for pos in take(3):
    rows[pos]["Product_ID"] = None
injection_log["sales: missing Product_ID"] = 3

# --- quantity ---------------------------------------------------------
for pos in take(22):                                          # valid numbers stored as text
    q = rows[pos]["Quantity"]
    rows[pos]["Quantity"] = rng.choice([f" {q}", f"{q}.0", f"{q} "])
injection_log["sales: Quantity stored as text (fixable)"] = 22
for pos in take(7):
    rows[pos]["Quantity"] = -rng.randint(1, 4)
for pos in take(5):
    rows[pos]["Quantity"] = 0
for pos, big in zip(take(3), [500, 999, 250]):
    rows[pos]["Quantity"] = big
for pos, word in zip(take(2), ["two", "three"]):
    rows[pos]["Quantity"] = word
for pos in take(2):
    rows[pos]["Quantity"] = "2.5"
for pos in take(6):
    rows[pos]["Quantity"] = None
injection_log["sales: negative Quantity"] = 7
injection_log["sales: zero Quantity"] = 5
injection_log["sales: extreme Quantity (>50)"] = 3
injection_log["sales: non-numeric / fractional Quantity"] = 4
injection_log["sales: missing Quantity"] = 6

# --- unit price -------------------------------------------------------
for pos in take(25):
    rows[pos]["Unit_Price"] = f"R{float(rows[pos]['Unit_Price']):.2f}"
for pos in take(10):
    rows[pos]["Unit_Price"] = f"{float(rows[pos]['Unit_Price']):.2f}".replace(".", ",")
injection_log["sales: Unit_Price as text ('R149.99' / '149,99')"] = 35
for pos in take(6):
    rows[pos]["Unit_Price"] = 0
for pos in take(4):
    rows[pos]["Unit_Price"] = -round(float(rows[pos]["Unit_Price"]), 2)
for pos in take(10):
    rows[pos]["Unit_Price"] = None
injection_log["sales: zero Unit_Price"] = 6
injection_log["sales: negative Unit_Price"] = 4
injection_log["sales: missing Unit_Price"] = 10

# --- payment method ---------------------------------------------------
payment_variants = {"Card": ["card", "CARD", "Credit Card"], "Cash": ["cash", "CASH ", "Cash "],
                    "EFT": ["eft", "Eft", "EFT "], "SnapScan": ["snapscan", "Snap Scan", "SNAPSCAN"]}
for pos in take(12):
    rows[pos]["Payment_Method"] = None
for pos in take(40):
    rows[pos]["Payment_Method"] = rng.choice(payment_variants[rows[pos]["Payment_Method"]])
injection_log["sales: missing Payment_Method"] = 12
injection_log["sales: Payment_Method variants"] = 40

# --- duplicates -------------------------------------------------------
# (a) exact duplicate rows (same dirty values), inserted right after the original
dup_positions = set(rng.sample(range(len(rows)), 30))
with_exact_dups = []
for pos, r in enumerate(rows):
    with_exact_dups.append(dict(r))
    if pos in dup_positions:
        with_exact_dups.append(dict(r))
injection_log["sales: exact duplicate rows"] = 30

# (b) near-duplicates: same transaction line but formatted differently
#     (these only become duplicates AFTER standardisation)
safe_sources = [r for r in rows
                if r["Transaction_ID"] and str(r["Transaction_ID"]).startswith("TXN-")
                and r["Branch"] in branch_variants and r["Product_ID"] and str(r["Product_ID"]).startswith("P")]
for src in rng.sample(safe_sources, 6):
    near = dict(src)
    near["Transaction_ID"] = near["Transaction_ID"].lower()
    near["Branch"] = rng.choice(branch_variants[near["Branch"]])
    with_exact_dups.append(near)
injection_log["sales: near-duplicates (differ only in formatting)"] = 6

sales_df = pd.DataFrame(with_exact_dups)[["Transaction_ID", "Transaction_Date", "Branch",
                                          "Customer_ID", "Product_ID", "Quantity",
                                          "Unit_Price", "Payment_Method"]]

# ----------------------------------------------------------------------
# 4. WRITE THE THREE RAW FILES
# ----------------------------------------------------------------------
sales_df.to_csv(RAW_DIR / "retail_sales.csv", index=False)

customers_df = pd.DataFrame(customers)
xlsx_path = RAW_DIR / "customer_data.xlsx"
with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
    customers_df.to_excel(writer, sheet_name="Customers", index=False)
    sheet = writer.sheets["Customers"]
    for col_number, column in enumerate(customers_df.columns, start=1):
        longest = max(len(str(column)), *(len(str(v)) for v in customers_df[column].fillna("")))
        sheet.column_dimensions[get_column_letter(col_number)].width = min(longest + 2, 40)
    for cell in sheet[1]:
        cell.font = Font(name="Arial", bold=True)

payload = {
    "metadata": {
        "source_system": "Inventory Management System (synthetic extract)",
        "currency": "ZAR",
        "note": "List_Price is the catalogue price in South African Rand.",
        "record_count": len(products),
    },
    "products": products,
}
with open(RAW_DIR / "product_data.json", "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, ensure_ascii=False)

print(f"retail_sales.csv    : {len(sales_df)} rows  ({genuine_rows} genuine line items + duplicates)")
print(f"customer_data.xlsx  : {len(customers_df)} rows (120 customers + duplicates)")
print(f"product_data.json   : {len(products)} rows (40 products + duplicates)")
print(f"unique transactions : {sales_df['Transaction_ID'].nunique()} (dirty IDs included)")
print("\nInjected data-quality problems (answer key):")
for issue, count in injection_log.items():
    print(f"  {count:>4}  {issue}")
