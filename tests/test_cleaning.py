import pandas as pd
import numpy as np
import pytest
from src.cleaning import clean_dataset

def test_clean_dataset_duplicates():
    # Setup duplicate rows
    df = pd.DataFrame({
        "OrderID": ["ORD-1", "ORD-1", "ORD-2"],
        "OrderDate": ["2026-01-01", "2026-01-01", "2026-01-02"],
        "CustomerID": ["C-1", "C-1", "C-2"],
        "CustomerName": ["Alice", "Alice", "Bob"],
        "Region": ["North", "North", "South"],
        "ProductID": ["P-1", "P-1", "P-2"],
        "ProductName": ["Lap", "Lap", "Pen"],
        "Category": ["Elec", "Elec", "Office"],
        "Quantity": [2, 2, 5],
        "UnitPrice": [100.0, 100.0, 5.0],
        "Discount": [0.0, 0.0, 0.1],
        "OrderStatus": ["Delivered", "Delivered", "Delivered"],
        "PaymentMethod": ["Card", "Card", "Card"]
    })
    
    cleaned, audit = clean_dataset(df)
    assert len(cleaned) == 2
    assert audit["duplicates_removed"] == 1

def test_clean_dataset_region_mapping():
    df = pd.DataFrame({
        "OrderID": ["ORD-1", "ORD-2", "ORD-3"],
        "OrderDate": ["2026-01-01", "2026-01-01", "2026-01-01"],
        "CustomerID": ["C-1", "C-1", "C-1"],
        "CustomerName": ["Alice", "Alice", "Alice"],
        "Region": ["n.", "s", None],
        "ProductID": ["P-1", "P-1", "P-1"],
        "ProductName": ["Lap", "Lap", "Lap"],
        "Category": ["Elec", "Elec", "Elec"],
        "Quantity": [1, 1, 1],
        "UnitPrice": [100.0, 100.0, 100.0],
        "Discount": [0.0, 0.0, 0.0],
        "OrderStatus": ["Delivered", "Delivered", "Delivered"],
        "PaymentMethod": ["Card", "Card", "Card"]
    })
    
    cleaned, audit = clean_dataset(df)
    regions = cleaned["Region"].tolist()
    assert regions[0] == "North"
    assert regions[1] == "South"
    assert regions[2] == "Unknown Region"
    assert audit["imputed_regions"] == 1

def test_clean_dataset_currency_strings():
    df = pd.DataFrame({
        "OrderID": ["ORD-1"],
        "OrderDate": ["2026-01-01"],
        "CustomerID": ["C-1"],
        "CustomerName": ["Alice"],
        "Region": ["North"],
        "ProductID": ["P-1"],
        "ProductName": ["Lap"],
        "Category": ["Elec"],
        "Quantity": [2],
        "UnitPrice": ["$1,200.50"],
        "Discount": ["15%"],
        "OrderStatus": ["Delivered"],
        "PaymentMethod": ["Card"]
    })
    
    cleaned, audit = clean_dataset(df)
    assert cleaned.loc[0, "UnitPrice"] == 1200.50
    assert cleaned.loc[0, "Discount"] == 0.15
