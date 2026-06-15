# Data Science Interview Preparation Guide - Union Budget Analysis

This guide contains 25 interview questions and detailed model answers related to this project, tailored for a 2026 graduate. It covers data cleaning, exploratory data analysis, visualizations, trend modeling, forecasting, and business insights.

---

### Part 1: Data Cleaning & Merging Questions

#### Q1: What was the structure of the raw budget datasets, and what major data quality issues did you detect during the initial analysis?
**Model Answer:**
The raw budget datasets were provided as Excel files (`.xls` and `.xlsx`). `Sheet1` contained a hierarchical structure of budget allocations:
* Column `Unnamed: 2` contained serial numbers (e.g., `1.`, `2.`, `3.`) for departments or ministry names when there were no sub-departments.
* Column `Unnamed: 3` contained the names of sub-departments.
* Columns `Unnamed: 6`, `Unnamed: 7`, and `Unnamed: 9` represented Revenue, Capital, and Total allocations respectively, denominated in Rs. Crores.
* Column `Unnamed: 12` contained page numbers.

The major data quality issues identified were:
1. **Typographical Errors in Key Identifiers**: For example, in FY 2023-24, row 148 had the name `"Deparment of Space"` instead of `"Department of Space"`.
2. **Inconsistent Ministry Spacing**: Spacing in ministry names differed across years (e.g., `"Ministry of  AYUSH"` with double spaces in FY 23-24 vs. `"Ministry of AYUSH"` in FY 24-25).
3. **Non-breaking Spaces and Carriage Returns**: Hidden characters like `\xa0` and `\n` were embedded in names (e.g., `"Ministry of AYUSH\n"`).
4. **Numeric Representation Nuances**: Numbers were formatted as strings with commas (e.g., `"124,982.96"`) or dashes (`"-"` or `"-"`) representing zero allocations.

#### Q2: How did you distinguish between a Ministry-level row and a Department-level row in your parsing script?
**Model Answer:**
By analyzing the spreadsheet layout, I discovered a consistent structural pattern:
* **Department rows** always had a serial number in column `Unnamed: 2` (such as `"1."`, `"10."`, or parsed as a float `"1.0"`) and the actual department name in column `Unnamed: 3`.
* **Ministry rows** contained the name of the ministry directly in `Unnamed: 2` (without any leading digits or serial numbers) and had a null (`NaN`) value in `Unnamed: 3`.

Using this heuristic, I wrote a regular expression `r'^\d+\.?0?$'` to check if `Unnamed: 2` represented a serial number. If it matched, the row was classified as a `"Department"` and mapped to the last seen parent ministry. If it did not match, the row was classified as a `"Ministry"`.

#### Q3: How did you handle standardizing ministry names across multiple financial years?
**Model Answer:**
I created a standardization pipeline:
1. **Whitespace Cleaning**: Replaced all non-breaking spaces (`\xa0` and `\u00a0`) and carriage returns (`\n`) with standard spaces, then collapsed multiple spaces into a single space and stripped leading/trailing spaces.
2. **Explicit Mapping Dictionary**: Created a lookup dictionary to map common variations to a canonical name (e.g., mapping `"Ministry of  AYUSH"`, `"Ministry of Ayush"`, and `"Ministry of AYUSH\n"` to `"Ministry of AYUSH"`, and correcting `"Deparment of Space"` to `"Department of Space"`).
3. **Default Fallback**: If a name was not in the mapping, the stripped, space-collapsed version was used.

#### Q4: Why is it important to use `encoding='utf-8-sig'` when saving files containing the Indian Rupee symbol (₹) or other unicode characters in Python on Windows?
**Model Answer:**
The Indian Rupee symbol (₹) is a Unicode character. If we save a CSV using standard `'utf-8'` on Windows, Excel might not render the unicode characters correctly because it expects a Byte Order Mark (BOM) to detect UTF-8 encoding. Using `encoding='utf-8-sig'` writes a UTF-8 BOM at the beginning of the file, which forces Microsoft Excel on Windows to open and display the unicode symbols correctly instead of rendering them as garbled text (mojibake).

#### Q5: How did you handle missing values or non-numeric representations like "-" in the allocation columns?
**Model Answer:**
I implemented a `clean_numeric` helper function that:
1. Checked if the value was null/NaN and returned `0.0`.
2. Converted the value to a string, stripped commas, and removed all spaces.
3. If the string was empty, `"-"`, `"-"` (em-dash), or `="..."`, it returned `0.0`.
4. Otherwise, it attempted to cast the cleaned string to a float. If casting failed due to an unexpected string pattern, it fell back to `0.0`.

---

### Part 2: Exploratory Data Analysis & Visualizations Questions

#### Q6: What does the term "Exploratory Data Analysis (EDA)" mean, and what were the primary statistics you calculated for this project?
**Model Answer:**
EDA is the process of examining a dataset to summarize its main characteristics, often using visual methods, before performing formal modeling. For this project, I calculated:
* **Total Yearly Budgets**: Aggregated allocations at the Ministry level for each financial year to compute total government outlays.
* **Top Ministries**: Identified the largest budget allocations by sorting total allocations in descending order for FY 2025-26.
* **Capital vs. Revenue Splits**: Evaluated how much budget went towards operational costs (Revenue) vs. asset creation (Capital).
* **Summary Distributions**: Grouped by Year and computed count, mean, standard deviation, min, max, and percentiles to analyze allocation spreads.

#### Q7: Why is it critical to filter by `Type == 'Ministry'` or `Type == 'Department'` before calculating total allocations?
**Model Answer:**
Because the sheet has a hierarchical structure where the Ministry row represents the sum of all its component Department rows. If we sum all rows without filtering by `Type`, we will double-count the allocations (adding both the department budgets and their parent ministry summaries). To calculate the true total budget, we must filter for `Type == 'Ministry'` only.

#### Q8: How does a bar chart compare to a pie chart for representing budget distribution, and which is preferred when there are 56 ministries?
**Model Answer:**
A pie chart represents parts of a whole but becomes unreadable when there are too many categories (like 56 ministries), leading to overlapping labels and visual clutter. A bar chart is far superior for comparison because it aligns items along a single axis, making it easy to compare lengths.
For this project, I used:
* A **bar chart** to display the Top 10 ministries clearly.
* A **pie chart** only after grouping the top 5 ministries and aggregating the remaining 51 into a single "Others" category, keeping the slices clear and readable.

#### Q9: What is a heatmap, and how did it help you analyze the budget data?
**Model Answer:**
A heatmap is a graphical representation of data where individual values contained in a matrix are represented as colors. For this project, I pivoted the allocations of the Top 10 ministries across the 3 financial years and plotted it as a heatmap. This allowed stakeholders to scan which ministries had the largest budgets (indicated by darker shades) and observe if their budgets grew or remained stable over time without reading a dense table.

#### Q10: How did you ensure your visualizations met professional, presentation-ready design standards?
**Model Answer:**
I followed strict design guidelines:
1. **Typography**: Set a clean, modern sans-serif font family.
2. **Curated Palette**: Avoided default bright red/green colors. Instead, I used a premium corporate color palette (slate blue `#2B5C8F`, steel blue `#4682B4`, and muted coral `#E9967A`).
3. **Data Labels**: Placed precise allocation labels above lines/bars to avoid requiring readers to trace lines back to the axis.
4. **Layout**: Ensured high DPI (200) for crisp rendering and used tight layout configurations to prevent label clipping.

---

### Part 3: Trend Analysis Questions

#### Q11: What is Compound Annual Growth Rate (CAGR), and what is its mathematical formula?
**Model Answer:**
CAGR is the geometric progression rate that provides a constant rate of return over a time period, smoothing out year-over-year fluctuations. The formula is:
$$\text{CAGR} = \left( \frac{\text{Ending Value}}{\text{Beginning Value}} \right)^{\frac{1}{n}} - 1$$
Where:
* **Ending Value** is the budget in FY 2025-2026.
* **Beginning Value** is the budget in FY 2023-2024.
* **$n$** is the number of compounding periods (in this case, $n = 2$ years).

#### Q12: Why is CAGR a better metric than average annual growth rate for evaluating budget trends over several years?
**Model Answer:**
The average annual growth rate (arithmetic mean of annual growth percentages) can be misleading due to compounding effects, especially with high volatility. CAGR represents the true steady annual growth rate required to get from the initial to the final value, making it highly accurate for compounding assets or multi-year budget shifts.

#### Q13: Which ministry had the highest growth CAGR in your analysis, and what was the rate?
**Model Answer:**
The **Ministry of Steel** had the highest growth rate, jumping from Rs. 70.15 Crores in FY 23-24 to Rs. 486.20 Crores in FY 25-26, showing a CAGR of **592.3%**. (Note: The Ministry of Corporate Affairs also had a massive CAGR of **291.0%**, rising from Rs. 756.19 Crores to Rs. 11,634.00 Crores).

#### Q14: Which major ministry saw a significant decline in allocation, and what might be the strategic reason?
**Model Answer:**
The **Ministry of Petroleum and Natural Gas** saw a sharp decline, with a negative CAGR of **-31.3%** (falling from Rs. 41,007.72 Crores to Rs. 19,326.90 Crores). Strategically, this indicates a reduction in domestic oil/fertilizer subsidies or a shift from public capital support for oil PSUs towards direct green energy funding (as seen in the 61.2% CAGR increase for the Ministry of New and Renewable Energy).

#### Q15: How did you compute Year-over-Year (YoY) growth in Python?
**Model Answer:**
I pivoted the dataframe to have ministries as rows and years as columns, and then applied the percentage change formula:
```python
df_pivot['YoY_24_25_%'] = ((df_pivot['2024-2025'] - df_pivot['2023-2024']) / df_pivot['2023-2024']) * 100
df_pivot['YoY_25_26_%'] = ((df_pivot['2025-2026'] - df_pivot['2024-2025']) / df_pivot['2024-2025']) * 100
```

---

### Part 4: Forecasting & Modeling Questions

#### Q16: Describe the two forecasting models you implemented. How do they operate?
**Model Answer:**
1. **Linear Regression (LR)**: A parametric machine learning model that fits a straight line ($y = mx + c$) through the historical data points using Ordinary Least Squares (OLS). It projects a constant annual increment in allocations.
2. **Facebook Prophet**: An additive regression model developed by Meta. It models time series with three main components: trend, seasonality (yearly, weekly, daily), and holiday effects. Since our data is yearly, I disabled all intra-year seasonalities, resulting in Prophet fitting a regularized trend curve.

#### Q17: What are the main limitations of training forecasting models on a dataset containing only three time points?
**Model Answer:**
Having only three data points (years 2023, 2024, and 2025) introduces severe limitations:
1. **Overfitting risk**: A model can fit the three points almost perfectly, but this may not represent long-term trends.
2. **Seasonality omission**: We cannot capture cyclical patterns or mid-term economic cycles.
3. **No test split**: We cannot perform a standard train-test split (e.g., 80/20) to validate model performance, as withholding even one year leaves too little data for training.
4. **Prophet limitation**: Prophet is designed for high-frequency (daily/weekly) data with multiple cycles. On three points, it acts as a simple linear extrapolator with heavy regularization.

#### Q18: What adjustments did you make to the Facebook Prophet model to make it run on annual data with only three points?
**Model Answer:**
To prevent Prophet from throwing errors or producing nonsense forecasts, I:
1. Set `yearly_seasonality=False`, `weekly_seasonality=False`, and `daily_seasonality=False` to turn off sub-yearly seasonality modeling.
2. Set `changepoint_prior_scale=0.001` (extremely low) to prevent it from detecting trend shifts on such a tiny dataset, forcing it to maintain a stable, linear projection.
3. Formatted the dates as standard pandas Timestamps (e.g. `2023-04-01`) for the `ds` column.

#### Q19: Compare the performance and projections of Linear Regression vs. Prophet for the Ministry of Defence.
**Model Answer:**
* For **Ministry of Defence**, the actual allocations were:
  * FY 23-24: Rs. 593,537.64 Cr
  * FY 24-25: Rs. 621,540.85 Cr
  * FY 25-26: Rs. 681,210.27 Cr
* **Linear Regression** fits a line that minimizes errors across all three years. It projects:
  * FY 26-27: Rs. 719,768.88 Cr
  * FY 28-29: Rs. 807,441.51 Cr
* **Prophet** applies L2 regularization on the trend slope. It projects:
  * FY 26-27: Rs. 719,612.70 Cr
  * FY 28-29: Rs. 807,331.89 Cr
The two projections are very close because, with all seasonalities disabled, both models default to linear extrapolation of the three points.

#### Q20: If you had 15 years of budget data, how would you change your validation strategy?
**Model Answer:**
With 15 years of data, I would implement **Time Series Cross-Validation (Rolling Origin)**:
* Train on years 1–10, test on year 11.
* Train on years 1–11, test on year 12, and so on.
Alternatively, I would use a simple temporal split (e.g. training on the first 12 years and evaluating on the final 3 years) using metrics like Mean Absolute Percentage Error (MAPE) or Root Mean Squared Error (RMSE) to compare model accuracy.

---

### Part 5: Business Insights & Dashboard Questions

#### Q21: What were the top 3 priorities of the government as revealed by the FY 2025-26 allocations?
**Model Answer:**
Based on the data, the top 3 operational priorities are:
1. **National Security**: Ministry of Defence received the largest share (**Rs. 6.81 Lakh Crores**).
2. **Infrastructure**: Massive capital allocations went to **Road Transport & Highways** (Rs. 2.9 Lakh Crores) and **Railways** (Rs. 2.55 Lakh Crores).
3. **Green Transition**: **New & Renewable Energy** outlay grew at a CAGR of **61.2%** to reach Rs. 26,615 Crores.

#### Q22: How does a Streamlit dashboard add value to a static business report?
**Model Answer:**
A Streamlit dashboard allows decision-makers to interactively explore the data:
* **Interactive Filters**: Users can zoom in on specific ministries, sectors, or years.
* **KPI Summaries**: Displays dynamic metric cards that update instantly.
* **Dynamic Projections**: Shows interactive charts where users can toggle between different models.
* **Self-Service Export**: Includes download buttons for CSV files, saving developers from running custom queries for business users.

#### Q23: What is the difference between Revenue Allocation and Capital Allocation in the context of government budgeting?
**Model Answer:**
* **Revenue Allocation** is for operational expenses (salaries, pensions, interest payments, administrative costs) that do not result in asset creation.
* **Capital Allocation** is for investments that create physical or financial assets (infrastructure construction, machinery, loans to states).
A healthy budget balances revenue needs while increasing capital allocations to drive long-term GDP growth.

#### Q24: What are the key elements of a production-ready Streamlit application?
**Model Answer:**
Key elements include:
1. **Modular Layout**: Using columns, tabs, and expanders to organize information.
2. **Session State & Caching**: Using `@st.cache_data` to load data once, ensuring fast transitions.
3. **Error Handling**: Wrapping database/file reads in try-except blocks with clean user messages.
4. **Interactive Components**: Including sliders, selectboxes, and download buttons.
5. **Responsive Charts**: Using Plotly or Streamlit charts that scale nicely on mobile and desktop.

#### Q25: How would you explain this project's findings to a non-technical stakeholder?
**Model Answer:**
I would focus on the "story" behind the numbers:
* The government's total budget grew by 12.5% over two years, crossing Rs. 50 Lakh Crores.
* Major funds are directed towards national security (Defence) and building infrastructure (highways and railways).
* The fastest-growing area is green energy (Renewable Energy grew 61% annually), while direct fossil fuel support (Petroleum) is decreasing.
* While social sectors like Education and Health are growing steadily (around 6-7% annually), they are outpaced by the infrastructure expansion.
* Projections indicate these trends will continue to rise over the next three years.
