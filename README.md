# Union Budget Analysis Project

A comprehensive data analytics project that processes, cleans, merges, and analyzes India's Union Budget data across three financial years: **FY 2023-24, FY 2024-25, and FY 2025-26**. The project generates key trend insights, compares ministry allocations, implements predictive modeling (Linear Regression and Facebook Prophet) for future allocations, and exposes an interactive dashboard built with Streamlit.

---

## 📁 Directory Structure

The project follows a clean, professional folder structure:
* `data/`: Stores raw Excel spreadsheets (`2023-2024.xls`, `2024-2025.xlsx`, `2025-2026.xls`) as well as the processed master files (`union_budget_master.csv`, `clean_budget.csv`) and forecast results (`budget_forecasts.csv`).
* `notebooks/`: Contains step-by-step Jupyter Notebooks for cleaning, EDA, visualization, and modeling.
* `images/`: Stores publication-quality visualizations generated from the analysis.
* `dashboard/`: Houses the interactive Streamlit dashboard application (`app.py`).
* `report/`: Contains the Executive Report detailing 15 key budget insights and the 25-question Interview Preparation Guide.

---

## 🛠️ Data Processing & Cleaning Pipeline

The data cleaning pipeline is implemented in [1_data_cleaning_and_merging.ipynb](notebooks/1_data_cleaning_and_merging.ipynb) and [data_cleaning.py](data_cleaning.py):
1. **Spreadsheet Structure Parsing**: Since the Excel files contain hierarchical allocations (where parent Ministry rows summarize the sub-department rows), the parser checks if a row is a department by scanning for a serial number (using regex `r'^\d+\.?0?$'`) in `Unnamed: 2`.
2. **Ministry Name Standardization**: Standardizes typographical and formatting inconsistencies across years, such as corrected spelling errors (e.g. correcting `"Deparment of Space"` to `"Department of Space"`) and removing double spacing.
3. **Numeric Cleaning**: Cleans all allocation values (Revenue, Capital, and Total) by stripping commas, spaces, dashes (e.g. `"-"` representing zero outlay), and casting to floating-point numbers in Rs. Crores.
4. **Temporal Merging**: Adds a `Year` column and merges the annual sheets into a single, flat CSV dataset (`data/clean_budget.csv`).

---

## 📊 Exploratory Data Analysis & Visualizations

We perform complete EDA in [2_eda_and_visualization.ipynb](notebooks/2_eda_and_visualization.ipynb) and generate publication-quality figures saved in the `images/` folder:
* **Yearly Budget Totals**: Identifies that India's total budget grew by **12.5%** over two years (crossing **Rs. 50.6 Lakh Crores** in FY 25-26).
* **Top 10 Ministry Allocations**: Displays a bar chart of the highest allocated ministries (with Defence, Road Transport, and Railways dominating outlays).
* **Budget Distribution Share**: Uses a pie chart to visualize the distribution share (Top 5 ministries make up over **67%** of the operational budget).
* **Ministry Allocation Heatmap**: Displays an allocation heatmap of the Top 10 ministries across years for quick scan of funding density.
* **YoY Growth Rates**: Calculates and displays YoY growth percentages for the top ministries.

---

## 🔮 Trend Analysis & Forecasting Projections

We compute the 3-Year Compound Annual Growth Rate (CAGR) for all ministries in [3_trend_analysis_and_forecasting.ipynb](notebooks/3_trend_analysis_and_forecasting.ipynb):
* **Fastest Growing Ministries**: **Ministry of Steel** (CAGR **592.3%**), **Ministry of Corporate Affairs** (CAGR **291.0%**), and **Ministry of New & Renewable Energy** (CAGR **61.2%**).
* **Declining Sectors**: **Petroleum and Natural Gas** (CAGR **-31.3%**) and **Civil Aviation** (CAGR **-12.2%**).

### Forecasting Projections (FY 2026 - 2029)
We trained **Linear Regression** (Ols trend) and **Facebook Prophet** (regularized linear trend) to project allocations for the next 3 years for four major ministries:
* **Defence**: Projected to cross **Rs. 800,000 Crores** by FY 2028-29.
* **Education**: Projected to reach **Rs. 152,000 Crores** by FY 2028-29.
* **Health**: Projected to grow to **Rs. 114,000 Crores** by FY 2028-29.
* **Railways**: Projected to approach **Rs. 280,000 Crores** by FY 2028-29.

---

## 🖥️ Streamlit Dashboard Features

The dashboard [app.py](dashboard/app.py) provides a modern interactive UI:
1. **Interactive Filters**: Toggle between different financial years, ministries, and download datasets.
2. **KPI Metrics**: Cards displaying Total Outlay, Revenue Exp, Capital Exp, and Capital Share % with real-time updates.
3. **Interactive Charts**: Responsive line, bar, and pie charts built with Plotly.
4. **Predictive Analytics Section**: Allows selecting a specific ministry to visualize historical actuals vs. model forecasts side-by-side.

---

## 🚀 How to Run Locally

### 1. Prerequisites
Ensure you have Python installed (Python 3.10+ recommended) and the required packages.

### 2. Installation
Install all project dependencies:
```bash
pip install pandas openpyxl xlrd matplotlib seaborn scikit-learn prophet plotly streamlit
```

### 3. Run the Processing Pipeline
Run the data cleaning and forecasting scripts to generate all CSVs and plots:
```bash
python data_cleaning.py
python eda_visualization.py
python forecasting.py
```

### 4. Run the Streamlit Dashboard
Launch the interactive dashboard locally:
```bash
streamlit run dashboard/app.py
```
Open the local URL (usually `http://localhost:8501`) in your browser to interact with the dashboard.
