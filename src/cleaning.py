import re
import pandas as pd
import numpy as np

def clean_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Clean and validate the raw sales dataset.
    
    Parameters:
    df (pd.DataFrame): Raw ingested DataFrame.
    
    Returns:
    tuple: (cleaned_df, cleaning_audit_log)
    """
    cleaned_df = df.copy()
    audit_log = {
        "initial_rows": len(df),
        "duplicates_removed": 0,
        "imputed_customer_names": 0,
        "imputed_regions": 0,
        "imputed_categories": 0,
        "imputed_dates": 0,
        "imputed_quantities": 0,
        "imputed_unit_prices": 0,
        "imputed_discounts": 0,
        "dropped_rows": 0,
        "records_flagged_as_anomalies": 0
    }
    
    # 1. Drop exact duplicate rows
    initial_len = len(cleaned_df)
    cleaned_df.drop_duplicates(inplace=True)
    audit_log["duplicates_removed"] = initial_len - len(cleaned_df)
    
    # 2. Validate columns
    required_cols = [
        "OrderID", "OrderDate", "CustomerID", "CustomerName", "Region", 
        "ProductID", "ProductName", "Category", "Quantity", "UnitPrice", 
        "Discount", "OrderStatus", "PaymentMethod"
    ]
    for col in required_cols:
        if col not in cleaned_df.columns:
            raise KeyError(f"Required column '{col}' is missing from raw dataset.")
            
    # Clean text columns: strip whitespace
    text_cols = ["OrderID", "CustomerID", "CustomerName", "Region", "ProductID", "ProductName", "Category", "OrderStatus", "PaymentMethod"]
    for col in text_cols:
        cleaned_df[col] = cleaned_df[col].astype(str).str.strip()
        # Replace string representation of null values
        cleaned_df[col] = cleaned_df[col].replace(["nan", "None", "NaN", "null", ""], np.nan)

    # 3. Clean and Standardize Dates
    # Parse dates with support for multiple formats
    raw_dates = cleaned_df["OrderDate"].copy()
    parsed_dates = pd.to_datetime(cleaned_df["OrderDate"], errors='coerce')
    
    # Find invalid or missing dates
    invalid_dates_mask = parsed_dates.isna() & raw_dates.notna()
    missing_dates_mask = raw_dates.isna()
    
    audit_log["imputed_dates"] = int((invalid_dates_mask | missing_dates_mask).sum())
    
    # Impute missing/invalid dates with the forward fill method or default to a reasonable date
    cleaned_df["OrderDate"] = parsed_dates
    cleaned_df["OrderDate"] = cleaned_df["OrderDate"].ffill().bfill()
    # In case there are no valid dates at all, set to current date
    if cleaned_df["OrderDate"].isna().all():
        cleaned_df["OrderDate"] = pd.Timestamp.now().normalize()
    
    # Ensure they are in datetime format
    cleaned_df["OrderDate"] = pd.to_datetime(cleaned_df["OrderDate"])
    
    # 4. Standardize Categoricals (Region, Category)
    # Map abbreviation regions
    region_map = {
        "n.": "North", "s.": "South", "e.": "East", "w.": "West",
        "n": "North", "s": "South", "e": "East", "w": "West"
    }
    
    def clean_region(val):
        if pd.isna(val):
            return np.nan
        val_str = str(val).strip().lower()
        if val_str in region_map:
            return region_map[val_str]
        return val_str.title()
        
    raw_regions = cleaned_df["Region"].copy()
    cleaned_df["Region"] = cleaned_df["Region"].apply(clean_region)
    # Impute missing regions
    missing_region_mask = cleaned_df["Region"].isna()
    audit_log["imputed_regions"] = int(missing_region_mask.sum())
    cleaned_df["Region"] = cleaned_df["Region"].fillna("Unknown Region")
    
    # Clean Category
    cleaned_df["Category"] = cleaned_df["Category"].apply(lambda val: str(val).title() if pd.notna(val) else np.nan)
    missing_cat_mask = cleaned_df["Category"].isna()
    audit_log["imputed_categories"] = int(missing_cat_mask.sum())
    cleaned_df["Category"] = cleaned_df["Category"].fillna("Other")

    # Clean Customer Names
    missing_cust_mask = cleaned_df["CustomerName"].isna()
    audit_log["imputed_customer_names"] = int(missing_cust_mask.sum())
    
    def clean_name(val):
        if pd.isna(val):
            return "Unknown Customer"
        return str(val).title()
    cleaned_df["CustomerName"] = cleaned_df["CustomerName"].apply(clean_name)

    # 5. Clean Numeric fields (UnitPrice, Quantity, Discount)
    
    # Function to parse UnitPrice strings (like "$1,200.00")
    def parse_price(val):
        if pd.isna(val):
            return np.nan
        if isinstance(val, (int, float)):
            return float(val)
        val_str = str(val).replace('$', '').replace(',', '').strip()
        try:
            return float(val_str)
        except ValueError:
            return np.nan

    cleaned_df["UnitPrice"] = cleaned_df["UnitPrice"].apply(parse_price)
    
    # Create product-to-price mapping from clean entries to impute missing UnitPrices
    price_map = cleaned_df[cleaned_df["UnitPrice"].notna() & (cleaned_df["UnitPrice"] > 0)].groupby("ProductID")["UnitPrice"].median().to_dict()
    
    # Impute missing prices
    missing_price_mask = cleaned_df["UnitPrice"].isna()
    def impute_price(row):
        if pd.notna(row["UnitPrice"]):
            return row["UnitPrice"]
        return price_map.get(row["ProductID"], np.nan)
        
    cleaned_df["UnitPrice"] = cleaned_df.apply(impute_price, axis=1)
    
    # If still missing (no price history for this product), use category median price
    cat_price_map = cleaned_df[cleaned_df["UnitPrice"].notna() & (cleaned_df["UnitPrice"] > 0)].groupby("Category")["UnitPrice"].median().to_dict()
    still_missing_price = cleaned_df["UnitPrice"].isna()
    cleaned_df.loc[still_missing_price, "UnitPrice"] = cleaned_df.loc[still_missing_price, "Category"].map(cat_price_map)
    # If still missing, fill with overall median
    overall_median = cleaned_df["UnitPrice"].median() if not cleaned_df["UnitPrice"].isna().all() else 10.0
    cleaned_df["UnitPrice"] = cleaned_df["UnitPrice"].fillna(overall_median)
    
    audit_log["imputed_unit_prices"] = int(missing_price_mask.sum())
    
    # Absolute value for unit price (negative prices are corrected)
    negative_price_mask = cleaned_df["UnitPrice"] < 0
    cleaned_df.loc[negative_price_mask, "UnitPrice"] = cleaned_df.loc[negative_price_mask, "UnitPrice"].abs()
    
    # Clean Quantity
    def parse_quantity(val):
        if pd.isna(val):
            return np.nan
        try:
            return int(float(val))
        except ValueError:
            return np.nan
            
    cleaned_df["Quantity"] = cleaned_df["Quantity"].apply(parse_quantity)
    missing_qty_mask = cleaned_df["Quantity"].isna()
    audit_log["imputed_quantities"] = int(missing_qty_mask.sum())
    cleaned_df["Quantity"] = cleaned_df["Quantity"].fillna(1)
    
    # Correct negative/zero quantities
    invalid_qty_mask = cleaned_df["Quantity"] <= 0
    cleaned_df.loc[invalid_qty_mask, "Quantity"] = cleaned_df.loc[invalid_qty_mask, "Quantity"].apply(lambda q: abs(q) if q != 0 else 1)
    
    # Clean Discount
    def parse_discount(val):
        if pd.isna(val):
            return np.nan
        if isinstance(val, (int, float)):
            return float(val)
        val_str = str(val).replace('%', '').strip()
        try:
            val_num = float(val_str)
            if "%" in str(val):
                return val_num / 100.0
            # If standard value > 1, assume it's percentage written as 10 instead of 0.10
            if val_num > 1.0:
                return val_num / 100.0
            return val_num
        except ValueError:
            return np.nan
            
    cleaned_df["Discount"] = cleaned_df["Discount"].apply(parse_discount)
    missing_discount_mask = cleaned_df["Discount"].isna()
    audit_log["imputed_discounts"] = int(missing_discount_mask.sum())
    cleaned_df["Discount"] = cleaned_df["Discount"].fillna(0.0)
    
    # Correct invalid discounts (negatives set to 0, values > 1 set to 0.5 max)
    negative_disc_mask = cleaned_df["Discount"] < 0
    cleaned_df.loc[negative_disc_mask, "Discount"] = 0.0
    excessive_disc_mask = cleaned_df["Discount"] > 1.0
    cleaned_df.loc[excessive_disc_mask, "Discount"] = 0.5 # Caps at 50% discount

    # 6. Flag anomalies (e.g., Quantity > 20 or UnitPrice > 1000) for logging
    price_q3 = cleaned_df["UnitPrice"].quantile(0.95)
    qty_q3 = cleaned_df["Quantity"].quantile(0.95)
    anomalies_mask = (cleaned_df["UnitPrice"] > price_q3 * 2.5) | (cleaned_df["Quantity"] > qty_q3 * 2.5)
    audit_log["records_flagged_as_anomalies"] = int(anomalies_mask.sum())
    
    # Standardize OrderStatus and PaymentMethod
    cleaned_df["OrderStatus"] = cleaned_df["OrderStatus"].fillna("Pending").apply(lambda x: str(x).title())
    cleaned_df["PaymentMethod"] = cleaned_df["PaymentMethod"].fillna("Credit Card").apply(lambda x: str(x).title())
    
    # Re-calculate final lengths
    audit_log["final_rows"] = len(cleaned_df)
    audit_log["dropped_rows"] = audit_log["initial_rows"] - audit_log["final_rows"] - audit_log["duplicates_removed"]
    
    return cleaned_df, audit_log
