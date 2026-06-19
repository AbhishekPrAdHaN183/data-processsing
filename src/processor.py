import pandas as pd
import numpy as np

def process_business_metrics(df: pd.DataFrame) -> tuple[pd.DataFrame, dict, dict]:
    """
    Compute business metrics and aggregations from the cleaned DataFrame.
    
    Parameters:
    df (pd.DataFrame): Cleaned sales DataFrame.
    
    Returns:
    tuple: (df_with_metrics, summary_metrics, aggregates_dict)
    """
    df_metrics = df.copy()
    
    # 1. Compute per-row financial metrics
    df_metrics["GrossRevenue"] = df_metrics["Quantity"] * df_metrics["UnitPrice"]
    df_metrics["DiscountAmount"] = df_metrics["GrossRevenue"] * df_metrics["Discount"]
    df_metrics["NetRevenue"] = df_metrics["GrossRevenue"] - df_metrics["DiscountAmount"]
    
    # Round financial fields to 2 decimal places
    df_metrics["GrossRevenue"] = df_metrics["GrossRevenue"].round(2)
    df_metrics["DiscountAmount"] = df_metrics["DiscountAmount"].round(2)
    df_metrics["NetRevenue"] = df_metrics["NetRevenue"].round(2)
    
    # 2. Compute overall summary metrics
    total_net_revenue = float(df_metrics["NetRevenue"].sum())
    total_orders = int(df_metrics["OrderID"].nunique())
    total_quantity = int(df_metrics["Quantity"].sum())
    aov = total_net_revenue / total_orders if total_orders > 0 else 0.0
    avg_discount = float(df_metrics["Discount"].mean())
    
    summary_metrics = {
        "TotalNetRevenue": round(total_net_revenue, 2),
        "TotalOrders": total_orders,
        "TotalQuantity": total_quantity,
        "AverageOrderValue": round(aov, 2),
        "AverageDiscount": round(avg_discount, 4)
    }
    
    # 3. Compute aggregations
    
    # Regional performance
    regional = df_metrics.groupby("Region").agg(
        TotalNetRevenue=("NetRevenue", "sum"),
        TotalQuantity=("Quantity", "sum"),
        TotalOrders=("OrderID", "nunique"),
        AvgDiscount=("Discount", "mean")
    ).reset_index()
    regional["TotalNetRevenue"] = regional["TotalNetRevenue"].round(2)
    regional["AvgDiscount"] = regional["AvgDiscount"].round(4)
    regional = regional.sort_values(by="TotalNetRevenue", ascending=False)
    
    # Category performance
    category = df_metrics.groupby("Category").agg(
        TotalNetRevenue=("NetRevenue", "sum"),
        TotalQuantity=("Quantity", "sum"),
        TotalOrders=("OrderID", "nunique")
    ).reset_index()
    category["TotalNetRevenue"] = category["TotalNetRevenue"].round(2)
    category = category.sort_values(by="TotalNetRevenue", ascending=False)
    
    # Product performance (Top 10)
    products = df_metrics.groupby(["ProductID", "ProductName", "Category"]).agg(
        TotalNetRevenue=("NetRevenue", "sum"),
        TotalQuantity=("Quantity", "sum"),
        AvgPrice=("UnitPrice", "mean")
    ).reset_index()
    products["TotalNetRevenue"] = products["TotalNetRevenue"].round(2)
    products["AvgPrice"] = products["AvgPrice"].round(2)
    top_products = products.sort_values(by="TotalNetRevenue", ascending=False).head(10)
    
    # Customer performance (Top 10)
    customers = df_metrics.groupby(["CustomerID", "CustomerName"]).agg(
        TotalNetRevenue=("NetRevenue", "sum"),
        TotalOrders=("OrderID", "nunique"),
        AvgOrderValue=("NetRevenue", lambda x: x.sum() / x.nunique())
    ).reset_index()
    customers["TotalNetRevenue"] = customers["TotalNetRevenue"].round(2)
    customers["AvgOrderValue"] = customers["AvgOrderValue"].round(2)
    top_customers = customers.sort_values(by="TotalNetRevenue", ascending=False).head(10)
    
    # Monthly trend & growth
    # Group by month
    monthly_df = df_metrics.copy()
    monthly_df["YearMonth"] = monthly_df["OrderDate"].dt.to_period("M")
    
    monthly = monthly_df.groupby("YearMonth").agg(
        TotalNetRevenue=("NetRevenue", "sum"),
        TotalOrders=("OrderID", "nunique")
    ).sort_index()
    
    # Compute MoM growth percentage
    monthly["TotalNetRevenue"] = monthly["TotalNetRevenue"].round(2)
    monthly["PrevMonthRevenue"] = monthly["TotalNetRevenue"].shift(1)
    monthly["MoMGrowthPercent"] = ((monthly["TotalNetRevenue"] - monthly["PrevMonthRevenue"]) / monthly["PrevMonthRevenue"] * 100).round(2)
    monthly["MoMGrowthPercent"] = monthly["MoMGrowthPercent"].fillna(0.0)
    
    # Convert period index back to string for easier serialization/display
    monthly.index = monthly.index.astype(str)
    monthly = monthly.reset_index()
    
    # Order Status & Payment Methods distributions
    order_status = df_metrics.groupby("OrderStatus").agg(
        TotalOrders=("OrderID", "nunique"),
        TotalNetRevenue=("NetRevenue", "sum")
    ).reset_index()
    order_status["TotalNetRevenue"] = order_status["TotalNetRevenue"].round(2)
    order_status = order_status.sort_values(by="TotalOrders", ascending=False)
    
    payment_method = df_metrics.groupby("PaymentMethod").agg(
        TotalOrders=("OrderID", "nunique"),
        TotalNetRevenue=("NetRevenue", "sum")
    ).reset_index()
    payment_method["TotalNetRevenue"] = payment_method["TotalNetRevenue"].round(2)
    payment_method = payment_method.sort_values(by="TotalOrders", ascending=False)
    
    aggregates = {
        "regional": regional,
        "category": category,
        "products": top_products,
        "customers": top_customers,
        "monthly": monthly,
        "order_status": order_status,
        "payment_method": payment_method
    }
    
    return df_metrics, summary_metrics, aggregates
