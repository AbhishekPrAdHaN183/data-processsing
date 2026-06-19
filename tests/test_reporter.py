import os
import tempfile
import pandas as pd
import pytest
from openpyxl import load_workbook
from src.reporter import export_to_excel, generate_html_dashboard

def test_export_to_excel():
    # Setup sample data
    df = pd.DataFrame({
        "OrderID": ["ORD-1"],
        "OrderDate": pd.to_datetime(["2026-01-01"]),
        "CustomerID": ["C-1"],
        "CustomerName": ["Alice"],
        "Region": ["North"],
        "ProductID": ["P-1"],
        "ProductName": ["Lap"],
        "Category": ["Electronics"],
        "Quantity": [2],
        "UnitPrice": [500.00],
        "Discount": [0.10],
        "OrderStatus": ["Delivered"],
        "PaymentMethod": ["Card"]
    })
    
    summary = {
        "TotalNetRevenue": 900.0,
        "TotalOrders": 1,
        "TotalQuantity": 2,
        "AverageOrderValue": 900.0,
        "AverageDiscount": 0.10
    }
    
    aggregates = {
        "regional": pd.DataFrame([{"Region": "North", "TotalNetRevenue": 900.0, "TotalQuantity": 2, "TotalOrders": 1, "AvgDiscount": 0.10}]),
        "category": pd.DataFrame([{"Category": "Electronics", "TotalNetRevenue": 900.0, "TotalQuantity": 2, "TotalOrders": 1}]),
        "products": pd.DataFrame([{"ProductID": "P-1", "ProductName": "Lap", "Category": "Electronics", "TotalNetRevenue": 900.0, "TotalQuantity": 2, "AvgPrice": 500.00}]),
        "customers": pd.DataFrame([{"CustomerID": "C-1", "CustomerName": "Alice", "TotalNetRevenue": 900.0, "TotalOrders": 1, "AvgOrderValue": 900.0}]),
        "monthly": pd.DataFrame([{"YearMonth": "2026-01", "TotalNetRevenue": 900.0, "TotalOrders": 1, "MoMGrowthPercent": 0.0}]),
        "order_status": pd.DataFrame([{"OrderStatus": "Delivered", "TotalOrders": 1, "TotalNetRevenue": 900.0}]),
        "payment_method": pd.DataFrame([{"PaymentMethod": "Card", "TotalOrders": 1, "TotalNetRevenue": 900.0}])
    }
    
    with tempfile.TemporaryDirectory() as tmpdir:
        excel_path = os.path.join(tmpdir, "test_report.xlsx")
        export_to_excel(df, summary, aggregates, excel_path)
        
        assert os.path.exists(excel_path)
        
        # Verify sheets
        wb = load_workbook(excel_path)
        assert "Overview" in wb.sheetnames
        assert "Clean Dataset" in wb.sheetnames
        assert "Regional Sales" in wb.sheetnames
        assert "Product Sales" in wb.sheetnames
        assert "Customer Performance" in wb.sheetnames
        assert "Monthly Trends" in wb.sheetnames

def test_generate_html_dashboard():
    summary = {
        "TotalNetRevenue": 900.0,
        "TotalOrders": 1,
        "TotalQuantity": 2,
        "AverageOrderValue": 900.0,
        "AverageDiscount": 0.10
    }
    
    aggregates = {
        "regional": pd.DataFrame([{"Region": "North", "TotalNetRevenue": 900.0, "TotalQuantity": 2, "TotalOrders": 1, "AvgDiscount": 0.10}]),
        "category": pd.DataFrame([{"Category": "Electronics", "TotalNetRevenue": 900.0, "TotalQuantity": 2, "TotalOrders": 1}]),
        "products": pd.DataFrame([{"ProductID": "P-1", "ProductName": "Lap", "Category": "Electronics", "TotalNetRevenue": 900.0, "TotalQuantity": 2, "AvgPrice": 500.00}]),
        "customers": pd.DataFrame([{"CustomerID": "C-1", "CustomerName": "Alice", "TotalNetRevenue": 900.0, "TotalOrders": 1, "AvgOrderValue": 900.0}]),
        "monthly": pd.DataFrame([{"YearMonth": "2026-01", "TotalNetRevenue": 900.0, "TotalOrders": 1, "MoMGrowthPercent": 0.0}]),
        "order_status": pd.DataFrame([{"OrderStatus": "Delivered", "TotalOrders": 1, "TotalNetRevenue": 900.0}]),
        "payment_method": pd.DataFrame([{"PaymentMethod": "Card", "TotalOrders": 1, "TotalNetRevenue": 900.0}])
    }
    
    audit = {
        "initial_rows": 1,
        "duplicates_removed": 0,
        "final_rows": 1,
        "records_flagged_as_anomalies": 0,
        "imputed_dates": 0,
        "imputed_regions": 0,
        "imputed_unit_prices": 0,
        "imputed_quantities": 0
    }
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a mock template in the temporary directory or use real template
        templates_dir = "templates"
        html_path = os.path.join(tmpdir, "test_dashboard.html")
        chart_paths = {
            "revenue_trend": "mock_non_existent.png",
            "regional_revenue": "mock_non_existent.png",
            "category_distribution": "mock_non_existent.png"
        }
        
        generate_html_dashboard(summary, aggregates, audit, chart_paths, templates_dir, html_path)
        
        assert os.path.exists(html_path)
        with open(html_path, "r", encoding="utf-8") as f:
            content = f.read()
            assert "Enterprise Analytics Dashboard" in content
            assert "900.00" in content
