import os
import base64
import pandas as pd
from jinja2 import Environment, FileSystemLoader
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def get_base64_img(img_path):
    """
    Reads an image file and returns its base64 encoded string.
    """
    if not os.path.exists(img_path):
        return ""
    with open(img_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def generate_html_dashboard(summary_metrics, aggregates, audit_log, chart_paths, templates_dir, output_path):
    """
    Generates a beautifully designed, self-contained HTML dashboard report.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Base64 encode the charts for inline embedding
    charts_base64 = {
        "revenue_trend": get_base64_img(chart_paths.get("revenue_trend")),
        "regional_revenue": get_base64_img(chart_paths.get("regional_revenue")),
        "category_distribution": get_base64_img(chart_paths.get("category_distribution"))
    }
    
    # Set up Jinja2 environment
    env = Environment(loader=FileSystemLoader(templates_dir))
    template = env.get_template("dashboard_template.html")
    
    # Convert DataFrames to dict/list of dicts for Jinja template processing
    aggregates_serializable = {}
    for key, df in aggregates.items():
        aggregates_serializable[key] = df.to_dict(orient="records")
        
    # Render template
    rendered_html = template.render(
        summary=summary_metrics,
        aggregates=aggregates_serializable,
        audit=audit_log,
        charts=charts_base64
    )
    
    # Write to file
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(rendered_html)
        
    print(f"Generated HTML dashboard at: {output_path}")


def export_to_excel(clean_df, summary_metrics, aggregates, output_path):
    """
    Exports clean data and summary tables to a multi-sheet Excel file with professional styling.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    wb = Workbook()
    
    # Style definitions
    font_family = "Segoe UI"
    title_font = Font(name=font_family, size=16, bold=True, color="FFFFFF")
    header_font = Font(name=font_family, size=11, bold=True, color="FFFFFF")
    data_font = Font(name=font_family, size=11, color="000000")
    total_font = Font(name=font_family, size=11, bold=True, color="000000")
    
    title_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid") # Dark Slate
    header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid") # Slate
    zebra_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid") # Very light grey/blue
    total_fill = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid") # Grey
    
    thin_border = Border(
        left=Side(style='thin', color='DDDDDD'),
        right=Side(style='thin', color='DDDDDD'),
        top=Side(style='thin', color='DDDDDD'),
        bottom=Side(style='thin', color='DDDDDD')
    )
    double_bottom_border = Border(
        top=Side(style='thin', color='000000'),
        bottom=Side(style='double', color='000000')
    )
    
    center_align = Alignment(horizontal="center", vertical="center")
    left_align = Alignment(horizontal="left", vertical="center")
    right_align = Alignment(horizontal="right", vertical="center")
    
    # 1. Sheet 1: Overview Dashboard
    ws_over = wb.active
    ws_over.title = "Overview"
    ws_over.views.sheetView[0].showGridLines = True
    
    # Title Block
    ws_over.merge_cells("A1:D2")
    ws_over["A1"] = "Executive Sales & Operations Report"
    ws_over["A1"].font = title_font
    ws_over["A1"].fill = title_fill
    ws_over["A1"].alignment = center_align
    
    # KPI Metrics Table
    ws_over["A4"] = "Core Metric"
    ws_over["B4"] = "Value"
    ws_over["A4"].font = header_font
    ws_over["A4"].fill = header_fill
    ws_over["B4"].font = header_font
    ws_over["B4"].fill = header_fill
    ws_over["A4"].alignment = left_align
    ws_over["B4"].alignment = right_align
    
    kpis = [
        ("Total Sales (Net Revenue)", summary_metrics["TotalNetRevenue"], "$#,##0.00"),
        ("Total Orders", summary_metrics["TotalOrders"], "#,##0"),
        ("Total Quantity Sold", summary_metrics["TotalQuantity"], "#,##0"),
        ("Average Order Value (AOV)", summary_metrics["AverageOrderValue"], "$#,##0.00"),
        ("Average Order Discount", summary_metrics["AverageDiscount"], "0.00%")
    ]
    
    for idx, (label, val, fmt) in enumerate(kpis):
        row = 5 + idx
        ws_over.cell(row=row, column=1, value=label).font = data_font
        cell_val = ws_over.cell(row=row, column=2, value=val)
        cell_val.font = total_font if idx == 0 else data_font
        cell_val.number_format = fmt
        cell_val.alignment = right_align
        
        # Borders
        ws_over.cell(row=row, column=1).border = thin_border
        cell_val.border = thin_border
        
    # Autofit Overview columns
    ws_over.column_dimensions['A'].width = 30
    ws_over.column_dimensions['B'].width = 20
    
    # Helper function to write standard tables with formatting
    def write_sheet_table(ws_name, title, df, number_formats=None):
        ws = wb.create_sheet(title=ws_name)
        ws.views.sheetView[0].showGridLines = True
        
        # Headers
        for col_idx, col_name in enumerate(df.columns):
            cell = ws.cell(row=1, column=col_idx+1, value=col_name)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center_align
            
        # Data Rows
        for row_idx, row_data in enumerate(df.itertuples(index=False)):
            r = row_idx + 2
            is_zebra = (row_idx % 2 == 1)
            for col_idx, val in enumerate(row_data):
                cell = ws.cell(row=r, column=col_idx+1)
                
                # Check for NaT/NaN and convert to None or string
                if pd.isna(val):
                    cell.value = ""
                elif isinstance(val, pd.Timestamp):
                    cell.value = val.strftime('%Y-%m-%d')
                    cell.alignment = center_align
                else:
                    cell.value = val
                    
                cell.font = data_font
                cell.border = thin_border
                
                if is_zebra:
                    cell.fill = zebra_fill
                    
                # Format numbers
                col_name = df.columns[col_idx]
                if number_formats and col_name in number_formats:
                    cell.number_format = number_formats[col_name]
                    cell.alignment = right_align
                elif isinstance(val, (int, float)):
                    if "revenue" in col_name.lower() or "price" in col_name.lower() or "value" in col_name.lower():
                        cell.number_format = "$#,##0.00"
                        cell.alignment = right_align
                    elif "percent" in col_name.lower() or "discount" in col_name.lower():
                        cell.number_format = "0.00%" if val <= 1.0 else "0.00"
                        cell.alignment = right_align
                    else:
                        cell.number_format = "#,##0"
                        cell.alignment = right_align
                else:
                    cell.alignment = left_align
                    
        # Autofit column widths
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val_str = str(cell.value or '')
                if len(val_str) > max_len:
                    max_len = len(val_str)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 12)
            
    # Number format specifications for clean sheets
    formats = {
        "OrderDate": "YYYY-MM-DD",
        "UnitPrice": "$#,##0.00",
        "Discount": "0.00%",
        "GrossRevenue": "$#,##0.00",
        "DiscountAmount": "$#,##0.00",
        "NetRevenue": "$#,##0.00",
        "TotalNetRevenue": "$#,##0.00",
        "AvgDiscount": "0.00%",
        "AvgPrice": "$#,##0.00",
        "AvgOrderValue": "$#,##0.00",
        "MoMGrowthPercent": "0.00\"%\""
    }
    
    # 2. Sheet 2: Processed & Cleaned Data
    write_sheet_table("Clean Dataset", "Cleaned Transactions", clean_df, formats)
    
    # 3. Sheet 3: Monthly Trends
    write_sheet_table("Monthly Trends", "Monthly Performance", aggregates["monthly"], formats)
    
    # 4. Sheet 4: Regional Performance
    write_sheet_table("Regional Sales", "Sales by Region", aggregates["regional"], formats)
    
    # 5. Sheet 5: Product Performance
    write_sheet_table("Product Sales", "Top Products", aggregates["products"], formats)
    
    # 6. Sheet 6: Customer Performance
    write_sheet_table("Customer Performance", "Top Customers", aggregates["customers"], formats)
    
    # Save Workbook
    wb.save(output_path)
    print(f"Exported detailed styled Excel report to: {output_path}")
