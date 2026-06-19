import os
import random
import pandas as pd
from datetime import datetime, timedelta

def generate_mock_data(output_dir="data/raw"):
    os.makedirs(output_dir, exist_ok=True)
    
    # Random seed for reproducibility
    random.seed(42)
    
    # Setup data sizes
    num_records = 150
    
    regions = ["North", "South", "East", "West"]
    categories = {
        "Electronics": [
            ("PROD-001", "Laptop", 899.99),
            ("PROD-002", "Wireless Mouse", 25.50),
            ("PROD-003", "Noise Cancelling Headphones", 149.99),
            ("PROD-004", "Keyboard", 45.00),
            ("PROD-005", "Monitor 27-inch", 299.99)
        ],
        "Office Supplies": [
            ("PROD-006", "Notebook Classic", 5.99),
            ("PROD-007", "Gel Pens 10-Pack", 8.50),
            ("PROD-008", "Desk Organizer", 19.99),
            ("PROD-009", "Paper Shredder", 79.99),
            ("PROD-010", "Stapler Heavy Duty", 12.50)
        ],
        "Furniture": [
            ("PROD-011", "Ergonomic Desk Chair", 189.99),
            ("PROD-012", "Standing Desk", 349.99),
            ("PROD-013", "Filing Cabinet", 89.99),
            ("PROD-014", "LED Desk Lamp", 34.99),
            ("PROD-015", "Bookshelf 5-Tier", 119.99)
        ]
    }
    
    customers = [
        ("CUST-101", "Acme Corporation"),
        ("CUST-102", "Stark Industries"),
        ("CUST-103", "Wayne Enterprises"),
        ("CUST-104", "Globex Corp"),
        ("CUST-105", "Initech LLC"),
        ("CUST-106", "Umbrella Corp"),
        ("CUST-107", "Hooli Inc"),
        ("CUST-108", "Tyrell Systems"),
        ("CUST-109", "Soylent Corp"),
        ("CUST-110", "Veidt Enterprises")
    ]
    
    payment_methods = ["Credit Card", "PayPal", "Bank Transfer", "Cash"]
    order_statuses = ["Delivered", "Pending", "Cancelled"]
    
    data = []
    start_date = datetime(2026, 1, 1)
    
    for i in range(num_records):
        order_id = f"ORD-{1000 + i}"
        
        # Ingest date with different formats & some missing/corrupt values
        date_offset = random.randint(0, 150)
        actual_date = start_date + timedelta(days=date_offset)
        
        date_format_choice = random.choice(["iso", "us", "slash", "corrupt", "missing"])
        if date_format_choice == "iso":
            order_date = actual_date.strftime("%Y-%m-%d")
        elif date_format_choice == "us":
            order_date = actual_date.strftime("%m/%d/%Y")
        elif date_format_choice == "slash":
            order_date = actual_date.strftime("%Y/%m/%d")
        elif date_format_choice == "corrupt":
            order_date = "INVALID_DATE_TEXT"
        else:
            order_date = None # Missing date
            
        cust_id, cust_name = random.choice(customers)
        # Randomly mess up customer name casing or make it missing
        name_choice = random.random()
        if name_choice < 0.05:
            cust_name = None # Missing
        elif name_choice < 0.15:
            cust_name = cust_name.lower()
        elif name_choice < 0.25:
            cust_name = cust_name.upper()
            
        region = random.choice(regions)
        # Mess up region spelling/casing/symbols
        region_choice = random.random()
        if region_choice < 0.05:
            region = None
        elif region_choice < 0.10:
            region = "N." if region == "North" else "S." if region == "South" else "E." if region == "East" else "W."
        elif region_choice < 0.15:
            region = region.lower()
            
        cat = random.choice(list(categories.keys()))
        # Mess up category name casing
        if random.random() < 0.15:
            category = cat.lower()
        else:
            category = cat
            
        prod_id, prod_name, default_price = random.choice(categories[cat])
        
        # Quantity could be normal, negative, zero, or missing
        qty_choice = random.random()
        if qty_choice < 0.03:
            quantity = None
        elif qty_choice < 0.08:
            quantity = -random.randint(1, 5) # Negative to clean up
        elif qty_choice < 0.12:
            quantity = 0 # Zero qty
        else:
            quantity = random.randint(1, 10)
            
        # Price could be formatted as currency string, float, negative, or missing
        price_choice = random.random()
        if price_choice < 0.03:
            unit_price = None
        elif price_choice < 0.08:
            unit_price = f"${default_price:,.2f}" # Currency string
        elif price_choice < 0.12:
            unit_price = -default_price # Negative
        else:
            unit_price = default_price
            
        # Discount from 0% to 30%, sometimes missing or invalid
        disc_choice = random.random()
        if disc_choice < 0.05:
            discount = None
        elif disc_choice < 0.10:
            discount = "10%" # Text style
        elif disc_choice < 0.15:
            discount = -0.05 # Negative discount
        else:
            discount = round(random.choice([0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3]), 2)
            
        status = random.choice(order_statuses)
        payment = random.choice(payment_methods)
        
        data.append({
            "OrderID": order_id,
            "OrderDate": order_date,
            "CustomerID": cust_id,
            "CustomerName": cust_name,
            "Region": region,
            "ProductID": prod_id,
            "ProductName": prod_name,
            "Category": category,
            "Quantity": quantity,
            "UnitPrice": unit_price,
            "Discount": discount,
            "OrderStatus": status,
            "PaymentMethod": payment
        })
        
    # Create pandas DataFrame
    df = pd.DataFrame(data)
    
    # Introduce a couple of duplicate records (exact duplicates)
    df = pd.concat([df, df.iloc[[5, 27, 45]]], ignore_index=True)
    
    # Write CSV version
    csv_path = os.path.join(output_dir, "orders_raw.csv")
    df.to_csv(csv_path, index=False)
    print(f"Generated raw CSV dataset: {csv_path}")
    
    # Write Excel version
    excel_path = os.path.join(output_dir, "orders_raw.xlsx")
    df.to_excel(excel_path, index=False)
    print(f"Generated raw Excel dataset: {excel_path}")
    
    return csv_path, excel_path

if __name__ == "__main__":
    generate_mock_data()
