import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import awswrangler as wr
import os
from dotenv import load_dotenv
from datetime import datetime

# Load environment
load_dotenv()

# Page config
st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Cache data loading
@st.cache_data(ttl=300)
def load_gold_data(table_name):
    """Load data from S3 gold layer"""
    bucket = os.getenv('S3_BUCKET_PROCESSED')
    path = f"s3://{bucket}/gold/sales/{table_name}/"
    
    try:
        df = wr.s3.read_parquet(path, dataset=True)
        return df
    except Exception as e:
        st.error(f"Error loading {table_name}: {e}")
        return None

# Main app
def main():
    # Header
    st.markdown('<h1 class="main-header">🚀 Sales Analytics Dashboard</h1>', unsafe_allow_html=True)
    st.markdown(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Sidebar
    st.sidebar.title("📊 Navigation")
    
    page = st.sidebar.radio(
        "Select View:",
        ["Overview", "Daily Trends", "Product Analysis", "Regional Performance", "Customer Insights"]
    )
    
    # Load data
    with st.spinner("Loading data from S3..."):
        daily_sales = load_gold_data('daily_sales')
        product_perf = load_gold_data('product_performance')
        regional = load_gold_data('regional_analysis')
        customer = load_gold_data('customer_analysis')
    
    # OVERVIEW PAGE
    if page == "Overview":
        st.header("📈 Business Overview")
        
        if daily_sales is not None:
            # KPI Metrics
            col1, col2, col3, col4 = st.columns(4)
            
            total_revenue = daily_sales['total_revenue'].sum()
            total_orders = daily_sales['total_orders'].sum()
            avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
            num_days = len(daily_sales)
            
            with col1:
                st.metric("💰 Total Revenue", f"${total_revenue:,.2f}")
            
            with col2:
                st.metric("🛒 Total Orders", f"{int(total_orders):,}")
            
            with col3:
                st.metric("📊 Avg Order Value", f"${avg_order_value:.2f}")
            
            with col4:
                st.metric("📅 Days of Data", num_days)
            
            st.markdown("---")
            
            # Quick Stats
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🏆 Top 5 Products")
                if product_perf is not None:
                    top_5 = product_perf.head(5)[['product', 'total_revenue']]
                    top_5['total_revenue'] = top_5['total_revenue'].apply(lambda x: f"${x:,.2f}")
                    st.dataframe(top_5, use_container_width=True, hide_index=True)
            
            with col2:
                st.subheader("🌍 Top Regions")
                if regional is not None:
                    top_regions = regional.nlargest(5, 'total_revenue')[['country', 'total_revenue']]
                    top_regions['total_revenue'] = top_regions['total_revenue'].apply(lambda x: f"${x:,.2f}")
                    st.dataframe(top_regions, use_container_width=True, hide_index=True)
    
    # DAILY TRENDS PAGE
    elif page == "Daily Trends":
        st.header("📅 Daily Sales Trends")
        
        if daily_sales is not None:
            # Line chart
            fig = px.line(
                daily_sales,
                x='date',
                y='total_revenue',
                title='Daily Revenue Trend',
                markers=True
            )
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)
            
            # Orders trend
            fig2 = px.bar(
                daily_sales,
                x='date',
                y='total_orders',
                title='Daily Orders Count',
                color='total_orders',
                color_continuous_scale='Blues'
            )
            fig2.update_layout(height=400)
            st.plotly_chart(fig2, use_container_width=True)
    
    # PRODUCT ANALYSIS PAGE
    elif page == "Product Analysis":
        st.header("🛍️ Product Performance")
        
        if product_perf is not None:
            # Top products bar chart
            top_10 = product_perf.head(10)
            
            fig = px.bar(
                top_10,
                x='total_revenue',
                y='product',
                orientation='h',
                title='Top 10 Products by Revenue',
                color='total_revenue',
                color_continuous_scale='Viridis'
            )
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)
            
            # Product metrics
            col1, col2 = st.columns(2)
            
            with col1:
                # Pie chart - top 5 products
                fig_pie = px.pie(
                    product_perf.head(5),
                    values='total_revenue',
                    names='product',
                    title='Revenue Distribution (Top 5)'
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col2:
                # Table
                st.subheader("Product Details")
                product_perf['total_revenue'] = product_perf['total_revenue'].apply(lambda x: f"${x:,.2f}")
                st.dataframe(product_perf, use_container_width=True, height=400)
    
    # REGIONAL PERFORMANCE PAGE
    elif page == "Regional Performance":
        st.header("🌍 Regional Analysis")
        
        if regional is not None:
            # Bar chart
            fig = px.bar(
                regional.sort_values('total_revenue', ascending=False),
                x='country',
                y='total_revenue',
                color='region',
                title='Revenue by Country and Region',
                barmode='group'
            )
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)
            
            # Treemap
            fig_tree = px.treemap(
                regional,
                path=['country', 'region'],
                values='total_revenue',
                title='Revenue Distribution by Geography',
                color='total_revenue',
                color_continuous_scale='RdYlGn'
            )
            fig_tree.update_layout(height=500)
            st.plotly_chart(fig_tree, use_container_width=True)
    
    # CUSTOMER INSIGHTS PAGE
    elif page == "Customer Insights":
        st.header("👥 Customer Analysis")
        
        if customer is not None:
            # KPIs
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("👥 Total Customers", f"{len(customer):,}")
            
            with col2:
                st.metric("📦 Avg Orders/Customer", f"{customer['total_orders'].mean():.1f}")
            
            with col3:
                st.metric("💵 Avg Customer Value", f"${customer['total_spent'].mean():,.2f}")
            
            st.markdown("---")
            
            # Customer distribution
            col1, col2 = st.columns(2)
            
            with col1:
                # Histogram
                fig_hist = px.histogram(
                    customer,
                    x='total_spent',
                    nbins=30,
                    title='Customer Spending Distribution',
                    color_discrete_sequence=['#1f77b4']
                )
                st.plotly_chart(fig_hist, use_container_width=True)
            
            with col2:
                # Top customers
                st.subheader("🏆 Top 10 Customers")
                top_customers = customer.nlargest(10, 'total_spent')[['customer_id', 'total_spent', 'total_orders']]
                top_customers['total_spent'] = top_customers['total_spent'].apply(lambda x: f"${x:,.2f}")
                st.dataframe(top_customers, use_container_width=True, hide_index=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray;'>
        <p>🚀 AWS Modern Data Platform | Built with Streamlit, AWS S3, and Python</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()