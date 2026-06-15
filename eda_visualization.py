import pandas as pd
import os
import matplotlib.pyplot as plt
import seaborn as sns

base_dir = r"d:\Union_budget_analysis"
data_dir = os.path.join(base_dir, "data")
images_dir = os.path.join(base_dir, "images")

# Set plotting style for professional look
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Helvetica', 'Arial', 'DejaVu Sans']
plt.rcParams['figure.dpi'] = 150
sns.set_theme(style="whitegrid")

# Modern, premium color palette
colors = ['#1f77b4', '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
custom_palette = sns.color_palette(["#2B5C8F", "#4682B4", "#48D1CC", "#E9967A", "#CD5C5C", "#8A2BE2", "#5F9EA0", "#D2691E", "#708090", "#2E8B57"])

# Load clean budget data
clean_path = os.path.join(data_dir, "clean_budget.csv")
df = pd.read_csv(clean_path)

# Filter for ministries (since ministries contain total sums, departments are subsets)
df_min = df[df['Type'] == 'Ministry'].copy()

# 1. Total Allocations by Year
yearly_totals = df_min.groupby('Year')['Total_Allocation'].sum().reset_index()
print("Yearly Totals:")
print(yearly_totals)

# Plot 1: Yearly Spending Trend
plt.figure(figsize=(8, 5))
ax = sns.lineplot(data=yearly_totals, x='Year', y='Total_Allocation', marker='o', linewidth=3, markersize=8, color='#2B5C8F')
plt.title("India's Union Budget Allocation Trend (2023 - 2026)", fontsize=14, fontweight='bold', pad=15)
plt.xlabel("Financial Year", fontsize=11, fontweight='bold')
plt.ylabel("Total Allocation (in Rs. Crores)", fontsize=11, fontweight='bold')
# Add value labels
for x, y in zip(yearly_totals['Year'], yearly_totals['Total_Allocation']):
    plt.text(x, y + 50000, f"Rs. {y:,.2f} Cr", ha='center', va='bottom', fontsize=9, fontweight='bold', color='#333333')
plt.tight_layout()
p1_path = os.path.join(images_dir, "yearly_spending_trend.png")
plt.savefig(p1_path, dpi=200)
plt.close()
print(f"Saved: {p1_path}")

# Filter for latest year 2025-2026 for top ministry allocations
df_latest = df_min[df_min['Year'] == '2025-2026'].copy()
top_10_latest = df_latest.sort_values(by='Total_Allocation', ascending=False).head(10)

# Plot 2: Top 10 Ministries by Allocation (2025-2026)
plt.figure(figsize=(12, 6))
sns.barplot(data=top_10_latest, x='Total_Allocation', y='Name', palette=custom_palette)
plt.title("Top 10 Ministries by Allocation (FY 2025-2026)", fontsize=14, fontweight='bold', pad=15)
plt.xlabel("Total Allocation (in Rs. Crores)", fontsize=11, fontweight='bold')
plt.ylabel("Ministry", fontsize=11, fontweight='bold')
# Add values to bars
for index, value in enumerate(top_10_latest['Total_Allocation']):
    plt.text(value + 10000, index, f"Rs. {value:,.2f} Cr", va='center', fontsize=9, fontweight='bold', color='#333333')
plt.tight_layout()
p2_path = os.path.join(images_dir, "top_10_ministries_allocation.png")
plt.savefig(p2_path, dpi=200)
plt.close()
print(f"Saved: {p2_path}")

# Plot 3: Budget Distribution (2025-2026) Pie Chart
top_5 = df_latest.sort_values(by='Total_Allocation', ascending=False).head(5)
other_val = df_latest.sort_values(by='Total_Allocation', ascending=False).iloc[5:]['Total_Allocation'].sum()
pie_data = pd.concat([top_5, pd.DataFrame([{"Name": "Others", "Total_Allocation": other_val}])], ignore_index=True)

plt.figure(figsize=(8, 8))
colors_pie = ['#2B5C8F', '#4682B4', '#48D1CC', '#E9967A', '#CD5C5C', '#D3D3D3']
plt.pie(pie_data['Total_Allocation'], labels=pie_data['Name'], autopct='%1.1f%%', startangle=140, 
        colors=colors_pie, textprops={'fontsize': 10, 'weight': 'bold'})
plt.title("Union Budget Distribution (FY 2025-2026)", fontsize=14, fontweight='bold', pad=15)
plt.tight_layout()
p3_path = os.path.join(images_dir, "budget_distribution_pie.png")
plt.savefig(p3_path, dpi=200)
plt.close()
print(f"Saved: {p3_path}")

# Plot 4: Ministry Comparison Chart (Allocations across all 3 years for Top 5 ministries)
top_5_names = df_latest.sort_values(by='Total_Allocation', ascending=False).head(5)['Name'].tolist()
df_top_5_all = df_min[df_min['Name'].isin(top_5_names)].copy()

plt.figure(figsize=(12, 6))
sns.barplot(data=df_top_5_all, x='Name', y='Total_Allocation', hue='Year', palette='Blues_r')
plt.title("Ministry Allocation Comparison Across Years (Top 5)", fontsize=14, fontweight='bold', pad=15)
plt.xlabel("Ministry", fontsize=11, fontweight='bold')
plt.ylabel("Allocation (in Rs. Crores)", fontsize=11, fontweight='bold')
plt.xticks(rotation=15, ha='right')
plt.legend(title="Financial Year", loc='upper right')
plt.tight_layout()
p4_path = os.path.join(images_dir, "ministry_comparison.png")
plt.savefig(p4_path, dpi=200)
plt.close()
print(f"Saved: {p4_path}")

# Plot 5: Heatmap of Ministry Allocations
# Let's pivot top 10 ministries across years
top_10_names = df_latest.sort_values(by='Total_Allocation', ascending=False).head(10)['Name'].tolist()
df_top_10_all = df_min[df_min['Name'].isin(top_10_names)].copy()
df_pivot = df_top_10_all.pivot(index='Name', columns='Year', values='Total_Allocation')
# Reorder index to match top allocation descending
df_pivot = df_pivot.loc[top_10_names]

plt.figure(figsize=(10, 6))
sns.heatmap(df_pivot, annot=True, fmt=",.2f", cmap="Blues", cbar_kws={'label': 'Rs. Crores'}, linewidths=.5)
plt.title("Heatmap of Top 10 Ministry Allocations (Rs. Crores)", fontsize=14, fontweight='bold', pad=15)
plt.xlabel("Financial Year", fontsize=11, fontweight='bold')
plt.ylabel("Ministry", fontsize=11, fontweight='bold')
plt.tight_layout()
p5_path = os.path.join(images_dir, "allocation_heatmap.png")
plt.savefig(p5_path, dpi=200)
plt.close()
print(f"Saved: {p5_path}")

# Plot 6: YoY Growth Rate of Top 5 Ministries
# Let's calculate growth rate
df_top_5_pivot = df_top_5_all.pivot(index='Name', columns='Year', values='Total_Allocation')
df_top_5_pivot['Growth_24_25'] = ((df_top_5_pivot['2024-2025'] - df_top_5_pivot['2023-2024']) / df_top_5_pivot['2023-2024']) * 100
df_top_5_pivot['Growth_25_26'] = ((df_top_5_pivot['2025-2026'] - df_top_5_pivot['2024-2025']) / df_top_5_pivot['2024-2025']) * 100
df_growth = df_top_5_pivot[['Growth_24_25', 'Growth_25_26']].reset_index()
df_growth_melted = df_growth.melt(id_vars='Name', var_name='Period', value_name='Growth_Percentage')
df_growth_melted['Period'] = df_growth_melted['Period'].map({'Growth_24_25': 'FY 2023-24 to 2024-25', 'Growth_25_26': 'FY 2024-25 to 2025-26'})

plt.figure(figsize=(12, 6))
sns.barplot(data=df_growth_melted, x='Name', y='Growth_Percentage', hue='Period', palette='Set2')
plt.title("Year-over-Year Growth Percentage of Top 5 Ministries", fontsize=14, fontweight='bold', pad=15)
plt.xlabel("Ministry", fontsize=11, fontweight='bold')
plt.ylabel("YoY Growth Rate (%)", fontsize=11, fontweight='bold')
plt.xticks(rotation=15, ha='right')
plt.axhline(0, color='grey', linewidth=0.8, linestyle='--')
# Add value labels
for p in plt.gca().patches:
    h = p.get_height()
    if pd.notna(h):
        plt.gca().annotate(f"{h:.1f}%", (p.get_x() + p.get_width() / 2., h),
                           ha='center', va='bottom' if h >= 0 else 'top', fontsize=8, fontweight='bold', color='#333333', xytext=(0, 3 if h >=0 else -10),
                           textcoords='offset points')
plt.legend(title="Growth Period", loc='upper right')
plt.tight_layout()
p6_path = os.path.join(images_dir, "growth_percentage.png")
plt.savefig(p6_path, dpi=200)
plt.close()
print(f"Saved: {p6_path}")
