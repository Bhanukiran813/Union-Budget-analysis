import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import io

# Set page config
st.set_page_config(
    page_title="India Union Budget Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Dark-themed dashboard style with blue accent)
st.markdown("""
<style>
    .main {
        background-color: #f7f9fc;
    }
    .kpi-card {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        text-align: center;
        border-top: 4px solid #1f77b4;
    }
    .kpi-val {
        font-size: 28px;
        font-weight: bold;
        color: #2B5C8F;
    }
    .kpi-lbl {
        font-size: 14px;
        color: #7f8c8d;
        font-weight: bold;
        margin-top: 5px;
    }
    h1, h2, h3 {
        color: #2B5C8F;
    }
</style>
""", unsafe_allow_html=True)

# Define paths
data_dir = os.path.join(os.path.dirname(__file__), "..", "data")

@st.cache_data
def load_data():
    clean_path = os.path.join(data_dir, "clean_budget.csv")
    df = pd.read_csv(clean_path)
    return df

@st.cache_data
def load_forecast_data():
    fc_path = os.path.join(data_dir, "budget_forecasts.csv")
    if os.path.exists(fc_path):
        return pd.read_csv(fc_path)
    return None

try:
    df = load_data()
    df_fc = load_forecast_data()
except Exception as e:
    st.error(f"Error loading datasets: {e}")
    st.stop()

# Filter datasets
df_min = df[df['Type'] == 'Ministry'].copy()
df_dept = df[df['Type'] == 'Department'].copy()

# Sidebar Navigation
st.sidebar.image("https://img.icons8.com/color/96/000000/analytics.png", width=80)
st.sidebar.title("Union Budget Analytics")
st.sidebar.markdown("*India Union Budget Analysis Dashboard (2023-2029)*")
st.sidebar.markdown("---")

view_mode = st.sidebar.radio(
    "Navigation Mode",
    ["Budget Summary Dashboard", "Ministry Analysis", "Growth & CAGR Trends", "Future Projections"]
)

st.sidebar.markdown("---")
st.sidebar.subheader("Download Center")

# Create in-memory CSVs for download buttons
def convert_df_to_csv(dataframe):
    return dataframe.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')

csv_clean = convert_df_to_csv(df)
st.sidebar.download_button(
    label="Download Clean Budget Data",
    data=csv_clean,
    file_name="clean_budget.csv",
    mime="text/csv"
)

if df_fc is not None:
    csv_fc = convert_df_to_csv(df_fc)
    st.sidebar.download_button(
        label="Download Forecast Results",
        data=csv_fc,
        file_name="budget_forecasts.csv",
        mime="text/csv"
    )

st.sidebar.markdown("---")
st.sidebar.info("Union Budget Analysis Project Dashboard.")

# ==========================================
# 1. Budget Summary Dashboard
# ==========================================
if view_mode == "Budget Summary Dashboard":
    st.title("🏛️ India Union Budget Summary Dashboard")
    st.markdown("Overview of the federal allocations, major operational expenditures, and overall financial outlays.")
    
    # Filter for year
    selected_year = st.selectbox("Select Financial Year", ["2023-2024", "2024-2025", "2025-2026"], index=2)
    
    df_year = df_min[df_min['Year'] == selected_year]
    total_outlay = df_year['Total_Allocation'].sum()
    total_rev = df_year['Revenue_Allocation'].sum()
    total_cap = df_year['Capital_Allocation'].sum()
    cap_pct = (total_cap / total_outlay) * 100
    
    # KPI metrics row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-val">₹ {total_outlay:,.2f} Cr</div>
            <div class="kpi-lbl">TOTAL BUDGET OUTLAY</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="kpi-card" style="border-top-color: #2ca02c;">
            <div class="kpi-val">₹ {total_rev:,.2f} Cr</div>
            <div class="kpi-lbl">REVENUE OUTLAY (Ops)</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="kpi-card" style="border-top-color: #ff7f0e;">
            <div class="kpi-val">₹ {total_cap:,.2f} Cr</div>
            <div class="kpi-lbl">CAPITAL OUTLAY (Assets)</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="kpi-card" style="border-top-color: #9467bd;">
            <div class="kpi-val">{cap_pct:.1f} %</div>
            <div class="kpi-lbl">CAPITAL EXP SHARE</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    
    col_l, col_r = st.columns(2)
    
    with col_l:
        st.subheader("📈 Total Budget Spending Trend")
        yearly_totals = df_min.groupby('Year')['Total_Allocation'].sum().reset_index()
        fig_trend = px.line(
            yearly_totals, x='Year', y='Total_Allocation', 
            markers=True, text='Total_Allocation',
            labels={'Total_Allocation': 'Allocation (Rs. Cr)', 'Year': 'Financial Year'}
        )
        fig_trend.update_traces(
            line=dict(color='#2B5C8F', width=3), 
            marker=dict(size=8),
            texttemplate='₹ %{y:,.0f} Cr', textposition='top center'
        )
        fig_trend.update_layout(height=400, margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_trend, use_container_width=True)
        
    with col_r:
        st.subheader("🥧 Budget Allocation Share")
        # Top 5 vs Others
        df_sorted = df_year.sort_values(by='Total_Allocation', ascending=False)
        top_5 = df_sorted.head(5)
        others_sum = df_sorted.iloc[5:]['Total_Allocation'].sum()
        pie_df = pd.concat([
            top_5[['Name', 'Total_Allocation']], 
            pd.DataFrame([{"Name": "Others", "Total_Allocation": others_sum}])
        ], ignore_index=True)
        
        fig_pie = px.pie(
            pie_df, values='Total_Allocation', names='Name',
            color_discrete_sequence=px.colors.qualitative.Prism
        )
        fig_pie.update_layout(height=400, margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_pie, use_container_width=True)
        
    st.markdown("---")
    
    st.subheader(f"📊 Top 10 Ministries by Allocation (FY {selected_year})")
    top_10 = df_year.sort_values(by='Total_Allocation', ascending=False).head(10)
    fig_bar = px.bar(
        top_10, x='Total_Allocation', y='Name', orientation='h',
        text='Total_Allocation', color='Total_Allocation',
        color_continuous_scale='Blues',
        labels={'Total_Allocation': 'Total Allocation (Rs. Crores)', 'Name': 'Ministry'}
    )
    fig_bar.update_layout(yaxis={'categoryorder':'total ascending'}, height=450, margin=dict(t=20, b=20, l=20, r=20))
    fig_bar.update_traces(texttemplate='₹ %{x:,.0f} Cr', textposition='outside')
    st.plotly_chart(fig_bar, use_container_width=True)

# ==========================================
# 2. Ministry Analysis
# ==========================================
elif view_mode == "Ministry Analysis":
    st.title("🏢 Ministry Specific Deep-Dive")
    st.markdown("Examine the details and budget distribution within a specific government ministry and its sub-departments.")
    
    selected_min = st.selectbox("Select Ministry", sorted(df_min['Name'].unique()))
    
    df_min_sel = df_min[df_min['Name'] == selected_min].sort_values(by='Year')
    df_dept_sel = df_dept[df_dept['Parent_Ministry'] == selected_min].sort_values(by=['Year', 'Serial_No'])
    
    # CAGR computation
    alloc_23 = df_min_sel[df_min_sel['Year'] == '2023-2024']['Total_Allocation'].values
    alloc_25 = df_min_sel[df_min_sel['Year'] == '2025-2026']['Total_Allocation'].values
    
    cagr_val = "N/A"
    if len(alloc_23) > 0 and len(alloc_25) > 0 and alloc_23[0] > 0:
        cagr_val = f"{(((alloc_25[0] / alloc_23[0])**(1/2) - 1)*100):.2f} %"
        
    latest_tot = df_min_sel[df_min_sel['Year'] == '2025-2026']['Total_Allocation'].values[0] if len(df_min_sel[df_min_sel['Year'] == '2025-2026']) > 0 else 0
    latest_rev = df_min_sel[df_min_sel['Year'] == '2025-2026']['Revenue_Allocation'].values[0] if len(df_min_sel[df_min_sel['Year'] == '2025-2026']) > 0 else 0
    latest_cap = df_min_sel[df_min_sel['Year'] == '2025-2026']['Capital_Allocation'].values[0] if len(df_min_sel[df_min_sel['Year'] == '2025-2026']) > 0 else 0
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-val">₹ {latest_tot:,.2f} Cr</div>
            <div class="kpi-lbl">LATEST ALLOCATION (FY 25-26)</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="kpi-card" style="border-top-color: #2ca02c;">
            <div class="kpi-val">₹ {latest_rev:,.2f} Cr</div>
            <div class="kpi-lbl">REVENUE EXP (FY 25-26)</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="kpi-card" style="border-top-color: #ff7f0e;">
            <div class="kpi-val">₹ {latest_cap:,.2f} Cr</div>
            <div class="kpi-lbl">CAPITAL EXP (FY 25-26)</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="kpi-card" style="border-top-color: #9467bd;">
            <div class="kpi-val">{cagr_val}</div>
            <div class="kpi-lbl">3-YEAR CAGR (2023-2026)</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    
    col_t_l, col_t_r = st.columns([1, 1])
    
    with col_t_l:
        st.subheader("Timeline Allocation Split")
        fig_split = go.Figure()
        fig_split.add_trace(go.Bar(
            x=df_min_sel['Year'], y=df_min_sel['Revenue_Allocation'],
            name='Revenue Allocation', marker_color='#4682B4'
        ))
        fig_split.add_trace(go.Bar(
            x=df_min_sel['Year'], y=df_min_sel['Capital_Allocation'],
            name='Capital Allocation', marker_color='#E9967A'
        ))
        fig_split.update_layout(barmode='stack', height=350, margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_split, use_container_width=True)
        
    with col_t_r:
        st.subheader("Department Breakdown (FY 2025-2026)")
        df_dept_latest = df_dept_sel[df_dept_sel['Year'] == '2025-2026']
        if len(df_dept_latest) > 0:
            fig_dept = px.bar(
                df_dept_latest, x='Total_Allocation', y='Name', 
                orientation='h', text='Total_Allocation',
                color='Total_Allocation', color_continuous_scale='Tealgrn'
            )
            fig_dept.update_layout(yaxis={'categoryorder':'total ascending'}, showlegend=False, height=350, margin=dict(t=20, b=20, l=20, r=20))
            fig_dept.update_traces(texttemplate='₹ %{x:,.0f} Cr', textposition='outside')
            st.plotly_chart(fig_dept, use_container_width=True)
        else:
            st.info("No sub-departments found under this Ministry. This ministry operates as a single entity.")
            
    st.markdown("---")
    st.subheader("Complete Historical Allocations Table")
    # Clean table representation
    table_df = df_min_sel[['Year', 'Revenue_Allocation', 'Capital_Allocation', 'Total_Allocation', 'Page_No']].copy()
    table_df.columns = ['Financial Year', 'Revenue (₹ Cr)', 'Capital (₹ Cr)', 'Total (₹ Cr)', 'Page Reference']
    st.dataframe(table_df.style.format({
        'Revenue (₹ Cr)': '{:,.2f}',
        'Capital (₹ Cr)': '{:,.2f}',
        'Total (₹ Cr)': '{:,.2f}'
    }), use_container_width=True)

# ==========================================
# 3. Growth & CAGR Trends
# ==========================================
elif view_mode == "Growth & CAGR Trends":
    st.title("📈 Growth Dynamics & CAGR Trends")
    st.markdown("Analyze Compound Annual Growth Rates (CAGR) and identify the fastest growing and declining ministries.")
    
    # Compute CAGR for all ministries
    df_pivot = df_min.pivot(index='Name', columns='Year', values='Total_Allocation')
    df_pivot['YoY_24_25_%'] = ((df_pivot['2024-2025'] - df_pivot['2023-2024']) / df_pivot['2023-2024']) * 100
    df_pivot['YoY_25_26_%'] = ((df_pivot['2025-2026'] - df_pivot['2024-2025']) / df_pivot['2024-2025']) * 100
    # Safe CAGR computation
    df_pivot['CAGR_%'] = ((df_pivot['2025-2026'] / df_pivot['2023-2024'])**(1/2) - 1) * 100
    
    df_pivot = df_pivot.reset_index()
    
    col_tr_l, col_tr_r = st.columns(2)
    
    with col_tr_l:
        st.subheader("🚀 Fastest Growing Ministries (CAGR %)")
        top_growers = df_pivot.sort_values(by='CAGR_%', ascending=False).head(5)
        fig_grow = px.bar(
            top_growers, x='CAGR_%', y='Name', orientation='h',
            text='CAGR_%', color='CAGR_%', color_continuous_scale='Greens'
        )
        fig_grow.update_layout(yaxis={'categoryorder':'total ascending'}, showlegend=False, height=350, margin=dict(t=20, b=20, l=20, r=20))
        fig_grow.update_traces(texttemplate='%{x:.2f}%', textposition='outside')
        st.plotly_chart(fig_grow, use_container_width=True)
        
    with col_tr_r:
        st.subheader("📉 Steepest Declining Ministries (CAGR %)")
        declining = df_pivot[df_pivot['CAGR_%'] < 0].sort_values(by='CAGR_%').head(5)
        if len(declining) > 0:
            fig_dec = px.bar(
                declining, x='CAGR_%', y='Name', orientation='h',
                text='CAGR_%', color='CAGR_%', color_continuous_scale='Reds_r'
            )
            fig_dec.update_layout(yaxis={'categoryorder':'total descending'}, showlegend=False, height=350, margin=dict(t=20, b=20, l=20, r=20))
            fig_dec.update_traces(texttemplate='%{x:.2f}%', textposition='outside')
            st.plotly_chart(fig_dec, use_container_width=True)
        else:
            st.info("No ministries recorded negative CAGR across these years.")
            
    st.markdown("---")
    st.subheader("Complete Ministry Growth Table")
    # Display table formatted nicely
    grow_display = df_pivot[['Name', '2023-2024', '2024-2025', '2025-2026', 'YoY_24_25_%', 'YoY_25_26_%', 'CAGR_%']].copy()
    grow_display.columns = ['Ministry Name', 'FY 23-24 (₹ Cr)', 'FY 24-25 (₹ Cr)', 'FY 25-26 (₹ Cr)', 'YoY Growth 23-24 to 24-25 (%)', 'YoY Growth 24-25 to 25-26 (%)', '3-Year CAGR (%)']
    st.dataframe(grow_display.style.format({
        'FY 23-24 (₹ Cr)': '{:,.2f}',
        'FY 24-25 (₹ Cr)': '{:,.2f}',
        'FY 25-26 (₹ Cr)': '{:,.2f}',
        'YoY Growth 23-24 to 24-25 (%)': '{:.2f}%',
        'YoY Growth 24-25 to 25-26 (%)': '{:.2f}%',
        '3-Year CAGR (%)': '{:.2f}%'
    }), use_container_width=True)

# ==========================================
# 4. Future Projections
# ==========================================
elif view_mode == "Future Projections":
    st.title("🔮 Predictive Projections & Forecasting")
    st.markdown("Examine the future projections for major ministries over the next 3 financial years (FY 2026-27, FY 2027-28, and FY 2028-29) based on Linear Regression and Facebook Prophet models.")
    
    if df_fc is None:
        st.warning("Forecasting projections not found! Run the forecasting script first.")
    else:
        selected_min_fc = st.selectbox("Select Ministry to View Projections", sorted(df_fc['Ministry'].unique()))
        
        df_m_fc = df_fc[df_fc['Ministry'] == selected_min_fc]
        
        # Split into historical and forecasted
        hist_df = df_m_fc[df_m_fc['Type'] == 'Historical']
        fc_df = df_m_fc[df_m_fc['Type'] == 'Forecasted']
        
        # Display charts
        fig_fc = go.Figure()
        
        # Actual Line
        fig_fc.add_trace(go.Scatter(
            x=hist_df['Year'], y=hist_df['Actual'],
            mode='lines+markers', name='Actual Allocations',
            line=dict(color='#333333', width=3),
            marker=dict(size=8)
        ))
        
        # Linear Regression Projections (includes historical fit)
        fig_fc.add_trace(go.Scatter(
            x=df_m_fc['Year'], y=df_m_fc['LR_Forecast'],
            mode='lines+markers', name='Linear Regression Projection',
            line=dict(color='#4682B4', dash='dash', width=2),
            marker=dict(size=6, symbol='x')
        ))
        
        # Prophet Projections
        fig_fc.add_trace(go.Scatter(
            x=df_m_fc['Year'], y=df_m_fc['Prophet_Forecast'],
            mode='lines+markers', name='Prophet Projection',
            line=dict(color='#CD5C5C', dash='dot', width=2),
            marker=dict(size=6, symbol='square')
        ))
        
        fig_fc.update_layout(
            title=f"Predictive Models Projections for {selected_min_fc}",
            xaxis_title="Financial Year",
            yaxis_title="Allocation (in Rs. Crores)",
            legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
            height=450, margin=dict(t=40, b=20, l=20, r=20)
        )
        st.plotly_chart(fig_fc, use_container_width=True)
        
        st.markdown("---")
        
        # Comparison Table
        st.subheader("Projections Comparison Data Table")
        
        col_tbl_l, col_tbl_r = st.columns([2, 1])
        
        with col_tbl_l:
            tbl_fc_df = df_m_fc[['Year', 'Type', 'Actual', 'LR_Forecast', 'Prophet_Forecast']].copy()
            tbl_fc_df.columns = ['Financial Year', 'Data Type', 'Actual (₹ Cr)', 'Linear Regression (₹ Cr)', 'Prophet Projection (₹ Cr)']
            st.dataframe(tbl_fc_df.style.format({
                'Actual (₹ Cr)': lambda x: f"{x:,.2f}" if pd.notnull(x) else "-",
                'Linear Regression (₹ Cr)': '{:,.2f}',
                'Prophet Projection (₹ Cr)': '{:,.2f}'
            }), use_container_width=True)
            
        with col_tbl_r:
            st.markdown("### Modeling Assumptions")
            st.markdown("""
            > [!NOTE]
            > **Data Limitation Caution**:
            > Projections are fitted using exactly 3 historical data points (FY 23-24, FY 24-25, FY 25-26).
            
            - **Linear Regression**: Assumes the budget will continue to change at a constant yearly absolute increment calculated using OLS.
            - **Prophet**: With seasonalities disabled, acts as a trend model that incorporates slight regularization to prevent extreme slope variations.
            - **Model Fit**: In almost all cases, the models run very close because they linearize the short 3-year historical pattern.
            """)
