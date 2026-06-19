import pandas as pd
import pytest
from src.processor import process_business_metrics

def test_process_business_metrics_calculation():
    # Setup standard cleaned dataframe
    df = pd.DataFrame({
        "OrderID": ["ORD-1", "ORD-2", "ORD-3"],
        "OrderDate": pd.to_datetime(["2026-01-01", "2026-01-15", "2026-02-01"]),
        "CustomerID": ["C-1", "C-2", "C-1"],
        "CustomerName": ["Alice", "Bob", "Alice"],
        "Region": ["North", "South", "North"],
        "ProductID": ["P-1", "P-2", "P-1"],
        "ProductName": ["Lap", "Pen", "Lap"],
        "Category": ["Electronics", "Office Supplies", "Electronics"],
        "Quantity": [2, 10, 1],
        "UnitPrice": [500.00, 5.00, 500.00],
        "Discount": [0.10, 0.0, 0.0],
        "OrderStatus": ["Delivered", "Delivered", "Delivered"],
        "PaymentMethod": ["Card", "PayPal", "Card"]
    })
    
    df_metrics, summary, aggregates = process_business_metrics(df)
    
    # NetRevenue checks
    # Row 1: 2 * 500 * 0.9 = 900
    # Row 2: 10 * 5 = 50
    # Row 3: 1 * 500 * 1.0 = 500
    # Total = 900 + 50 + 500 = 1450
    assert df_metrics.loc[0, "NetRevenue"] == 900.0
    assert df_metrics.loc[1, "NetRevenue"] == 50.0
    assert df_metrics.loc[2, "NetRevenue"] == 500.0
    
    assert summary["TotalNetRevenue"] == 1450.0
    assert summary["TotalOrders"] == 3
    assert summary["TotalQuantity"] == 13
    assert summary["AverageOrderValue"] == round(1450.0 / 3, 2)
    
    # Aggregates checks
    reg_df = aggregates["regional"]
    north_rev = reg_df.loc[reg_df["Region"] == "North", "TotalNetRevenue"].values[0]
    assert north_rev == 1400.0
    
    monthly_df = aggregates["monthly"]
    assert len(monthly_df) == 2 # Jan and Feb
