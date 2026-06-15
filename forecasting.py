import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression
from prophet import Prophet
import warnings
import logging

# Configure logging to suppress verbose Prophet output
logging.getLogger('prophet').setLevel(logging.ERROR)
logging.getLogger('cmdstanpy').setLevel(logging.ERROR)
warnings.filterwarnings('ignore')

base_dir = r"d:\Union_budget_analysis"
data_dir = os.path.join(base_dir, "data")
images_dir = os.path.join(base_dir, "images")

# Load clean budget data
clean_path = os.path.join(data_dir, "clean_budget.csv")
df = pd.read_csv(clean_path)

# Filter for ministries
df_min = df[df['Type'] == 'Ministry'].copy()

# List of target ministries for forecasting
target_ministries = [
    "Ministry of Defence",
    "Ministry of Education",
    "Ministry of Health and Family Welfare",
    "Ministry of Railways"
]

# Standardize year formatting to numeric year (e.g., "2023-2024" -> 2023)
def get_start_year(year_str):
    return int(year_str.split('-')[0])

df_min['Start_Year'] = df_min['Year'].apply(get_start_year)

future_years = [2026, 2027, 2028]
future_year_strs = ["2026-2027", "2027-2028", "2028-2029"]

forecast_results = []

for min_name in target_ministries:
    print(f"\n=====================================")
    print(f"Forecasting for: {min_name}")
    
    df_m = df_min[df_min['Name'] == min_name].sort_values(by='Start_Year').copy()
    if len(df_m) < 3:
        print(f"Warning: Not enough data for {min_name}. Found {len(df_m)} rows.")
        continue
        
    X_hist = df_m['Start_Year'].values.reshape(-1, 1)
    y_hist = df_m['Total_Allocation'].values
    
    # 1. Linear Regression Model
    lr = LinearRegression()
    lr.fit(X_hist, y_hist)
    
    # Predict historical and future
    y_hist_lr = lr.predict(X_hist)
    X_fut = np.array(future_years).reshape(-1, 1)
    y_fut_lr = lr.predict(X_fut)
    
    # 2. Prophet Model
    prophet_df = pd.DataFrame({
        'ds': [pd.Timestamp(f"{yr}-04-01") for yr in df_m['Start_Year']],
        'y': df_m['Total_Allocation'].values
    })
    
    # Fit Prophet with no seasonality
    m = Prophet(
        yearly_seasonality=False,
        weekly_seasonality=False,
        daily_seasonality=False,
        changepoint_prior_scale=0.001
    )
    
    try:
        m.fit(prophet_df)
        
        # Create future dataframe
        future_ds = pd.DataFrame({
            'ds': [pd.Timestamp(f"{yr}-04-01") for yr in future_years]
        })
        full_df = pd.concat([prophet_df[['ds']], future_ds], ignore_index=True)
        
        forecast = m.predict(full_df)
        
        y_hist_prophet = forecast['yhat'].values[:3]
        y_fut_prophet = forecast['yhat'].values[3:]
    except Exception as e:
        print(f"Error fitting Prophet: {e}. Falling back to Linear Regression values.")
        y_hist_prophet = y_hist_lr
        y_fut_prophet = y_fut_lr
        
    # Print results comparison
    print("Year | Actual | LR Forecast | Prophet Forecast")
    for i in range(3):
        print(f"{df_m['Year'].iloc[i]} | {y_hist[i]:,.2f} | {y_hist_lr[i]:,.2f} | {y_hist_prophet[i]:,.2f}")
    print("Future Projections:")
    for i in range(3):
        print(f"{future_year_strs[i]} | - | {y_fut_lr[i]:,.2f} | {y_fut_prophet[i]:,.2f}")
        
    # Append results
    for i in range(3):
        forecast_results.append({
            "Ministry": min_name,
            "Year": df_m['Year'].iloc[i],
            "Type": "Historical",
            "Actual": y_hist[i],
            "LR_Forecast": y_hist_lr[i],
            "Prophet_Forecast": y_hist_prophet[i]
        })
    for i in range(3):
        forecast_results.append({
            "Ministry": min_name,
            "Year": future_year_strs[i],
            "Type": "Forecasted",
            "Actual": np.nan,
            "LR_Forecast": y_fut_lr[i],
            "Prophet_Forecast": y_fut_prophet[i]
        })
        
    # Save a comparison plot
    plt.figure(figsize=(10, 5))
    years_all = list(df_m['Year'].values) + future_year_strs
    
    # Plot Actuals
    plt.plot(df_m['Year'].values, y_hist, marker='o', label='Actual Allocations', linewidth=2.5, color='#333333', zorder=5)
    
    # Plot LR
    lr_vals = list(y_hist_lr) + list(y_fut_lr)
    plt.plot(years_all, lr_vals, marker='x', linestyle='--', label='Linear Regression Projection', linewidth=2, color='#4682B4')
    
    # Plot Prophet
    prophet_vals = list(y_hist_prophet) + list(y_fut_prophet)
    plt.plot(years_all, prophet_vals, marker='s', linestyle=':', label='Prophet Projection', linewidth=2, color='#CD5C5C')
    
    plt.title(f"Budget Forecast Comparison for {min_name} (2023 - 2029)", fontsize=12, fontweight='bold', pad=15)
    plt.xlabel("Financial Year", fontsize=10, fontweight='bold')
    plt.ylabel("Allocation (in Rs. Crores)", fontsize=10, fontweight='bold')
    plt.legend(loc='upper left')
    plt.tight_layout()
    
    clean_name_fn = min_name.lower().replace(" ", "_").replace("'", "")
    p_path = os.path.join(images_dir, f"forecast_{clean_name_fn}.png")
    plt.savefig(p_path, dpi=200)
    plt.close()
    print(f"Saved plot: {p_path}")

# Save results to csv
df_fc = pd.DataFrame(forecast_results)
fc_path = os.path.join(data_dir, "budget_forecasts.csv")
df_fc.to_csv(fc_path, index=False)
print(f"\nSaved all forecast results to {fc_path}")
