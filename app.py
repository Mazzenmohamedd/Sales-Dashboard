import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------------------------------------------------------
# Configuration and Styling
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Sales Analytics AI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject custom CSS for premium dark glassmorphism UI
st.markdown("""
<style>
/* Main App Background */
.stApp {
    background: linear-gradient(135deg, #020617, #071A2F, #031B34);
    color: #ffffff;
}

/* Sidebar with Glass Effect */
section[data-testid="stSidebar"] {
    background: rgba(15, 23, 42, 0.6) !important;
    backdrop-filter: blur(12px);
    border-right: 1px solid rgba(255, 255, 255, 0.08);
}

/* Metric Container styling (Glassmorphism) */
div[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(10px);
    border-radius: 16px;
    padding: 20px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
}

/* General metric text color */
[data-testid="stMetricValue"] {
    color: #60A5FA !important;
    font-weight: 700 !important;
}

/* Dataframe and Chart container styling */
div[data-testid="stDataFrame"], div[data-testid="stPlotlyChart"] {
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(10px);
    border-radius: 16px;
    padding: 15px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
}

/* Info boxes / error boxes */
div[data-testid="stAlert"] {
    background: rgba(255, 255, 255, 0.08) !important;
    backdrop-filter: blur(10px);
    color: white !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 12px;
}

/* File uploader hover and style */
[data-testid="stFileUploadDropzone"] {
    background-color: rgba(255, 255, 255, 0.02);
    border: 1px dashed #3B82F6;
    border-radius: 12px;
}

/* Typography styling */
h1, h2, h3 {
    font-family: 'Inter', sans-serif;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Sidebar Layout
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("<h1>✨ AI Sales Hub</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #94A3B8;'>Instant Intelligent Analytics</p>", unsafe_allow_html=True)
    st.divider()
    
    st.markdown("### Upload Data")
    st.markdown("<p style='font-size: 14px; color: #94A3B8;'>Please upload your sales dataset below.</p>", unsafe_allow_html=True)
    
    # 1. File Upload: Allows users to upload CSV files (and XLSX to support the provided test data)
    uploaded_file = st.file_uploader("", type=["csv", "xlsx"])

# -----------------------------------------------------------------------------
# Main App Layout
# -----------------------------------------------------------------------------
st.markdown("<h1>Dashboard Overview</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #94A3B8; font-size: 16px;'>Gain real-time insights from your latest sales data using advanced visualization.</p>", unsafe_allow_html=True)
st.write("") # spacing

if uploaded_file is None:
    # 6. Error Handling: No file uploaded
    st.info("👋 Welcome! Please upload a CSV file from the sidebar to begin analyzing your sales data.")
else:
    try:
        # 1. File Upload: Read the uploaded file using Pandas
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
            
        # Clean column names (strip whitespace)
        df.columns = df.columns.astype(str).str.strip()
        
        # Make a mapping for case-insensitive lookup
        col_map = {col.lower(): col for col in df.columns}
        
        # 1. Dynamically find the Sales column (must be numeric)
        sales_col = None
        
        # Try finding a column containing 'sales', 'revenue', or 'amount'
        for col_lower, original_col in col_map.items():
            if 'sales' in col_lower or 'revenue' in col_lower or 'amount' in col_lower or 'total' in col_lower:
                if pd.api.types.is_numeric_dtype(df[original_col]):
                    sales_col = original_col
                    break
                    
        # If still not found, just pick the first numeric column available
        if not sales_col:
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) > 0:
                sales_col = numeric_cols[0]

        # 2. Dynamically find the Region/Grouping column
        region_col = None
        # Try finding a column containing 'region', 'city', 'state', or 'category'
        for col_lower, original_col in col_map.items():
            if 'region' in col_lower or 'city' in col_lower or 'state' in col_lower or 'country' in col_lower or 'category' in col_lower:
                region_col = original_col
                break
                
        # If still not found, pick the first non-numeric (text/object) column
        if not region_col:
            object_cols = df.select_dtypes(include=['object', 'string', 'category']).columns
            if len(object_cols) > 0:
                region_col = object_cols[0]
        
        missing_columns = []
        if not sales_col:
            missing_columns.append("Numeric column for Sales")
        if not region_col:
            missing_columns.append("Text column for Region/Category")
        
        if missing_columns:
            st.error(f"❌ Error: The uploaded dataset is missing required columns: {', '.join(missing_columns)}")
            st.info(f"Available columns in your file are: {', '.join(df.columns)}")
        else:
            # 3. Data Analysis: Calculate Total Sales
            total_sales = df[sales_col].sum()
            
            # Display Metric Card
            st.metric(label="Total Sales", value=f"${total_sales:,.2f}")
            
            st.write("---")
            
            # Layout columns for preview and chart
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.markdown("### 📋 Data Preview")
                st.markdown("<p style='color: #94A3B8; font-size: 14px;'>First 5 rows of the dataset</p>", unsafe_allow_html=True)
                
                # 2. Data Preview: Show first 5 rows
                st.dataframe(df.head(), use_container_width=True)
                
            with col2:
                st.markdown("### 📊 Sales by Region")
                st.markdown("<p style='color: #94A3B8; font-size: 14px;'>Distribution of sales across different regions</p>", unsafe_allow_html=True)
                
                # 4. Visualization: Bar Chart Grouped by Region
                region_sales = df.groupby(region_col)[sales_col].sum().reset_index()
                
                # Using Plotly for a cleaner and more modern UI
                fig = px.bar(
                    region_sales, 
                    x=region_col, 
                    y=sales_col,
                    color_discrete_sequence=["#3B82F6"]
                )
                
                # Update layout for transparent background to match dark theme
                fig.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="white"),
                    xaxis=dict(showgrid=False),
                    yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.1)"),
                    margin=dict(l=20, r=20, t=20, b=20)
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
    except Exception as e:
        st.error(f"❌ An error occurred while reading the file: {e}")
