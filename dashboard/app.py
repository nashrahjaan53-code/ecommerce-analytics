"""
E-commerce Analytics Dashboard
Interactive Streamlit application
"""
import sys
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database import ECommerceDB
from src.analytics import AnalyticsEngine

# Page configuration
st.set_page_config(
    page_title="E-commerce Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styles
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

def get_analytics():
    """Get fresh analytics engine without caching database connection"""
    db = ECommerceDB('data/ecommerce.db')
    db.connect()
    return AnalyticsEngine(db)

def main():
    st.title("🛒 E-commerce Analytics Dashboard")
    st.markdown("---")
    
    # Get data (fresh connection to avoid threading issues)
    analytics = get_analytics()
    
    # Sidebar
    st.sidebar.header("📊 Dashboard Controls")
    selected_tab = st.sidebar.radio(
        "Select View",
        ["📈 Overview", "👥 Customer Analytics", "📦 Product Intelligence", 
         "🌍 Geographic Analysis", "🎯 Advanced Metrics"]
    )
    
    # ==================== OVERVIEW TAB ====================
    if selected_tab == "📈 Overview":
        st.header("Business Overview")
        
        kpis = analytics.get_kpis()
        
        # KPI Metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric("Total Revenue", f"${kpis['total_revenue']:,.0f}", delta="+12.5%")
        with col2:
            st.metric("Total Orders", kpis['total_orders'], delta="+8.2%")
        with col3:
            st.metric("Total Customers", kpis['total_customers'], delta="+5.3%")
        with col4:
            st.metric("Avg Order Value", f"${kpis['avg_order_value']:.2f}", delta="+3.1%")
        with col5:
            st.metric("Repeat Rate", f"{kpis['repeat_rate']:.1f}%", delta="+2.5%")
        
        st.markdown("---")
        
        # Revenue trends by orders
        col1, col2 = st.columns(2)
        
        with col1:
            orders = db.get_data('''
                SELECT order_date, SUM(total_amount) as daily_revenue, COUNT(*) as order_count
                FROM orders WHERE status = 'Completed'
                GROUP BY order_date ORDER BY order_date
            ''')
            orders['order_date'] = pd.to_datetime(orders['order_date'])
            
            fig_revenue = px.line(
                orders, x='order_date', y='daily_revenue',
                title='Daily Revenue Trend',
                labels={'order_date': 'Date', 'daily_revenue': 'Revenue ($)'},
                markers=True
            )
            st.plotly_chart(fig_revenue, use_container_width=True)
        
        with col2:
            fig_orders = px.bar(
                orders, x='order_date', y='order_count',
                title='Daily Order Count',
                labels={'order_date': 'Date', 'order_count': 'Orders'},
                color_discrete_sequence=['#667eea']
            )
            st.plotly_chart(fig_orders, use_container_width=True)
    
    # ==================== CUSTOMER ANALYTICS TAB ====================
    elif selected_tab == "👥 Customer Analytics":
        st.header("Customer Segmentation & Analysis")
        
        rfm = analytics.get_rfm_analysis()
        
        # Segment distribution
        col1, col2 = st.columns(2)
        
        with col1:
            segment_counts = rfm['segment'].value_counts()
            colors = {'Champions': '#FF6B6B', 'Loyal': '#4ECDC4', 'Potential': '#45B7D1',
                     'At-Risk': '#FFA07A', 'Lost': '#95E1D3'}
            
            fig_segment = px.pie(
                values=segment_counts.values,
                names=segment_counts.index,
                title='Customer Segments',
                color_discrete_map=colors
            )
            st.plotly_chart(fig_segment, use_container_width=True)
        
        with col2:
            segment_stats = rfm.groupby('segment').agg({
                'monetary': 'mean',
                'frequency': 'mean',
                'recency': 'mean'
            }).round(2)
            
            st.subheader("Segment Metrics")
            st.dataframe(segment_stats, use_container_width=True)
        
        st.markdown("---")
        
        # RFM Scatter (Recency vs Monetary)
        fig_rfm = px.scatter(
            rfm, x='recency', y='monetary', color='segment',
            size='frequency', hover_name='customer_name',
            title='RFM Analysis: Recency vs Monetary Value',
            color_discrete_map=colors,
            labels={'recency': 'Days Since Purchase', 'monetary': 'Total Spend ($)'}
        )
        st.plotly_chart(fig_rfm, use_container_width=True)
        
        # Top customers
        st.subheader("🏆 Top 10 Customers")
        top_customers = rfm.nlargest(10, 'monetary')[['customer_name', 'monetary', 'frequency', 'segment']]
        st.dataframe(top_customers, use_container_width=True)
    
    # ==================== PRODUCT ANALYTICS TAB ====================
    elif selected_tab == "📦 Product Intelligence":
        st.header("Product Performance Analysis")
        
        products = analytics.get_product_analytics()
        
        col1, col2 = st.columns(2)
        
        with col1:
            top_revenue = products.nlargest(10, 'revenue')
            fig_revenue = px.barh(
                top_revenue, x='revenue', y='product_name',
                title='Top 10 Products by Revenue',
                color='profit_margin',
                color_continuous_scale='viridis'
            )
            st.plotly_chart(fig_revenue, use_container_width=True)
        
        with col2:
            fig_units = px.bar(
                products.nlargest(10, 'units_sold'),
                x='product_name', y='units_sold',
                title='Top 10 Products by Units Sold',
                color_discrete_sequence=['#667eea']
            )
            st.plotly_chart(fig_units, use_container_width=True)
        
        st.markdown("---")
        
        # Category analysis
        category_stats = products.groupby('category').agg({
            'revenue': 'sum',
            'units_sold': 'sum',
            'profit': 'sum'
        }).reset_index().sort_values('revenue', ascending=False)
        
        fig_category = px.pie(
            category_stats, values='revenue', names='category',
            title='Revenue by Category'
        )
        st.plotly_chart(fig_category, use_container_width=True)
        
        st.subheader("📊 Product Details")
        st.dataframe(
            products[['product_name', 'category', 'units_sold', 'revenue', 'profit', 'profit_margin']].sort_values('revenue', ascending=False),
            use_container_width=True
        )
    
    # ==================== GEOGRAPHIC ANALYSIS TAB ====================
    elif selected_tab == "🌍 Geographic Analysis":
        st.header("Geographic Sales Distribution")
        
        geo = analytics.get_geographic_analysis()
        
        col1, col2 = st.columns(2)
        
        with col1:
            country_sales = geo.groupby('country').agg({'total_revenue': 'sum'}).reset_index().sort_values('total_revenue', ascending=False)
            fig_country = px.bar(
                country_sales, x='country', y='total_revenue',
                title='Revenue by Country',
                color_discrete_sequence=['#667eea']
            )
            st.plotly_chart(fig_country, use_container_width=True)
        
        with col2:
            region_sales = geo.groupby('region').agg({'total_revenue': 'sum'}).reset_index().sort_values('total_revenue', ascending=False)
            fig_region = px.pie(
                region_sales, values='total_revenue', names='region',
                title='Revenue Distribution by Region'
            )
            st.plotly_chart(fig_region, use_container_width=True)
        
        st.markdown("---")
        st.subheader("🗺️ Geographic Metrics")
        st.dataframe(geo.sort_values('total_revenue', ascending=False), use_container_width=True)
    
    # ==================== ADVANCED METRICS TAB ====================
    elif selected_tab == "🎯 Advanced Metrics":
        st.header("Advanced Analytics")
        
        cohort = analytics.get_cohort_analysis()
        
        if not cohort.empty:
            st.subheader("📅 Cohort Retention Analysis")
            
            # Normalize cohort to percentage
            cohort_pct = cohort.div(cohort.iloc[:, 0], axis=0) * 100
            
            fig_cohort = px.imshow(
                cohort_pct, labels=dict(x="Months Since Signup", y="Cohort Month", color="Retention %"),
                title='Customer Retention by Cohort',
                color_continuous_scale='RdYlGn'
            )
            st.plotly_chart(fig_cohort, use_container_width=True)
            
            st.dataframe(cohort_pct.round(1), use_container_width=True)
        
        st.markdown("---")
        
        # Customer lifetime value distribution
        rfm = analytics.get_rfm_analysis()
        fig_clv = px.histogram(
            rfm, x='monetary', nbins=30,
            title='Customer Lifetime Value Distribution',
            labels={'monetary': 'Total Spend ($)'},
            color_discrete_sequence=['#667eea']
        )
        st.plotly_chart(fig_clv, use_container_width=True)

if __name__ == '__main__':
    main()
