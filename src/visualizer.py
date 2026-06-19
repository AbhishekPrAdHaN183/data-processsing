import os
import matplotlib.pyplot as plt

# Define color palette matching a sleek dashboard design
PRIMARY_COLOR = "#0f172a"  # Slate 900
SECONDARY_COLOR = "#0ea5e9"  # Sky 500
ACCENT_COLOR = "#10b981"  # Emerald 500
GRID_COLOR = "#e2e8f0"  # Slate 200
MUTED_TEXT = "#64748b"  # Slate 500
COLORS = ["#0ea5e9", "#10b981", "#f59e0b", "#6366f1", "#ec4899", "#14b8a6"]

def apply_plot_styles(ax):
    """
    Applies custom clean styles to a matplotlib axes object.
    """
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color(GRID_COLOR)
    ax.spines['bottom'].set_color(GRID_COLOR)
    ax.tick_params(colors=MUTED_TEXT, labelsize=9)
    ax.yaxis.label.set_color(PRIMARY_COLOR)
    ax.xaxis.label.set_color(PRIMARY_COLOR)
    ax.title.set_color(PRIMARY_COLOR)
    ax.grid(True, linestyle='--', alpha=0.5, color=GRID_COLOR)

def plot_revenue_trend(monthly_df, out_path):
    """
    Generate and save a modern line chart for monthly revenue trend.
    """
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    
    fig, ax = plt.subplots(figsize=(8, 4), dpi=300, facecolor='none')
    ax.set_facecolor('none')
    
    # Plot line and fill area
    ax.plot(monthly_df['YearMonth'], monthly_df['TotalNetRevenue'], 
            color=SECONDARY_COLOR, marker='o', linewidth=2.5, markersize=6, label='Net Revenue')
    ax.fill_between(monthly_df['YearMonth'], monthly_df['TotalNetRevenue'], 
                    color=SECONDARY_COLOR, alpha=0.15)
    
    # Titles and Labels
    ax.set_title("Monthly Net Revenue Trend ($)", fontsize=12, fontweight='bold', pad=15)
    ax.set_xlabel("Month", fontsize=10, labelpad=8)
    ax.set_ylabel("Revenue ($)", fontsize=10, labelpad=8)
    
    # Format Y axis values as currency
    ax.get_yaxis().set_major_formatter(plt.FuncFormatter(lambda x, loc: "{:,}".format(int(x))))
    
    apply_plot_styles(ax)
    plt.tight_layout()
    plt.savefig(out_path, transparent=True, bbox_inches='tight')
    plt.close()
    print(f"Saved monthly trend chart to {out_path}")

def plot_regional_revenue(regional_df, out_path):
    """
    Generate and save a modern horizontal bar chart for regional revenue.
    """
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    
    fig, ax = plt.subplots(figsize=(6, 4), dpi=300, facecolor='none')
    ax.set_facecolor('none')
    
    # Sort for horizontal bar (bottom up)
    df_sorted = regional_df.sort_values(by="TotalNetRevenue", ascending=True)
    
    bars = ax.barh(df_sorted['Region'], df_sorted['TotalNetRevenue'], 
                   color=ACCENT_COLOR, height=0.6, edgecolor='none')
    
    # Add values on the bar caps
    for bar in bars:
        width = bar.get_width()
        ax.text(width + (width * 0.02), bar.get_y() + bar.get_height()/2,
                f"${width:,.2f}", 
                va='center', ha='left', fontsize=8, color=PRIMARY_COLOR, fontweight='semibold')
                
    ax.set_title("Revenue by Region ($)", fontsize=12, fontweight='bold', pad=15)
    ax.set_xlabel("Revenue ($)", fontsize=10, labelpad=8)
    
    # Pad X axis to fit labels
    max_val = df_sorted['TotalNetRevenue'].max() if not df_sorted.empty else 0
    ax.set_xlim(0, max_val * 1.2)
    ax.get_xaxis().set_major_formatter(plt.FuncFormatter(lambda x, loc: "{:,}".format(int(x))))
    
    apply_plot_styles(ax)
    # Turn off vertical grid for horizontal bars
    ax.grid(axis='x', linestyle='--', alpha=0.5, color=GRID_COLOR)
    ax.grid(visible=False, axis='y')
    
    plt.tight_layout()
    plt.savefig(out_path, transparent=True, bbox_inches='tight')
    plt.close()
    print(f"Saved regional revenue chart to {out_path}")

def plot_category_distribution(category_df, out_path):
    """
    Generate and save a modern doughnut chart for category sales distribution.
    """
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    
    fig, ax = plt.subplots(figsize=(6, 4), dpi=300, facecolor='none')
    ax.set_facecolor('none')
    
    # Plot Pie Chart
    wedges, texts, autotexts = ax.pie(
        category_df['TotalNetRevenue'], 
        labels=category_df['Category'], 
        autopct='%1.1f%%', 
        startangle=90, 
        colors=COLORS[:len(category_df)],
        wedgeprops=dict(width=0.4, edgecolor='w', linewidth=2), # Doughnut style
        textprops=dict(color=PRIMARY_COLOR, fontsize=9, fontweight='semibold')
    )
    
    # Style percentages inside wedges
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontsize(8)
        
    ax.set_title("Sales Distribution by Category", fontsize=12, fontweight='bold', pad=15)
    
    plt.tight_layout()
    plt.savefig(out_path, transparent=True, bbox_inches='tight')
    plt.close()
    print(f"Saved category distribution chart to {out_path}")
