# Methodology Note

**Data collection.** Three synthetic extracts represent a point-of-sale system (CSV), a CRM (Excel) and an inventory product master (JSON). A seeded Python script generated them with deliberate quality problems.

**Data ingestion.** The notebook loads each file from `data/raw` using pandas, openpyxl and the json module. All cleaning is performed on `.copy()` objects, so the raw files remain unchanged.

**Data exploration.** Methods such as head, tail, shape, dtypes, info, describe and value counts profile missing values, duplicates and categories.

**Data cleaning.** Exact duplicates are removed, categorical gaps become "Unknown", missing ages receive the median, and text, branch names, identifiers, dates, quantities and prices are standardised. Records with invalid identifiers, dates, quantities or unrecoverable prices are quarantined with a recorded reason instead of being silently deleted.

**Data transformation.** Invalid or missing prices are recovered from the product catalogue, near-duplicates exposed by standardisation are removed, and Total_Sales is calculated as Quantity multiplied by Unit_Price.

**Data integration.** Left merges on Customer_ID and Product_ID, with relationship validation, combine the three sources; unmatched records are counted.

**Data validation.** Automated checks confirm there are no duplicate transaction lines, data types are correct, dates are valid and Total_Sales is accurate.

**Export.** The result is written to `cleaned_retail_sales.csv` with `index=False`, then reloaded and compared with the in-memory dataset.
