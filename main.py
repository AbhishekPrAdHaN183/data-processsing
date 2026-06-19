import os
import argparse
from src.mock_generator import generate_mock_data
from src.ingestion import load_data
from src.cleaning import clean_dataset
from src.processor import process_business_metrics
from src.visualizer import plot_revenue_trend, plot_regional_revenue, plot_category_distribution
from src.reporter import export_to_excel, generate_html_dashboard

def main():
    parser = argparse.ArgumentParser(description="Python Business Data Processing and Reporting System")
    parser.add_argument("--input", type=str, help="Path to raw CSV or Excel dataset. If not provided, a messy mock dataset will be generated.")
    parser.add_argument("--output-dir", type=str, default="data", help="Root directory for storing outputs (default: 'data').")
    
    args = parser.parse_args()
    
    # 1. Setup paths
    raw_dir = os.path.join(args.output_dir, "raw")
    processed_dir = os.path.join(args.output_dir, "processed")
    reports_dir = os.path.join(args.output_dir, "reports")
    charts_dir = os.path.join(args.output_dir, "charts")
    templates_dir = "templates"
    
    os.makedirs(processed_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)
    os.makedirs(charts_dir, exist_ok=True)
    
    # 2. Ingestion/Mock data generation
    input_file = args.input
    if not input_file:
        print("No input dataset specified. Generating a realistic messy business dataset...")
        csv_path, excel_path = generate_mock_data(raw_dir)
        # Default to loading the CSV raw file for testing
        input_file = csv_path
        
    print(f"\n[Step 1] Ingesting raw dataset from {input_file}...")
    raw_df = load_data(input_file)
    
    # 3. Clean and validate data
    print("\n[Step 2] Cleaning and validating data...")
    clean_df, audit_log = clean_dataset(raw_df)
    
    # Save cleaned data
    clean_output_path = os.path.join(processed_dir, "orders_cleaned.csv")
    clean_df.to_csv(clean_output_path, index=False)
    print(f"Cleaned dataset saved to: {clean_output_path}")
    
    # 4. Process business metrics
    print("\n[Step 3] Transforming data and calculating business metrics...")
    metrics_df, summary_metrics, aggregates = process_business_metrics(clean_df)
    
    # Save metrics data
    metrics_output_path = os.path.join(processed_dir, "orders_with_metrics.csv")
    metrics_df.to_csv(metrics_output_path, index=False)
    print(f"Cleaned dataset with added metrics saved to: {metrics_output_path}")
    
    # 5. Data visualization
    print("\n[Step 4] Generating business metric charts...")
    chart_paths = {
        "revenue_trend": os.path.join(charts_dir, "revenue_trend.png"),
        "regional_revenue": os.path.join(charts_dir, "regional_revenue.png"),
        "category_distribution": os.path.join(charts_dir, "category_distribution.png")
    }
    
    plot_revenue_trend(aggregates["monthly"], chart_paths["revenue_trend"])
    plot_regional_revenue(aggregates["regional"], chart_paths["regional_revenue"])
    plot_category_distribution(aggregates["category"], chart_paths["category_distribution"])
    
    # 6. Generate reports
    print("\n[Step 5] Writing automated reports...")
    excel_report_path = os.path.join(reports_dir, "Executive_Sales_Report.xlsx")
    export_to_excel(clean_df, summary_metrics, aggregates, excel_report_path)
    
    html_report_path = os.path.join(reports_dir, "dashboard.html")
    generate_html_dashboard(summary_metrics, aggregates, audit_log, chart_paths, templates_dir, html_report_path)
    
    # 7. Print Terminal Summary Report
    print_cli_summary(summary_metrics, audit_log)
    
    print("\n" + "="*60)
    print("SUCCESS: Data processing pipeline complete!")
    print(f"1. Cleaned Data:    {clean_output_path}")
    print(f"2. Excel Workbook:  {excel_report_path}")
    print(f"3. HTML Dashboard:  {html_report_path}")
    print("="*60)
    print(f"To view the dashboard, open this path in your browser:")
    print(f"file:///{os.path.abspath(html_report_path).replace(os.sep, '/')}")
    print("="*60 + "\n")

def print_cli_summary(summary, audit):
    print("\n" + "="*50)
    print("         EXECUTIVE SUMMARY DASHBOARD")
    print("="*50)
    print(f" Total Net Revenue:   ${summary['TotalNetRevenue']:,.2f}")
    print(f" Total Orders:         {summary['TotalOrders']:,}")
    print(f" Total Units Sold:     {summary['TotalQuantity']:,}")
    print(f" Avg Order Value:      ${summary['AverageOrderValue']:,.2f}")
    print(f" Avg Discount Applied: {summary['AverageDiscount']*100:.2f}%")
    print("-" * 50)
    print("         DATA INTEGRITY AUDIT LOG")
    print("-" * 50)
    print(f" Initial Raw Rows:    {audit['initial_rows']}")
    print(f" Cleaned Output Rows: {audit['final_rows']}")
    print(f" Duplicate Rows:      {audit['duplicates_removed']} (dropped)")
    print(f" Missing Dates:       {audit['imputed_dates']} (imputed)")
    print(f" Missing Regions:     {audit['imputed_regions']} (standardized)")
    print(f" Missing Unit Prices: {audit['imputed_unit_prices']} (restored from product map)")
    print(f" Missing Quantities:  {audit['imputed_quantities']} (filled)")
    print(f" Flagged Anomalies:   {audit['records_flagged_as_anomalies']} (outlier threshold)")
    print("="*50)

if __name__ == "__main__":
    main()
